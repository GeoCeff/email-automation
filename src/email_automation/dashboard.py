from __future__ import annotations

from dataclasses import dataclass
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse
import base64
import csv
import io
import json
import secrets
import webbrowser

from .ai import draft_reply
from .config import ConfigError, SmtpConfig, load_config
from .contacts import EMAIL_RE, Contact, normalize_email, read_contacts
from .dashboard_assets import DASHBOARD_HTML
from .database import add_schedule, check_user, list_schedules, users_exist
from .mailbox import build_message
from .safety import (
    BLOCKED_REPLY_STATUSES,
    append_suppression,
    message_requests_unsubscribe,
    read_suppression,
    sent_successful_recipients,
)
from .store import append_rows, read_fieldnames, read_rows, read_values, write_rows
from .templates import render_template, render_text


DEFAULT_SUBJECT = "Quick note for {company}"
SENT_FIELDS = ["sent_at", "email", "subject", "status", "message_id", "error"]
REPLY_FIELDS = [
    "collected_at",
    "status",
    "category",
    "email",
    "name",
    "subject",
    "date",
    "message_id",
    "in_reply_to",
    "references",
    "body_preview",
    "body",
]
CONTACT_FIELDS = ["email", "first_name", "last_name", "company", "opt_in", "consent_source", "notes"]
DOWNLOADS = {
    "contacts": ("contacts.csv", "contacts"),
    "sent": ("sent.csv", "sent_log"),
    "replies": ("replies.csv", "replies"),
    "responses": ("responses.csv", "responses"),
    "suppression": ("suppression.csv", "suppression"),
}


@dataclass(frozen=True)
class DashboardPaths:
    root: Path
    env: Path
    contacts: Path
    sent_log: Path
    replies: Path
    responses: Path
    suppression: Path
    outreach_template: Path
    reply_template: Path

    @classmethod
    def from_root(cls, root: Path) -> DashboardPaths:
        root = root.resolve()
        return cls(
            root=root,
            env=root / ".env",
            contacts=root / "data" / "contacts.csv",
            sent_log=root / "data" / "sent.csv",
            replies=root / "data" / "replies.csv",
            responses=root / "data" / "responses.csv",
            suppression=root / "data" / "suppression.csv",
            outreach_template=root / "templates" / "outreach.txt",
            reply_template=root / "templates" / "reply.txt",
        )


def read_text_if_exists(path: Path) -> str:
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8")


def first_rows(rows: list[dict[str, str]], limit: int = 200) -> list[dict[str, str]]:
    return rows[:limit]


def contact_rows(paths: DashboardPaths, suppressed: set[str]) -> tuple[list[dict[str, str]], list[str]]:
    issues: list[str] = []
    rows = read_rows(paths.contacts)
    contacts: list[dict[str, str]] = []
    for row in rows:
        email = row.get("email", "")
        normalized = normalize_email(email)
        contacts.append(
            {
                "email": email,
                "name": " ".join(part for part in [row.get("first_name", ""), row.get("last_name", "")] if part).strip()
                or email,
                "company": row.get("company", ""),
                "opt_in": row.get("opt_in", ""),
                "consent_source": row.get("consent_source", ""),
                "suppressed": normalized in suppressed,
            }
        )

    try:
        read_contacts(paths.contacts, blocked_emails=suppressed)
    except (FileNotFoundError, ValueError) as exc:
        issues.append(str(exc))

    return contacts, issues


def config_issues(paths: DashboardPaths) -> list[str]:
    issues: list[str] = []
    try:
        config = load_config(paths.env)
    except ConfigError as exc:
        return [str(exc)]

    if config.smtp.password == "replace-me" or config.imap.password == "replace-me":
        issues.append("Mailbox password still looks like the example value.")
    if config.smtp.use_tls and config.smtp.starttls:
        issues.append("SMTP_USE_TLS and SMTP_STARTTLS are both true; usually only one is needed.")
    return issues


def dashboard_state(paths: DashboardPaths) -> dict[str, Any]:
    suppressed = read_suppression(paths.suppression)
    contacts, contact_issues = contact_rows(paths, suppressed)
    sent = read_rows(paths.sent_log)
    replies = read_rows(paths.replies)
    responses = read_rows(paths.responses)
    suppression = read_rows(paths.suppression)

    eligible_contacts = 0
    try:
        eligible_contacts = len(read_contacts(paths.contacts, blocked_emails=suppressed))
    except (FileNotFoundError, ValueError):
        eligible_contacts = 0

    issues = []
    for required in [paths.contacts, paths.outreach_template, paths.reply_template]:
        if not required.exists():
            issues.append(f"Missing file: {required.relative_to(paths.root)}")
    issues.extend(contact_issues)
    issues.extend(config_issues(paths))

    approved_replies = sum(1 for row in replies if (row.get("status") or "").lower() in {"approved", "ready"})
    unsubscribe_replies = sum(1 for row in replies if (row.get("category") or "").lower() == "unsubscribe")
    sent_success = sum(1 for row in sent if row.get("status") == "sent")
    response_success = sum(1 for row in responses if row.get("status") == "sent")

    return {
        "project_root": str(paths.root),
        "issues": issues,
        "stats": {
            "contacts": len(contacts),
            "eligible_contacts": eligible_contacts,
            "suppressed": len(suppression),
            "sent": sent_success,
            "sent_log_rows": len(sent),
            "replies": len(replies),
            "approved_replies": approved_replies,
            "unsubscribe_replies": unsubscribe_replies,
            "responses": response_success,
        },
        "contacts": first_rows(contacts),
        "sent": first_rows(list(reversed(sent))),
        "replies": first_rows(list(reversed(replies))),
        "responses": first_rows(list(reversed(responses))),
        "suppression": first_rows(list(reversed(suppression))),
        "queue": send_queue(paths),
        "schedules": list_schedules(paths.root),
        "users_enabled": users_exist(paths.root),
        "templates": {
            "outreach": read_text_if_exists(paths.outreach_template),
            "reply": read_text_if_exists(paths.reply_template),
        },
        "defaults": {"subject": DEFAULT_SUBJECT},
    }


def update_reply_status(paths: DashboardPaths, *, message_id: str, email: str, status: str) -> bool:
    allowed_statuses = {"new", "approved", "ready", "skip", "closed", "suppressed"}
    status = status.strip().lower()
    if status not in allowed_statuses:
        raise ValueError(f"Status must be one of: {', '.join(sorted(allowed_statuses))}")

    rows = read_rows(paths.replies)
    fieldnames = read_fieldnames(paths.replies) or REPLY_FIELDS
    if "status" not in fieldnames:
        fieldnames.insert(1, "status")

    updated = False
    normalized_email = normalize_email(email)
    for row in rows:
        message_matches = bool(message_id) and row.get("message_id") == message_id
        email_matches = bool(normalized_email) and normalize_email(row.get("email", "")) == normalized_email
        if message_matches or (not message_id and email_matches):
            row["status"] = status
            updated = True
            break

    if not updated:
        return False

    write_rows(paths.replies, fieldnames, rows)
    return True


def update_reply_statuses(paths: DashboardPaths, *, message_ids: list[str], status: str) -> int:
    count = 0
    for message_id in message_ids:
        if update_reply_status(paths, message_id=message_id, email="", status=status):
            count += 1
    return count


def save_template(paths: DashboardPaths, *, kind: str, content: str) -> Path:
    destinations = {
        "outreach": paths.outreach_template,
        "reply": paths.reply_template,
    }
    if kind not in destinations:
        raise ValueError("Template kind must be 'outreach' or 'reply'.")
    destination = destinations[kind]
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(content, encoding="utf-8")
    return destination


def import_contacts(paths: DashboardPaths, csv_text: str, *, mode: str) -> int:
    rows = list(csv.DictReader(io.StringIO(csv_text)))
    if not rows:
        return 0
    if "email" not in (rows[0].keys()):
        raise ValueError("Contacts CSV must include an email column.")
    for row in rows:
        email = (row.get("email") or "").strip()
        if not EMAIL_RE.match(email):
            raise ValueError(f"Invalid email address: {email}")

    fieldnames = list(rows[0].keys())
    for field in CONTACT_FIELDS:
        if field not in fieldnames:
            fieldnames.append(field)
    if mode == "replace":
        return write_rows(paths.contacts, fieldnames, rows)
    if mode != "append":
        raise ValueError("Import mode must be append or replace.")

    existing = {normalize_email(row.get("email", "")) for row in read_rows(paths.contacts)}
    new_rows = [row for row in rows if normalize_email(row.get("email", "")) not in existing]
    return append_rows(paths.contacts, fieldnames, new_rows)


def add_contact(paths: DashboardPaths, payload: dict[str, Any]) -> bool:
    email = str(payload.get("email", "")).strip()
    if not EMAIL_RE.match(email):
        raise ValueError("A valid email address is required.")

    existing = {normalize_email(row.get("email", "")) for row in read_rows(paths.contacts)}
    if normalize_email(email) in existing:
        raise ValueError("Contact already exists.")

    fieldnames = read_fieldnames(paths.contacts) or CONTACT_FIELDS
    for required in CONTACT_FIELDS:
        if required not in fieldnames:
            fieldnames.append(required)

    row = {
        "email": email,
        "first_name": str(payload.get("first_name", "")).strip(),
        "last_name": str(payload.get("last_name", "")).strip(),
        "company": str(payload.get("company", "")).strip(),
        "opt_in": str(payload.get("opt_in", "yes")).strip() or "yes",
        "consent_source": str(payload.get("consent_source", "")).strip(),
        "notes": str(payload.get("notes", "")).strip(),
    }
    append_rows(paths.contacts, fieldnames, [row])
    return True


def send_queue(paths: DashboardPaths, limit: int = 200) -> list[dict[str, str]]:
    suppressed = read_suppression(paths.suppression)
    already_sent = sent_successful_recipients(paths.sent_log)
    try:
        contacts = read_contacts(paths.contacts, blocked_emails=suppressed)
    except (FileNotFoundError, ValueError):
        return []
    rows = []
    for contact in contacts:
        if normalize_email(contact.email) in already_sent:
            continue
        rows.append(
            {
                "email": contact.email,
                "name": contact.display_name,
                "company": contact.fields.get("company", ""),
                "consent_source": contact.fields.get("consent_source", ""),
            }
        )
    return rows[:limit]


def draft_rows(paths: DashboardPaths, *, message_ids: list[str]) -> int:
    rows = read_rows(paths.replies)
    fieldnames = read_fieldnames(paths.replies) or REPLY_FIELDS
    if "ai_draft" not in fieldnames:
        fieldnames.append("ai_draft")
    wanted = set(message_ids)
    count = 0
    for row in rows:
        if wanted and row.get("message_id") not in wanted:
            continue
        if row.get("ai_draft"):
            continue
        row["ai_draft"] = draft_reply(row, paths.env)
        count += 1
    write_rows(paths.replies, fieldnames, rows)
    return count


def preview_text(message) -> str:
    body = message.get_content().rstrip()
    return f'To: {message["To"]}\nSubject: {message["Subject"]}\n\n{body}'


def fallback_smtp_config() -> SmtpConfig:
    return SmtpConfig(
        host="localhost",
        port=25,
        username="preview",
        password="preview",
        from_addr="Preview <preview@example.com>",
        use_tls=False,
        starttls=False,
        reply_to=None,
        list_unsubscribe=None,
        timeout=30,
    )


def load_preview_smtp(paths: DashboardPaths) -> tuple[SmtpConfig, str, str]:
    try:
        config = load_config(paths.env)
        return config.smtp, config.sender_name, config.unsubscribe_text
    except ConfigError:
        return (
            fallback_smtp_config(),
            "Preview Sender",
            'Reply with "unsubscribe" and I will not email you again.',
        )


def build_outreach_previews(paths: DashboardPaths, *, subject: str, limit: int) -> list[str]:
    smtp, sender_name, unsubscribe_text = load_preview_smtp(paths)
    suppressed = read_suppression(paths.suppression)
    already_sent = sent_successful_recipients(paths.sent_log)
    contacts = [
        contact
        for contact in read_contacts(paths.contacts, blocked_emails=suppressed)
        if normalize_email(contact.email) not in already_sent
    ]
    if limit > 0:
        contacts = contacts[:limit]

    previews: list[str] = []
    for contact in contacts:
        values = {
            **contact.fields,
            "name": contact.display_name,
            "sender_name": sender_name,
            "unsubscribe_text": unsubscribe_text,
        }
        message = build_message(
            smtp,
            to_addr=contact.email,
            subject=render_text(subject, values),
            body=render_template(paths.outreach_template, values),
        )
        previews.append(preview_text(message))
    return previews


def build_reply_previews(paths: DashboardPaths, *, limit: int) -> list[str]:
    smtp, sender_name, unsubscribe_text = load_preview_smtp(paths)
    replies = read_rows(paths.replies)
    answered = read_values(paths.responses, "original_message_id")
    suppressed = read_suppression(paths.suppression)
    previews: list[str] = []

    for reply in replies:
        email = normalize_email(reply.get("email", ""))
        if not email or email in suppressed:
            continue
        if message_requests_unsubscribe(reply.get("body", "")):
            continue
        reply_status = (reply.get("status") or "new").strip().lower()
        if reply_status in BLOCKED_REPLY_STATUSES:
            continue
        original_message_id = reply.get("message_id", "")
        if original_message_id and original_message_id in answered:
            continue

        subject = reply.get("subject", "").strip() or "your note"
        response_subject = subject if subject.lower().startswith("re:") else f"Re: {subject}"
        values = {
            **reply,
            "name": reply.get("name") or reply.get("email", ""),
            "sender_name": sender_name,
            "unsubscribe_text": unsubscribe_text,
        }
        body = reply.get("ai_draft") or render_template(paths.reply_template, values)
        message = build_message(
            smtp,
            to_addr=reply["email"],
            subject=response_subject,
            body=body,
            in_reply_to=original_message_id or None,
            references=original_message_id or None,
        )
        previews.append(preview_text(message))
        if limit > 0 and len(previews) >= limit:
            break
    return previews


class DashboardHTTPServer(ThreadingHTTPServer):
    def __init__(self, server_address: tuple[str, int], paths: DashboardPaths, token: str) -> None:
        self.paths = paths
        self.token = token
        super().__init__(server_address, DashboardHandler)


class DashboardHandler(BaseHTTPRequestHandler):
    server: DashboardHTTPServer

    def log_message(self, format: str, *args: Any) -> None:
        return

    def send_json(self, payload: dict[str, Any], status: HTTPStatus = HTTPStatus.OK) -> None:
        body = json.dumps(payload, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def send_csv_file(self, path: Path, filename: str) -> None:
        if not path.exists():
            self.send_json({"error": "File not found."}, HTTPStatus.NOT_FOUND)
            return
        body = path.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/csv; charset=utf-8")
        self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def read_json(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0") or "0")
        if length == 0:
            return {}
        body = self.rfile.read(length)
        return json.loads(body.decode("utf-8"))

    def is_authorized(self) -> bool:
        parsed = urlparse(self.path)
        query_token = ""
        if "token=" in parsed.query:
            query_token = parsed.query.split("token=", 1)[1].split("&", 1)[0]
        header_token = self.headers.get("X-Dashboard-Token", "")
        return self.is_user_authorized() and secrets.compare_digest(header_token or query_token, self.server.token)

    def is_user_authorized(self) -> bool:
        if not users_exist(self.server.paths.root):
            return True
        header = self.headers.get("Authorization", "")
        if not header.startswith("Basic "):
            return False
        try:
            decoded = base64.b64decode(header.split(" ", 1)[1]).decode("utf-8")
            username, password = decoded.split(":", 1)
        except (ValueError, UnicodeDecodeError):
            return False
        return check_user(self.server.paths.root, username, password)

    def require_user_authorized(self) -> bool:
        if self.is_user_authorized():
            return True
        self.send_response(HTTPStatus.UNAUTHORIZED)
        self.send_header("WWW-Authenticate", 'Basic realm="Auto Response Email"')
        self.send_header("Content-Length", "0")
        self.end_headers()
        return False

    def require_authorized(self) -> bool:
        if self.is_authorized():
            return True
        self.send_json({"error": "Unauthorized dashboard request."}, HTTPStatus.FORBIDDEN)
        return False

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/":
            if not self.require_user_authorized():
                return
            html = DASHBOARD_HTML.replace("__TOKEN__", self.server.token).encode("utf-8")
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(html)
            return

        if parsed.path.startswith("/download/"):
            if not self.require_authorized():
                return
            key = parsed.path.rsplit("/", 1)[1]
            if key not in DOWNLOADS:
                self.send_json({"error": "Not found."}, HTTPStatus.NOT_FOUND)
                return
            filename, attr = DOWNLOADS[key]
            self.send_csv_file(getattr(self.server.paths, attr), filename)
            return

        if not parsed.path.startswith("/api/"):
            self.send_json({"error": "Not found."}, HTTPStatus.NOT_FOUND)
            return
        if not self.require_authorized():
            return
        if parsed.path == "/api/state":
            self.send_json(dashboard_state(self.server.paths))
            return
        self.send_json({"error": "Not found."}, HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if not parsed.path.startswith("/api/"):
            self.send_json({"error": "Not found."}, HTTPStatus.NOT_FOUND)
            return
        if not self.require_authorized():
            return

        try:
            payload = self.read_json()
            response = self.handle_api_post(parsed.path, payload)
        except (ConfigError, FileNotFoundError, OSError, ValueError, json.JSONDecodeError) as exc:
            self.send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
            return
        self.send_json(response)

    def handle_api_post(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        paths = self.server.paths
        if path == "/api/replies/status":
            updated = update_reply_status(
                paths,
                message_id=str(payload.get("message_id", "")),
                email=str(payload.get("email", "")),
                status=str(payload.get("status", "")),
            )
            if not updated:
                raise ValueError("Reply row not found.")
            return {"ok": True}

        if path == "/api/replies/statuses":
            count = update_reply_statuses(
                paths,
                message_ids=[str(item) for item in payload.get("message_ids", [])],
                status=str(payload.get("status", "")),
            )
            return {"ok": True, "updated": count}

        if path == "/api/suppression":
            email = str(payload.get("email", "")).strip()
            if not EMAIL_RE.match(email):
                raise ValueError("A valid email address is required.")
            count = append_suppression(
                paths.suppression,
                [email],
                reason=str(payload.get("reason", "manual") or "manual"),
                source="dashboard",
                notes=str(payload.get("notes", "")),
            )
            return {"ok": True, "added": count}

        if path == "/api/contacts":
            add_contact(paths, payload)
            return {"ok": True}

        if path == "/api/contacts/import":
            count = import_contacts(
                paths,
                str(payload.get("csv", "")),
                mode=str(payload.get("mode", "append")),
            )
            return {"ok": True, "imported": count}

        if path == "/api/templates":
            destination = save_template(
                paths,
                kind=str(payload.get("kind", "")),
                content=str(payload.get("content", "")),
            )
            return {"ok": True, "path": str(destination)}

        if path == "/api/drafts":
            count = draft_rows(paths, message_ids=[str(item) for item in payload.get("message_ids", [])])
            return {"ok": True, "drafted": count}

        if path == "/api/schedules":
            schedule_id = add_schedule(
                paths.root,
                name=str(payload.get("name", "")) or "Scheduled command",
                command=str(payload.get("command", "")).split(" ", 1)[0],
                args=str(payload.get("command", "")).split(),
                run_at=str(payload.get("run_at", "")),
                interval_minutes=int(payload.get("interval_minutes", 0) or 0),
            )
            return {"ok": True, "id": schedule_id}

        if path == "/api/preview/outreach":
            limit = int(payload.get("limit", 1) or 1)
            subject = str(payload.get("subject", DEFAULT_SUBJECT) or DEFAULT_SUBJECT)
            previews = build_outreach_previews(paths, subject=subject, limit=limit)
            return {"ok": True, "preview": "\n\n---\n\n".join(previews), "count": len(previews)}

        if path == "/api/preview/reply":
            limit = int(payload.get("limit", 1) or 1)
            previews = build_reply_previews(paths, limit=limit)
            return {"ok": True, "preview": "\n\n---\n\n".join(previews), "count": len(previews)}

        raise ValueError("Unknown API endpoint.")


def run_dashboard(*, root: Path, host: str, port: int, open_browser: bool = False) -> str:
    paths = DashboardPaths.from_root(root)
    token = secrets.token_urlsafe(24)
    server = DashboardHTTPServer((host, port), paths, token)
    actual_host, actual_port = server.server_address
    url = f"http://{actual_host}:{actual_port}/"
    print(f"Dashboard: {url}")
    print("Press Ctrl+C to stop.")
    if open_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print()
    finally:
        server.server_close()
    return url

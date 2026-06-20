from __future__ import annotations

from datetime import datetime, timezone
from email.message import EmailMessage
from pathlib import Path
from typing import TypeVar
import argparse
import getpass
import json
import subprocess
import sys

from .ai import draft_reply
from .config import ConfigError, load_config
from .contacts import EMAIL_RE, normalize_email, read_contacts
from .database import add_schedule, due_schedules, list_schedules, mark_schedule_run, set_user
from .defaults import DEFAULT_FILES
from .mailbox import build_message, collect_incoming, send_messages
from .safety import (
    APPROVED_REPLY_STATUSES,
    BLOCKED_REPLY_STATUSES,
    append_suppression,
    bounced_addresses,
    is_bounce,
    message_requests_unsubscribe,
    read_suppression,
    sent_successful_recipients,
)
from .store import append_rows, read_fieldnames, read_rows, read_values, write_rows
from .templates import render_template, render_text, template_file_fields, template_fields


DEFAULT_SEND_LIMIT = 25
T = TypeVar("T")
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
RESPONSE_FIELDS = [
    "sent_at",
    "email",
    "subject",
    "status",
    "message_id",
    "original_message_id",
    "reply_status",
    "error",
]
AI_DRAFT_FIELD = "ai_draft"


def non_negative_int(value: str) -> int:
    try:
        parsed = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("must be an integer") from exc
    if parsed < 0:
        raise argparse.ArgumentTypeError("must be 0 or greater")
    return parsed


def preview_message(message: EmailMessage) -> str:
    body = message.get_content().rstrip()
    return f'To: {message["To"]}\nSubject: {message["Subject"]}\n\n{body}'


def apply_limit(items: list[T], limit: int) -> list[T]:
    if limit == 0:
        return items
    return items[:limit]


def print_previews(messages: list[EmailMessage], *, preview_count: int) -> None:
    if preview_count == 0:
        return
    for index, message in enumerate(messages[:preview_count], start=1):
        if index > 1:
            print()
            print("---")
            print()
        print(preview_message(message))


def command_init(args: argparse.Namespace) -> int:
    created = 0
    for target, content in DEFAULT_FILES.items():
        if target.exists() and not args.overwrite:
            print(f"Exists, skipped: {target}")
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        created += 1
        print(f"Created: {target}")
    if created == 0:
        print("Nothing changed. Add --overwrite to replace existing setup files.")
    return 0


def command_send(args: argparse.Namespace) -> int:
    if args.send and not args.confirm_consent:
        print(
            "Refusing to send outreach without --confirm-consent. "
            "Use it only after verifying every recipient opted in.",
            file=sys.stderr,
        )
        return 2

    config = load_config(args.env)
    suppressed = read_suppression(args.suppression_list)
    contacts = read_contacts(
        args.contacts,
        require_opt_in=not args.include_unverified,
        blocked_emails=suppressed,
    )

    already_sent = set()
    if not args.resend:
        already_sent = sent_successful_recipients(args.sent_log)
        contacts = [contact for contact in contacts if normalize_email(contact.email) not in already_sent]

    contacts = apply_limit(contacts, args.limit)
    messages: list[EmailMessage] = []
    for contact in contacts:
        values = {
            **contact.fields,
            "name": contact.display_name,
            "sender_name": config.sender_name,
            "unsubscribe_text": config.unsubscribe_text,
        }
        subject = render_text(args.subject, values)
        body = render_template(args.template, values)
        messages.append(build_message(config.smtp, to_addr=contact.email, subject=subject, body=body))

    if not messages:
        print("No eligible contacts found.")
        if suppressed:
            print(f"Suppression list entries loaded: {len(suppressed)}")
        if already_sent and not args.resend:
            print("Previously sent recipients were skipped. Add --resend to override.")
        return 0

    if not args.send:
        print(f"Dry run: {len(messages)} message(s) prepared.")
        if args.limit == DEFAULT_SEND_LIMIT:
            print(f"Default limit applied: {DEFAULT_SEND_LIMIT}. Use --limit 0 to preview all eligible contacts.")
        print()
        print_previews(messages, preview_count=args.preview_count)
        print()
        print("Add --send --confirm-consent to actually send.")
        return 0

    rows = send_messages(config.smtp, messages, delay_seconds=args.delay)
    append_rows(args.sent_log, SENT_FIELDS, rows)
    print(f"Sent {sum(row['status'] == 'sent' for row in rows)} of {len(rows)} message(s).")
    print(f"Log: {args.sent_log}")
    return 0


def command_collect(args: argparse.Namespace) -> int:
    config = load_config(args.env)
    existing = read_values(args.out, "message_id")
    sent_message_ids = read_values(args.sent_log, "message_id")
    if not sent_message_ids and not args.all_incoming:
        print(f"No sent message IDs found in {args.sent_log}.")
        print("Use --all-incoming only if you intentionally want to collect broader inbox mail.")
        return 0

    incoming = collect_incoming(
        config.imap,
        mailbox=args.mailbox,
        since_days=args.since_days,
        skip_from=config.smtp.from_addr,
    )

    rows: list[dict[str, str]] = []
    unsubscribe_emails: list[str] = []
    bounce_emails: list[str] = []
    for message in incoming:
        if not message.sender_email:
            continue
        if message.message_id and message.message_id in existing:
            continue
        if message.auto_submitted and message.auto_submitted.lower() != "no":
            continue
        if sent_message_ids and not args.all_incoming:
            reply_headers = f"{message.in_reply_to} {message.references}"
            if not any(sent_id in reply_headers for sent_id in sent_message_ids):
                continue

        bounced = is_bounce(message.sender_email, message.subject, message.body)
        requested_unsubscribe = message_requests_unsubscribe(message.body)
        status = "suppressed" if requested_unsubscribe or bounced else "new"
        category = "bounce" if bounced else "unsubscribe" if requested_unsubscribe else "reply"
        if bounced:
            bounce_emails.extend(bounced_addresses(message.body))
        if requested_unsubscribe:
            unsubscribe_emails.append(message.sender_email)

        rows.append(
            {
                "collected_at": datetime.now(timezone.utc).isoformat(),
                "status": status,
                "category": category,
                "email": message.sender_email,
                "name": message.sender_name,
                "subject": message.subject,
                "date": message.date,
                "message_id": message.message_id,
                "in_reply_to": message.in_reply_to,
                "references": message.references,
                "body_preview": message.body[:240].replace("\r", " ").replace("\n", " "),
                "body": message.body,
            }
        )

    count = append_rows(args.out, REPLY_FIELDS, rows)
    suppressed_count = 0
    if args.suppress_unsubscribes and unsubscribe_emails:
        suppressed_count = append_suppression(
            args.suppression_list,
            unsubscribe_emails,
            reason="unsubscribe",
            source="collect",
            notes="Detected unsubscribe language in collected reply.",
        )
    if args.suppress_bounces and bounce_emails:
        suppressed_count += append_suppression(
            args.suppression_list,
            bounce_emails,
            reason="bounce",
            source="collect",
            notes="Detected delivery failure reply.",
        )

    print(f"Collected {count} new reply/replies into {args.out}.")
    if suppressed_count:
        print(f"Added {suppressed_count} address(es) to {args.suppression_list}.")
    return 0


def command_draft(args: argparse.Namespace) -> int:
    rows = read_rows(args.replies)
    fieldnames = read_fieldnames(args.replies) or REPLY_FIELDS
    if AI_DRAFT_FIELD not in fieldnames:
        fieldnames.append(AI_DRAFT_FIELD)

    count = 0
    for row in rows:
        status = (row.get("status") or "new").lower()
        if status in BLOCKED_REPLY_STATUSES or row.get(AI_DRAFT_FIELD):
            continue
        if args.limit and count >= args.limit:
            break
        row[AI_DRAFT_FIELD] = draft_reply(row, args.env)
        count += 1

    write_rows(args.replies, fieldnames, rows)
    print(f"Drafted {count} reply/replies into {args.replies}.")
    return 0


def command_reply(args: argparse.Namespace) -> int:
    if args.send and not args.confirm_reviewed:
        print(
            "Refusing to send responses without --confirm-reviewed. "
            "Review collected replies first and mark approved rows with status=approved.",
            file=sys.stderr,
        )
        return 2

    config = load_config(args.env)
    replies = read_rows(args.replies)
    answered = read_values(args.response_log, "original_message_id")
    suppressed = read_suppression(args.suppression_list)
    messages: list[tuple[EmailMessage, str, str]] = []

    for reply in replies:
        email = normalize_email(reply.get("email", ""))
        if not email or email in suppressed:
            continue
        if message_requests_unsubscribe(reply.get("body", "")):
            continue

        reply_status = (reply.get("status") or "new").strip().lower()
        if reply_status in BLOCKED_REPLY_STATUSES:
            continue
        if args.send and not args.include_new and reply_status not in APPROVED_REPLY_STATUSES:
            continue

        original_message_id = reply.get("message_id", "")
        if original_message_id and original_message_id in answered:
            continue

        subject = reply.get("subject", "").strip() or "your note"
        response_subject = subject if subject.lower().startswith("re:") else f"Re: {subject}"
        values = {
            **reply,
            "name": reply.get("name") or reply.get("email", ""),
            "sender_name": config.sender_name,
            "unsubscribe_text": config.unsubscribe_text,
        }
        body = reply.get(AI_DRAFT_FIELD) or render_template(args.template, values)
        message = build_message(
            config.smtp,
            to_addr=reply["email"],
            subject=response_subject,
            body=body,
            in_reply_to=original_message_id or None,
            references=original_message_id or None,
        )
        messages.append((message, original_message_id, reply_status))

    messages = apply_limit(messages, args.limit)

    if not messages:
        print("No eligible replies found.")
        if args.send and not args.include_new:
            print("For sending, rows must have status=approved or status=ready.")
        return 0

    if not args.send:
        print(f"Dry run: {len(messages)} response(s) prepared.")
        print()
        print_previews([message for message, _, _ in messages], preview_count=args.preview_count)
        print()
        print("Add --send --confirm-reviewed to actually send approved responses.")
        return 0

    sent = send_messages(config.smtp, [message for message, _, _ in messages], delay_seconds=args.delay)
    rows = []
    for row, (_, original_message_id, reply_status) in zip(sent, messages, strict=True):
        rows.append({**row, "original_message_id": original_message_id, "reply_status": reply_status})
    append_rows(args.response_log, RESPONSE_FIELDS, rows)
    print(f"Sent {sum(row['status'] == 'sent' for row in sent)} of {len(sent)} response(s).")
    print(f"Log: {args.response_log}")
    return 0


def command_suppress(args: argparse.Namespace) -> int:
    invalid = [email for email in args.email if not EMAIL_RE.match(email)]
    if invalid:
        raise ValueError(f"Invalid email address(es): {', '.join(invalid)}")
    count = append_suppression(
        args.suppression_list,
        args.email,
        reason=args.reason,
        source="manual",
        notes=args.notes,
    )
    print(f"Added {count} new address(es) to {args.suppression_list}.")
    return 0


def command_doctor(args: argparse.Namespace) -> int:
    issues: list[str] = []

    try:
        config = load_config(args.env)
    except ConfigError as exc:
        config = None
        issues.append(str(exc))

    if config:
        print(f"SMTP: {config.smtp.username} via {config.smtp.host}:{config.smtp.port}")
        print(f"IMAP: {config.imap.username} via {config.imap.host}:{config.imap.port}")
        host_text = f"{config.smtp.host} {config.imap.host}".lower()
        if "gmail" in host_text:
            print("Hint: Gmail usually needs IMAP enabled and an app password.")
        if "outlook" in host_text or "office365" in host_text:
            print("Hint: Microsoft 365 may require SMTP AUTH to be enabled by an admin.")
        if config.smtp.password == "replace-me" or config.imap.password == "replace-me":
            issues.append("Mailbox password still looks like the example value.")
        if config.smtp.use_tls and config.smtp.starttls:
            issues.append("SMTP_USE_TLS and SMTP_STARTTLS are both true; usually only one is needed.")

    for path in [args.contacts, args.outreach_template, args.reply_template]:
        if not path.exists():
            issues.append(f"Missing file: {path}")

    if args.contacts.exists():
        suppressed = read_suppression(args.suppression_list)
        contacts = read_contacts(args.contacts, blocked_emails=suppressed)
        print(f"Eligible opted-in contacts: {len(contacts)}")

    for template_path in [args.outreach_template, args.reply_template]:
        if template_path.exists():
            print(f"Template fields in {template_path}: {', '.join(sorted(template_file_fields(template_path))) or 'none'}")

    subject_fields = template_fields(args.subject)
    if subject_fields:
        print(f"Subject fields: {', '.join(sorted(subject_fields))}")

    if issues:
        print()
        print("Issues:")
        for issue in issues:
            print(f"- {issue}")
        return 1

    print()
    print("Doctor passed.")
    return 0


def command_user(args: argparse.Namespace) -> int:
    password = args.password or getpass.getpass("Dashboard password: ")
    set_user(args.root, args.username, password)
    print(f"Dashboard user saved: {args.username}")
    return 0


def command_schedule_add(args: argparse.Namespace) -> int:
    if not args.command:
        raise ValueError("A scheduled command is required.")
    schedule_id = add_schedule(args.root, args.name, args.command[0], args.command, args.run_at, args.interval_minutes)
    print(f"Schedule added: {schedule_id}")
    return 0


def command_schedule_list(args: argparse.Namespace) -> int:
    rows = list_schedules(args.root)
    if not rows:
        print("No schedules.")
        return 0
    for row in rows:
        print(f"{row['id']}: {row['name']} {row['run_at']} enabled={row['enabled']} command={' '.join(json.loads(row['args_json']))}")
    return 0


def command_schedule_run(args: argparse.Namespace) -> int:
    rows = due_schedules(args.root)
    if not rows:
        print("No due schedules.")
        return 0
    for row in rows:
        command = json.loads(row["args_json"])
        result = subprocess.run([sys.executable, "-m", "email_automation.cli", *command], cwd=args.root, check=False)
        if result.returncode == 0:
            mark_schedule_run(args.root, int(row["id"]))
        print(f"{row['id']}: exit {result.returncode}")
    return 0


def command_dashboard(args: argparse.Namespace) -> int:
    from .dashboard import run_dashboard

    run_dashboard(
        root=args.root,
        host=args.host,
        port=args.port,
        open_browser=args.open,
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="email-auto",
        description="Consent-first email outreach, reply collection, and response automation.",
    )
    parser.add_argument("--env", type=Path, default=Path(".env"), help="Path to .env config.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    init = subparsers.add_parser("init", help="Create local .env and contacts CSV from examples.")
    init.add_argument("--overwrite", action="store_true", help="Replace existing setup files.")
    init.set_defaults(func=command_init)

    send = subparsers.add_parser("send", help="Send or preview outreach emails.")
    send.add_argument("--contacts", type=Path, default=Path("data/contacts.csv"))
    send.add_argument("--template", type=Path, default=Path("templates/outreach.txt"))
    send.add_argument("--subject", default="Quick note for {company}")
    send.add_argument("--sent-log", type=Path, default=Path("data/sent.csv"))
    send.add_argument("--suppression-list", type=Path, default=Path("data/suppression.csv"))
    send.add_argument("--limit", type=non_negative_int, default=DEFAULT_SEND_LIMIT, help="Max messages. Use 0 for no limit.")
    send.add_argument("--preview-count", type=non_negative_int, default=1)
    send.add_argument("--delay", type=float, default=2.0)
    send.add_argument("--include-unverified", action="store_true", help="Include contacts without opt_in=yes.")
    send.add_argument("--resend", action="store_true", help="Do not skip recipients already sent successfully.")
    send.add_argument("--send", action="store_true", help="Actually send messages.")
    send.add_argument("--confirm-consent", action="store_true", help="Confirm all recipients gave permission.")
    send.set_defaults(func=command_send)

    collect = subparsers.add_parser("collect", help="Collect inbox replies into CSV.")
    collect.add_argument("--mailbox", default="INBOX")
    collect.add_argument("--since-days", type=non_negative_int, default=14)
    collect.add_argument("--out", type=Path, default=Path("data/replies.csv"))
    collect.add_argument("--sent-log", type=Path, default=Path("data/sent.csv"))
    collect.add_argument("--suppression-list", type=Path, default=Path("data/suppression.csv"))
    collect.add_argument("--all-incoming", action="store_true")
    collect.add_argument("--suppress-unsubscribes", action=argparse.BooleanOptionalAction, default=True)
    collect.add_argument("--suppress-bounces", action=argparse.BooleanOptionalAction, default=True)
    collect.set_defaults(func=command_collect)

    draft = subparsers.add_parser("draft", help="Generate AI or fallback reply drafts into replies.csv.")
    draft.add_argument("--replies", type=Path, default=Path("data/replies.csv"))
    draft.add_argument("--limit", type=non_negative_int, default=0, help="Max drafts. Use 0 for no limit.")
    draft.set_defaults(func=command_draft)

    reply = subparsers.add_parser("reply", help="Reply to collected messages.")
    reply.add_argument("--replies", type=Path, default=Path("data/replies.csv"))
    reply.add_argument("--template", type=Path, default=Path("templates/reply.txt"))
    reply.add_argument("--response-log", type=Path, default=Path("data/responses.csv"))
    reply.add_argument("--suppression-list", type=Path, default=Path("data/suppression.csv"))
    reply.add_argument("--limit", type=non_negative_int, default=DEFAULT_SEND_LIMIT, help="Max responses. Use 0 for no limit.")
    reply.add_argument("--preview-count", type=non_negative_int, default=1)
    reply.add_argument("--delay", type=float, default=2.0)
    reply.add_argument("--include-new", action="store_true", help="Allow sending rows that are not approved yet.")
    reply.add_argument("--send", action="store_true", help="Actually send responses.")
    reply.add_argument("--confirm-reviewed", action="store_true", help="Confirm replies were reviewed before sending.")
    reply.set_defaults(func=command_reply)

    suppress = subparsers.add_parser("suppress", help="Add one or more addresses to the suppression list.")
    suppress.add_argument("email", nargs="+")
    suppress.add_argument("--suppression-list", type=Path, default=Path("data/suppression.csv"))
    suppress.add_argument("--reason", default="manual")
    suppress.add_argument("--notes", default="")
    suppress.set_defaults(func=command_suppress)

    doctor = subparsers.add_parser("doctor", help="Validate local setup without sending mail.")
    doctor.add_argument("--contacts", type=Path, default=Path("data/contacts.csv"))
    doctor.add_argument("--outreach-template", type=Path, default=Path("templates/outreach.txt"))
    doctor.add_argument("--reply-template", type=Path, default=Path("templates/reply.txt"))
    doctor.add_argument("--suppression-list", type=Path, default=Path("data/suppression.csv"))
    doctor.add_argument("--subject", default="Quick note for {company}")
    doctor.set_defaults(func=command_doctor)

    dashboard = subparsers.add_parser("dashboard", help="Start the local web dashboard.")
    dashboard.add_argument("--root", type=Path, default=Path("."), help="Project directory to manage.")
    dashboard.add_argument("--host", default="127.0.0.1", help="Bind address. Default keeps the dashboard local.")
    dashboard.add_argument("--port", type=int, default=8765)
    dashboard.add_argument("--open", action="store_true", help="Open the dashboard in your default browser.")
    dashboard.set_defaults(func=command_dashboard)

    user = subparsers.add_parser("user", help="Manage local dashboard users.")
    user_sub = user.add_subparsers(dest="user_command", required=True)
    user_add = user_sub.add_parser("add", help="Add or update a dashboard user.")
    user_add.add_argument("username")
    user_add.add_argument("--root", type=Path, default=Path("."))
    user_add.add_argument("--password")
    user_add.set_defaults(func=command_user)

    schedule = subparsers.add_parser("schedule", help="Manage local scheduled CLI commands.")
    schedule_sub = schedule.add_subparsers(dest="schedule_command", required=True)
    schedule_add = schedule_sub.add_parser("add", help="Add a schedule.")
    schedule_add.add_argument("name")
    schedule_add.add_argument("run_at", help="ISO datetime, for example 2026-06-20T09:00:00+08:00")
    schedule_add.add_argument("--root", type=Path, default=Path("."))
    schedule_add.add_argument("--interval-minutes", type=non_negative_int, default=0)
    schedule_add.add_argument("command", nargs=argparse.REMAINDER, help="CLI command, for example collect --since-days 1")
    schedule_add.set_defaults(func=command_schedule_add)
    schedule_list = schedule_sub.add_parser("list", help="List schedules.")
    schedule_list.add_argument("--root", type=Path, default=Path("."))
    schedule_list.set_defaults(func=command_schedule_list)
    schedule_run = schedule_sub.add_parser("run", help="Run due schedules once.")
    schedule_run.add_argument("--root", type=Path, default=Path("."))
    schedule_run.set_defaults(func=command_schedule_run)
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        return args.func(args)
    except (ConfigError, FileNotFoundError, OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

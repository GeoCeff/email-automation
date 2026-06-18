from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from email import policy
from email.header import decode_header
from email.message import EmailMessage, Message
from email.parser import BytesParser
from email.utils import formatdate, make_msgid, parseaddr, parsedate_to_datetime
import html
import imaplib
import re
import smtplib
import ssl
import time

from .config import ImapConfig, SmtpConfig


TAG_RE = re.compile(r"<[^>]+>")
HEADER_NEWLINE_RE = re.compile(r"[\r\n]+")


@dataclass(frozen=True)
class IncomingEmail:
    sender_email: str
    sender_name: str
    subject: str
    date: str
    message_id: str
    in_reply_to: str
    references: str
    body: str
    auto_submitted: str


def decode_mime_header(value: str | None) -> str:
    if not value:
        return ""
    chunks = []
    for text, encoding in decode_header(value):
        if isinstance(text, bytes):
            chunks.append(text.decode(encoding or "utf-8", errors="replace"))
        else:
            chunks.append(text)
    return "".join(chunks)


def extract_body(message: Message) -> str:
    if message.is_multipart():
        html_part = ""
        for part in message.walk():
            content_type = part.get_content_type()
            disposition = part.get_content_disposition()
            if disposition == "attachment":
                continue
            if content_type == "text/plain":
                return part.get_content()
            if content_type == "text/html" and not html_part:
                html_part = part.get_content()
        if html_part:
            return html.unescape(TAG_RE.sub(" ", html_part))
        return ""

    if message.get_content_type() == "text/html":
        return html.unescape(TAG_RE.sub(" ", message.get_content()))
    return message.get_content()


def normalize_date(value: str | None) -> str:
    if not value:
        return ""
    try:
        return parsedate_to_datetime(value).isoformat()
    except (TypeError, ValueError):
        return value


def connect_smtp(config: SmtpConfig) -> smtplib.SMTP:
    if config.use_tls:
        server: smtplib.SMTP = smtplib.SMTP_SSL(
            config.host,
            config.port,
            context=ssl.create_default_context(),
            timeout=config.timeout,
        )
    else:
        server = smtplib.SMTP(config.host, config.port, timeout=config.timeout)
        server.ehlo()
        if config.starttls:
            server.starttls(context=ssl.create_default_context())
            server.ehlo()
    server.login(config.username, config.password)
    return server


def clean_header(value: str) -> str:
    return HEADER_NEWLINE_RE.sub(" ", value).strip()


def build_message(
    config: SmtpConfig,
    *,
    to_addr: str,
    subject: str,
    body: str,
    in_reply_to: str | None = None,
    references: str | None = None,
) -> EmailMessage:
    message = EmailMessage()
    message["From"] = config.from_addr
    message["To"] = to_addr
    message["Subject"] = clean_header(subject)
    message["Date"] = formatdate(localtime=True)
    message["Message-ID"] = make_msgid()
    if config.reply_to:
        message["Reply-To"] = config.reply_to
    if config.list_unsubscribe:
        message["List-Unsubscribe"] = f"<mailto:{parseaddr(config.list_unsubscribe)[1]}>"
    if in_reply_to:
        message["In-Reply-To"] = in_reply_to
    if references:
        message["References"] = references
    message.set_content(body)
    return message


def send_messages(
    config: SmtpConfig,
    messages: list[EmailMessage],
    *,
    delay_seconds: float = 2.0,
) -> list[dict[str, str]]:
    results: list[dict[str, str]] = []
    with connect_smtp(config) as server:
        for index, message in enumerate(messages):
            error = ""
            status = "sent"
            try:
                server.send_message(message)
            except Exception as exc:  # noqa: BLE001 - keep per-recipient errors in the log.
                error = str(exc)
                status = "error"

            results.append(
                {
                    "sent_at": datetime.now(timezone.utc).isoformat(),
                    "email": parseaddr(message["To"])[1],
                    "subject": message["Subject"],
                    "status": status,
                    "message_id": message["Message-ID"],
                    "error": error,
                }
            )

            if delay_seconds > 0 and index < len(messages) - 1:
                time.sleep(delay_seconds)
    return results


def connect_imap(config: ImapConfig) -> imaplib.IMAP4:
    if config.use_ssl:
        client: imaplib.IMAP4 = imaplib.IMAP4_SSL(config.host, config.port, timeout=config.timeout)
    else:
        client = imaplib.IMAP4(config.host, config.port, timeout=config.timeout)
    client.login(config.username, config.password)
    return client


def collect_incoming(
    config: ImapConfig,
    *,
    mailbox: str = "INBOX",
    since_days: int = 14,
    skip_from: str | None = None,
) -> list[IncomingEmail]:
    since = datetime.now() - timedelta(days=since_days)
    since_token = since.strftime("%d-%b-%Y")

    messages: list[IncomingEmail] = []
    with connect_imap(config) as client:
        client.select(mailbox)
        status, data = client.search(None, "SINCE", since_token)
        if status != "OK":
            raise RuntimeError(f"IMAP search failed: {status}")

        skip_address = parseaddr(skip_from or "")[1].lower()
        for message_id in data[0].split():
            status, payload = client.fetch(message_id, "(RFC822)")
            if status != "OK" or not payload or not isinstance(payload[0], tuple):
                continue

            parsed = BytesParser(policy=policy.default).parsebytes(payload[0][1])
            sender_name, sender_email = parseaddr(parsed.get("From", ""))
            if skip_address and sender_email.lower() == skip_address:
                continue

            body = extract_body(parsed).strip()
            messages.append(
                IncomingEmail(
                    sender_email=sender_email,
                    sender_name=decode_mime_header(sender_name),
                    subject=decode_mime_header(parsed.get("Subject")),
                    date=normalize_date(parsed.get("Date")),
                    message_id=parsed.get("Message-ID", ""),
                    in_reply_to=parsed.get("In-Reply-To", ""),
                    references=parsed.get("References", ""),
                    body=body,
                    auto_submitted=parsed.get("Auto-Submitted", ""),
                )
            )
    return messages

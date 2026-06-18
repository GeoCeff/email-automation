from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from .contacts import normalize_email
from .store import append_rows, read_rows


SUPPRESSION_FIELDS = ["email", "reason", "source", "created_at", "notes"]
UNSUBSCRIBE_KEYWORDS = (
    "unsubscribe",
    "un-subscribe",
    "opt out",
    "opt-out",
    "remove me",
    "stop emailing",
    "stop contacting",
    "do not email",
    "don't email",
)
BLOCKED_REPLY_STATUSES = {"skip", "suppressed", "unsubscribed", "closed", "sent"}
APPROVED_REPLY_STATUSES = {"approved", "ready"}


def read_suppression(path: Path) -> set[str]:
    return {normalize_email(row["email"]) for row in read_rows(path) if row.get("email")}


def append_suppression(
    path: Path,
    emails: list[str],
    *,
    reason: str,
    source: str,
    notes: str = "",
) -> int:
    existing = read_suppression(path)
    rows: list[dict[str, str]] = []
    for email in emails:
        normalized = normalize_email(email)
        if not normalized or normalized in existing:
            continue
        existing.add(normalized)
        rows.append(
            {
                "email": normalized,
                "reason": reason,
                "source": source,
                "created_at": datetime.now(timezone.utc).isoformat(),
                "notes": notes,
            }
        )
    return append_rows(path, SUPPRESSION_FIELDS, rows)


def message_requests_unsubscribe(text: str) -> bool:
    normalized = " ".join(text.lower().split())
    return any(keyword in normalized for keyword in UNSUBSCRIBE_KEYWORDS)


def sent_successful_recipients(path: Path) -> set[str]:
    return {
        normalize_email(row["email"])
        for row in read_rows(path)
        if row.get("email") and row.get("status") == "sent"
    }

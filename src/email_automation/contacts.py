from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import csv
import re


EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
OPT_IN_VALUES = {"yes", "y", "true", "1", "opt-in", "opted-in", "subscribed"}
OPT_OUT_VALUES = {"no", "n", "false", "0", "opt-out", "unsubscribed", "unsubscribe"}


@dataclass(frozen=True)
class Contact:
    email: str
    fields: dict[str, str]

    @property
    def opt_in(self) -> bool:
        value = self.fields.get("opt_in", "").strip().lower()
        if not value:
            return False
        if value in OPT_OUT_VALUES:
            return False
        return value in OPT_IN_VALUES

    @property
    def display_name(self) -> str:
        first = self.fields.get("first_name", "").strip()
        last = self.fields.get("last_name", "").strip()
        name = f"{first} {last}".strip()
        return name or self.email


def normalize_email(email: str) -> str:
    return email.strip().lower()


def read_contacts(
    path: Path,
    *,
    require_opt_in: bool = True,
    blocked_emails: set[str] | None = None,
) -> list[Contact]:
    if not path.exists():
        raise FileNotFoundError(f"Contacts CSV not found: {path}")

    blocked = {normalize_email(email) for email in blocked_emails or set()}
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames or "email" not in reader.fieldnames:
            raise ValueError("Contacts CSV must include an 'email' column.")

        contacts: list[Contact] = []
        seen: set[str] = set()
        opted_out: set[str] = set()
        for row_number, row in enumerate(reader, start=2):
            email = (row.get("email") or "").strip()
            if not EMAIL_RE.match(email):
                raise ValueError(f"Invalid email at row {row_number}: {email!r}")

            normalized = normalize_email(email)
            # Record opt-outs before deduplicating so a later "no" is never missed.
            if (row.get("opt_in") or "").strip().lower() in OPT_OUT_VALUES:
                opted_out.add(normalized)
            if normalized in seen:
                continue
            seen.add(normalized)
            if normalized in blocked:
                continue

            fields = {key: (value or "").strip() for key, value in row.items() if key}
            fields["email"] = email
            contact = Contact(email=email, fields=fields)
            if require_opt_in and not contact.opt_in:
                continue
            contacts.append(contact)

    # An explicit opt-out on any row wins, even when require_opt_in is False.
    return [contact for contact in contacts if normalize_email(contact.email) not in opted_out]

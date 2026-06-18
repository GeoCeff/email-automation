from __future__ import annotations

from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from email_automation.contacts import read_contacts


class ContactTests(unittest.TestCase):
    def test_reads_only_unique_opted_in_contacts(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "contacts.csv"
            path.write_text(
                "\n".join(
                    [
                        "email,first_name,last_name,opt_in",
                        "alex@example.com,Alex,Rivera,yes",
                        "alex@example.com,Alex,Rivera,yes",
                        "sam@example.com,Sam,Chen,no",
                        "blocked@example.com,Blocked,Person,yes",
                    ]
                ),
                encoding="utf-8",
            )

            contacts = read_contacts(path, blocked_emails={"blocked@example.com"})

        self.assertEqual([contact.email for contact in contacts], ["alex@example.com"])
        self.assertEqual(contacts[0].display_name, "Alex Rivera")

    def test_invalid_email_raises_clear_error(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "contacts.csv"
            path.write_text("email,opt_in\nnot-an-email,yes\n", encoding="utf-8")

            with self.assertRaisesRegex(ValueError, "Invalid email"):
                read_contacts(path)

from __future__ import annotations

from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from email_automation.contacts import OPT_OUT_VALUES, Contact, read_contacts


class ContactTests(unittest.TestCase):
    def read_csv(
        self,
        *lines: str,
        require_opt_in: bool = True,
        blocked_emails: set[str] | None = None,
    ) -> list[Contact]:
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "contacts.csv"
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")
            return read_contacts(path, require_opt_in=require_opt_in, blocked_emails=blocked_emails)

    def test_opt_out_blocks_duplicates_in_either_order(self) -> None:
        for values in (("yes", "no"), ("no", "yes"), ("yes", "yes", "no"), ("", "no")):
            for require_opt_in in (True, False):
                with self.subTest(values=values, require_opt_in=require_opt_in):
                    contacts = self.read_csv(
                        "email,opt_in",
                        *(f"alex@example.com,{value}" for value in values),
                        "sam@example.com,yes",
                        require_opt_in=require_opt_in,
                    )
                    self.assertEqual([contact.email for contact in contacts], ["sam@example.com"])

    def test_opt_out_matches_normalized_email_and_value(self) -> None:
        for require_opt_in in (True, False):
            with self.subTest(require_opt_in=require_opt_in):
                contacts = self.read_csv(
                    "email,opt_in",
                    "Alex@Example.com,yes",
                    " alex@example.COM , UnSubscribed ",
                    require_opt_in=require_opt_in,
                )
                self.assertEqual(contacts, [])

    def test_every_opt_out_value_blocks_single_and_duplicate_rows(self) -> None:
        for value in sorted(OPT_OUT_VALUES):
            for require_opt_in in (True, False):
                with self.subTest(value=value, require_opt_in=require_opt_in):
                    contacts = self.read_csv(
                        "email,opt_in",
                        f"single@example.com,{value}",
                        "duplicate@example.com,yes",
                        f"duplicate@example.com,{value}",
                        require_opt_in=require_opt_in,
                    )
                    self.assertEqual(contacts, [])

    def test_include_unverified_admits_only_contacts_without_opt_out(self) -> None:
        lines = (
            "email,opt_in",
            "verified@example.com,yes",
            "blank@example.com,",
            "unknown@example.com,maybe",
            "optedout@example.com,no",
            "blocked@example.com,",
        )
        blocked = {"blocked@example.com"}

        strict = self.read_csv(*lines, blocked_emails=blocked)
        unverified = self.read_csv(*lines, require_opt_in=False, blocked_emails=blocked)

        self.assertEqual([contact.email for contact in strict], ["verified@example.com"])
        self.assertEqual(
            [contact.email for contact in unverified],
            ["verified@example.com", "blank@example.com", "unknown@example.com"],
        )

    def test_first_duplicate_row_still_wins_without_opt_out(self) -> None:
        contacts = self.read_csv(
            "email,first_name,opt_in",
            "Alex@example.com,First,yes",
            "alex@example.com,Second,yes",
            "pending@example.com,Pending,",
            "pending@example.com,Pending,yes",
        )

        self.assertEqual([contact.email for contact in contacts], ["Alex@example.com"])
        self.assertEqual(contacts[0].display_name, "First")

    def test_invalid_email_after_opt_out_still_raises(self) -> None:
        with self.assertRaisesRegex(ValueError, "Invalid email at row 3"):
            self.read_csv("email,opt_in", "alex@example.com,no", "not-an-email,no", require_opt_in=False)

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

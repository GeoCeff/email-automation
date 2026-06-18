from __future__ import annotations

from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from email_automation.config import SmtpConfig
from email_automation.mailbox import build_message


class MailboxTests(unittest.TestCase):
    def test_build_message_sanitizes_subject_and_sets_unsubscribe_header(self) -> None:
        config = SmtpConfig(
            host="smtp.example.com",
            port=587,
            username="user",
            password="secret",
            from_addr="Sender <sender@example.com>",
            use_tls=False,
            starttls=True,
            reply_to="reply@example.com",
            list_unsubscribe="unsubscribe@example.com",
            timeout=30,
        )

        message = build_message(
            config,
            to_addr="person@example.com",
            subject="Hello\r\nBcc: hidden@example.com",
            body="Hi",
        )

        self.assertEqual(message["Subject"], "Hello Bcc: hidden@example.com")
        self.assertEqual(message["Reply-To"], "reply@example.com")
        self.assertEqual(message["List-Unsubscribe"], "<mailto:unsubscribe@example.com>")

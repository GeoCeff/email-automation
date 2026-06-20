from __future__ import annotations

from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from email_automation.safety import append_suppression, bounced_addresses, is_bounce, message_requests_unsubscribe, read_suppression


class SafetyTests(unittest.TestCase):
    def test_detects_unsubscribe_language(self) -> None:
        self.assertTrue(message_requests_unsubscribe("Please remove me from this list."))
        self.assertTrue(message_requests_unsubscribe("I want to opt out, thanks."))
        self.assertFalse(message_requests_unsubscribe("Thanks, this looks useful."))

    def test_append_suppression_is_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "suppression.csv"

            first = append_suppression(path, ["ALEX@example.com"], reason="manual", source="test")
            second = append_suppression(path, ["alex@example.com"], reason="manual", source="test")

            self.assertEqual(first, 1)
            self.assertEqual(second, 0)
            self.assertEqual(read_suppression(path), {"alex@example.com"})

    def test_detects_bounces(self) -> None:
        body = "Delivery has failed for person@example.com"

        self.assertTrue(is_bounce("mailer-daemon@example.com", "Undeliverable", body))
        self.assertEqual(bounced_addresses(body), ["person@example.com"])

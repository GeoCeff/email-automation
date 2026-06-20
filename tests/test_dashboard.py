from __future__ import annotations

from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from email_automation.dashboard import (
    DashboardPaths,
    add_contact,
    build_outreach_previews,
    dashboard_state,
    import_contacts,
    save_template,
    update_reply_statuses,
    update_reply_status,
)
from email_automation.database import add_schedule, check_user, list_schedules, set_user
from email_automation.safety import append_suppression


def write_env(path: Path) -> None:
    path.write_text(
        "\n".join(
            [
                "SMTP_HOST=smtp.example.com",
                "SMTP_PORT=587",
                "SMTP_USERNAME=you@example.com",
                "SMTP_PASSWORD=secret",
                "SMTP_FROM=You <you@example.com>",
                "SMTP_USE_TLS=false",
                "SMTP_STARTTLS=true",
                "IMAP_HOST=imap.example.com",
                "IMAP_PORT=993",
                "IMAP_USERNAME=you@example.com",
                "IMAP_PASSWORD=secret",
                "IMAP_USE_SSL=true",
            ]
        ),
        encoding="utf-8",
    )


def make_project(root: Path) -> DashboardPaths:
    (root / "data").mkdir()
    (root / "templates").mkdir()
    write_env(root / ".env")
    (root / "data" / "contacts.csv").write_text(
        "\n".join(
            [
                "email,first_name,last_name,company,opt_in,consent_source",
                "alex@example.com,Alex,Rivera,Example Co,yes,Signup",
                "blocked@example.com,Bad,Fit,Example Co,yes,Old list",
            ]
        ),
        encoding="utf-8",
    )
    (root / "data" / "replies.csv").write_text(
        "\n".join(
            [
                "collected_at,status,category,email,name,subject,date,message_id,in_reply_to,references,body_preview,body",
                "now,new,reply,alex@example.com,Alex,Question,,m1,,,,Please tell me more",
            ]
        ),
        encoding="utf-8",
    )
    (root / "templates" / "outreach.txt").write_text("Hi {first_name} from {company}", encoding="utf-8")
    (root / "templates" / "reply.txt").write_text("Hi {name}, thanks", encoding="utf-8")
    return DashboardPaths.from_root(root)


class DashboardTests(unittest.TestCase):
    def test_dashboard_state_counts_and_suppression(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            paths = make_project(Path(temp_dir))
            append_suppression(paths.suppression, ["blocked@example.com"], reason="manual", source="test")

            state = dashboard_state(paths)

            self.assertEqual(state["stats"]["contacts"], 2)
            self.assertEqual(state["stats"]["eligible_contacts"], 1)
            self.assertEqual(state["stats"]["suppressed"], 1)
            self.assertFalse(state["issues"])

    def test_update_reply_status_persists_review_state(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            paths = make_project(Path(temp_dir))

            updated = update_reply_status(paths, message_id="m1", email="", status="approved")

            self.assertTrue(updated)
            rows = (paths.replies).read_text(encoding="utf-8")
            self.assertIn("approved", rows)

    def test_save_template_and_build_preview(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            paths = make_project(Path(temp_dir))

            save_template(paths, kind="outreach", content="Hello {first_name}")
            previews = build_outreach_previews(paths, subject="Hi {company}", limit=1)

            self.assertEqual(len(previews), 1)
            self.assertIn("Subject: Hi Example Co", previews[0])
            self.assertIn("Hello Alex", previews[0])

    def test_add_contact_validates_and_appends(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            paths = make_project(Path(temp_dir))

            add_contact(
                paths,
                {
                    "email": "new@example.com",
                    "first_name": "New",
                    "last_name": "Person",
                    "company": "Example Co",
                    "opt_in": "yes",
                    "consent_source": "Demo request",
                },
            )

            state = dashboard_state(paths)
            self.assertEqual(state["stats"]["contacts"], 3)
            self.assertEqual(state["stats"]["eligible_contacts"], 3)

    def test_import_contacts_and_batch_approve(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            paths = make_project(Path(temp_dir))

            imported = import_contacts(
                paths,
                "email,first_name,opt_in\nnew@example.com,New,yes\n",
                mode="append",
            )
            updated = update_reply_statuses(paths, message_ids=["m1"], status="approved")

            self.assertEqual(imported, 1)
            self.assertEqual(updated, 1)
            state = dashboard_state(paths)
            self.assertEqual(state["stats"]["contacts"], 3)
            self.assertEqual(state["stats"]["approved_replies"], 1)

    def test_users_and_schedules_use_sqlite(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)

            set_user(root, "admin", "secret")
            schedule_id = add_schedule(root, "Collect", "collect", ["collect", "--since-days", "1"], "2099-01-01T00:00:00+00:00")

            self.assertTrue(check_user(root, "admin", "secret"))
            self.assertEqual(schedule_id, 1)
            self.assertEqual(list_schedules(root)[0]["name"], "Collect")

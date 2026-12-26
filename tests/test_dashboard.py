from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path
import json
import re
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from email_automation.contacts import OPT_IN_VALUES, OPT_OUT_VALUES
from email_automation.dashboard_assets import DASHBOARD_HTML
from email_automation.dashboard import (
    DashboardPaths,
    add_contact,
    build_outreach_previews,
    dashboard_state,
    import_contacts,
    save_template,
    send_queue,
    update_reply_statuses,
    update_reply_status,
)
from email_automation.database import add_schedule, check_user, list_schedules, set_user
from email_automation.safety import append_suppression, read_suppression
from email_automation.store import read_rows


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


def queued_emails(paths: DashboardPaths) -> list[str]:
    return [row["email"] for row in send_queue(paths)]


def data_snapshot(paths: DashboardPaths) -> dict[str, bytes]:
    return {path.name: path.read_bytes() for path in paths.contacts.parent.iterdir()}


def parse_elements(markup: str) -> list[tuple[str, dict[str, str | None]]]:
    elements: list[tuple[str, dict[str, str | None]]] = []

    class Collector(HTMLParser):
        def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
            elements.append((tag, dict(attrs)))

    parser = Collector()
    parser.feed(markup)
    parser.close()
    return elements


def js_function(name: str) -> str:
    match = re.search(rf"^    function {name}\(.*?^    }}$", DASHBOARD_HTML, re.MULTILINE | re.DOTALL)
    if match is None:
        raise AssertionError(f"missing dashboard function: {name}")
    return match.group(0)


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

    def test_import_append_suppresses_opted_out_duplicate(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            paths = make_project(Path(temp_dir))
            contacts_before = read_rows(paths.contacts)
            self.assertIn("alex@example.com", queued_emails(paths))

            for attempt in ("first", "retry"):
                with self.subTest(attempt=attempt):
                    imported = import_contacts(paths, "email,opt_in\nALEX@example.com, No \n", mode="append")

                    self.assertEqual(imported, 0)
                    self.assertEqual(read_rows(paths.contacts), contacts_before)
                    self.assertEqual([row["email"] for row in read_rows(paths.suppression)], ["alex@example.com"])
                    self.assertEqual(queued_emails(paths), ["blocked@example.com"])

            for mode in ("append", "replace"):
                with self.subTest(opt_in_again=mode):
                    import_contacts(paths, "email,opt_in\nalex@example.com,yes\n", mode=mode)

                    self.assertEqual(read_suppression(paths.suppression), {"alex@example.com"})
                    self.assertNotIn("alex@example.com", queued_emails(paths))

    def test_import_replace_suppresses_opt_outs(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            paths = make_project(Path(temp_dir))
            csv_text = "email,opt_in\nalex@example.com,yes\nalex@example.com,no\nkeep@example.com,yes\n"

            for attempt in ("first", "retry"):
                with self.subTest(attempt=attempt):
                    imported = import_contacts(paths, csv_text, mode="replace")

                    self.assertEqual(imported, 3)
                    self.assertEqual(len(read_rows(paths.contacts)), 3)
                    self.assertEqual([row["email"] for row in read_rows(paths.suppression)], ["alex@example.com"])
                    self.assertEqual(queued_emails(paths), ["keep@example.com"])

    def test_import_replace_keeps_opt_outs_from_replaced_contacts(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            paths = make_project(Path(temp_dir))
            paths.contacts.write_text("email,opt_in\nalex@example.com,no\n", encoding="utf-8")

            imported = import_contacts(
                paths, "email,opt_in\nalex@example.com,yes\nkeep@example.com,yes\n", mode="replace"
            )

            self.assertEqual(imported, 2)
            self.assertEqual(read_suppression(paths.suppression), {"alex@example.com"})
            self.assertEqual(queued_emails(paths), ["keep@example.com"])

    def test_import_suppresses_only_recognized_opt_outs(self) -> None:
        opted_out = {f"user{index}@example.com": value for index, value in enumerate(sorted(OPT_OUT_VALUES))}
        lines = ["email,opt_in", "blank@example.com,", "unknown@example.com,maybe", "yes@example.com,yes"]
        lines.extend(f"{email},{value.upper()}" for email, value in opted_out.items())
        for mode in ("append", "replace"):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as temp_dir:
                paths = make_project(Path(temp_dir))

                imported = import_contacts(paths, "\n".join(lines), mode=mode)

                self.assertEqual(imported, len(lines) - 1)
                self.assertEqual(read_suppression(paths.suppression), set(opted_out))

    def test_invalid_import_changes_nothing(self) -> None:
        opt_out = "email,opt_in,notes\nalex@example.com,no,\n"
        cases = [
            ("bad mode", opt_out, "merge"),
            *[
                (name, csv_text, mode)
                for mode in ("append", "replace")
                for name, csv_text in [
                    ("bad email", opt_out + "not-an-email,yes,\n"),
                    ("no email column", "name,opt_in\nAlex,no\n"),
                    ("unencodable text", opt_out + "new@example.com,yes,\ud800\n"),
                ]
            ],
        ]
        for name, csv_text, mode in cases:
            with self.subTest(name=name, mode=mode), tempfile.TemporaryDirectory() as temp_dir:
                paths = make_project(Path(temp_dir))
                before = data_snapshot(paths)

                with self.assertRaises(ValueError):
                    import_contacts(paths, csv_text, mode=mode)

                self.assertEqual(data_snapshot(paths), before)
                self.assertFalse(paths.suppression.exists())

    def test_import_append_keeps_existing_column_order(self) -> None:
        default = "email,first_name,last_name,company,opt_in,consent_source\n"
        custom = "email,opt_in,company,region\n"
        cases = [
            # (name, existing header, import, expected non-blank fields, eligible)
            (
                "reordered company",
                default,
                "email,opt_in,first_name,last_name,company\nnew@example.com,,New,Person,yes\n",
                {"first_name": "New", "last_name": "Person", "company": "yes"},
                False,
            ),
            (
                "reordered name",
                default,
                "email,company,last_name,opt_in,first_name\nnew@example.com,Co,Person,maybe,yes\n",
                {"company": "Co", "last_name": "Person", "opt_in": "maybe", "first_name": "yes"},
                False,
            ),
            ("subset", custom, "email,company\nnew@example.com,yes\n", {"company": "yes"}, False),
            (
                "opted in",
                custom,
                "region,company,opt_in,email\nNorth,no, YES ,new@example.com\n",
                {"region": "North", "company": "no", "opt_in": " YES "},
                True,
            ),
            (
                "opted out",
                custom,
                "company,opt_in,email\nyes,no,new@example.com\n",
                {"company": "yes", "opt_in": "no"},
                False,
            ),
        ]
        for name, header, csv_text, expected, eligible in cases:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as temp_dir:
                paths = make_project(Path(temp_dir))
                paths.contacts.write_text(header, encoding="utf-8")
                before = paths.contacts.read_bytes()

                self.assertEqual(import_contacts(paths, csv_text, mode="append"), 1)

                blank = dict.fromkeys(header.strip().split(","), "")
                self.assertTrue(paths.contacts.read_bytes().startswith(before))
                self.assertEqual(read_rows(paths.contacts), [{**blank, "email": "new@example.com", **expected}])
                self.assertEqual(queued_emails(paths), ["new@example.com"] if eligible else [])
                self.assertEqual(
                    read_suppression(paths.suppression), {"new@example.com"} if name == "opted out" else set()
                )

    def test_import_rejects_unsafe_columns_without_changes(self) -> None:
        opt_out = "email,opt_in\nalex@example.com,no\n"
        cases = [
            # (name, existing contacts or None for the default, import, mode, error)
            *[
                (name, None, csv_text, mode, error)
                for mode in ("append", "replace")
                for name, csv_text, error in [
                    ("duplicate header", "email,opt_in,opt_in\nalex@example.com,no,yes\n", "repeats column"),
                    ("blank header", "email, ,opt_in\nalex@example.com,x,no\n", "blank column"),
                    ("short row", "email,opt_in,company\nalex@example.com,no,Co\nnew@example.com,yes\n", "line 3 has 2"),
                    ("long row", opt_out + "new@example.com,yes,Co\n", "line 3 has 3"),
                    ("open quote", opt_out + '"new@example.com,yes\n', "malformed"),
                ]
            ],
            ("unknown column", None, "email,opt_in,region\nalex@example.com,no,North\n", "append", "region"),
            ("existing duplicate", "email,opt_in,opt_in\n", opt_out, "append", "Existing.*repeats column"),
            ("existing blank", "email,,opt_in\n", opt_out, "append", "Existing.*blank column"),
            ("existing blank line", "\nemail,opt_in\n", opt_out, "append", "Existing.*blank column"),
            ("existing without email", "name,opt_in\n", opt_out, "append", "Existing.*email column"),
        ]
        for name, existing, csv_text, mode, error in cases:
            with self.subTest(name=name, mode=mode), tempfile.TemporaryDirectory() as temp_dir:
                paths = make_project(Path(temp_dir))
                if existing is not None:
                    paths.contacts.write_text(existing, encoding="utf-8")
                before = data_snapshot(paths)

                with self.assertRaisesRegex(ValueError, error):
                    import_contacts(paths, csv_text, mode=mode)

                self.assertEqual(data_snapshot(paths), before)

    def test_users_and_schedules_use_sqlite(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)

            set_user(root, "admin", "secret")
            schedule_id = add_schedule(root, "Collect", "collect", ["collect", "--since-days", "1"], "2099-01-01T00:00:00+00:00")

            self.assertTrue(check_user(root, "admin", "secret"))
            self.assertEqual(schedule_id, 1)
            self.assertEqual(list_schedules(root)[0]["name"], "Collect")


class DashboardAssetTests(unittest.TestCase):
    def test_opt_in_and_opt_out_sets_match_contacts_module(self) -> None:
        opt_in_match = re.search(r"const OPT_IN_VALUES = new Set\((\[[^\]]+\])\);", DASHBOARD_HTML)
        opt_out_match = re.search(r"const OPT_OUT_VALUES = new Set\((\[[^\]]+\])\);", DASHBOARD_HTML)

        self.assertIsNotNone(opt_in_match)
        self.assertIsNotNone(opt_out_match)
        self.assertEqual(set(json.loads(opt_in_match.group(1))), OPT_IN_VALUES)
        self.assertEqual(set(json.loads(opt_out_match.group(1))), OPT_OUT_VALUES)

    def test_review_filters_focus_preservation_and_consent_copy(self) -> None:
        for snippet in [
            "queue: renderQueue",
            "data-filter-tab",
            "data-reset-tab",
            'aria-pressed="',
            'role="group"',
            "captureFocusState",
            "restoreFocusState",
            "setSelectionRange",
            "updateTabResults",
            "Queue scope:",
            "Opt-in does not guarantee eligibility",
            "prefers-color-scheme: dark",
            "backdrop-filter: blur",
            "Reset filters",
            "No contacts match the current filters or search",
            "No replies match the current filters or search",
        ]:
            with self.subTest(snippet=snippet):
                self.assertIn(snippet, DASHBOARD_HTML)

        self.assertNotIn('row.opt_in || "no"', DASHBOARD_HTML)
        self.assertNotIn("\\", DASHBOARD_HTML)

    def test_queue_consent_chips_intersect_search_and_reset(self) -> None:
        for snippet in [
            "queue: \"all\"",
            "function queueConsentKey",
            "function queueFilterOptions",
            "function queueRowsFiltered",
            'renderFilterBar("queue", "Filter queue by consent source"',
            'wireFilterButtons("queue")',
            "No queued recipients match the current filters or search",
        ]:
            with self.subTest(snippet=snippet):
                self.assertIn(snippet, DASHBOARD_HTML)
        self.assertIn('return raw ? `source:${raw}` : "blank";', js_function("queueConsentKey"))
        # Chip filter is applied first, then the shared search filter (intersection).
        rows_fn = js_function("queueRowsFiltered")
        self.assertIn("queueConsentKey(row) === active", rows_fn)
        self.assertIn('filtered(base, "queue")', rows_fn)
        # Reset clears both search and chip state for any tab in `filters`.
        self.assertIn("if (tab in filters)", js_function("resetTab"))

    def test_navigation_is_a_tablist_with_one_tabpanel(self) -> None:
        elements = parse_elements(DASHBOARD_HTML)
        tablists = [attrs for _, attrs in elements if attrs.get("role") == "tablist"]
        panels = [attrs for _, attrs in elements if attrs.get("role") == "tabpanel"]

        self.assertEqual(len(tablists), 1)
        self.assertEqual(tablists[0]["id"], "tabs")
        self.assertEqual(tablists[0]["aria-orientation"], "horizontal")
        self.assertTrue(tablists[0]["aria-label"])
        self.assertEqual(len(panels), 1)
        self.assertEqual(panels[0]["id"], "view")
        self.assertEqual(panels[0]["tabindex"], "0")

        template = re.search(r"`(<button [^`]*role=\"tab\"[^`]*</button>)`", DASHBOARD_HTML)
        self.assertIsNotNone(template)
        [(tag, tab)] = parse_elements(template.group(1))
        self.assertEqual(tag, "button")
        self.assertEqual(tab["type"], "button")
        self.assertEqual(tab["id"], "tab-${id}")
        self.assertEqual(tab["aria-controls"], panels[0]["id"])
        self.assertIn('setAttribute("aria-selected"', DASHBOARD_HTML)
        self.assertIn('setAttribute("aria-labelledby", `tab-${currentTab}`)', DASHBOARD_HTML)
        self.assertNotIn("aria-current", DASHBOARD_HTML)

    def test_tab_keyboard_and_focus_behavior(self) -> None:
        keydown = js_function("handleTabKeydown")
        for key in ["ArrowLeft", "ArrowRight", "Home", "End"]:
            with self.subTest(key=key):
                self.assertIn(f'event.key === "{key}"', keydown)
        self.assertIn("preventDefault", keydown)
        # Manual activation: moving focus must not open a section.
        self.assertNotIn("render(", keydown)
        self.assertNotIn("currentTab", keydown)
        self.assertNotIn("click", keydown)

        self.assertIn("button.tabIndex = button === target ? 0 : -1", js_function("setRovingTab"))
        render_tabs = js_function("renderTabs")
        self.assertNotIn("innerHTML", render_tabs)
        self.assertIn("if (!tabButtons().length) createTabs();", render_tabs)
        self.assertIn("document.activeElement", render_tabs)

        self.assertIn("scrollLeft", js_function("revealTab"))
        self.assertNotIn("scrollIntoView", DASHBOARD_HTML)
        self.assertIn('[role="tab"]:focus-visible', DASHBOARD_HTML)
        self.assertIn('[role="tab"][aria-selected="true"]', DASHBOARD_HTML)
        self.assertIn("prefers-reduced-motion: reduce", DASHBOARD_HTML)

    def test_api_endpoints_remain_unchanged(self) -> None:
        endpoints = set(re.findall(r'"(/api/[^"]+)"', DASHBOARD_HTML))
        allowed = {
            "/api/state",
            "/api/replies/status",
            "/api/replies/statuses",
            "/api/drafts",
            "/api/suppression",
            "/api/contacts",
            "/api/contacts/import",
            "/api/schedules",
            "/api/templates",
            "/api/preview/outreach",
            "/api/preview/reply",
        }
        self.assertEqual(endpoints, allowed)

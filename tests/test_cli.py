from __future__ import annotations

from pathlib import Path
import os
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
PYTHONPATH = str(ROOT / "src")


def run_cli(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["PYTHONPATH"] = PYTHONPATH
    return subprocess.run(
        [sys.executable, "-m", "email_automation.cli", *args],
        cwd=cwd,
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )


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


class CliTests(unittest.TestCase):
    def test_init_creates_local_setup_files(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            cwd = Path(temp_dir)

            result = run_cli(cwd, "init")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((cwd / ".env").exists())
            self.assertTrue((cwd / "data" / "contacts.csv").exists())
            self.assertTrue((cwd / "templates" / "outreach.txt").exists())

    def test_send_dry_run_does_not_write_sent_log(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            cwd = Path(temp_dir)
            (cwd / "data").mkdir()
            (cwd / "templates").mkdir()
            write_env(cwd / ".env")
            (cwd / "data" / "contacts.csv").write_text(
                "email,first_name,company,opt_in\nalex@example.com,Alex,Example Co,yes\n",
                encoding="utf-8",
            )
            (cwd / "templates" / "outreach.txt").write_text("Hi {first_name}", encoding="utf-8")

            result = run_cli(cwd, "send", "--limit", "1")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Dry run", result.stdout)
            self.assertFalse((cwd / "data" / "sent.csv").exists())

    def test_send_requires_consent_confirmation(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            cwd = Path(temp_dir)

            result = run_cli(cwd, "send", "--send")

            self.assertEqual(result.returncode, 2)
            self.assertIn("--confirm-consent", result.stderr)

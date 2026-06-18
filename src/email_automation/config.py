from __future__ import annotations

from dataclasses import dataclass
from email.utils import parseaddr
from pathlib import Path
import os


TRUTHY = {"1", "true", "yes", "on"}
FALSEY = {"0", "false", "no", "off"}


class ConfigError(RuntimeError):
    """Raised when required runtime configuration is missing or invalid."""


def load_dotenv(path: Path = Path(".env")) -> None:
    """Load simple KEY=VALUE pairs without adding a runtime dependency."""
    if not path.exists():
        return

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


def env_bool(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    normalized = value.strip().lower()
    if normalized in TRUTHY:
        return True
    if normalized in FALSEY:
        return False
    raise ConfigError(f"{name} must be one of: {', '.join(sorted(TRUTHY | FALSEY))}")


def env_int(name: str, default: int, *, min_value: int | None = None, max_value: int | None = None) -> int:
    value = os.getenv(name)
    if not value:
        return default
    try:
        parsed = int(value)
    except ValueError as exc:
        raise ConfigError(f"{name} must be an integer.") from exc
    if min_value is not None and parsed < min_value:
        raise ConfigError(f"{name} must be at least {min_value}.")
    if max_value is not None and parsed > max_value:
        raise ConfigError(f"{name} must be at most {max_value}.")
    return parsed


def env_float(name: str, default: float, *, min_value: float | None = None) -> float:
    value = os.getenv(name)
    if not value:
        return default
    try:
        parsed = float(value)
    except ValueError as exc:
        raise ConfigError(f"{name} must be a number.") from exc
    if min_value is not None and parsed < min_value:
        raise ConfigError(f"{name} must be at least {min_value}.")
    return parsed


@dataclass(frozen=True)
class SmtpConfig:
    host: str
    port: int
    username: str
    password: str
    from_addr: str
    use_tls: bool
    starttls: bool
    reply_to: str | None
    list_unsubscribe: str | None
    timeout: float


@dataclass(frozen=True)
class ImapConfig:
    host: str
    port: int
    username: str
    password: str
    use_ssl: bool
    timeout: float


@dataclass(frozen=True)
class AppConfig:
    smtp: SmtpConfig
    imap: ImapConfig
    sender_name: str
    unsubscribe_text: str


def require_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise ConfigError(f"Missing required environment variable: {name}")
    return value


def optional_email(name: str) -> str | None:
    value = os.getenv(name)
    if not value:
        return None
    _, address = parseaddr(value)
    if not address:
        raise ConfigError(f"{name} must contain a valid email address.")
    return value


def load_config(dotenv_path: Path = Path(".env")) -> AppConfig:
    load_dotenv(dotenv_path)

    from_addr = require_env("SMTP_FROM")
    if not parseaddr(from_addr)[1]:
        raise ConfigError("SMTP_FROM must contain a valid email address.")
    sender_name = os.getenv("SENDER_NAME") or from_addr.split("<", 1)[0].strip() or from_addr

    return AppConfig(
        smtp=SmtpConfig(
            host=require_env("SMTP_HOST"),
            port=env_int("SMTP_PORT", 587, min_value=1, max_value=65535),
            username=require_env("SMTP_USERNAME"),
            password=require_env("SMTP_PASSWORD"),
            from_addr=from_addr,
            use_tls=env_bool("SMTP_USE_TLS", False),
            starttls=env_bool("SMTP_STARTTLS", True),
            reply_to=optional_email("REPLY_TO"),
            list_unsubscribe=optional_email("LIST_UNSUBSCRIBE"),
            timeout=env_float("SMTP_TIMEOUT", 30.0, min_value=1.0),
        ),
        imap=ImapConfig(
            host=require_env("IMAP_HOST"),
            port=env_int("IMAP_PORT", 993, min_value=1, max_value=65535),
            username=require_env("IMAP_USERNAME"),
            password=require_env("IMAP_PASSWORD"),
            use_ssl=env_bool("IMAP_USE_SSL", True),
            timeout=env_float("IMAP_TIMEOUT", 30.0, min_value=1.0),
        ),
        sender_name=sender_name,
        unsubscribe_text=os.getenv(
            "UNSUBSCRIBE_TEXT",
            'Reply with "unsubscribe" and I will not email you again.',
        ),
    )

"""
Configuration loader for the Daily Email Sender.

Reads environment variables from a local `.env` file using only the Python
standard library.
"""

import os
from pathlib import Path

# Project directory paths resolved relative to this file so cron jobs work
# regardless of the current working directory.
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
HISTORY_FILE = DATA_DIR / "sent_history.json"
ENV_FILE = BASE_DIR / ".env"


def load_env_file(env_path: Path = ENV_FILE) -> None:
    """
    Parse key=value pairs from `.env` and store them in `os.environ`.

    Existing environment variables are preserved so VPS/system env vars
    can override `.env` if needed.
    """
    if not env_path.exists():
        return

    with env_path.open("r", encoding="utf-8") as file:
        for raw_line in file:
            line = raw_line.strip()

            # Skip blank lines and comment lines.
            if not line or line.startswith("#") or "=" not in line:
                continue

            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip()

            # Strip matching single or double quotes around values.
            if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
                value = value[1:-1]

            # Do not overwrite variables already exported in the environment.
            if key and key not in os.environ:
                os.environ[key] = value


def load_email_config() -> dict:
    """
    Load and validate Gmail SMTP configuration from environment variables.

    Returns a dictionary containing all SMTP settings needed to send mail.
    Raises ValueError if required fields are missing or left as placeholders.
    """
    load_env_file()

    sender_email = os.environ.get("GMAIL_SENDER_EMAIL", "").strip()
    app_password = os.environ.get("GMAIL_APP_PASSWORD", "").strip()
    recipient_email = os.environ.get("RECIPIENT_EMAIL", "").strip() or sender_email
    sender_name = os.environ.get("SENDER_NAME", "Daily Dose").strip()
    smtp_host = os.environ.get("SMTP_HOST", "smtp.gmail.com").strip()
    smtp_port = int(os.environ.get("SMTP_PORT", "465").strip())

    # Validate required credentials before attempting an SMTP connection.
    missing = []
    if not sender_email or "your_email" in sender_email.lower():
        missing.append("GMAIL_SENDER_EMAIL")
    if not app_password or "your_app_password" in app_password.lower():
        missing.append("GMAIL_APP_PASSWORD")
    if not recipient_email or "your_email" in recipient_email.lower():
        missing.append("RECIPIENT_EMAIL")

    if missing:
        joined = ", ".join(missing)
        raise ValueError(
            f"Missing or placeholder email config in .env: {joined}. "
            "Update .env with GMAIL_SENDER_EMAIL, GMAIL_APP_PASSWORD, and RECIPIENT_EMAIL."
        )

    return {
        "sender_email": sender_email,
        "sender_name": sender_name,
        "app_password": app_password,
        "recipient_email": recipient_email,
        "smtp_host": smtp_host,
        "smtp_port": smtp_port,
    }

"""
Main entry point for Daily Email Sender (Idioms, Words & Quotes).

Run daily via cron at 8:00 AM:
    python3 main.py

Optional flags for local testing:
    python3 main.py --dry-run
    python3 main.py --dry-run --preview-html preview.html
"""

import argparse
from datetime import datetime
from pathlib import Path

from config import HISTORY_FILE, load_email_config
from helpers.email_helper import build_email_content, send_email
from helpers.idiom_helper import build_idiom_section
from helpers.quote_helper import build_quote_section
from helpers.storage_helper import load_history, mark_item_sent, save_history
from helpers.word_helper import build_word_section

# Register every content helper here.
# To add a new category later, create helpers/<name>_helper.py and add its builder below.
CONTENT_BUILDERS = [
    build_idiom_section,
    build_word_section,
    build_quote_section,
]


def parse_args() -> argparse.Namespace:
    """
    Parse optional command-line arguments.
    """
    parser = argparse.ArgumentParser(
        description="Send daily idiom, word, and quote email via Gmail SMTP."
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview today's email in the terminal without sending or saving history.",
    )
    parser.add_argument(
        "--preview-html",
        type=Path,
        default=None,
        help="Optional file path to save the rendered HTML email for browser inspection.",
    )
    return parser.parse_args()


def run(dry_run: bool = False, preview_html: Path = None) -> None:
    """
    Orchestrate helper calls, email generation, SMTP delivery, and history saving.
    """
    # 1. Load previously sent item IDs so we never repeat entries prematurely.
    history = load_history(HISTORY_FILE)

    # 2. Call each registered content helper to pick today's items and format them.
    sections = [builder(history) for builder in CONTENT_BUILDERS]

    # 3. Combine all sections into a clean morning email.
    date_label = datetime.now().strftime("%A, %b %d, %Y")
    subject, text_body, html_body = build_email_content(sections, date_label)

    # Write HTML preview to disk if requested.
    if preview_html is not None:
        preview_html.write_text(html_body, encoding="utf-8")
        print(f"Saved HTML preview to: {preview_html.resolve()}")

    # In dry-run mode, show the email without sending or mutating sent_history.json.
    if dry_run:
        print("=" * 60)
        print(f"SUBJECT: {subject}")
        print("=" * 60)
        print(text_body)
        print("=" * 60)
        print("Dry run complete. Email was NOT sent and history was NOT updated.")
        return

    # 4. Load Gmail SMTP credentials from .env and send the email.
    email_config = load_email_config()
    send_email(email_config, subject, text_body, html_body)

    # 5. Only after SMTP succeeds, record today's sent IDs into sent_history.json.
    for section in sections:
        mark_item_sent(
            history=history,
            category_key=section["category"],
            item_id=section["item_id"],
            was_reset=section["was_reset"],
        )
    save_history(HISTORY_FILE, history)

    picked_summary = ", ".join(
        f"{section['category']}#{section['item_id']}" for section in sections
    )
    print(
        f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] "
        f"Sent '{subject}' to {email_config['recipient_email']} ({picked_summary})."
    )


if __name__ == "__main__":
    arguments = parse_args()
    run(dry_run=arguments.dry_run, preview_html=arguments.preview_html)

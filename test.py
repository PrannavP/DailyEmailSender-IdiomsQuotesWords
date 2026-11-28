"""
Quick test script to send a random daily email without updating sent_history.json.

Picked items are NOT saved to history, so they will still be available for
future scheduled emails.

Usage:
    python3 test.py
"""

from datetime import datetime

from config import load_email_config
from helpers.email_helper import build_email_content, send_email
from main import CONTENT_BUILDERS


def send_test_email() -> None:
    """
    Pick random items from every helper and send a test email via Gmail SMTP.
    """
    # Pass an empty history so selection is purely random and sent_history.json is untouched.
    sections = [builder({}) for builder in CONTENT_BUILDERS]

    date_label = datetime.now().strftime("%A, %b %d, %Y")
    subject, text_body, html_body = build_email_content(sections, date_label)
    test_subject = f"[TEST] {subject}"

    email_config = load_email_config()
    send_email(email_config, test_subject, text_body, html_body)

    print(f"Test email sent to {email_config['recipient_email']}.")
    print("sent_history.json was not modified.")
    print()
    print(text_body)


if __name__ == "__main__":
    send_test_email()

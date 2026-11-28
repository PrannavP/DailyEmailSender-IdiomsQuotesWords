"""
Email formatting and Gmail SMTP delivery helper.

Combines rendered sections from all content helpers into plain-text and HTML
email bodies and delivers them via Gmail SMTP.
"""

import smtplib
import ssl
from email.message import EmailMessage
from email.utils import formataddr
from html import escape


def build_email_content(sections: list, date_label: str) -> tuple:
    """
    Assemble the subject line, plain-text body, and HTML body from sections.

    Args:
        sections: List of section dicts returned by content helpers.
        date_label: Formatted date string like "Saturday, Nov 28, 2026".

    Returns:
        (subject: str, text_body: str, html_body: str)
    """
    subject = f"Your Daily Dose — {date_label}"

    # Build plain-text fallback for simple email clients and terminal previews.
    text_parts = [
        f"Good morning! Here is your Daily Dose for {date_label}.",
        "",
    ]
    for section in sections:
        text_parts.append(section["text"])
        text_parts.append("")
    text_parts.append("Try using today's idiom or word in a conversation today!")
    text_body = "\n".join(text_parts)

    # Build clean, mobile-friendly HTML layout using inline styles for Gmail compatibility.
    cards_html = "\n".join(section["html"] for section in sections)
    safe_date = escape(date_label)

    html_body = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{escape(subject)}</title>
</head>
<body style="margin:0; padding:0; background-color:#f3f4f6; font-family:-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif;">
    <div style="max-width:600px; margin:0 auto; padding:24px 16px;">
        <div style="margin-bottom:20px;">
            <h1 style="margin:0 0 4px 0; font-size:22px; color:#111827;">Good Morning!</h1>
            <p style="margin:0; font-size:14px; color:#6b7280;">Your Daily Dose &middot; {safe_date}</p>
        </div>

        {cards_html}

        <div style="text-align:center; padding-top:8px; font-size:13px; color:#6b7280;">
            Try weaving today&rsquo;s idiom or word into one conversation today.
        </div>
    </div>
</body>
</html>
"""

    return subject, text_body, html_body


def send_email(
    email_config: dict,
    subject: str,
    text_body: str,
    html_body: str,
) -> None:
    """
    Send a multipart plain-text and HTML email using Gmail SMTP.

    Supports SSL on port 465 and STARTTLS on port 587.
    """
    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = formataddr(
        (email_config["sender_name"], email_config["sender_email"])
    )
    message["To"] = email_config["recipient_email"]

    # Plain-text version comes first; HTML is attached as the rich alternative.
    message.set_content(text_body)
    message.add_alternative(html_body, subtype="html")

    smtp_host = email_config["smtp_host"]
    smtp_port = email_config["smtp_port"]
    ssl_context = ssl.create_default_context()

    if smtp_port == 465:
        with smtplib.SMTP_SSL(smtp_host, smtp_port, context=ssl_context, timeout=30) as server:
            server.login(email_config["sender_email"], email_config["app_password"])
            server.send_message(message)
    else:
        with smtplib.SMTP(smtp_host, smtp_port, timeout=30) as server:
            server.ehlo()
            server.starttls(context=ssl_context)
            server.ehlo()
            server.login(email_config["sender_email"], email_config["app_password"])
            server.send_message(message)

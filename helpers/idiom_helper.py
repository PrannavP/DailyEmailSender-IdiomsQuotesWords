"""
Idiom helper module.

Responsible for selecting today's non-repeating idiom from `data/idioms.json`
and formatting it for both plain-text and HTML emails.
"""

from html import escape

from config import DATA_DIR
from helpers.storage_helper import pick_next_item

CATEGORY_KEY = "idioms"
DATA_FILE = DATA_DIR / "idioms.json"


def get_daily_idiom(history: dict) -> tuple:
    """
    Pick one unseen idiom using the shared storage helper.

    Returns:
        (idiom_item: dict, was_reset: bool)
    """
    return pick_next_item(
        category_key=CATEGORY_KEY,
        file_path=DATA_FILE,
        list_key="idioms",
        history=history,
    )


def format_idiom_text(item: dict) -> str:
    """
    Format an idiom entry into a clean plain-text email block.
    """
    return (
        "IDIOM OF THE DAY\n"
        "----------------\n"
        f"{item['idiom']}\n"
        f"Meaning: {item['meaning']}\n"
        f"Usage:   \"{item['usage_example']}\""
    )


def format_idiom_html(item: dict) -> str:
    """
    Format an idiom entry into a simple, readable HTML card.
    """
    idiom = escape(item["idiom"])
    meaning = escape(item["meaning"])
    usage = escape(item["usage_example"])

    return (
        '<div style="background-color:#ffffff; border:1px solid #e5e7eb; '
        'border-left:4px solid #2563eb; border-radius:6px; padding:18px 20px; '
        'margin-bottom:16px;">'
        '<div style="font-size:11px; font-weight:700; letter-spacing:1px; '
        'text-transform:uppercase; color:#2563eb; margin-bottom:6px;">'
        "Idiom of the Day</div>"
        f'<div style="font-size:20px; font-weight:700; color:#111827; '
        f'margin-bottom:10px;">{idiom}</div>'
        f'<p style="margin:0 0 8px 0; font-size:15px; line-height:1.5; '
        f'color:#374151;"><strong>Meaning:</strong> {meaning}</p>'
        f'<p style="margin:0; font-size:15px; line-height:1.5; '
        f'color:#4b5563;"><strong>Usage:</strong> &ldquo;{usage}&rdquo;</p>'
        "</div>"
    )


def build_idiom_section(history: dict) -> dict:
    """
    Standard helper entry point called by `main.py`.

    Returns a section dictionary containing the chosen ID, cycle-reset flag,
    and ready-to-render plain-text and HTML blocks.
    """
    item, was_reset = get_daily_idiom(history)
    return {
        "category": CATEGORY_KEY,
        "item_id": item["id"],
        "was_reset": was_reset,
        "label": item["idiom"],
        "text": format_idiom_text(item),
        "html": format_idiom_html(item),
    }

"""
Quote helper module.

Responsible for selecting today's non-repeating quote from `data/quotes.json`
and formatting it for both plain-text and HTML emails.
"""

from html import escape

from config import DATA_DIR
from helpers.storage_helper import pick_next_item

CATEGORY_KEY = "quotes"
DATA_FILE = DATA_DIR / "quotes.json"


def get_daily_quote(history: dict) -> tuple:
    """
    Pick one unseen quote using the shared storage helper.

    Returns:
        (quote_item: dict, was_reset: bool)
    """
    return pick_next_item(
        category_key=CATEGORY_KEY,
        file_path=DATA_FILE,
        list_key="quotes",
        history=history,
    )


def format_quote_text(item: dict) -> str:
    """
    Format a quote entry into a clean plain-text email block.
    """
    author = item.get("author", "Unknown").strip()
    category = item.get("category", "").strip()
    attribution = f"— {author}" + (f" ({category})" if category else "")

    return (
        "QUOTE OF THE DAY\n"
        "----------------\n"
        f"\"{item['quote']}\"\n"
        f"{attribution}"
    )


def format_quote_html(item: dict) -> str:
    """
    Format a quote entry into a simple, readable HTML card.
    """
    quote = escape(item["quote"])
    author = escape(item.get("author", "Unknown").strip())
    category = escape(item.get("category", "").strip())

    category_tag = ""
    if category:
        category_tag = (
            f' <span style="font-size:12px; color:#9ca3af;">&middot; '
            f"{category}</span>"
        )

    return (
        '<div style="background-color:#ffffff; border:1px solid #e5e7eb; '
        'border-left:4px solid #d97706; border-radius:6px; padding:18px 20px; '
        'margin-bottom:16px;">'
        '<div style="font-size:11px; font-weight:700; letter-spacing:1px; '
        'text-transform:uppercase; color:#d97706; margin-bottom:6px;">'
        "Quote of the Day</div>"
        f'<p style="margin:0 0 10px 0; font-size:17px; line-height:1.55; '
        f'font-style:italic; color:#111827;">&ldquo;{quote}&rdquo;</p>'
        f'<div style="font-size:14px; font-weight:600; color:#4b5563;">'
        f"&mdash; {author}{category_tag}</div>"
        "</div>"
    )


def build_quote_section(history: dict) -> dict:
    """
    Standard helper entry point called by `main.py`.

    Returns a section dictionary containing the chosen ID, cycle-reset flag,
    and ready-to-render plain-text and HTML blocks.
    """
    item, was_reset = get_daily_quote(history)
    return {
        "category": CATEGORY_KEY,
        "item_id": item["id"],
        "was_reset": was_reset,
        "label": f"{item['author']}",
        "text": format_quote_text(item),
        "html": format_quote_html(item),
    }

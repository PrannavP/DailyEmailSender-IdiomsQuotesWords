"""
Word helper module.

Responsible for selecting today's non-repeating vocabulary word from
`data/words.json` and formatting it for both plain-text and HTML emails.
"""

from html import escape

from config import DATA_DIR
from helpers.storage_helper import pick_next_item

CATEGORY_KEY = "words"
DATA_FILE = DATA_DIR / "words.json"


def get_daily_word(history: dict) -> tuple:
    """
    Pick one unseen vocabulary word using the shared storage helper.

    Returns:
        (word_item: dict, was_reset: bool)
    """
    return pick_next_item(
        category_key=CATEGORY_KEY,
        file_path=DATA_FILE,
        list_key="words",
        history=history,
    )


def format_word_text(item: dict) -> str:
    """
    Format a vocabulary word entry into a clean plain-text email block.
    """
    part_of_speech = item.get("part_of_speech", "").strip()
    header = f"{item['word']} ({part_of_speech})" if part_of_speech else item["word"]

    return (
        "WORD OF THE DAY\n"
        "---------------\n"
        f"{header}\n"
        f"Meaning: {item['meaning']}\n"
        f"Usage:   \"{item['usecase']}\""
    )


def format_word_html(item: dict) -> str:
    """
    Format a vocabulary word entry into a simple, readable HTML card.
    """
    word = escape(item["word"])
    part_of_speech = escape(item.get("part_of_speech", "").strip())
    meaning = escape(item["meaning"])
    usage = escape(item["usecase"])

    pos_badge = ""
    if part_of_speech:
        pos_badge = (
            f' <span style="font-size:13px; font-weight:500; color:#6b7280; '
            f'font-style:italic;">({part_of_speech})</span>'
        )

    return (
        '<div style="background-color:#ffffff; border:1px solid #e5e7eb; '
        'border-left:4px solid #059669; border-radius:6px; padding:18px 20px; '
        'margin-bottom:16px;">'
        '<div style="font-size:11px; font-weight:700; letter-spacing:1px; '
        'text-transform:uppercase; color:#059669; margin-bottom:6px;">'
        "Word of the Day</div>"
        f'<div style="font-size:20px; font-weight:700; color:#111827; '
        f'margin-bottom:10px;">{word}{pos_badge}</div>'
        f'<p style="margin:0 0 8px 0; font-size:15px; line-height:1.5; '
        f'color:#374151;"><strong>Meaning:</strong> {meaning}</p>'
        f'<p style="margin:0; font-size:15px; line-height:1.5; '
        f'color:#4b5563;"><strong>Usage:</strong> &ldquo;{usage}&rdquo;</p>'
        "</div>"
    )


def build_word_section(history: dict) -> dict:
    """
    Standard helper entry point called by `main.py`.

    Returns a section dictionary containing the chosen ID, cycle-reset flag,
    and ready-to-render plain-text and HTML blocks.
    """
    item, was_reset = get_daily_word(history)
    return {
        "category": CATEGORY_KEY,
        "item_id": item["id"],
        "was_reset": was_reset,
        "label": item["word"],
        "text": format_word_text(item),
        "html": format_word_html(item),
    }

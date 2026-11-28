"""
Shared JSON storage and non-repeating item selection helper.

Used by all content helpers so history tracking and cycle reset stay consistent.
"""

import json
import random
from pathlib import Path


def load_json_items(file_path: Path, list_key: str) -> list:
    """
    Load and return the list of entries stored under `list_key` in a JSON file.
    """
    if not file_path.exists():
        raise FileNotFoundError(f"Data file not found: {file_path}")

    with file_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    items = data.get(list_key)
    if not isinstance(items, list) or not items:
        raise ValueError(f"Expected a non-empty '{list_key}' list in {file_path}")

    return items


def load_history(history_path: Path) -> dict:
    """
    Load the sent-item history from disk.

    Returns an empty dict on the very first run when the file does not exist yet.
    """
    if not history_path.exists():
        return {}

    with history_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        return {}

    return data


def save_history(history_path: Path, history: dict) -> None:
    """
    Save updated sent-item history cleanly to disk.

    Writes to a temporary file first and replaces the target file so an
    interrupted run cannot corrupt `sent_history.json`.
    """
    history_path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = history_path.with_suffix(".tmp")

    with temp_path.open("w", encoding="utf-8") as file:
        json.dump(history, file, indent=4)
        file.write("\n")

    temp_path.replace(history_path)


def pick_next_item(
    category_key: str,
    file_path: Path,
    list_key: str,
    history: dict,
) -> tuple:
    """
    Pick one random item from `file_path` that has not been sent yet.

    If every item in the category has already been sent, the cycle automatically
    starts fresh and `was_reset` is returned as True.

    Returns:
        (selected_item: dict, was_reset: bool)
    """
    items = load_json_items(file_path, list_key)
    sent_ids = set(history.get(category_key, []))

    # Filter down to entries whose ID has not been sent yet.
    unseen_items = [item for item in items if item["id"] not in sent_ids]

    was_reset = False
    if not unseen_items:
        # All items have been seen; start a fresh cycle for this category.
        unseen_items = items
        was_reset = True

    selected_item = random.choice(unseen_items)
    return selected_item, was_reset


def mark_item_sent(
    history: dict,
    category_key: str,
    item_id: int,
    was_reset: bool = False,
) -> None:
    """
    Record an item's ID in the in-memory history dictionary.

    Call this only after the email has been sent successfully so failed runs
    never skip an unseen item.
    """
    if was_reset or category_key not in history:
        history[category_key] = [item_id]
    elif item_id not in history[category_key]:
        history[category_key].append(item_id)

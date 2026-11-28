"""
Dataset validator and deduplicator for `data/*.json`.

Run after adding new entries to `data/idioms.json`, `data/words.json`,
or `data/quotes.json` to check for duplicates, missing fields, and
clean sequential IDs.

Usage:
    python3 scripts/validate_data.py          # Check only
    python3 scripts/validate_data.py --fix    # Remove duplicates and renumber IDs
"""

import argparse
import json
import re
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

# Schema definitions for each dataset file.
DATASETS = [
    {
        "file": DATA_DIR / "idioms.json",
        "list_key": "idioms",
        "unique_field": "idiom",
        "required_fields": ["id", "idiom", "meaning", "usage_example"],
    },
    {
        "file": DATA_DIR / "words.json",
        "list_key": "words",
        "unique_field": "word",
        "required_fields": ["id", "word", "part_of_speech", "meaning", "usecase"],
    },
    {
        "file": DATA_DIR / "quotes.json",
        "list_key": "quotes",
        "unique_field": "quote",
        "required_fields": ["id", "quote", "author"],
    },
]


def normalize_text(value: str) -> str:
    """
    Normalize text for case- and punctuation-insensitive duplicate detection.
    """
    cleaned = value.lower().strip()
    cleaned = re.sub(r"[^a-z0-9\s]", "", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned


def validate_dataset(spec: dict, fix: bool = False) -> bool:
    """
    Validate a single JSON dataset and optionally deduplicate and renumber it.

    Returns True if valid or fixed, False otherwise.
    """
    file_path = spec["file"]
    list_key = spec["list_key"]
    unique_field = spec["unique_field"]
    required_fields = spec["required_fields"]

    if not file_path.exists():
        print(f"[ERROR] Missing file: {file_path}")
        return False

    with file_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    items = data.get(list_key)
    if not isinstance(items, list):
        print(f"[ERROR] '{list_key}' must be a JSON list in {file_path.name}")
        return False

    seen_values = set()
    seen_ids = set()
    duplicates = []
    missing_field_errors = []
    duplicate_ids = []
    cleaned_items = []

    for index, item in enumerate(items, start=1):
        # Verify every required field exists and is non-empty.
        item_missing = [
            field
            for field in required_fields
            if field not in item or str(item[field]).strip() == ""
        ]
        if item_missing:
            missing_field_errors.append((index, item_missing))

        item_id = item.get("id")
        if item_id in seen_ids:
            duplicate_ids.append(item_id)
        else:
            seen_ids.add(item_id)

        unique_val = str(item.get(unique_field, ""))
        norm_val = normalize_text(unique_val)
        if norm_val in seen_values:
            duplicates.append(unique_val)
            continue

        seen_values.add(norm_val)
        cleaned_items.append(item)

    metadata = data.get("metadata", {})
    count_mismatch = metadata.get("total_count") != len(items)

    if fix and not missing_field_errors:
        # Re-assign clean sequential IDs and update metadata.total_count.
        renumbered = []
        for new_id, item in enumerate(cleaned_items, start=1):
            ordered = {"id": new_id}
            for key, value in item.items():
                if key != "id":
                    ordered[key] = value.strip() if isinstance(value, str) else value
            renumbered.append(ordered)

        metadata["total_count"] = len(renumbered)
        data["metadata"] = metadata
        data[list_key] = renumbered

        with file_path.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)
            file.write("\n")

        print(
            f"[FIXED] {file_path.name}: {len(renumbered)} unique items "
            f"(removed {len(duplicates)} duplicates)."
        )
        return True

    has_issues = bool(
        duplicates or missing_field_errors or duplicate_ids or count_mismatch
    )

    if not has_issues:
        print(f"[OK]    {file_path.name}: {len(items)} unique items, 0 issues.")
        return True

    print(f"[WARN]  {file_path.name}:")
    if duplicates:
        print(f"        - {len(duplicates)} duplicate(s): {duplicates[:5]}")
    if duplicate_ids:
        print(f"        - {len(duplicate_ids)} duplicate ID(s): {duplicate_ids[:5]}")
    if missing_field_errors:
        print(f"        - {len(missing_field_errors)} missing field issue(s): {missing_field_errors[:5]}")
    if count_mismatch:
        print(
            f"        - metadata.total_count ({metadata.get('total_count')}) "
            f"!= actual count ({len(items)})"
        )
    return False


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Validate and optionally deduplicate JSON data files."
    )
    parser.add_argument(
        "--fix",
        action="store_true",
        help="Remove duplicate entries, renumber IDs sequentially, and update total_count.",
    )
    args = parser.parse_args()

    all_ok = True
    for spec in DATASETS:
        if not validate_dataset(spec, fix=args.fix):
            all_ok = False

    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()

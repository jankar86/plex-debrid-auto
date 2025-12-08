import json
import os

PROCESSED_FILE = "processed.json"


def load_processed():
    """
    Load processed ratingKeys from file.
    """
    if not os.path.exists(PROCESSED_FILE):
        return set()

    try:
        with open(PROCESSED_FILE, "r") as f:
            data = json.load(f)
            return set(data.get("processed_items", []))
    except:
        return set()


def save_processed(processed_set):
    """
    Write processed ratingKeys to file.
    """
    with open(PROCESSED_FILE, "w") as f:
        json.dump({"processed_items": list(processed_set)}, f, indent=4)


def mark_processed(rating_key):
    """
    Add a single rating_key to processed log.
    """
    processed = load_processed()
    processed.add(rating_key)
    save_processed(processed)

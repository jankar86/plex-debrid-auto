import json
import os

from plex import fetch_watchlist_items, PLEX_USERS
from metadata import normalize_item, resolve_provider_ids

from jackett import (
    jackett_search_movie,
    normalize_jackett_result,
    pick_best
)

from rd import rd_test_magnet_cached, rd_add_to_rd


STATE_FILE = "state.json"


# Initialize state file
if not os.path.exists(STATE_FILE):
    with open(STATE_FILE, "w") as f:
        json.dump({"processed": []}, f)

with open(STATE_FILE, "r") as f:
    state = json.load(f)

processed_ids = set(state.get("processed", []))


def save_state():
    with open(STATE_FILE, "w") as f:
        json.dump({"processed": list(processed_ids)}, f, indent=4)


def filter_cached_only(results):
    """
    DMM-style cached-only filter using rd_test_magnet_cached().
    """
    cached = []

    for r in results:
        magnet = r.get("magnet")
        if not magnet:
            continue

        print(f"[RD] Testing cache for: {r.get('title')}")

        is_cached, rd_preview = rd_test_magnet_cached(magnet)

        print(f"[DEBUG] RD Response: {rd_preview}")

        if is_cached:
            print("[RD] ✔ Cached torrent detected!")
            cached.append(r)
        else:
            print("[RD] ✖ Not cached.")

    return cached


def main():
    print("=== Version 0.7 — Plex → Jackett → RD (DMM Cache Mode) ===")

    items = fetch_watchlist_items()
    plex_token = PLEX_USERS[0]["token"]

    for item in items:
        rating_key = item.get("ratingKey")

        if rating_key in processed_ids:
            continue

        normalized = normalize_item(item)

        imdb_id, tmdb_id = resolve_provider_ids(rating_key, plex_token)
        normalized["imdb"] = imdb_id
        normalized["tmdb"] = tmdb_id

        print("\n=== NEW WATCHLIST ITEM ===")
        print(json.dumps(normalized, indent=4))

        title = normalized["title"]
        year = normalized["year"]
        media_type = normalized["type"]

        if media_type != "movie":
            print("[INFO] Skipping TV entry — TV support coming soon.")
            continue

        # 🔎 JACKett Search
        print(f"[Jackett] Searching for: {title} ({year})")
        raw_results = jackett_search_movie(title, year)
        results = [normalize_jackett_result(r) for r in raw_results]

        print(f"[Jackett] Found {len(results)} torrents. Checking RD cache...")

        cached_results = filter_cached_only(results)

        if not cached_results:
            print("[RD] No cached torrents found for this movie.")
            continue

        best = pick_best(cached_results)

        if not best:
            print("[ERROR] No valid torrent selected.")
            continue

        print("\n=== SELECTED TORRENT ===")
        print(json.dumps(best, indent=4))

        magnet = best["magnet"]

        print("[RD] Adding torrent to Real-Debrid...")
        rd_info = rd_add_to_rd(magnet)

        print("[RD] Added torrent:")
        print(json.dumps(rd_info, indent=4))

        processed_ids.add(rating_key)
        save_state()

    print("\n=== Version 0.7 Complete ===")


if __name__ == "__main__":
    main()

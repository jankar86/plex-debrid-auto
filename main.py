import json
from plex import fetch_watchlist_items
from jackett import jackett_search
from rd import rd_is_cached, rd_add_and_select, rd_torrent_exists
from config import CONFIG
from processed import load_processed, mark_processed


def normalize_watchlist_item(item):
    """Normalize Plex metadata into a predictable format."""
    title = item.get("title")
    year = item.get("year")
    guid = item.get("guid", "")
    rating_key = item.get("ratingKey")
    ttype = item.get("type")

    imdb = None
    tmdb = None

    if "imdb://" in guid:
        imdb = guid.split("imdb://")[1]
    if "tmdb://" in guid:
        tmdb = guid.split("tmdb://")[1]

    return {
        "title": title,
        "year": year,
        "guid": guid,
        "rating_key": rating_key,
        "type": ttype,
        "imdb": imdb,
        "tmdb": tmdb
    }


def select_best_cached(cached_items):
    """Pick the best cached torrent based on seeders and size."""
    if not cached_items:
        return None

    try:
        cached_items.sort(
            key=lambda x: (x[0].get("Seeders", 0), x[0].get("Size", 0)),
            reverse=True
        )
    except Exception:
        pass

    return cached_items[0]


def main():
    print("=== Version 0.7.4 — RD Duplicate Prevention + Processed Tracking ===\n")

    processed = load_processed()
    print(f"[Tracker] Loaded {len(processed)} processed items.\n")

    raw_items = fetch_watchlist_items()
    print(f"Found {len(raw_items)} total raw watchlist entries\n")

    normalized_items = [normalize_watchlist_item(i) for i in raw_items]

    for item in normalized_items:
        rk = item["rating_key"]

        print("\n=== NEW WATCHLIST ITEM ===")
        print(json.dumps(item, indent=4))

        # Skip already processed items
        if rk in processed:
            print(f"[Skip] Already processed (ratingKey={rk}). Skipping.\n")
            continue

        title = item["title"]
        year = item["year"]

        query = f"{title} {year}".strip()
        print(f"\n[Jackett] Searching for: {query}")

        torrents = jackett_search(query)
        print(f"[Jackett] Found {len(torrents)} torrents.\n")

        cached_candidates = []

        # === RD Cached Test Loop ===
        for tor in torrents:
            magnet = tor.get("MagnetUri")
            if not magnet:
                continue

            name = tor.get("Title", "")
            print(f"[RD] Testing cache for: {name}")

            cached, rd_data = rd_is_cached(magnet)
            print(f"[DEBUG] RD Response: {rd_data}")

            if cached:
                print("[RD] ✔ Cached hit found!")
                cached_candidates.append((tor, rd_data))

                # Early pick for best formats
                lower = name.lower()
                if any(q in lower for q in ["2160p", "1080p", "remastered", "uhd"]):
                    print("[RD] 🎯 Early best match detected — selecting immediately.\n")
                    cached_candidates = [(tor, rd_data)]
                    break
            else:
                print("[RD] ✖ Not cached.")

        if not cached_candidates:
            print("[RD] No cached torrents found.\n")
            continue

        # === Select the best cached torrent ===
        best_torrent, best_rd_data = select_best_cached(cached_candidates)
        magnet = best_torrent["MagnetUri"]

        print("\n=== SELECTED BEST CACHED TORRENT ===")
        print(best_torrent["Title"])
        print(magnet)

        # === RD Duplicate Prevention ===
        if rd_torrent_exists(magnet):
            print("[RD] Skipping — torrent already exists in Real-Debrid.\n")
            mark_processed(rk)
            continue

        # === Safe to Add to RD ===
        added = rd_add_and_select(magnet)
        print("\n[RD] Added to Real-Debrid:")
        print(json.dumps(added, indent=4))

        # === Mark item processed ===
        print(f"[Tracker] Marking processed: {rk}")
        mark_processed(rk)

    print("\n=== Version 0.7.4 Complete ===")


if __name__ == "__main__":
    main()

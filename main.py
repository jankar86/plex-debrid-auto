import json
from plex import fetch_watchlist_items
from jackett import jackett_search
from rd import rd_is_cached, rd_add_and_select
from config import CONFIG


def normalize_watchlist_item(item):
    """
    Normalize Plex watchlist entries into a structure with title/year/etc.
    """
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
    """
    Selects the best torrent based on seeders/size.
    cached_items format: [(torrent_data, rd_data)]
    """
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
    print("=== Version 0.8.0 — Jackett + RD Accurate Cache Detection ===")

    plex_users = CONFIG["plex"]["users"]
    print(f"Scanning Plex watchlists for {len(plex_users)} Plex user(s)…\n")

    raw_items = fetch_watchlist_items()
    print(f"Found {len(raw_items)} total raw watchlist entries\n")

    normalized_items = [normalize_watchlist_item(i) for i in raw_items]

    for item in normalized_items:
        print("\n=== NEW WATCHLIST ITEM ===")
        print(json.dumps(item, indent=4))

        title = item["title"]
        year = item["year"]
        query = f"{title} {year}".strip()

        print(f"\n[Jackett] Searching for: {query}")
        torrents = jackett_search(query)
        print(f"[Jackett] Found {len(torrents)} torrents. Checking RD cache...\n")

        cached_candidates = []

        for tor in torrents:
            magnet = tor.get("MagnetUri")
            if not magnet:
                continue

            name = tor.get("Title", "")
            print(f"[RD] Testing cache for: {name}")

            cached, rd_data = rd_is_cached(magnet)
            print(f"[DEBUG] RD Cache Test Response: {rd_data}")

            if cached:
                print("[RD] ✔ Cached match found!")
                cached_candidates.append((tor, rd_data))

                # Early selection for high-quality cached torrents
                lower = name.lower()
                if any(q in lower for q in ["2160p", "1080p", "remastered"]):
                    print("[RD] 🎯 High-quality cached match detected — selecting immediately.")
                    cached_candidates = [(tor, rd_data)]
                    break

            else:
                print("[RD] ✖ Not cached.")

        # No cached torrents
        if not cached_candidates:
            print("[RD] No cached torrents found for this title.\n")
            continue

        # Select the best cached result
        best_torrent, rd_data = select_best_cached(cached_candidates)
        magnet = best_torrent["MagnetUri"]

        print("\n=== SELECTED CACHED TORRENT ===")
        print(best_torrent["Title"])
        print(f"Magnet: {magnet}\n")

        # Add to RD and auto-start download
        print("[RD] Adding torrent to Real-Debrid and auto-selecting files…")
        added = rd_add_and_select(magnet)

        print("\n[RD] Real-Debrid Add/Select Response:")
        print(json.dumps(added, indent=4))

        print("[RD] ✔ Torrent added and started successfully.\n")

    print("\n=== Version 0.8.0 Complete ===")


if __name__ == "__main__":
    main()

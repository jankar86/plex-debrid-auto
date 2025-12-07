import json
from plex import fetch_watchlist_items
from jackett import jackett_search
from rd import rd_test_magnet_cached, rd_add_to_rd
from config import CONFIG


def normalize_watchlist_item(item):
    """
    Extract clean title/year/imdb/tmdb from Plex entry.
    """
    title = item.get("title")
    year = item.get("year")
    guid = item.get("guid", "")
    rating_key = item.get("ratingKey")
    ttype = item.get("type")

    imdb = None
    tmdb = None

    # GUID can include imdb:// or tmdb:// refs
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
    Choose the best cached torrent.
    """
    if not cached_items:
        return None

    try:
        cached_items.sort(
            key=lambda x: (x[0].get("Seeders", 0), x[0].get("Size", 0)),
            reverse=True
        )
    except:
        pass

    return cached_items[0]


def main():
    print("=== Version 0.7.1 — Jackett + RD Cached Detection (Single Selection) ===")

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

        # Check each torrent for RD cache availability
        for tor in torrents:
            magnet = tor.get("MagnetUri")
            if not magnet:
                continue

            name = tor.get("Title", "")
            print(f"[RD] Testing cache for: {name}")

            cached, rd_data = rd_test_magnet_cached(magnet)
            print(f"[DEBUG] RD Response: {rd_data}")

            if cached:
                print("[RD] ✔ Cached match found!")
                cached_candidates.append((tor, rd_data))

                # Early exit for quality matches
                lower = name.lower()
                if "2160p" in lower or "1080p" in lower or "remastered" in lower:
                    print("[RD] 🎯 Quality match detected — selecting immediately.")
                    cached_candidates = [(tor, rd_data)]
                    break
            else:
                print("[RD] ✖ Not cached.")

        # No cached torrents? Move on.
        if not cached_candidates:
            print("[RD] No cached torrents found for this item.\n")
            continue

        # Choose one torrent only — best one
        best_torrent, best_rd_data = select_best_cached(cached_candidates)
        magnet = best_torrent["MagnetUri"]

        print("\n=== SELECTED CACHED TORRENT ===")
        print(best_torrent["Title"])
        print(f"Magnet: {magnet}\n")

        # Add ONLY this torrent to Real-Debrid
        print("[RD] Adding selected torrent to Real-Debrid...")
        added = rd_add_to_rd(magnet)

        print("\n[RD] Real-Debrid Add Response:")
        print(json.dumps(added, indent=4))

        print("[RD] ✔ Completed — will NOT add any additional cached torrents.\n")

    print("\n=== Version 0.7.1 Complete ===")


if __name__ == "__main__":
    main()

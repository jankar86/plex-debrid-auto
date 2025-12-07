import requests
from config import CONFIG

PLEX_USERS = CONFIG["plex"]["users"]

WATCHLIST_URL = "https://discover.provider.plex.tv/library/sections/watchlist/all"


def plex_headers(token):
    return {
        "X-Plex-Token": token,
        "Accept": "application/json",
        "X-Plex-Product": "Plex Debail",
        "X-Plex-Version": "1.0",
        "X-Plex-Client-Identifier": "plex-debail-client-1234",
        "X-Plex-Platform": "Linux",
        "X-Plex-Platform-Version": "1.0",
        "X-Plex-Device": "PlexDebailScript",
        "X-Plex-Device-Name": "PlexDebail",
        "X-Plex-Model": "PlexDebail"
    }


def fetch_watchlist_items():
    all_items = []

    for user in PLEX_USERS:
        name = user["name"]
        token = user["token"]

        print(f"Fetching watchlist for: {name}")

        url = f"{WATCHLIST_URL}?X-Plex-Token={token}"

        try:
            r = requests.get(url, headers=plex_headers(token))

            if r.status_code != 200:
                print(f"[Plex] HTTP {r.status_code}: {r.text[:200]}")
                continue

            # Debug – print first 200 chars if JSON fails
            try:
                data = r.json()
            except Exception:
                print("[Plex] Non-JSON response:")
                print(r.text[:500])
                raise

            metadata = data.get("MediaContainer", {}).get("Metadata", [])
            print(f"Found {len(metadata)} items for {name}")
            all_items.extend(metadata)

        except Exception as e:
            print(f"[Plex] Error fetching watchlist for {name}: {e}")

    return all_items

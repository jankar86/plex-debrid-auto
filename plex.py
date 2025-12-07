import requests
import json

CONFIG_FILE = "config.json"

with open(CONFIG_FILE, "r") as f:
    config = json.load(f)

PLEX_USERS = config.get("plex_users", [])


def extract_items(data):
    """
    Normalize watchlist responses across Plex API variants.
    """

    # Format: { "MediaContainer": { "Metadata": [...] } }
    if "MediaContainer" in data:
        mc = data["MediaContainer"]
        if "Metadata" in mc:
            return mc["Metadata"]

    # Format: { "items": [...] }
    if "items" in data and isinstance(data["items"], list):
        return data["items"]

    # Format: { "items": { "Metadata": [...] } }
    if "items" in data and isinstance(data["items"], dict):
        if "Metadata" in data["items"]:
            return data["items"]["Metadata"]

    # Format: { "Metadata": [...] }
    if "Metadata" in data:
        return data["Metadata"]

    return []


def fetch_watchlist_items():
    all_items = []

    for user in PLEX_USERS:
        token = user["token"]
        name = user.get("name", "Unknown User")

        url = "https://discover.provider.plex.tv/library/sections/watchlist/all"

        headers = {
            "X-Plex-Token": token,
            "X-Plex-Client-Identifier": "plexdebrid-lite",
            "X-Plex-Product": "PlexDebridLite",
            "X-Plex-Version": "1.0",
            "X-Plex-Device": "Python Script",
            "X-Plex-Device-Name": "PlexDebridLite",
            "Accept": "application/json"
        }

        print(f"\nFetching watchlist for: {name}")

        response = requests.get(url, headers=headers)

        if response.status_code != 200:
            print(f"Error fetching watchlist for {name}: {response.text}")
            continue

        data = response.json()
        items = extract_items(data)

        print(f"Found {len(items)} watchlist items for {name}")

        all_items.extend(items)

    return all_items

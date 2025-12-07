import re
import requests


def extract_ids_from_guid(guid: str):
    """
    Extract IMDb or TMDb IDs from the GUID string if present.
    Only works when GUID includes provider info (rare in watchlist).
    """

    if not guid:
        return None, None

    imdb = None
    tmdb = None

    imdb_match = re.search(r"imdb://(tt\d+)", guid)
    tmdb_match = re.search(r"tmdb://(\d+)", guid)

    if imdb_match:
        imdb = imdb_match.group(1)

    if tmdb_match:
        tmdb = tmdb_match.group(1)

    return imdb, tmdb


def resolve_provider_ids(rating_key, plex_token):
    """
    Use Plex metadata provider service to resolve IMDb/TMDb IDs.
    """

    url = f"https://metadata.provider.plex.tv/library/metadata/{rating_key}"

    headers = {
        "X-Plex-Token": plex_token,
        "X-Plex-Client-Identifier": "plexdebrid-lite",
        "Accept": "application/json"
    }

    r = requests.get(url, headers=headers)

    if r.status_code != 200:
        print(f"Metadata lookup failed for {rating_key}: {r.text}")
        return None, None

    data = r.json()

    md = data.get("MediaContainer", {}).get("Metadata", [{}])[0]

    imdb_id = None
    tmdb_id = None

    # GUIDs appear as an array of provider IDs
    for g in md.get("Guid", []):
        gid = g.get("id", "")

        if gid.startswith("imdb://"):
            imdb_id = gid.replace("imdb://", "")

        if gid.startswith("tmdb://"):
            tmdb_id = gid.replace("tmdb://", "")

    return imdb_id, tmdb_id


def normalize_item(item):
    """
    Normalize Plex metadata fields into a standard dict.
    """

    return {
        "title": item.get("title"),
        "year": item.get("year"),
        "guid": item.get("guid"),
        "rating_key": item.get("ratingKey"),
        "type": item.get("type")
    }

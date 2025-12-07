import requests
import urllib.parse
import base64
import re

# ================================================
# CONFIGURATION — UPDATE THESE TWO VALUES
# ================================================
JACKETT_URL = "http://192.168.1.15:9117"  # <-- CHANGE TO YOUR UNRAID IP
JACKETT_API_KEY = "2rvetv84v8qab4ob9nj4grpykvmvxt23"  # <-- PASTE JACKERT API KEY HERE
# ================================================


# -------------------------------------------
# HASH NORMALIZATION (RD requires hex format)
# -------------------------------------------
def normalize_hash(h):
    if not h:
        return None

    h = h.strip().lower()

    # From magnet URI
    if h.startswith("magnet:"):
        xt = re.findall(r"btih:([0-9a-fA-F]+)", h)
        if xt:
            return xt[0].lower()
        return None

    # Base32 → hex
    if len(h) == 32:
        try:
            return base64.b32decode(h.upper()).hex()
        except Exception:
            return None

    # 40-character hex → OK
    if len(h) == 40:
        return h

    return None


# -------------------------------------------
# JACKETT SEARCH
# -------------------------------------------
def jackett_search(query, category=None):
    encoded = urllib.parse.quote(query)

    url = (
        f"{JACKETT_URL}/api/v2.0/indexers/all/results?"
        f"apikey={JACKETT_API_KEY}&Query={encoded}"
    )

    if category:
        url += f"&Category={category}"

    print(f"[Jackett] Query URL: {url}")

    try:
        r = requests.get(url)
    except Exception as e:
        print(f"[Jackett] Connection error: {e}")
        return []

    if r.status_code != 200:
        print(f"[Jackett] Error {r.status_code}: {r.text}")
        return []

    try:
        data = r.json()
        return data.get("Results", [])
    except Exception:
        print("[Jackett] Invalid JSON response")
        return []


def jackett_search_movie(title, year):
    query = f"{title} {year}".strip()
    return jackett_search(query, category=2000)  # 2000 = Movies


# -------------------------------------------
# NORMALIZATION
# -------------------------------------------
def normalize_jackett_result(r):
    return {
        "title": r.get("Title"),
        "seeders": r.get("Seeders", 0),
        "size": r.get("Size", 0),
        "tracker": r.get("Tracker"),
        "magnet": r.get("MagnetUri"),
        "infoHash": r.get("InfoHash"),
    }


# -------------------------------------------
# SCORING (DMM-like light version)
# -------------------------------------------
def score_result(r):
    score = 0
    title = (r.get("title") or "").lower()

    if "2160" in title or "4k" in title:
        score += 50
    elif "1080" in title:
        score += 40
    elif "720" in title:
        score += 20

    score += int(r.get("seeders", 0)) / 10

    size = r.get("size", 0)
    if size > 0:
        size_gb = size / (1024**3)
        if size_gb < 1:
            score -= 20
        elif size_gb > 60:
            score -= 200

    return score


def pick_best(results):
    if not results:
        return None

    scored = []
    for r in results:
        try:
            scored.append((score_result(r), r))
        except Exception as e:
            print(f"[Jackett] Scoring error: {e}")

    if not scored:
        return None

    scored.sort(reverse=True, key=lambda x: x[0])
    return scored[0][1]

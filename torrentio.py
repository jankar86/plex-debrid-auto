import requests
import urllib.parse

TORRENTIO_MIRRORS = [
    "https://torrentio.strem.fun",                     # May block with Cloudflare
    "https://streamingcommunity.buzz/torrentio",       # Works in most cases
    "https://torrentio-api.korobando.com",             # Reliable backup
    "https://torrentio.beyond-hd.xyz",                 # Alternative mirror
    "https://torrentio-mirror.vercel.app"              # Latest backup
]


def format_query(title, year):
    title = title.replace(":", "").replace("’", "").replace("'", "")
    return urllib.parse.quote(f"{title} {year}".strip())


def torrentio_search_movie(title, year):
    query = format_query(title, year)

    for base in TORRENTIO_MIRRORS:
        url = (
            f"{base}/sort=seeders|qualityfilter=720p,1080p,2160p/"
            f"stream/movie/{query}.json"
        )

        print(f"[Torrentio] Trying mirror: {base}")

        try:
            r = requests.get(url, timeout=5)
        except Exception as e:
            print(f"[Torrentio] Error connecting to mirror: {e}")
            continue

        if r.status_code != 200:
            print(f"[Torrentio] Mirror failed: HTTP {r.status_code}")
            # If site is Cloudflare-blocked, response is HTML
            if "<html" in r.text.lower():
                print("[Torrentio] Cloudflare block detected, trying next mirror…")
            continue

        try:
            data = r.json()
            streams = data.get("streams", [])
            if streams:
                print(f"[Torrentio] Working mirror found: {base}")
                return streams
        except Exception:
            print("[Torrentio] Non-JSON response, trying next mirror…")
            continue

    print("[Torrentio] All mirrors failed. No streams available.")
    return []


def score_stream(stream):
    title = stream.get("title", "").lower()
    size = stream.get("size", 0)

    score = 0

    # Quality
    if "2160" in title or "4k" in title or "uhd" in title:
        score += 50
    elif "1080" in title:
        score += 40
    elif "720" in title:
        score += 20

    # Seeds
    score += stream.get("seeders", 0) / 10

    # Size preferences
    if size > 0:
        size_gb = size / (1024**3)
        if size_gb < 1:
            score -= 20
        elif size_gb > 60:
            score -= 200

    return score


def pick_best_stream(streams):
    if not streams:
        return None

    scored = [(score_stream(s), s) for s in streams]
    scored.sort(reverse=True, key=lambda x: x[0])

    best_score, best_stream = scored[0]
    print(f"[Torrentio] Best score: {best_score}")
    print(f"[Torrentio] Best result: {best_stream.get('title')}")

    return best_stream

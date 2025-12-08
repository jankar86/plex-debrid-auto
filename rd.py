import requests
from config import CONFIG

RD_TOKEN = CONFIG["realdebrid"]["token"]


def rd_headers():
    return {"Authorization": f"Bearer {RD_TOKEN}"}


# ============================================================
# ORIGINAL FUNCTION — DO NOT TOUCH
# ============================================================
def rd_is_cached(magnet):
    """
    Checks if a torrent is cached by calling addMagnet *without keeping the torrent*.
    RD instantly returns {"id": "..."} if cached.
    If cached, delete the created torrent to avoid clutter.
    """
    add_url = "https://api.real-debrid.com/rest/1.0/torrents/addMagnet"
    resp = requests.post(add_url, headers=rd_headers(), data={"magnet": magnet})

    if not resp.text:
        return False, {}

    try:
        data = resp.json()
    except:
        print("[RD] Non-JSON addMagnet response:", resp.text)
        return False, {}

    if "id" not in data:
        return False, data  # Not cached

    # Cached — RD created a torrent
    tid = data["id"]

    # Delete it so we don’t clutter
    del_url = f"https://api.real-debrid.com/rest/1.0/torrents/delete/{tid}"
    requests.delete(del_url, headers=rd_headers())

    return True, data


# ============================================================
# ORIGINAL FUNCTION — DO NOT TOUCH
# ============================================================
def rd_add_and_select(magnet):
    """
    Adds magnet permanently and selects all files.
    """
    add_url = "https://api.real-debrid.com/rest/1.0/torrents/addMagnet"
    resp_add = requests.post(add_url, headers=rd_headers(), data={"magnet": magnet})

    if not resp_add.text:
        return {"error": "RD returned empty response for addMagnet."}

    try:
        add_json = resp_add.json()
    except:
        print("[RD] addMagnet non-JSON:", resp_add.text)
        return {"error": "Bad RD response on addMagnet", "raw": resp_add.text}

    if "id" not in add_json:
        return {"error": "RD addMagnet failed", "response": add_json}

    tid = add_json["id"]

    # Auto-select all files
    select_url = f"https://api.real-debrid.com/rest/1.0/torrents/selectFiles/{tid}"
    resp_sel = requests.post(select_url, headers=rd_headers(), data={"files": "all"})

    try:
        select_json = resp_sel.json()
    except:
        select_json = {"status": "OK", "raw": resp_sel.text}

    return {"add_response": add_json, "select_response": select_json}


# ============================================================
# NEW: Get list of active RD torrents
# ============================================================
def rd_get_torrents():
    """
    Returns all active Real-Debrid torrents.
    """
    try:
        url = "https://api.real-debrid.com/rest/1.0/torrents"
        resp = requests.get(url, headers=rd_headers())
        if resp.status_code != 200:
            print("[RD] Failed to fetch active torrent list:", resp.text)
            return []
        return resp.json()
    except Exception as e:
        print("[RD] Exception fetching torrent list:", e)
        return []


# ============================================================
# NEW: Extract BTIH hash from a magnet link
# ============================================================
def extract_hash_from_magnet(magnet):
    """
    Extracts the BTIH hash from a magnet URI.
    """
    try:
        magnet = magnet.lower()
        if "xt=urn:btih:" not in magnet:
            return None
        return magnet.split("xt=urn:btih:")[1].split("&")[0]
    except:
        return None


# ============================================================
# NEW: Detect duplicate torrents in RD
# ============================================================
def rd_torrent_exists(magnet):
    """
    Prevents duplicates by checking if the torrent hash already exists in RD.
    """
    existing = rd_get_torrents()
    if not existing:
        return False

    new_hash = extract_hash_from_magnet(magnet)
    if not new_hash:
        return False

    new_hash = new_hash.lower()

    for tor in existing:
        if "hash" in tor and tor["hash"]:
            if tor["hash"].lower() == new_hash:
                print(f"[RD] Duplicate detected: Torrent hash already exists ({new_hash})")
                return True

    return False

import requests
from config import CONFIG

RD_TOKEN = CONFIG["realdebrid"]["token"]


def rd_headers():
    return {"Authorization": f"Bearer {RD_TOKEN}"}


def rd_is_cached(magnet):
    """
    Checks if a torrent is cached by calling addMagnet *without keeping the torrent*.
    If cached:
        RD immediately returns {"id": "..."}.
        We then DELETE the created torrent to avoid duplicates.
    If not cached:
        RD returns an error or waiting_files.
    """
    add_url = "https://api.real-debrid.com/rest/1.0/torrents/addMagnet"
    resp = requests.post(add_url, headers=rd_headers(), data={"magnet": magnet})

    # No text? treat as not cached
    if not resp.text:
        return False, {}

    try:
        data = resp.json()
    except:
        print("[RD] Non-JSON addMagnet response:", resp.text)
        return False, {}

    # NOT cached case
    if "id" not in data:
        return False, data

    # CACHED case — RD created a torrent ID instantly
    tid = data["id"]

    # Delete the torrent so we don't clutter the UI
    del_url = f"https://api.real-debrid.com/rest/1.0/torrents/delete/{tid}"
    requests.delete(del_url, headers=rd_headers())

    return True, data


def rd_add_and_select(magnet):
    """
    Adds magnet (for real), then selects all files.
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

    if not resp_sel.text:
        select_json = {"status": "OK (empty RD response)"}
    else:
        try:
            select_json = resp_sel.json()
        except:
            select_json = {"status": "OK", "raw": resp_sel.text}

    return {
        "add_response": add_json,
        "select_response": select_json
    }

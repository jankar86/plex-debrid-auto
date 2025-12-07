from config import CONFIG
import requests

RD_TOKEN = CONFIG["realdebrid"]["api_key"]


def rd_headers():
    return {
        "Authorization": f"Bearer {RD_TOKEN}"
    }


# ----------------------------------------------------------
# NEW: DMM-STYLE CACHE TEST USING addMagnet
# ----------------------------------------------------------
def rd_test_magnet_cached(magnet):
    """
    Determine if a torrent is already cached on RD.
    Method:
      - Try adding the magnet
      - If RD returns {"id": ...} => cached
      - If RD returns {"waiting_files": ...} => NOT cached
    This is the most reliable method because RD disabled instantAvailability.
    """

    url = "https://api.real-debrid.com/rest/1.0/torrents/addMagnet"

    try:
        r = requests.post(url, headers=rd_headers(), data={"magnet": magnet})

        # RD returns empty string on error sometimes
        if not r.text.strip():
            return False, {}

        data = r.json()

        # Case 1: Cached instantly
        if "id" in data:
            return True, data

        # Case 2: RD wants .torrent file → NOT cached
        if "waiting_files" in data:
            return False, data

        # Any other response → not cached
        return False, data

    except Exception as e:
        print(f"[RD] Magnet cache test failed: {e}")
        return False, {}
    

# ----------------------------------------------------------
# FINAL: Add torrent to RD (AFTER selection)
# ----------------------------------------------------------
def rd_add_to_rd(magnet):
    """
    Add the chosen magnet to Real-Debrid.
    """
    url = "https://api.real-debrid.com/rest/1.0/torrents/addMagnet"

    try:
        r = requests.post(url, headers=rd_headers(), data={"magnet": magnet})
        if not r.text.strip():
            return {"error": "Empty RD response"}

        return r.json()

    except Exception as e:
        print(f"[RD] Error adding torrent to RD: {e}")
        return {"error": str(e)}

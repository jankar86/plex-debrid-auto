# Plex Debail — Automated Plex Watchlist → Jackett → Real-Debrid Downloader  
**Version:** 0.7.1  
**Status:** Early MVP (Movies Only)

Plex Debail is a lightweight automation tool that:

- Reads your Plex Watchlist (multiple user support)
- Searches Jackett for matching torrents
- Tests each torrent for Real-Debrid cached availability
- Selects *one* best cached torrent
- Adds it to Real-Debrid automatically

This behaves similarly to Plex-Debrid or Debrid Media Manager but stays fully self-hosted, scriptable, and controlled.

---

## 🚀 Features (v0.7.1)

### ✔ Pull Plex Watchlists (Discover API)  
Supports multiple Plex users and Plex Cloud Watchlist.

### ✔ Search torrents using Jackett’s `v2.0` API  
Works with any enabled Jackett indexers.

### ✔ Detect Real-Debrid Cached Torrents  
Uses the correct `addMagnet` cache test instead of deprecated endpoints.

### ✔ Select only ONE best cached torrent  
Avoids spamming Real-Debrid with multiple adds.

### ✔ Config-Driven Architecture  
All secrets stored in `config.json` (ignored by Git).

---

## 📦 Installation

Clone the repo:

git clone https://github.com/YOURNAME/YOURREPO.git
cd YOURREPO

Create and activate the environment:
python3 -m venv venv
source venv/bin/activate

Install Requirements:
pip install -r requirements.txt

```bash
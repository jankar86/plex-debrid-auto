# Plex Debrid Automation
An automated system that synchronizes your Plex Watchlist with Real-Debrid.  
It searches Jackett for cached torrents, validates RD caching using DMM-style logic,  
and automatically adds the best torrent to Real-Debrid.

This is a lightweight, self-hosted alternative to Plex-Debrid and Debrid Media Manager.

---

## Features

### ✔ Plex Integration
- Fetches your Plex Watchlist
- Normalizes metadata and resolves IMDB/TMDB IDs

### ✔ Torrent Search (via Jackett)
- Multi-indexer search using Jackett
- Automatic result normalization
- Quality + seed + size scoring system

### ✔ Real-Debrid Integration
- DMM-style caching detection via addMagnet
- Adds cached torrents instantly
- Skips non-cached torrents
- Future: auto-delete, auto-cleanup

### ✔ State Tracking
- Prevents duplicates
- Remembers what’s been processed

---

## Requirements

- Python 3.10+
- Jackett
- Plex account with token
- Real-Debrid API token
- `config.json` file containing Plex settings

---

## Installation

```bash
git clone https://github.com/yourname/plex-debrid-automation
cd plex-debrid-automation
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

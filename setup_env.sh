#!/bin/bash
set -e

echo "=== Setting up Python environment for plex_debrid_test ==="

VENV_DIR="venv"
REQ_FILE="requirements.txt"

#############################################
# 1. Create or reuse virtual environment
#############################################

if [ ! -d "$VENV_DIR" ]; then
    echo "[+] Creating virtual environment..."
    python3 -m venv "$VENV_DIR"
else
    echo "[=] Virtual environment already exists — reusing."
fi

# shellcheck disable=SC1091
source "$VENV_DIR/bin/activate"
echo "[+] Virtual environment activated."

#############################################
# 2. Ensure requirements.txt exists
#############################################

if [ ! -f "$REQ_FILE" ]; then
    echo "[+] Creating empty requirements.txt..."
    touch "$REQ_FILE"
else
    echo "[=] Found requirements.txt"
fi

#############################################
# 3. Install requirements
#############################################

echo "[+] Upgrading pip…"
pip install --upgrade pip >/dev/null

if [ -s "$REQ_FILE" ]; then
    echo "[+] Installing dependencies from requirements.txt..."
    pip install -r "$REQ_FILE"
else
    echo "[=] requirements.txt is empty — nothing to install yet."
fi

echo "=== Environment setup complete ==="
echo "To activate env later:  source venv/bin/activate"
echo "To add new deps:        pip install <pkg> && pip freeze > requirements.txt"

import json
import os

CONFIG_PATH = "config.json"

def load_config():
    if not os.path.exists(CONFIG_PATH):
        raise FileNotFoundError("config.json not found!")

    with open(CONFIG_PATH, "r") as f:
        return json.load(f)

# Single global config object
CONFIG = load_config()

import json

def load_themes():
    config_path = "./config/card_themes.json"
    try:
        with open(config_path, "r") as f:
            themes = json.load(f)
        return list(themes.keys())
    except Exception as e:
        print(f"Error loading themes: {e}")
        return []
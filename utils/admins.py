import json

def load_admins():
    try:
        with open("config/administrators.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        raise FileNotFoundError("administrators.json not found!")

def get_admins_ids():
    admins = load_admins()
    return [int(details["userid"]) for details in admins.values()]

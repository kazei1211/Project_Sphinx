import json

from utils.member_card_factory import MemberCardFactory

def load_themes():
    themes = MemberCardFactory._load_themes_cached()
    return list(themes.keys()) if themes else []
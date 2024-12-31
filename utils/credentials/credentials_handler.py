import os
from dotenv import load_dotenv
from utils.credentials.env_handler import ensure_env_file

if ensure_env_file():
    load_dotenv()
else:
    exit(0)

# region: Credentials
# Discord token
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
#Reddit credentials
REDDIT_CLIENT_SECRET = os.getenv("REDDIT_CLIENT_SECRET")
REDDIT_CLIENT_ID = os.getenv("REDDIT_CLIENT_ID")
# endregion

if not DISCORD_TOKEN:
    print("DISCORD_TOKEN not found in .env file!")
    exit(0)
if not REDDIT_CLIENT_SECRET:
    print("REDDIT_CLIENT_SECRET not found in .env file!")
    exit(0)
if not REDDIT_CLIENT_ID:
    print("REDDIT_CLIENT_ID not found in .env file!")
    exit(0)

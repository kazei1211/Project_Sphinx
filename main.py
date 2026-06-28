from utils.credentials.dependency_handler import validate_dependencies, check_and_update_packages
validate_dependencies()
check_and_update_packages()
import discord
from discord.ext import commands
import os
import asyncio
import json
from utils.credentials.credentials_handler import DISCORD_TOKEN

intents = discord.Intents.default()
intents.members = True
intents.message_content = True  # Required for prefix commands
# load prefix from json file
with open("config/bot_config.json", "r") as f:
    prefixes = json.load(f)
    commands_prefix = prefixes["prefix"]
    print(f"Prefix loaded: {commands_prefix}")


bot = commands.Bot(command_prefix=commands_prefix, intents=intents)

# Load cogs
async def load_cogs():
    for filename in os.listdir("./cogs"):
        if filename.endswith(".py") and filename != "__init__.py":
            cog_name = filename[:-3]
            try:
                await bot.load_extension(f"cogs.{cog_name}")  # Asynchronous loading
                print(f'Loaded {filename} successfully!')
            except Exception as load_error:
                print(f'Failed to load {filename}: {load_error}')

    for filename in os.listdir("./registers"):
        if filename.endswith(".py") and filename != "__init__.py":
            register_name = filename[:-3]
            try:
                await bot.load_extension(f"registers.{register_name}")  # Asynchronous loading
                print(f'Loaded {filename} successfully!')
            except Exception as load_error:
                print(f'Failed to load {filename}: {load_error}')


# Main function to start the bot
async def main():
    print("Waking Sphinx up...")
    async with bot:
        await load_cogs()
        try:
            await bot.start(DISCORD_TOKEN)
        except discord.LoginFailure:
            print("Invalid DISCORD_TOKEN provided!")
        except Exception as load_error:
            print(f"Unexpected error while waking Sphinx up: {load_error}")


@bot.event
async def on_ready():
    print("Sphinx is ready!")
    print("=========================================")

    try:
        synced_commands = await bot.tree.sync()
        print(f"Synced {len(synced_commands)} commands!")
    except Exception as sync_error:
        print(f"Failed to sync commands: {sync_error}")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Yawwwn... Sphinx is going to sleep now... (´～`)")
    except Exception as error:
        print(f"Unexpected error: {error}")
import discord
from discord.ext import commands

import os
import asyncio
from dotenv import load_dotenv

#Load environment variables
load_dotenv()

# region: Credentials
# Discord token
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
#API 1...
# endregion

if not DISCORD_TOKEN:
    raise ValueError("DISCORD_TOKEN is missing")

#Bot instance
intents = discord.Intents.all()
commands_prefix = '.' # Bot command prefix
bot = commands.Bot(command_prefix=commands_prefix, intents=intents)

# Load cogs
async def load_cogs():
    for filename in os.listdir("./cogs"):
        if filename.endswith(".py"):
            cog_name = filename[:-3]
            try:
                await bot.load_extension(f"cogs.{cog_name}")  # Asynchronous loading
                print(f'Loaded {filename}')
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


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Yawwwn... Sphinx is going to sleep now... (´～`)")
    except Exception as error:
        print(f"Unexpected error: {error}")
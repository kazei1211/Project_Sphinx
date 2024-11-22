import discord
import dotenv
from discord.ext import commands

import os
import asyncio
from dotenv import load_dotenv

load_dotenv()

# Bot instance
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")

bot = commands.Bot(command_prefix='.', intents=discord.Intents.all())  # bot call prefixes

# Load cogs
async def load():
    for filename in os.listdir("./cogs"):
        if filename.endswith(".py"):
            try:
                await bot.load_extension(f"cogs.{filename[:-3]}")  # Asynchronous loading
                print(f'Loaded {filename}')
            except Exception as e:
                print(f'Failed to load {filename}: {e}')

async def main():
    async with bot:
        await load()
        await bot.start(DISCORD_TOKEN)

asyncio.run(main())

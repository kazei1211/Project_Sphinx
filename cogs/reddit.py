import discord
from discord import app_commands
from discord.ext import commands
from random import choice
import asyncpraw
from utils.config_handler import REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET


class Reddit(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        # Initialize asyncpraw Reddit instance
        try:
            self.reddit = asyncpraw.Reddit(
                client_id=REDDIT_CLIENT_ID,
                client_secret=REDDIT_CLIENT_SECRET,
                user_agent='script:RandomMeme:v1.0 (by /u/Wild-Mouse6935)'
            )
        except Exception as e:
            self.reddit = None
            print(f'Failed to initialize Reddit instance: {e}')

    async def get_reddit_instance(self):
        return self.reddit


    async def cog_unload(self):
        if self.reddit:
            await self.reddit.close()
        print('Reddit cog unloaded!')

async def setup(bot):
    print('Reddit cog is ready!')
    await bot.add_cog(Reddit(bot))

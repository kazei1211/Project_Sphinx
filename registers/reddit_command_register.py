import discord
from discord import app_commands
from discord.ext import commands

from commands.slash_commands.reddit.get_cat_pic import GetCatPic
from commands.slash_commands.reddit.get_meme import GetMeme
from commands.slash_commands.reddit.get_random_post import GetRandomPost

class RedditCommandRegister(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.get_meme_command = GetMeme(bot)
        self.get_cat_command = GetCatPic(bot)
        self.get_random_command = GetRandomPost(bot)

    @app_commands.command(name="meme", description="Get a random meme from Reddit")
    async def get_random_meme(self, interaction: discord.Interaction):
        await self.get_meme_command.execute(interaction)
    @app_commands.command(name="cat", description="Get a random cat related post from Reddit")
    async def get_random_cat_pic(self, interaction: discord.Interaction):
        await self.get_cat_command.execute(interaction)
    @app_commands.command(name="random_post", description="Get a random post from given sub Reddit")
    @app_commands.describe(sub="Sub Reddit")
    async def get_reddit_post(self, interaction: discord.Interaction, sub: str ):
        await self.get_random_command.execute(interaction, sub_reddit=sub)


async def cog_unload(self):
    if self.reddit:
        await self.reddit.close()
    print('Reddit command register cog unloaded!')

async def setup(bot):
    print("Reddit command register cog is ready!")
    await bot.add_cog(RedditCommandRegister(bot))

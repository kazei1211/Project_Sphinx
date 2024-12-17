import discord
from discord import app_commands
from discord.ext import commands
from slash_commands.user_level.get_meme import GetMeme # Ensure this path is correct

class UserLevel(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.get_meme_command = GetMeme(bot)

    @app_commands.command(name="get_random_meme", description="Get a random meme from Reddit")
    async def get_reddit_post(self, interaction: discord.Interaction):
        await self.get_meme_command.execute(interaction)

async def setup(bot):
    print("UserLevel cog is ready!")
    await bot.add_cog(UserLevel(bot))

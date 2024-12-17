import discord
from discord import app_commands
from discord.ext import commands
from slash_commands.user_level.get_reddit_post import GetRedditPost  # Ensure this path is correct

class UserLevel(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.get_reddit_post_command = GetRedditPost(bot)

    @app_commands.command(name="get_random_meme", description="Get a random meme from Reddit")
    async def get_reddit_post(self, interaction: discord.Interaction):
        await self.get_reddit_post_command.execute(interaction)

async def setup(bot):
    print("UserLevel cog is ready!")
    await bot.add_cog(UserLevel(bot))

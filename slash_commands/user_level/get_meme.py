from slash_commands.user_level.command_base import CommandBase
from utils.get_reddit_post_handler import RandomRedditPostGetter
import discord

class GetMeme(CommandBase):
    async def execute(self, interaction: discord.Interaction):
        fetcher = RandomRedditPostGetter(self.bot, subreddit_name="memes")
        await fetcher.fetch_and_send(interaction)
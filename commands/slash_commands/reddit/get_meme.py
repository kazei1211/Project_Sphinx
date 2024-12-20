from commands.slash_commands.reddit.command_base import CommandBase
from utils.get_reddit_post_handler import GetRedditPostHandler
import discord

class GetMeme(CommandBase):
    async def execute(self, interaction: discord.Interaction, **kwargs):
        fetcher = GetRedditPostHandler(self.bot, subreddit_name="memes")
        await fetcher.fetch_and_send(interaction)
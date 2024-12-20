import discord
from random import choice
from commands.slash_commands.reddit.command_base import CommandBase
from utils.get_reddit_post_handler import GetRedditPostHandler


class GetCatPic(CommandBase):
    async def execute(self, interaction: discord.Interaction, **kwargs):
        subs_list = ["cat", "cats", "CatsBeingCats","Catmemes"]
        random_choice = choice(subs_list)
        fetcher = GetRedditPostHandler(self.bot, subreddit_name=random_choice)
        await fetcher.fetch_and_send(interaction)
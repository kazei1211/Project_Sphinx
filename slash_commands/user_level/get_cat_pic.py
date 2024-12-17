import discord
from random import choice
from slash_commands.user_level.command_base import CommandBase
from utils.get_reddit_post_handler import GetRedditPostHandler


class GetCatPic(CommandBase):
    async def execute(self, interaction: discord.Interaction):
        subs_list = ["cat", "cats", "CatsBeingCats","Catmemes"]
        random_choice = choice(subs_list)
        fetcher = GetRedditPostHandler(self.bot, subreddit_name=random_choice)
        await fetcher.fetch_and_send(interaction)
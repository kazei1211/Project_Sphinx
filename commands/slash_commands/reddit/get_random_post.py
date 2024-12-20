import discord
from commands.slash_commands.reddit.command_base import CommandBase
from utils.get_reddit_post_handler import GetRedditPostHandler


class GetRandomPost(CommandBase):
    def __init__(self, bot):
        super().__init__(bot)

    async def execute(self, interaction: discord.Interaction, sub_reddit: str = "none", **kwargs):
        if sub_reddit == "none":
            await interaction.response.send_message("Sub reddit name is missing", ephemeral=True)
            return
        fetcher = GetRedditPostHandler(self.bot, subreddit_name=sub_reddit)
        # print("getting random post from " + sub_reddit) #debugging
        await fetcher.fetch_and_send(interaction)
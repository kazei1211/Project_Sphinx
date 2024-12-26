import discord
from discord import app_commands
from discord.ext import commands

from commands.slash_commands.member.get_banner import GetBanner
from commands.slash_commands.member.get_card import GetCard
from utils.card_theme_handler import load_themes


class MemberCommandRegister(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.themes = load_themes()
        self.get_banner_command = GetBanner(bot)
        self.get_card_command = GetCard(bot)

    @app_commands.command(name="get_banner", description="Get banner for a user")
    @app_commands.describe(member="Member to get banner")
    @app_commands.describe(scope="global or server banner")
    async def get_banner(self, interaction: discord.Interaction, member: discord.Member, scope:str ):
        await self.get_banner_command.execute(interaction, member, scope)

    @get_banner.autocomplete("scope")
    async def scope_autocomplete(self,interaction: discord.Interaction, current: str):
        # Provide autocomplete options with descriptions "global" and "server"
        options = [
            app_commands.Choice(name="global (Fetch global banner)", value="global"),
            app_commands.Choice(name="server (Fetch server banner)", value="server"),
        ]

        # Filter the options based on the current input
        return [
            option for option in options if current.lower() in option.name.lower()
        ]

    @app_commands.command(name="my_card", description="Get your member card.")
    @app_commands.describe(theme="Select a theme for your card.")
    async def my_card(self, interaction: discord.Interaction, theme: str, member: discord.Member = None):
        await self.get_card_command.execute(interaction, theme, member)


    @my_card.autocomplete("theme")
    async def theme_autocomplete(self, interaction: discord.Interaction, current: str):
        # Provide autocomplete options based on current input
        return [
            app_commands.Choice(name=theme, value=theme)
            for theme in self.themes
            if current.lower() in theme.lower()
        ]
#region: Cog base code

async def setup(bot):
    print("Reddit command register cog is ready!")
    await bot.add_cog(MemberCommandRegister(bot))
#endregion
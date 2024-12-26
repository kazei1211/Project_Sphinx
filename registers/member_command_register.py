import discord
from discord import app_commands
from discord.ext import commands

from commands.slash_commands.member.get_banner import GetBanner

class MemberCommandRegister(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.get_banner_command = GetBanner(bot)

    @app_commands.command(name="get_banner", description="Get banner for a user")
    @app_commands.describe(member="Member to get banner")
    @app_commands.describe(scope="global or server banner")
    async def get_banner(self, interaction: discord.Interaction, member: discord.Member, scope:str ):
        await self.get_banner_command.execute(interaction, member, scope)

    @get_banner.autocomplete("scope")
    async def theme_autocomplete(self, interaction: discord.Interaction, current: str):
        # Provide autocomplete options with descriptions "global" and "server"
        options = [
            app_commands.Choice(name="global (Fetch global banner)", value="global"),
            app_commands.Choice(name="server (Fetch server banner)", value="server"),
        ]

        # Filter the options based on the current input
        return [
            option for option in options if current.lower() in option.name.lower()
        ]
#region: Cog base code

async def setup(bot):
    print("Reddit command register cog is ready!")
    await bot.add_cog(MemberCommandRegister(bot))
#endregion
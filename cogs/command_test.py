from imghdr import test_tiff
from operator import truediv

import discord
from discord.ext import commands
from discord import http
from discord import app_commands
from utils.member_card_generator import MemberCardGenerator
from utils.admins import is_admin

class CommandTest(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.CardGenerator = MemberCardGenerator(bot)

    @app_commands.command(name="test_join", description="Simulate a member joining the server.")
    async def test_join(self, interaction: discord.Interaction, member: discord.Member = None):
        """Simulates a member joining the server."""
        # Check if the user has admin privileges
        if not is_admin(interaction.user.id):
            await interaction.response.send_message("You are not authorized to use this command.", ephemeral=True)
            return

        # Use the current user if no member is specified
        if not member:
            member = interaction.user

        guild = interaction.guild  # Get the guild from the interaction
        if not guild:
            await interaction.response.send_message("This command must be run in a server.", ephemeral=True)
            return

        welcome_channel = guild.system_channel
        if not welcome_channel:
            await interaction.response.send_message("No system channel set for this server.", ephemeral=True)
            return

        try:
            # Simulate the `member_join` event
            self.bot.dispatch("member_join", member)
            await interaction.response.send_message(f"Simulated member join for {member}.", ephemeral=True)
        except Exception as e:
            await interaction.response.send_message(f"Error simulating: {e}", ephemeral=True)

    @app_commands.command(name="test_banner", description="Get the member's banner or server banner.")
    @app_commands.describe(which="Choose between the user profile banner and the server profile banner.")
    async def test_banner(self, interaction: discord.Interaction, which: str, member: discord.Member = None):
        if member == None:
            member = self.bot.author
        if which == "server":
            banner_url = await self.CardGenerator.get_banner(member, global_banner=True)
        else:
            banner_url = await self.CardGenerator.get_banner(member, global_banner=False)
        if not banner_url:
            await interaction.response.send_message("No banner found.")
            return
        await interaction.response.send_message(f"{banner_url}")

    @test_banner.autocomplete("which")
    async def which_autocomplete(self, interaction: discord.Interaction, current: str):
        options = ["server", "global"]
        return [
            app_commands.Choice(name=option, value=option)
            for option in options
            if current.lower() in option.lower()
        ]

    async def cog_unload(self) -> None:
        print('CommandTest cog is unloaded!')

async def setup(bot):
    print('CommandTest cog is ready!')
    await bot.add_cog(CommandTest(bot))

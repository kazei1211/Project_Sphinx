from commands.slash_commands.kernel.command_base import CommandBase
from utils.admins_handler import is_admin
import discord

class TestJoin(CommandBase):
    async def execute(self, interaction, member:discord.Member = None, **kwargs):
        """Simulates a member joining the server."""
        # Check if the user has admin privileges
        if not await is_admin(interaction):
            await interaction.response.send_message("You are not authorized to use this command.", ephemeral=True)
            return

        # Use the current user if no member is specified
        if member is None:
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
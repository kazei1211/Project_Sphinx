from commands.slash_commands.kernel.command_base import CommandBase
from utils.admins_handler import is_admin
import re
import json
import discord
from discord.ext import commands

class SetPrefix(CommandBase):
    async def execute(self, interaction, prefix: str = None, **kwargs):
        # Check if the user has admin privileges
        if not await is_admin(interaction):
            await interaction.response.send_message("You are not authorized to use this command.", ephemeral=True)
            return

        # Check if the prefix is provided
        if prefix is None:
            await interaction.response.send_message("Please specify a prefix to set.", ephemeral=True)
            return

        # Validate that the prefix is a single special character
        if not re.match(r"^[\W_]$", prefix):
            await interaction.response.send_message(
                "The prefix must be a single special character (e.g., ;, !, :, ...).", ephemeral=True
            )
            return

        # Update the bot prefix in the configuration file
        try:
            config_path = "config/bot_config.json"
            with open(config_path, "r") as file:
                config = json.load(file)

            # Update the prefix in the configuration
            config["prefix"] = prefix

            with open(config_path, "w") as file:
                json.dump(config, file, indent=4)

            # Notify the user
            await interaction.response.send_message(
                f"The bot prefix has been successfully updated to `{prefix}`.", ephemeral=True
            )
            # Dynamically reload the prefix
            self.bot.command_prefix = lambda bot, message: prefix

        except Exception as e:
            await interaction.response.send_message(
                f"An error occurred while updating the prefix: {str(e)}", ephemeral=True
            )

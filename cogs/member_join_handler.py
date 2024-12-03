from email.policy import default

import discord
import json
from discord.ext import commands
from discord import app_commands
from utils.member_card_generator import MemberCardGenerator


class MemberJoinHandler(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.new_card = MemberCardGenerator(bot)
        self.themes = self.load_themes()
    @staticmethod
    def load_themes():
        config_path = "./config/card_themes.json"
        try:
            with open(config_path, "r") as f:
                themes = json.load(f)
            return list(themes.keys())
        except Exception as e:
            print(f"Error loading themes: {e}")
            return []

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        welcome_channel = member.guild.system_channel
        if not welcome_channel:
            print("No system channel set for this server.")
            return

        try:
            card = await MemberCardGenerator.new_member_card(self.new_card, member)
            await welcome_channel.send(f"Welcome {member.name}!", file=card)
            print(f"{member} has joined the server!")
        except Exception as e:
            print(f"Error creating or sending the welcome card: {e}")


    @app_commands.command(name="my_card", description="Get your member card.")
    @app_commands.describe(theme="Select a theme for your card.")
    async def my_card(self, interaction: discord.Interaction, theme: str, member: discord.Member = None):
        if theme not in self.themes:
            await interaction.response.send_message(
                f"Invalid theme selected! Available themes are: {', '.join(self.themes)}", ephemeral=True
            )
            return

        if member is None:
            member = interaction.user

        try:
            generator = MemberCardGenerator(self.bot)
            card = await generator.card_template(member, theme=theme)
            # Convert the card to a file
            card_file = discord.File(fp=card.image_bytes, filename="member_card.png")
            await interaction.response.send_message("Here is your member card!", file=card_file)
        except Exception as e:
            await interaction.response.send_message(
                "An error occurred while creating your member card. Please try again later!", ephemeral=True
            )
            print(f"Error creating member card: {e}")

    @my_card.autocomplete("theme")
    async def theme_autocomplete(self, interaction: discord.Interaction, current: str):
        # Provide autocomplete options based on current input
        return [
            app_commands.Choice(name=theme, value=theme)
            for theme in self.themes
            if current.lower() in theme.lower()
        ]

    async def cog_unload(self):
        print('MemberJoinHandler cog is unloaded!')

async def setup(bot):
    print('MemberJoinHandler cog is ready!')
    await bot.add_cog(MemberJoinHandler(bot))

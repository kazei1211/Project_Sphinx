import discord
import json
from discord.ext import commands
from discord import app_commands
from utils.member_card import MemberCard


class MemberJoinHandler(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.new_card = MemberCard(bot)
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
            card = await MemberCard.new_member_card(self.new_card, member)
            await welcome_channel.send(f"Welcome {member.mention}!", file=card)
            print(f"{member} has joined the server!")
        except Exception as e:
            print(f"Error creating or sending the welcome card: {e}")

    @app_commands.command(name="my_card", description="Get your member card.")
    @app_commands.describe(theme="Select a theme for your card.")
    async def my_card(self, interaction: discord.Interaction, theme: str, member: discord.Member = None):
        if member is None:
            member = interaction.user

        if theme not in self.themes:
            await interaction.response.send_message(
                f"Invalid theme selected! Available themes are: {', '.join(self.themes)}", ephemeral=True
            )
            return

        await interaction.response.defer()  # Acknowledge the interaction early

        try:
            generator = MemberCard(self.bot)
            card = await generator.card_template(member, theme=theme)

            # Convert the card to a file
            card_file = discord.File(fp=card.image_bytes, filename="member_card.png")
            await interaction.followup.send("Here is your member card!", file=card_file)
        except Exception as e:
            import traceback
            traceback.print_exc()  # Print the full error traceback to the console
            await interaction.followup.send(
                "An error occurred while creating your member card. Please try again later!", ephemeral=True
            )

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

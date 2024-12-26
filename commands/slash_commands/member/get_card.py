import discord

from utils.card_theme_handler import load_themes
from utils.member_card_factory import MemberCardFactory
from commands.slash_commands.member.command_base import CommandBase

class GetCard(CommandBase):
    def __init__(self, bot):
        super().__init__(bot)
        self.themes = load_themes()

    async def execute(self, interaction: discord.Interaction,
                        theme:str = 'default',
                        member: discord.Member = None, **kwargs):
        if member is None:
            member = interaction.user

        if theme not in self.themes:
            await interaction.response.send_message(
                f"Invalid theme selected! Available themes are: {', '.join(self.themes)}", ephemeral=True
            )
            return

        await interaction.response.defer()  # Acknowledge the interaction early

        try:
            generator = MemberCardFactory(self.bot)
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
            print(f'Error when creating your member card. Error: {e}')
            return
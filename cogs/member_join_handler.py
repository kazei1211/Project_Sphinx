from operator import truediv

import discord
from discord.ext import commands
from discord import app_commands
from utils.member_card_generator import MemberCardGenerator


class MemberJoinHandler(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.new_card = MemberCardGenerator()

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
    async def my_card(self, interaction: discord.Interaction, member: discord.Member = None):
        try:
            card = await MemberCardGenerator.member_card(self.new_card, member)
            # noinspection PyUnresolvedReferences
            await interaction.response.send_message("Here is your member card!", file=card)
        except Exception as e:
            # noinspection PyUnresolvedReferences
            await interaction.response.send_message("An error occurred while creating your member card. Please try again later!", ephemeral=True)
            print(f"Error creating member card: {e}")

    async def cog_unload(self):
        print('MemberJoinHandler cog is unloaded!')

async def setup(bot):
    print('MemberJoinHandler cog is ready!')
    await bot.add_cog(MemberJoinHandler(bot))

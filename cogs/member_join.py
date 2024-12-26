import discord
from discord.ext import commands
from discord import app_commands
from utils.card_theme_handler import load_themes
from utils.member_card_factory import MemberCardFactory


class MemberJoin(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.new_card = MemberCardFactory(bot)
        self.themes = load_themes()

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        welcome_channel = member.guild.system_channel
        if not welcome_channel:
            print("No system channel set for this server.")
            return

        try:
            card = await MemberCardFactory.new_member_card(self.new_card, member)
            await welcome_channel.send(f"Welcome {member.mention}!", file=card)
            print(f"{member} has joined the server!")
        except Exception as e:
            print(f"Error creating or sending the welcome card: {e}")

    async def cog_unload(self):
        print('MemberJoin cog is unloaded!')

async def setup(bot):
    print('MemberJoin cog is ready!')
    await bot.add_cog(MemberJoin(bot))

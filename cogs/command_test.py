import discord
from discord.ext import commands
from discord import http
from discord import app_commands
from utils.member_card_generator import MemberCardGenerator

class CommandTest(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.CardGenerator = MemberCardGenerator(bot)

    @commands.command()
    async def test_join(self, ctx, member_id: int = None):
        """Simulates a member joining the server."""
        guild = ctx.guild
        if not member_id:
            # Use the command author as the simulated member
            member = ctx.author
        else:
            # Fetch a specific member using their ID
            member = guild.get_member(member_id)
            if not member:
                await ctx.send("Member not found in the server.")
                return

        # Simulate the on_member_join event
        await self.bot.dispatch("member_join", member)
        await ctx.send(f"Simulated member join for {member.name}.")

    # @staticmethod
    # @bot.command()
    # async def banner(ctx, user: discord.Member):

    @app_commands.command(name="test_banner", description="get member banner command.")
    async def test_banner(self, interaction: discord.Interaction, member: discord.Member = None):
        if member == None:
            member = self.bot.author
        banner_url = await self.CardGenerator.get_banner(member)
        if not banner_url:
            await interaction.response.send_message("No banner found.")
            return
        await interaction.response.send_message(f"{banner_url}")


    async def cog_unload(self) -> None:
        print('CommandTest cog is unloaded!')

async def setup(bot):
    print('CommandTest cog is ready!')
    await bot.add_cog(CommandTest(bot))

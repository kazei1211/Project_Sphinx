from discord.ext import commands

class CommandTest(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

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

    async def cog_unload(self) -> None:
        print('CommandTest cog is unloaded!')

async def setup(bot):
    print('CommandTest cog is ready!')
    await bot.add_cog(CommandTest(bot))

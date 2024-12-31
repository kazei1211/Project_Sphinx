import discord
from discord import app_commands
from discord.ext import commands

from commands.slash_commands.kernel.set_prefix import SetPrefix
from commands.slash_commands.kernel.shutdown import Shutdown
from commands.slash_commands.kernel.restart import Restart
from commands.slash_commands.kernel.test_join import TestJoin


class KernelCommandRegister(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        #init the commands
        self.shutdown_command = Shutdown(bot)
        self.restart_command = Restart(bot)
        self.set_prefix_command = SetPrefix(bot)

    @app_commands.command(name="shutdown", description="Shut down Sphinx.")
    async def shutdown(self, interaction):
        await self.shutdown_command.execute(interaction)

    @app_commands.command(name="restart", description="Restart Sphinx.")
    async def restart(self, interaction):
        await self.restart_command.execute(interaction)

    @app_commands.command(name="test_join", description="Simulate member join event.")
    async def test_join(self, interaction, member:discord.Member = None):
        await TestJoin(self.bot).execute(interaction, member)

    @app_commands.command(name="set_prefix", description="Change prefix for Sphinx.")
    @app_commands.describe(prefix="prefix")
    async def set_prefix(self, interaction, prefix:str):
        await self.set_prefix_command.execute(interaction, prefix)

async def setup(bot):
    print("Kernel command register is ready!")
    await bot.add_cog(KernelCommandRegister(bot))

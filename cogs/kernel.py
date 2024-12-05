from discord.ext import commands
import os
from utils.admins_handler import get_admins_ids
admin_ids = get_admins_ids()

class Kernel(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    admin_ids = get_admins_ids()
    # Shutdown command
    @commands.command()
    async def shutdown(self, ctx):
        if ctx.author.id in self.admin_ids:
            print("=========================================")
            print("Shutting down Sphinx...")
            await ctx.send('See you later, Master! (´～`)')
            await self.bot.close()
        else:
            await ctx.send("Only my master can shut me down! (╯°□°）╯︵ ┻━┻")

    # Shutdown command
    @commands.command(aliases=['sleep', 'goodnight'])
    async def go_to_sleep(self, ctx):
        if ctx.author.id in self.admin_ids:
            print("=========================================")
            print("Shutting down Sphinx...")
            await ctx.send('Sleep well, Master! ><')
            await self.bot.close()
        else:
            await ctx.send("Only my master can shut me down! (╯°□°）╯︵ ┻━┻")
    # Restart command
    @commands.command()
    async def restart(self, ctx):
        if ctx.author.id in self.admin_ids:
            print("=========================================")
            print("Restarting Sphinx...")
            await ctx.send('Sphinx will be back in a sec~ (´～`)')
            os.system('python main.py')
        else:
            await ctx.send("Only my master can restart me! (╯°□°）╯︵ ┻━┻")

    async def cog_unload(self) -> None:
        print('Kernel cog is unloaded!')

async def setup(bot):
    print('Kernel cog is ready!')
    await bot.add_cog(Kernel(bot))

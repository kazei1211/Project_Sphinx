import discord
from discord.ext import commands
import os
from dotenv import load_dotenv

class Kernel(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    # Shutdown command
    @commands.command()
    async def shutdown(self, ctx):
        if ctx.author.id == 700715322889601064:
            await ctx.send('See you later, Master! (´～`)')
            await self.bot.close()
        else:
            await ctx.send("Only my master can shut me down! (╯°□°）╯︵ ┻━┻")

    # Restart command
    @commands.command()
    async def restart(self, ctx):
        if ctx.author.id == 700715322889601064:
            await ctx.send('Sphinx will be back in a sec~ (´～`)')
            os.system('python main.py')
            await self.bot.close()
        else:
            await ctx.send("Only my master can restart me! (╯°□°）╯︵ ┻━┻")

async def setup(bot):
    await bot.add_cog(Kernel(bot))

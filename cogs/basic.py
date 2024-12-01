import discord
from discord.ext import commands

class Basic(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    #greets the user
    @commands.command(aliases=['hi', 'hey'])
    async def hello(self, ctx):
        await ctx.send('Hello! I am Sphinx! Nice to meet you!')

    #ping command
    @commands.command()
    async def ping(self, ctx):
        ping_msg = discord.Embed(
            title='Pong!',
            description=f'{round(self.bot.latency * 1000)}ms',
            color=discord.Color.blue()
        )
        ping_msg.set_thumbnail(url=self.bot.user.avatar.url)
        await ctx.send(embed=ping_msg)

    #rickroll command
    @commands.command()
    async def porn(self, ctx):
        await ctx.send('https://www.youtube.com/watch?v=dQw4w9WgXcQ')

async def setup(bot):
    print('Basic cog is ready!')
    await bot.add_cog(Basic(bot))
import discord
from discord.ext import commands
from discord import app_commands

class Basic(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    #greets the user
    @commands.command(aliases=['hi', 'hey'])
    async def hello(self, ctx):
        await ctx.send('Hello! I am Sphinx! Nice to meet you!')

    #ping command
    @app_commands.command(name="ping", description="Check the bot's latency.")
    async def ping(self, interaction: discord.Interaction):
        ping_msg = discord.Embed(
            title='Pong!',
            description=f'{round(self.bot.latency * 1000)}ms',
            color=discord.Color.blue()
        )
        ping_msg.set_thumbnail(url=self.bot.user.avatar.url)
        # noinspection PyUnresolvedReferences
        await interaction.response.send_message(embed=ping_msg)

    #rickroll command
    @commands.command()
    async def porn(self, ctx):
        await ctx.send('https://www.youtube.com/watch?v=dQw4w9WgXcQ')

    async def cog_unload(self) -> None:
        print('Basic cog is unloaded!')

async def setup(bot):
    print('Basic cog is ready!')
    await bot.add_cog(Basic(bot))
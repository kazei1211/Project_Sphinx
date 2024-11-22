import discord
from discord.ext import commands

class Basic(commands.Cog):

  def __init__(self, bot):
    self.bot = bot

  @commands.Cog.listener()
  async def on_ready(self):
    print("Sphinx is ready!") 
    await self.bot.change_presence(status=discord.Status.idle, activity=discord.Game(name="╰(*°▽°*)╯"))

  @commands.command()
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
      embed_msg = discord.Embed(
          title='Suprise!',
          description='U just got rickrolled!',
          color=discord.Color.blue()
      )
      embed_msg.set_image(url=ctx.guild.icon)
      embed_msg.add_field(name='Rick Astley', value='Never gonna give you up!')
      embed_msg.set_footer(text='Never gonna give you up!', icon_url=ctx.author.avatar)
      await ctx.send(embed=embed_msg)


async def setup(bot):
  await bot.add_cog(Basic(bot))
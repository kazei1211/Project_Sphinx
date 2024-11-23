import discord
from discord.ext import commands
import os
from dotenv import load_dotenv
class Basic(commands.Cog):

  def __init__(self, bot):
    self.bot = bot

  #setting the status of the bot
  @commands.Cog.listener()
  async def on_ready(self):
    print("Sphinx is ready!") 
    await self.bot.change_presence(status=discord.Status.idle, activity=discord.Game(name="╰(*°▽°*)╯"))

  #greets the user
  @commands.command()
  async def hello(self, ctx):
    await ctx.send('Hello! I am Sphinx! Nice to meet you!')
  
  #Shutdown command
  @commands.command()
  async def shutdown(self, ctx):
     if ctx.author.id == 700715322889601064: #replace 1234567890 with your discord id    
      await ctx.send('See you later, Master! (´～`)')
      await self.bot.close()
     else:
      await ctx.send("Only my master can shut me down! (╯°□°）╯︵ ┻━┻")

  #restart command(todo)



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
      file = discord.File("images//rickroll.gif", filename="rickroll.gif")
      rickRoll_msg = discord.Embed(
          title='Suprise!',
          description='U just got rickrolled!',
          color=discord.Color.blue()
      )
      rickRoll_msg.set_image(url="attachment://rickroll.gif")
      rickRoll_msg.add_field(name='Rick Astley', value='Never gonna give you up!')
      rickRoll_msg.set_footer(text='Never gonna give you up!', icon_url=ctx.author.avatar)
      await ctx.send(embed=rickRoll_msg)



async def setup(bot):
  await bot.add_cog(Basic(bot))
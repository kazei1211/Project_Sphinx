import discord
import requests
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

    @commands.command()
    async def chat(self, ctx, *, query: str):
        """Command to send a query to the FastAPI API and return the response."""
        try:
            # Send a POST request to the FastAPI API
            response = requests.post("http://0.0.0.0:3147/query", json={"query": query})

            # Check if the response was successful
            if response.status_code == 200:
                data = response.json()
                if "response" in data:
                    # Send the response back to Discord
                    await ctx.send(f"{data['response']}")
                else:
                    # If the response doesn't contain "response", send an error message
                    print(f"Error: {data.get('error', 'Unknown error')}")
                    await ctx.send("Internal Neural Reasoning module Error. Incapable of answer your question. Sorry")
            elif response.status_code == 404:
                await ctx.send("Sphinx has no idea what you're looking for.")
            else:
                await ctx.send("Your question is beyond my capability ")

        except requests.exceptions.ConnectionError:
            # Handle connection error
            await ctx.send("Reasoning module not recognized. Cannot answer your queries.")
        except requests.exceptions.RequestException as e:
            # Handle other request-related exceptions
            await ctx.send("Reasoning module central link broken. Cannot answer your queries.")
            print(e)
        except Exception as e:
            # Handle general exceptions
            await ctx.send("Sphinx is having a really bad headache xwx")
            print(e)





    async def cog_unload(self) -> None:
        print('Basic cog is unloaded!')

async def setup(bot):
    print('Basic cog is ready!')
    await bot.add_cog(Basic(bot))
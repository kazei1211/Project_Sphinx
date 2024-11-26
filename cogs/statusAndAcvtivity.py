import discord
from discord.ext import commands, tasks
import json
import random


def load_activities():
    # Load activities from activities.json file
    try:
        with open("config/activities.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        print("activities.json not found!")
        return []


class StatusAndActivity(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.activities = load_activities()
        self.change_activity.start()

    @tasks.loop(seconds=30)
    async def change_activity(self):
        if self.activities:
            activity_data = random.choice(self.activities)
            activity_type = getattr(discord.ActivityType, activity_data["type"], discord.ActivityType.playing)
            activity_name = activity_data["name"]

            await self.bot.change_presence(
                status=discord.Status.invisible,
                activity=discord.Activity(type=activity_type, name=activity_name)
            )
        else:
            print("No activities found to set!")


    # setting the status of the bot
    @commands.Cog.listener()
    async def on_ready(self):
      print("Sphinx is ready!")
      await self.change_activity()


    def cog_unload(self):
        self.change_activity.cancel()

async def setup(bot):
    await bot.add_cog(StatusAndActivity(bot))
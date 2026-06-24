import discord
from discord.ext import commands, tasks
import json
import random

_activities_cache = None


def _load_activities_cached():
    global _activities_cache
    if _activities_cache is None:
        try:
            with open("config/activities.json", "r") as f:
                _activities_cache = json.load(f)
        except FileNotFoundError:
            print("Activities.json not found!")
            print("Setting activities to default...")
            _activities_cache = []
    return _activities_cache


class StatusAndActivity(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.activities = _load_activities_cached()

    @tasks.loop(seconds=300)
    async def change_activity(self):
        try:
            if self.activities:
                activity_data = random.choice(self.activities)
                valid_activity_type = {
                    "playing": discord.ActivityType.playing,
                    "listening": discord.ActivityType.listening,
                    "watching": discord.ActivityType.watching,
                    "streaming": discord.ActivityType.streaming,
                    "competing": discord.ActivityType.competing,
                }
                if "type" in activity_data and "name" in activity_data:
                    activity_type = valid_activity_type.get(activity_data["type"].lower(), discord.ActivityType.playing)
                    activity_name = activity_data["name"]
                    await self.bot.change_presence(
                        status=discord.Status.idle,
                        activity=discord.Activity(type=activity_type, name=activity_name),
                    )
                    print(f"Activity set to: {activity_data['type']} {activity_name}")
                else:
                    print("Invalid activity data:", activity_data)
            else:
                print("No activities available!")
        except Exception as e:
            print(f"Error in change_activity: {e}")

    @commands.Cog.listener()
    async def on_ready(self):
        print("Sphinx is going to do something...")

        if not self.change_activity.is_running():
            self.change_activity.start()

    def cog_unload(self):
        self.change_activity.cancel()
        print("StatusAndActivity cog is unloaded!")



async def setup(bot):
    print("StatusAndActivity cog is ready!")
    await bot.add_cog(StatusAndActivity(bot))

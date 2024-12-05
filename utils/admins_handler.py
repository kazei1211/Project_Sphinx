import json
import discord
from discord import Interaction


async def load_admins():
    try:
        with open("config/administrators.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        raise FileNotFoundError("administrators.json not found!")

async def get_admins_ids():
    admins = await load_admins()
    return [int(details["userid"]) for details in admins.values()]

async def is_admin_id(user_id) -> bool:
    return user_id in await get_admins_ids()

async def is_admin(interaction: Interaction) -> bool:
    return await is_admin_id(interaction.user.id)
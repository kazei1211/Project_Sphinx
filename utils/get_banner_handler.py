import discord
from discord import http

class GetBannerHandler:
    def __init__(self, bot):
        self.bot = bot


    # Get the banner of the member
    async def get_banner(self, member: discord.Member, get_animated: bool = True, global_banner: bool = False):
        try:
            if global_banner:
                req2 = await self.bot.http.request(discord.http.Route("GET", "/guilds/{guild_id}/members/{member_id}", guild_id=member.guild.id, member_id=member.id))
                server_banner_id = req2.get("banner")

                if server_banner_id:
                    print(f"Server Banner ID: {server_banner_id}")
                    if get_animated:
                        is_animated = server_banner_id.startswith("a_")
                        extension = "gif" if is_animated else "png"
                        return f"https://cdn.discordapp.com/guilds/{member.guild.id}/users/{member.id}/banners/{server_banner_id}.{extension}?size=4096&ignore=true"
                    else:
                        return f"https://cdn.discordapp.com/guilds/{member.guild.id}/users/{member.id}/banners/{server_banner_id}.png?size=4096&ignore=true"
                else:
                    return None
            else:
                req = await self.bot.http.request(discord.http.Route("GET", "/users/{uid}", uid=member.id))
                banner_id = req.get("banner")
                if banner_id:
                    # Construct the banner URL
                    print(f"Banner ID: {banner_id}")
                    if get_animated:
                        # Determine the correct file extension
                        is_animated = banner_id.startswith("a_")  # Animated banners start with "a_"
                        extension = "gif" if is_animated else "png"
                        return f"https://cdn.discordapp.com/banners/{member.id}/{banner_id}.{extension}?size=2048"

                    else:
                        return f"https://cdn.discordapp.com/banners/{member.id}/{banner_id}.png?size=2048"
                else:
                    # No banner found
                    return None
        except Exception as e:
            import traceback
            traceback.print_exc()  # Print the full error traceback to the console
            print(f"Error fetching banner: {e}")
            return None
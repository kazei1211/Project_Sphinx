import discord
from utils.get_banner_handler import GetBannerHandler

from commands.slash_commands.member.command_base import CommandBase

class GetBanner(CommandBase):
    def __init__(self, bot):
        super().__init__(bot)

    async def execute(self, interaction: discord.Interaction,
                        member: discord.Member = None, scope: str= "global", **kwargs):
        fetcher = GetBannerHandler(self.bot)
        if scope == "global":
            server = False
        else:
            server = True
        try:
            if member is None:
                banner_url = await fetcher.get_banner(member=interaction.user,
                                                        get_animated=True,
                                                        global_banner=server)
            else:
                banner_url = await fetcher.get_banner(member=member,
                                                        get_animated=True,
                                                        global_banner=server)

            if server:
                banner_type = "Server"
            else:
                banner_type = "Global"

            if banner_url is None:
                await interaction.response.send_message(f"This member doesn't have any {banner_type} banner yet.")

            embed = discord.Embed(
                title=f"{banner_type} banner of {member.name}:",
                color=discord.Color.blue(),
            )
            embed.set_author(name=f"Requested by {interaction.user.name}", icon_url=interaction.user.avatar)
            embed.set_image(url=banner_url)

            await interaction.response.send_message(embed=embed)
        except Exception as e:
            await interaction.response.send_message("An error occurred: " + str(e))
            print(f"Error getting banner: {e}")
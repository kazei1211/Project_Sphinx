from commands.slash_commands.kernel.command_base import CommandBase
from utils.admins_handler import is_admin

class Shutdown(CommandBase):
    async def execute(self, interaction, **kwargs):
        if not await is_admin(interaction):
            await interaction.response.send_message("Only my master can shut me down! (╯°□°）╯︵ ┻━┻", ephemeral=True)
            print (f"An unauthorized user {interaction.user.name} tried to shut me down!")
            return
        await interaction.response.send_message("See you later, Master (´～`)")
        await self.bot.close()
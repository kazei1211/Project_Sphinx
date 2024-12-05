from discord import Interaction

class CommandBase:
    def __init__(self, bot):
        self.bot = bot

    @staticmethod
    async def is_admin(self, interaction: Interaction) -> bool:
        """Check if the interaction author is an admin."""
        from utils.admins_handler import get_admins_ids
        admin_ids = get_admins_ids()
        return interaction.user.id in admin_ids

    async def execute(self, interaction: Interaction):
        """Execute the command. Must be overridden by subclasses."""
        raise NotImplementedError("Subclasses must override the execute method.")

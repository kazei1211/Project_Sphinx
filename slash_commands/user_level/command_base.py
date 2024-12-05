from discord import Interaction

class CommandBase:
    def __init__(self, bot):
        self.bot = bot

    async def execute(self, interaction: Interaction, *args, **kwargs):
        """Execute the command. Must be overridden by subclasses."""
        raise NotImplementedError("Subclasses must override the execute method.")
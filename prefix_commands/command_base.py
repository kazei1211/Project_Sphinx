from abc import ABC, abstractmethod
import discord
from discord.ext import commands

class CommandBase(ABC):
    @abstractmethod
    async def execute(self, ctx):
        """Execute the command."""
        pass

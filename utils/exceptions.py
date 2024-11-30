# Description: Custom exceptions for the bot.
# Status: STILL IN DEVELOPMENT
class UnauthorizedAccessError(Exception):
    """Raised when a user tries to access a restricted command."""
    pass

class MissingConfigurationError(Exception):
    """Raised when a required configuration value is missing."""
    pass

class GenericBotError(Exception):
    """Generic error for unexpected issues."""
    pass

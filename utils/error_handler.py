# STILL IN DEVELOPMENT
import json
import logging
from functools import wraps

# Load error messages from JSON
def load_error_messages(file_path="config/errors.json"):
    try:
        with open(file_path, "r") as file:
            return json.load(file)
    except FileNotFoundError:
        raise FileNotFoundError(f"Error file {file_path} not found.")
    except json.JSONDecodeError:
        raise ValueError(f"Error file {file_path} contains invalid JSON.")

ERROR_MESSAGES = load_error_messages()

# Error wrapper
def error_wrapper(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            error_type = type(e).__name__
            message = ERROR_MESSAGES.get(error_type, ERROR_MESSAGES.get("GenericError"))
            logging.error(f"{error_type}: {str(e)}", exc_info=True)
            return message
    return wrapper

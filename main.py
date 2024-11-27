import discord
from discord.ext import commands
import os
import asyncio
from dotenv import load_dotenv

#ensure the .env file exists if not create it
def ensure_env_file(file_path=".env", target_region="Credentials"):
    if not os.path.exists(file_path):
        print (f"{file_path} not found, generating template...")
        env_generator(file_path, "main.py", target_region)
        print (f"{file_path} generated successfully, please fill in the required values.")
        return False
    else:
        print (f"{file_path} found, checking for missing variables...")
        if env_generator(file_path, "main.py", target_region):
            print (f"Missing variables added to {file_path}, please fill in the required values.")
            return False
        else:
            print (f"No missing variables found in {file_path}, continuing...")
            return True

def extract_region(file_path, target_region):
    variables =[]
    region_active = False

    with open(file_path, "r") as file:
        for line in file:
            stripped_line = line.strip()
            if stripped_line.startswith("# region:"):
                region_active = stripped_line == f"# region: {target_region}"
            elif stripped_line.startswith("# endregion"):
                region_active = False
            elif region_active:
                #filter out comments and empty lines and get just the variable names before and include the '='
                if stripped_line and not stripped_line.startswith("#"):
                    stripped_line = stripped_line.split("#")[0].strip()
                    if "=" in stripped_line:
                        stripped_line = stripped_line.split("=")[0].strip()
                        variables.append(stripped_line)

    return variables

def env_generator(env_path, file_path, target_region):
    variables = extract_region(file_path, target_region)
    flag = False

    #check if .env file exists if not create it
    if not os.path.exists(env_path):
        with open(env_path, "w") as file:
            for variable in variables:
                file.write(f"{variable}=\n")
    else:
        # check the end of the file is not a \n
        with open(env_path, "r") as file:
            lines = file.readlines()
            if lines:
                if not lines[-1].endswith("\n"):
                    with open(env_path, "a") as f:
                        f.write("\n")
        #check if variables are in the .env file if not add them
        with open(env_path, "r") as file:
            exist_env_variables = [line.split("=")[0].strip() for line in file.readlines()]
            for variable in variables:
                if variable not in exist_env_variables:
                    flag = True
                    print(f"Adding missing variable: {variable}")
                    with open(env_path, "a") as f:
                        f.write(f"{variable}=\n")
    return flag

if ensure_env_file():
    load_dotenv()
else:
    exit(0)

# region: Credentials
# Discord token
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
#API 1...
API_KEY = os.getenv("API_KEY")
#API 2...
API_KEY_2 = os.getenv("API_KEY_2")
# endregion

if not DISCORD_TOKEN:
    raise ValueError("DISCORD_TOKEN is missing")



#Bot instance
intents = discord.Intents.all()
commands_prefix = '.' # Bot command prefix
bot = commands.Bot(command_prefix=commands_prefix, intents=intents)

# Load cogs
async def load_cogs():
    for filename in os.listdir("./cogs"):
        if filename.endswith(".py"):
            cog_name = filename[:-3]
            try:
                await bot.load_extension(f"cogs.{cog_name}")  # Asynchronous loading
                print(f'Loaded {filename}')
            except Exception as load_error:
                print(f'Failed to load {filename}: {load_error}')


# Main function to start the bot
async def main():
    print("Waking Sphinx up...")
    async with bot:
        await load_cogs()
        try:
            await bot.start(DISCORD_TOKEN)
        except discord.LoginFailure:
            print("Invalid DISCORD_TOKEN provided!")
        except Exception as load_error:
            print(f"Unexpected error while waking Sphinx up: {load_error}")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Yawwwn... Sphinx is going to sleep now... (´～`)")
    except Exception as error:
        print(f"Unexpected error: {error}")
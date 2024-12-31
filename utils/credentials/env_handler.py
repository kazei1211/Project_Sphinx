import os

# Ensure the .env file exists; if not, create it and prompt the user for input
def ensure_env_file(file_path=".env", target_region="Credentials", check_path="utils/credentials/credentials_handler.py"):
    if not os.path.exists(file_path):
        print(f"{file_path} not found, generating template...")
        env_generator(file_path, check_path, target_region)
        print(f"{file_path} generated successfully, please fill in the required values.")
        return False
    else:
        print(f"{file_path} found, checking for missing variables...")
        if env_generator(file_path, check_path, target_region):
            print(f"Missing variables added to {file_path}, please fill in the required values.")
            return False
        else:
            print(f"No missing variables found in {file_path}, continuing...")
            return True

def extract_region(file_path, target_region):
    variables = []
    region_active = False

    with open(file_path, "r") as file:
        for line in file:
            stripped_line = line.strip()
            if stripped_line.startswith("# region:"):
                region_active = stripped_line == f"# region: {target_region}"
            elif stripped_line.startswith("# endregion"):
                region_active = False
            elif region_active:
                # Filter out comments and empty lines and get just the variable names before and include the '='
                if stripped_line and not stripped_line.startswith("#"):
                    stripped_line = stripped_line.split("#")[0].strip()
                    if "=" in stripped_line:
                        stripped_line = stripped_line.split("=")[0].strip()
                        variables.append(stripped_line)

    return variables

def prompt_for_input(variable):
    """Prompt the user for input, with validation."""
    while True:
        user_input = input(f"Please enter the value for {variable}: ").strip()
        if user_input:
            return user_input
        else:
            print(f"Input for {variable} cannot be empty. Please try again.")

def env_generator(env_path, file_path, target_region):
    variables = extract_region(file_path, target_region)
    flag = False

    # Check if .env file exists; if not, create it
    if not os.path.exists(env_path):
        with open(env_path, "w") as file:
            for variable in variables:
                user_value = prompt_for_input(variable)  # Ask for user input
                file.write(f"{variable}={user_value}\n")
                print(f"Added {variable} to .env file.")
    else:
        # Check if the end of the file is not a \n
        with open(env_path, "r") as file:
            lines = file.readlines()
            if lines and not lines[-1].endswith("\n"):
                with open(env_path, "a") as f:
                    f.write("\n")

        # Check if variables are in the .env file; if not, add them
        with open(env_path, "r") as file:
            exist_env_variables = [line.split("=")[0].strip() for line in file.readlines()]
            for variable in variables:
                if variable not in exist_env_variables:
                    flag = True
                    print(f"Adding missing variable: {variable}")
                    user_value = prompt_for_input(variable)  # Ask for user input for missing variable
                    with open(env_path, "a") as f:
                        f.write(f"{variable}={user_value}\n")
                    print(f"Added {variable} to .env file.")
    return flag

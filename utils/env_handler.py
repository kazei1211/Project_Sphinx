import os

#ensure the .env file exists if not create it
def ensure_env_file(file_path=".env", target_region="Credentials", check_path="utils/config_handler.py"):
    if not os.path.exists(file_path):
        print (f"{file_path} not found, generating template...")
        env_generator(file_path, check_path, target_region)
        print (f"{file_path} generated successfully, please fill in the required values.")
        return False
    else:
        print (f"{file_path} found, checking for missing variables...")
        if env_generator(file_path, check_path, target_region):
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

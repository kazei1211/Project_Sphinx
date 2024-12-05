import sys
import subprocess
from pkg_resources import parse_requirements, get_distribution, DistributionNotFound


def install_package(requirement: str):
    """
    Install a package using pip.
    :param requirement: The package requirement string (e.g., "discord.py>=2.0.0").
    """
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", requirement])
    except subprocess.CalledProcessError as e:
        print(f"Failed to install package: {requirement}")
        print(f"Error: {e}")
        sys.exit(1)


def validate_dependencies(requirements_file: str = "requirements.txt"):
    """
    Validate that the installed packages match the requirements.
    Offer to install missing or mismatched packages.
    :param requirements_file: Path to the requirements.txt file.
    """
    try:
        # Parse requirements.txt
        with open(requirements_file, "r") as file:
            requirements = parse_requirements(file.readlines())

        issues = []

        # Check each requirement
        for req in requirements:
            try:
                pkg = get_distribution(req.key)
                if req.specifier and not req.specifier.contains(pkg.version, prereleases=True):
                    issues.append(
                        f"Package '{req.key}' version mismatch: "
                        f"Required {req.specifier}, but installed {pkg.version}."
                    )
            except DistributionNotFound:
                issues.append(f"Package '{req.key}' is not installed.")

        # Report issues
        if issues:
            print("Dependency validation failed. Issues found:")
            for issue in issues:
                print(f" - {issue}")

            # user_choice = input(
            #     "Would you like to automatically install/upgrade the missing or mismatched packages? (y/n): "
            # ).strip().lower()
            #
            # if user_choice == "y":
            #     for req in requirements:
            #         try:
            #             pkg = get_distribution(req.key)
            #             if req.specifier and not req.specifier.contains(pkg.version, prereleases=True):
            #                 print(f"Upgrading {req.key} to match {req.specifier}...")
            #                 install_package(str(req))
            #         except DistributionNotFound:
            #             print(f"Installing {req.key}...")
            #             install_package(str(req))
            #
            #     print("All dependencies are now satisfied!")
            # else:
            #     print("Exiting without resolving dependencies.")
            #     sys.exit(1)
        else:
            print("All dependencies are satisfied!")

    except FileNotFoundError:
        print(f"Error: {requirements_file} not found.")
        sys.exit(1)

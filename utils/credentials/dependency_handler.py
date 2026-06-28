import sys
import subprocess
from importlib.metadata import version as get_version, PackageNotFoundError

AUTO_UPDATE = True  # Set to False to disable auto-update on startup


def install_package(requirement: str):
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", requirement])
    except subprocess.CalledProcessError as e:
        print(f"Failed to install package: {requirement}")
        print(f"Error: {e}")
        sys.exit(1)


def validate_dependencies(requirements_file: str = "requirements.txt"):
    try:
        with open(requirements_file, "r") as file:
            raw_lines = file.readlines()

        issues = []

        for line in raw_lines:
            line = line.strip()
            if not line or line.startswith("#"):
                continue

            # Strip comments and inline extras (e.g. "package>=1.0 ; ..." or "package[extra]==1.0")
            if " #" in line:
                line = line.split(" #")[0].strip()
            req_str = line.split(";")[0].strip()
            if not req_str:
                continue

            # Parse name==version (our requirements.txt uses == pinning)
            if "==" in req_str:
                pkg_name, req_ver = req_str.split("==", 1)
                pkg_name = pkg_name.strip()
                req_ver = req_ver.strip()
            else:
                # Fallback for non-pinned requirements
                pkg_name = req_str.split("<")[0].split(">")[0].split("=")[0].strip()
                req_ver = None

            try:
                installed_ver = get_version(pkg_name)
                if req_ver and installed_ver != req_ver:
                    issues.append(
                        f"Package '{pkg_name}' version mismatch: "
                        f"Required {req_ver}, but installed {installed_ver}."
                    )
            except PackageNotFoundError:
                issues.append(f"Package '{pkg_name}' is not installed.")

        if issues:
            print("Dependency validation failed. Issues found:")
            for issue in issues:
                print(f" - {issue}")
        else:
            print("All dependencies are satisfied!")

    except FileNotFoundError:
        print(f"Error: {requirements_file} not found.")
        sys.exit(1)


def check_and_update_packages():
    if not AUTO_UPDATE:
        return
    
    try:
        from utils.package_updater import auto_update
        print("\n" + "=" * 50)
        print("Auto-update check starting...")
        print("=" * 50)
        auto_update(check_only=False)
        print("=" * 50 + "\n")
    except ImportError:
        pass  # package_updater not available

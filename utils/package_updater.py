import subprocess
import sys
import re
from importlib.metadata import version as get_version, PackageNotFoundError

try:
    from packaging.requirements import Requirement
    from packaging.version import parse as parse_version
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "packaging"])
    from packaging.requirements import Requirement
    from packaging.version import parse as parse_version

try:
    import requests
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "requests"])
    import requests


def get_latest_version(package_name: str) -> str | None:
    try:
        response = requests.get(f"https://pypi.org/pypi/{package_name}/json", timeout=5)
        if response.status_code == 200:
            data = response.json()
            return data["info"]["version"]
    except Exception:
        pass
    return None


def check_for_updates() -> list[dict]:
    outdated = []
    
    try:
        with open("requirements.txt", "r") as f:
            requirements = f.readlines()
    except FileNotFoundError:
        print("requirements.txt not found.")
        return outdated
    
    for line in requirements:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        
        if " #" in line:
            line = line.split(" #")[0].strip()
        req_str = line.split(";")[0].strip()
        if not req_str:
            continue
        
        try:
            req = Requirement(req_str)
            pkg_name = req.name
        except Exception:
            pkg_name = req_str.split("<")[0].split(">")[0].split("=")[0].split("==")[0].split(">=")[0].split("<=")[0].strip()
        
        try:
            installed_ver = get_version(pkg_name)
        except PackageNotFoundError:
            continue
        
        latest_ver = get_latest_version(pkg_name)
        if latest_ver:
            if parse_version(installed_ver) < parse_version(latest_ver):
                outdated.append({
                    "package": pkg_name,
                    "installed": installed_ver,
                    "latest": latest_ver
                })
    
    return outdated


def update_packages(packages: list[dict] = None):
    if packages is None:
        packages = check_for_updates()
    
    if not packages:
        print("All packages are up to date!")
        return True
    
    print("Updating packages...")
    for pkg in packages:
        print(f"  Updating {pkg['package']}: {pkg['installed']} -> {pkg['latest']}")
    
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", 
            "--upgrade", 
            *[pkg["package"] for pkg in packages]
        ])
        print("Update complete!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"Update failed: {e}")
        return False


def auto_update(check_only: bool = True) -> bool:
    print("Checking for package updates...")
    outdated = check_for_updates()
    
    if not outdated:
        print("All dependencies are up to date!")
        return True
    
    print(f"\nFound {len(outdated)} package(s) with updates available:")
    for pkg in outdated:
        print(f"  - {pkg['package']}: {pkg['installed']} -> {pkg['latest']}")
    
    if check_only:
        return False
    
    print("\nUpdating...")
    return update_packages(outdated)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Check and update package dependencies")
    parser.add_argument("--update", action="store_true", help="Update packages automatically")
    args = parser.parse_args()
    
    if args.update:
        auto_update(check_only=False)
    else:
        auto_update(check_only=True)

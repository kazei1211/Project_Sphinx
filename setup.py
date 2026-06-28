#!/usr/bin/env python3
"""
Project Sphinx - Setup & Launcher
==================================
A plug-and-play script that handles installation, configuration, and launching
on a fresh environment. Supports both bare-metal (native Python) and Docker.

Usage:
    python setup.py                  # Interactive setup
    python setup.py --bare-metal     # Bare-metal without prompt
    python setup.py --docker         # Docker without prompt
    python setup.py --skip-checks    # Skip dependency checks (use existing env)
    python setup.py --help           # Show this help
"""

import argparse
import os
import platform
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

# ─────────────────────────────────────────────────────────────────────────────
# Constants
# ─────────────────────────────────────────────────────────────────────────────

PROJECT_ROOT = Path(__file__).parent.resolve()
REQUIREMENTS_FILE = PROJECT_ROOT / "requirements.txt"
ENV_FILE = PROJECT_ROOT / ".env"
ENV_EXAMPLE_FILE = PROJECT_ROOT / ".env.example"
DOCKER_COMPOSE_FILE = PROJECT_ROOT / "docker-compose.yml"

REQUIRED_DISCORD = {"DISCORD_TOKEN"}
OPTIONAL_REDDIT = {"REDDIT_CLIENT_ID", "REDDIT_CLIENT_SECRET"}
ALL_CREDENTIALS = REQUIRED_DISCORD | OPTIONAL_REDDIT

MIN_PYTHON_VERSION = (3, 11)

PYTHON_INSTALL_URLS = {
    "windows": "https://www.python.org/downloads/",
    "linux": "https://docs.python.org/3/using/unix.html",
    "darwin": "https://www.python.org/downloads/macos/",
}


# ─────────────────────────────────────────────────────────────────────────────
# Styling
# ─────────────────────────────────────────────────────────────────────────────

class Colors:
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    RESET = "\033[0m"


def style(text: str, *styles: str) -> str:
    return "".join(styles) + text + Colors.RESET


def ok(text: str) -> str:
    return style(f"  ✔  {text}", Colors.GREEN)


def warn(text: str) -> str:
    return style(f"  ⚠  {text}", Colors.YELLOW)


def err(text: str) -> str:
    return style(f"  ✖  {text}", Colors.RED)


def info(text: str) -> str:
    return style(f"  ℹ  {text}", Colors.BLUE)


def header(text: str) -> str:
    return style(f"\n{'=' * 56}\n  {text}\n{'=' * 56}", Colors.BOLD + Colors.CYAN)


def subheader(text: str) -> str:
    return style(f"\n  {text}", Colors.BOLD)


def step(num: int, text: str) -> str:
    return style(f"\n[{num}] ", Colors.MAGENTA) + style(text, Colors.BOLD)


def print_box(text: str, width: int = 58):
    lines = textwrap.wrap(text, width=width - 4)
    print(style("  +" + "-" * (width - 2) + "+", Colors.DIM))
    for line in lines:
        print(style("  │ ", Colors.DIM) + line.ljust(width - 4) + style(" │", Colors.DIM))
    print(style("  +" + "-" * (width - 2) + "+", Colors.DIM))


# ─────────────────────────────────────────────────────────────────────────────
# Input helpers
# ─────────────────────────────────────────────────────────────────────────────

def prompt_yes_no(question: str, default: bool = True) -> bool:
    suffix = "[Y/n]" if default else "[y/N]"
    while True:
        response = input(f"  {question} {suffix}: ").strip().lower()
        if not response:
            return default
        if response in ("y", "yes"):
            return True
        if response in ("n", "no"):
            return False
        print(err("Please answer 'yes' or 'no'."))


def prompt_choice(question: str, options: list[str], default: int = 0) -> int:
    print(f"  {question}:")
    for i, opt in enumerate(options, 1):
        marker = " ← default" if i == default + 1 else ""
        print(f"    [{i}] {opt}{marker}")
    while True:
        try:
            response = input(f"  Choice [{default + 1}]: ").strip()
            if not response:
                return default
            idx = int(response) - 1
            if 0 <= idx < len(options):
                return idx
            print(err(f"Enter a number between 1 and {len(options)}."))
        except ValueError:
            print(err("Enter a valid number."))


def prompt_credential(var_name: str, example: str = "") -> str:
    prompt = f"  Enter {style(var_name, Colors.BOLD)}"
    if example:
        prompt += f" {style(f'(e.g. {example})', Colors.DIM)}"
    prompt += ": "
    value = input(prompt).strip()
    return value


def mask_credential(value: str) -> str:
    if len(value) <= 4:
        return "*" * len(value)
    return value[:2] + "*" * (len(value) - 4) + value[-2:]


# ─────────────────────────────────────────────────────────────────────────────
# System detection
# ─────────────────────────────────────────────────────────────────────────────

def get_system() -> str:
    return platform.system().lower()


def is_windows() -> bool:
    return get_system() == "windows"


def is_linux() -> bool:
    return get_system() == "linux"


def is_macos() -> bool:
    return get_system() == "darwin"


# ─────────────────────────────────────────────────────────────────────────────
# Python checks
# ─────────────────────────────────────────────────────────────────────────────

def get_python_version() -> tuple[int, int, int] | None:
    try:
        result = subprocess.run(
            [sys.executable, "--version"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        output = result.stdout.strip() or result.stderr.strip()
        if "Python" in output:
            parts = output.split()[1].split(".")
            return (int(parts[0]), int(parts[1]), int(parts[2]) if len(parts) > 2 else 0)
    except Exception:
        pass
    return None


def find_python_executables() -> list[tuple[str, str]]:
    candidates = ["python", "python3", "py"]
    if is_windows():
        candidates = ["python", "py", "python3"]
        # Check common installation paths
        import pathlib
        for ver in ["3.14", "3.13", "3.12", "3.11"]:
            program_files = os.environ.get("ProgramFiles", "C:\\Program Files")
            path = Path(program_files) / "Python" / ver / "python.exe"
            if path.exists():
                candidates.insert(0, str(path))
    found = []
    for candidate in candidates:
        try:
            result = subprocess.run(
                [candidate, "--version"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            output = result.stdout.strip() or result.stderr.strip()
            if "Python" in output:
                found.append((candidate, output.strip()))
        except Exception:
            pass
    return found


def check_python_installed() -> bool:
    version = get_python_version()
    if version is None:
        return False
    if version < MIN_PYTHON_VERSION:
        print(warn(f"Python {version[0]}.{version[1]} detected, but {'.'.join(map(str, MIN_PYTHON_VERSION))}+ is required."))
        return False
    return True


# ─────────────────────────────────────────────────────────────────────────────
# Credential handling
# ─────────────────────────────────────────────────────────────────────────────

def load_env_file(path: Path) -> dict[str, str]:
    env = {}
    if not path.exists():
        return env
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" in line:
            key, value = line.split("=", 1)
            env[key.strip()] = value.strip().strip('"').strip("'")
    return env


def save_env_file(path: Path, env: dict[str, str]):
    lines = []
    if path.exists():
        lines = path.read_text().splitlines()
    else:
        lines = [
            "# Project Sphinx - Environment Variables",
            "# Generated by setup.py",
            "# Edit these values or run setup.py again to update them.",
            "",
        ]

    existing_keys = {line.split("=", 1)[0].strip() for line in lines if "=" in line and not line.strip().startswith("#")}

    for key, value in env.items():
        if key in existing_keys:
            for i, line in enumerate(lines):
                if line.startswith(f"{key}="):
                    lines[i] = f"{key}={value}"
                    break
        else:
            lines.append(f"{key}={value}")

    path.write_text("\n".join(lines) + "\n")


def check_missing_credentials() -> tuple[dict[str, str], dict[str, bool]]:
    env = load_env_file(ENV_FILE)
    found = {}
    missing_required = False

    for key in ALL_CREDENTIALS:
        value = env.get(key, "")
        if value:
            found[key] = mask_credential(value)
        else:
            found[key] = None
            if key in REQUIRED_DISCORD:
                missing_required = True

    return found, {"missing_required": missing_required}


def interactive_credential_setup(current_env: dict[str, str | None]) -> dict[str, str]:
    print(header("Credential Setup"))
    print_box(
        "Credentials are stored in .env and never committed to git.\n"
        "If you skip optional credentials, their features will be disabled.",
        width=58,
    )

    new_env = {}

    print(subheader("Required"))
    token = prompt_credential("DISCORD_TOKEN")
    while not token:
        print(err("DISCORD_TOKEN is required to run the bot."))
        token = prompt_credential("DISCORD_TOKEN")
    new_env["DISCORD_TOKEN"] = token

    print(subheader("Optional (Reddit commands)"))
    reddit_id = prompt_credential("REDDIT_CLIENT_ID", "abcde12345")
    reddit_secret = prompt_credential("REDDIT_CLIENT_SECRET", "your_secret_here")
    if reddit_id:
        new_env["REDDIT_CLIENT_ID"] = reddit_id
    if reddit_secret:
        new_env["REDDIT_CLIENT_SECRET"] = reddit_secret

    return new_env


def apply_credential_updates(new_creds: dict[str, str]):
    env = load_env_file(ENV_FILE)
    env.update(new_creds)
    save_env_file(ENV_FILE, env)

    enabled = [k for k in new_creds if k in ALL_CREDENTIALS]
    disabled = []
    if "REDDIT_CLIENT_ID" not in enabled:
        disabled.append("Reddit commands")
    if "DISCORD_TOKEN" not in enabled:
        disabled.append("Discord bot (required)")

    for key in enabled:
        print(ok(f"  {key} configured"))
    for feature in disabled:
        print(warn(f"  {feature} will be disabled"))


# ─────────────────────────────────────────────────────────────────────────────
# Environment selection
# ─────────────────────────────────────────────────────────────────────────────

def detect_docker_available() -> bool:
    if is_windows():
        result = subprocess.run(["docker", "--version"], capture_output=True, timeout=10)
        return result.returncode == 0
    else:
        result = subprocess.run(["docker", "--version"], capture_output=True, timeout=10)
        return result.returncode == 0


def detect_venv_exists() -> bool:
    venv_path = PROJECT_ROOT / ".venv"
    if is_windows():
        return (venv_path / "Scripts" / "python.exe").exists()
    else:
        return (venv_path / "bin" / "python").exists()


def select_environment(docker_available: bool) -> str:
    options = ["Bare Metal (native Python)"]
    if docker_available:
        options.append("Docker (containerized)")
    options.append("Quit")

    print(header("Environment Selection"))
    print(f"  Detected: {style(sys.executable, Colors.DIM)}")
    print(f"  Python:   {style('.'.join(map(str, get_python_version() or (0, 0))), Colors.DIM)}")
    if docker_available:
        print(f"  Docker:   {style('available', Colors.GREEN)}")
    else:
        print(f"  Docker:   {style('not found', Colors.DIM)}")

    idx = prompt_choice("Select installation environment", options)
    return options[idx]


# ─────────────────────────────────────────────────────────────────────────────
# Dependency installation
# ─────────────────────────────────────────────────────────────────────────────

def install_dependencies_bare_metal(python_cmd: str):
    print(header("Installing Dependencies"))
    print(f"  Using: {python_cmd}")

    # Determine venv Python executable
    venv_path = PROJECT_ROOT / ".venv"
    if is_windows():
        venv_python = venv_path / "Scripts" / "python.exe"
        venv_python_exe = str(venv_python)
    else:
        venv_python = venv_path / "bin" / "python"
        venv_python_exe = str(venv_python)

    # Check if venv is valid (matches current Python version)
    venv_valid = venv_python.exists()
    if venv_valid:
        try:
            result = subprocess.run(
                [venv_python_exe, "--version"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            output = result.stdout.strip() or result.stderr.strip()
            if "Python" in output:
                parts = output.split()[1].split(".")
                venv_version = (int(parts[0]), int(parts[1]), int(parts[2]) if len(parts) > 2 else 0)
                current_version = get_python_version() or (0, 0, 0)
                if venv_version != current_version:
                    print(warn(f"Virtual environment was created with Python {venv_version[0]}.{venv_version[1]}, but current is {current_version[0]}.{current_version[1]}. Recreating..."))
                    venv_valid = False
        except Exception:
            venv_valid = False

    # Recreate venv if needed
    if not venv_valid:
        if venv_path.exists():
            print(info("Removing old virtual environment..."))
            shutil.rmtree(venv_path)

        print(info("Creating virtual environment..."))
        try:
            subprocess.run([python_cmd, "-m", "venv", str(venv_path)], check=True, timeout=120)
            print(ok("Virtual environment created"))
        except subprocess.CalledProcessError:
            print(err("Failed to create virtual environment."))
            raise
    else:
        print(ok("Virtual environment already exists"))

    # Upgrade pip using -m pip (more reliable than pip.exe)
    print(info("Upgrading pip..."))
    try:
        subprocess.run([venv_python_exe, "-m", "pip", "install", "--upgrade", "pip"], check=True, timeout=120)
        print(ok("pip upgraded"))
    except subprocess.CalledProcessError:
        print(warn("pip upgrade failed, continuing anyway..."))

    # Install requirements
    if REQUIREMENTS_FILE.exists():
        print(info(f"Installing from {REQUIREMENTS_FILE.name}..."))
        subprocess.run(
            [venv_python_exe, "-m", "pip", "install", "-r", str(REQUIREMENTS_FILE)],
            check=True,
            timeout=300,
        )
        print(ok("Dependencies installed"))
    else:
        print(warn(f"{REQUIREMENTS_FILE.name} not found, skipping pip install"))

    return venv_python_exe


def install_dependencies_docker():
    print(header("Building Docker Image"))
    print(info("Running docker compose build..."))
    try:
        subprocess.run(["docker", "compose", "build"], cwd=PROJECT_ROOT, check=True, timeout=600)
        print(ok("Docker image built successfully"))
    except subprocess.CalledProcessError:
        print(err("Docker build failed."))
        raise


# ─────────────────────────────────────────────────────────────────────────────
# Launcher
# ─────────────────────────────────────────────────────────────────────────────

def launch_bare_metal(python_exe: str):
    print(header("Launching Project Sphinx"))
    print(f"  Running: {python_exe}")
    print(f"  Command: {python_exe} main.py")
    print()
    print(style("  Press Ctrl+C to stop the bot.", Colors.DIM))
    print()

    try:
        subprocess.run([python_exe, "-u", "main.py"], cwd=PROJECT_ROOT)
    except KeyboardInterrupt:
        print(style("\n  Bot stopped by user.", Colors.DIM))
    except Exception as e:
        print(err(f"Failed to launch: {e}"))
        raise


def launch_docker():
    print(header("Launching Project Sphinx (Docker)"))
    print(info("Running docker compose up..."))
    print()
    print(style("  Press Ctrl+C to stop the bot.", Colors.DIM))
    print()

    try:
        subprocess.run(["docker", "compose", "up", "--remove-orphans"], cwd=PROJECT_ROOT)
    except KeyboardInterrupt:
        print(style("\n  Bot stopped by user.", Colors.DIM))
        # Cleanup docker compose
        subprocess.run(["docker", "compose", "down"], cwd=PROJECT_ROOT, timeout=30)
    except Exception as e:
        print(err(f"Failed to launch Docker: {e}"))
        raise


# ─────────────────────────────────────────────────────────────────────────────
# Step runners
# ─────────────────────────────────────────────────────────────────────────────

def step_1_python_check() -> tuple[bool, str | None]:
    print(step(1, "Checking Python Installation"))

    if check_python_installed():
        print(ok(f"Python {'.'.join(map(str, get_python_version()))} is installed"))
        return True, sys.executable

    print(warn("Python is not installed or version is too old."))

    install_url = PYTHON_INSTALL_URLS.get(get_system(), PYTHON_INSTALL_URLS["linux"])
    print(f"  Download Python {'.'.join(map(str, MIN_PYTHON_VERSION))}: {install_url}")

    found = find_python_executables()
    if found:
        print(f"  Other Python installations found:")
        for cmd, ver in found:
            print(f"    {cmd} → {ver}")

    if is_windows():
        print(f"\n  Run: {style('py -3.12 -m venv .venv', Colors.CYAN)}")
        print(f"  Then: {style('.venv\\Scripts\\python.exe main.py', Colors.CYAN)}")
    else:
        print(f"\n  Run: {style('python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt', Colors.CYAN)}")

    return False, None


def step_2_credentials() -> tuple[bool, dict[str, str]]:
    print(step(2, "Checking Credentials"))
    current, status = check_missing_credentials()

    if not status["missing_required"]:
        print(ok("Required credentials are configured"))
        for key, masked in current.items():
            if masked:
                print(f"    {key}: {masked}")
        return True, {}

    print(warn("Some required credentials are missing"))

    if not prompt_yes_no("Do you want to configure credentials now"):
        print(info("Skipping credential setup. The bot may not start without DISCORD_TOKEN."))
        return False, {}

    new_creds = interactive_credential_setup(current)
    apply_credential_updates(new_creds)
    return True, new_creds


def step_3_dependencies(env_type: str):
    print(step(3, f"Installing Dependencies ({env_type})"))

    if env_type == "Bare Metal":
        python_exe = install_dependencies_bare_metal(sys.executable)
        return python_exe
    else:
        install_dependencies_docker()
        return None


def step_4_launch(env_type: str, python_exe: str | None):
    print(step(4, "Launching Bot"))
    print(f"  Environment: {env_type}")

    if not prompt_yes_no("Start the bot now"):
        print(info("Launch skipped. Run the bot manually later."))
        return

    if env_type == "Bare Metal" and python_exe:
        launch_bare_metal(python_exe)
    else:
        launch_docker()


# ─────────────────────────────────────────────────────────────────────────────
# Wizard
# ─────────────────────────────────────────────────────────────────────────────

def run_wizard(args: argparse.Namespace):
    print()
    print(style("  ╔══════════════════════════════════════════════════╗", Colors.BOLD + Colors.CYAN))
    print(style("  ║          Project Sphinx - Setup Wizard           ║", Colors.BOLD + Colors.CYAN))
    print(style("  ╚══════════════════════════════════════════════════╝", Colors.BOLD + Colors.CYAN))
    print(f"  {style('Detected:', Colors.DIM)} {get_system().capitalize()}")
    print(f"  {style('Python:', Colors.DIM)} {'.'.join(map(str, get_python_version() or (0, 0)))}")
    print(f"  {style('Docker:', Colors.DIM)} {'available' if args.docker else 'not available'}")
    print()

    # Step 1: Python check
    python_ok, python_cmd = step_1_python_check()
    if not python_ok:
        print(err("Python is required. Please install it and run setup.py again."))
        return

    # Step 2: Credentials
    creds_ok, _ = step_2_credentials()
    if not creds_ok:
        print(warn("Missing required credentials. Setup complete but bot may fail to start."))

    # Step 3: Environment selection
    print(step(3, "Selecting Environment"))
    docker_available = detect_docker_available()
    env_choice = select_environment(docker_available)

    if env_choice == "Quit":
        print(info("Setup cancelled."))
        return

    env_type = "Bare Metal" if "Bare Metal" in env_choice else "Docker"

    # Step 4: Dependencies
    python_exe = step_3_dependencies(env_type)

    # Step 5: Launch
    step_4_launch(env_type, python_exe)


# ─────────────────────────────────────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Project Sphinx Setup & Launcher",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent("""\
            Examples:
              python setup.py                  # Interactive setup
              python setup.py --bare-metal     # Bare-metal, skip prompts
              python setup.py --docker         # Docker, skip prompts
              python setup.py --quick          # Quick launch (skip checks)
        """),
    )
    parser.add_argument("--bare-metal", action="store_true", help="Force bare-metal mode")
    parser.add_argument("--docker", action="store_true", help="Force Docker mode")
    parser.add_argument("--quick", action="store_true", help="Skip checks, launch directly")
    parser.add_argument("--skip-checks", action="store_true", help="Skip dependency checks")
    args = parser.parse_args()

    if args.quick:
        args.skip_checks = True

    if args.skip_checks:
        python_ok, python_cmd = True, sys.executable
        env_type = "Docker" if args.docker else "Bare Metal"
        python_exe = None

        if env_type == "Bare Metal":
            venv_path = PROJECT_ROOT / ".venv"
            if is_windows():
                python_exe = str(venv_path / "Scripts" / "python.exe")
            else:
                python_exe = str(venv_path / "bin" / "python")

            if not Path(python_exe).exists():
                print(err(f"Virtual environment not found at {venv_path}"))
                print(info("Run setup.py without --skip-checks first."))
                return

        if env_type == "Docker":
            if not detect_docker_available():
                print(err("Docker is not available."))
                return

        print(info(f"Quick launching ({env_type})..."))
        if env_type == "Bare Metal":
            launch_bare_metal(python_exe)
        else:
            launch_docker()
        return

    if args.bare_metal and args.docker:
        print(err("Cannot use both --bare-metal and --docker at the same time."))
        return

    if not args.bare_metal and not args.docker:
        run_wizard(args)
        return

    # Non-interactive mode
    env_type = "Docker" if args.docker else "Bare Metal"
    print(info(f"Running in {env_type} mode..."))

    python_ok, python_cmd = step_1_python_check()
    if not python_ok:
        return

    _, new_creds = step_2_credentials()
    if new_creds:
        apply_credential_updates(new_creds)

    python_exe = step_3_dependencies(env_type)
    step_4_launch(env_type, python_exe)


if __name__ == "__main__":
    main()

# Project Sphinx

> A general-purpose Discord bot with member welcome cards, Reddit content fetching, rotating presence, and auto-update — built on `discord.py` with a clean cog + register architecture. Supports bare-metal, Docker, and Kubernetes deployment.

---

## Table of Contents

1. [Features](#features)
2. [Architecture](#architecture)
3. [Tech Stack](#tech-stack)
4. [Project Structure](#project-structure)
5. [Prerequisites](#prerequisites)
6. [Configuration](#configuration)
7. [Quick Start](#quick-start)
8. [Running Locally](#running-locally)
9. [Running with Docker](#running-with-docker)
10. [Running with Kubernetes](#running-with-kubernetes)
11. [Commands](#commands)
12. [Cogs Overview](#cogs-overview)
13. [Administration](#administration)
14. [Testing](#testing)
15. [Troubleshooting](#troubleshooting)

---

## Features

| Feature | Description |
|---|---|
| **Welcome Cards** | Generates custom PNG member cards with themeable colors, posted to the guild's system channel on member join. |
| **Reddit Integration** | Slash commands for random memes, cat pictures, and posts from any subreddit via `asyncpraw`. |
| **Member Banners** | `/get_banner` retrieves a user's global or server-specific profile banner. |
| **Rotating Presence** | Status text cycles through `config/activities.json` entries every 5 minutes. |
| **Bot Administration** | Admin-only commands: `/shutdown`, `/restart`, `/set_prefix`, `/test_join`. |
| **Auto `.env` Generation** | Creates `.env` on first run and prompts for missing credentials. |
| **Auto Dependency Updates** | Checks PyPI for newer packages on startup (when `AUTO_UPDATE = True`). |
| **Hot-Swappable Cogs** | Drop a `.py` file into `cogs/` or `registers/` — auto-loaded on next boot. |

---

## Architecture

```
main.py
├── validate_dependencies()          # Requirements.txt validator
├── check_and_update_packages()    # Auto-update from PyPI
├── Load prefix from config/bot_config.json
├── Build commands.Bot (intents.members = True)
├── load_cogs()
│   ├── cogs/*.py                  # Event listeners & utility cogs
│   └── registers/*.py            # Slash-command registries
└── bot.start(DISCORD_TOKEN)
    └── on_ready → bot.tree.sync() # Sync commands to Discord

Key utilities:
├── utils/credentials/credentials_handler.py  # DISCORD_TOKEN / REDDIT_* env vars
└── utils/admins_handler.py                 # config/administrators.json gate
```

The bot uses a hybrid command model: `commands.Bot` for legacy prefix commands (`;hello`, `;chat`) and `app_commands` for Discord slash commands. Both coexist; the slash tree syncs globally on `on_ready`.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Discord API | [`discord.py`](https://discordpy.readthedocs.io/) ≥ 2.6.4 |
| Reddit API | [`asyncpraw`](https://asyncpraw.readthedocs.io/) 7.8.0 |
| Image Rendering | [`easy-pil`](https://github.com/shahriyardx/easy-pil) ≥ 0.6.1 + [`Pillow`](https://pillow.readthedocs.io/) ≥ 12.2.0 |
| Config / Secrets | `python-dotenv` 1.0.1, JSON config files |
| Auto-Update | Custom `utils/package_updater.py` (PyPI-based) |
| Container | Docker (`python:3.14-slim-bookworm`) + `docker compose` |
| Orchestration | Kubernetes manifests under `k8s/` |
| CI/CD | GitHub Actions (`.github/workflows/`) |
| Runtime | Python 3.11+ |

---

## Project Structure

```
Project_Sphinx/
├── main.py                        # Entry point — boots bot, validates deps, syncs slash tree
├── requirements.txt               # Pinned Python dependencies
├── Dockerfile                     # python:3.14-slim-bookworm, non-root user
├── docker-compose.yml             # Compose service definition
├── setup.py                       # Plug-and-play setup & launcher
├── test_offline.py                # AST-based offline smoke tests
│
├── .github/workflows/
│   └── deploy-k8s.yml            # CI/CD: build image + kubectl rollout
│
├── k8s/                          # Kubernetes manifests
│   ├── README.md                  # Full K8s deployment guide
│   ├── namespace.yaml             # sphinx-bot namespace
│   ├── configmap.yaml            # Non-sensitive config
│   ├── bot-configmap.yaml        # Bot JSON configs
│   ├── secret.yaml               # Credentials template
│   ├── deployment.yaml           # Deployment + HPA
│   ├── service.yaml              # ClusterIP + PDB
│   └── ingress.yaml              # Optional HTTP ingress
│
├── cogs/                         # Auto-loaded event/listener cogs
│   ├── basic.py                  # /ping, prefix commands
│   ├── member_join.py            # Welcome card on member join
│   ├── reddit.py                 # Shared asyncpraw instance
│   └── status_and_activities.py  # Rotating presence
│
├── registers/                     # Auto-loaded slash-command registries
│   ├── kernel_command_register.py   # /shutdown, /restart, /set_prefix, /test_join
│   ├── member_command_register.py   # /get_banner, /my_card
│   └── reddit_command_register.py   # /meme, /cat, /random_post
│
├── commands/
│   ├── slash_commands/           # One subfolder per command group
│   │   ├── kernel/              # Admin commands
│   │   ├── member/              # Member commands
│   │   └── reddit/              # Reddit commands
│   └── prefix_commands/         # Legacy prefix command base
│
├── utils/
│   ├── package_updater.py        # Auto-check & update from PyPI
│   ├── admins_handler.py         # Admin ID validation
│   ├── card_theme_handler.py     # Card theme loader
│   ├── member_card_factory.py    # easy-pil card renderer
│   ├── get_banner_handler.py     # Banner URL resolver
│   ├── get_reddit_post_handler.py # Reddit fetch + embed
│   ├── text_handler.py
│   ├── exceptions.py
│   ├── credentials/              # Credential management
│   │   ├── credentials_handler.py
│   │   ├── env_handler.py
│   │   └── dependency_handler.py
│   └── errors/
│       └── error_handler.py      # @error_wrapper decorator
│
└── config/
    ├── bot_config.json           # Command prefix
    ├── administrators.json       # Admin user IDs
    ├── activities.json           # Rotating presence entries
    ├── card_themes.json          # Member card themes
    └── errors.json               # Exception → message map
```

---

## Prerequisites

| Requirement | Details |
|---|---|
| **Python 3.11+** | The project requires Python 3.11 or newer. |
| **Discord Bot Token** | Create at [Discord Developer Portal](https://discord.com/developers/applications). Enable **Server Members Intent** and **Message Content Intent** under *Bot → Privileged Gateway Intents*. |
| **Reddit App** *(optional)* | Create at [Reddit Apps](https://www.reddit.com/prefs/apps) (script-type). Only `client_id` and `client_secret` needed. |
| **Docker + Docker Compose** | Required for containerized deployment. |
| **kubectl + K8s Cluster** | Required for Kubernetes deployment. |
| **py Launcher** *(Windows)* | Optional, for fetching specific Python versions. |

---

## Configuration

### Environment Variables

Create `.env` at the project root. The bot auto-generates it on first run if missing.

```ini
# Required
DISCORD_TOKEN=your-bot-token-here

# Optional (Reddit commands)
REDDIT_CLIENT_ID=your-reddit-client-id
REDDIT_CLIENT_SECRET=your-reddit-client-secret
```

> `.env` and `.env.prod` are gitignored and never committed.

### Config Files

| File | Purpose | Key Setting |
|---|---|---|
| `config/bot_config.json` | Command prefix | `{"prefix": ";"}` |
| `config/administrators.json` | Bot admin user IDs | `"master": {"userid": "...", "username": "..."}` |
| `config/activities.json` | Rotating status entries | `[{"type": "listening", "name": "DOOM"}]` |
| `config/card_themes.json` | Member card palettes | Shipped: `default`, `dark`, `gundam` |
| `config/errors.json` | Exception → friendly message map | Class name → user message |

### Auto-Update

In `utils/credentials/dependency_handler.py`:

```python
AUTO_UPDATE = True  # Set to False to disable
```

When enabled, the bot checks PyPI for newer package versions on every startup.

---

## Quick Start

```bash
# 1. Clone the repository
git clone <your-repo-url>
cd Project_Sphinx

# 2. Run the setup wizard (recommended)
python setup.py

# 3. Follow the prompts to configure credentials and select your environment
```

The `setup.py` wizard handles Python checks, credential setup, dependency installation, and bot launch automatically.

---

## Running Locally

### Using `setup.py` (Recommended)

```bash
python setup.py
```

The wizard will:

1. Check Python version
2. Set up credentials (Discord token required, Reddit optional)
3. Select environment (bare-metal or Docker)
4. Install dependencies
5. Launch the bot

For quick launch after initial setup:

```bash
python setup.py --quick --bare-metal   # Use existing venv
python setup.py --quick --docker       # Use Docker
```

### Manual Setup

**Windows:**

```powershell
cd h:\Projects\Dev\Discord-bot\Project_Sphinx
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -u main.py
```

**Linux / macOS:**

```bash
cd Project_Sphinx
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
python -u main.py
```

### First Launch Output

```
All dependencies are satisfied!

========================================
Auto-update check starting...
========================================
Checking for package updates...
Found 2 package(s) with updates available:
  - easy-pil: 0.4.0 -> 0.6.1
  - pillow: 10.4.0 -> 12.2.0
========================================
Update complete!
========================================

.env found, checking for missing variables...
Prefix loaded: ;
Waking Sphinx up...
Basic cog is ready!
MemberJoin cog is ready!
Reddit cog is ready!
StatusAndActivity cog is ready!
Kernel command register is ready!
Member command register cog is ready!
Reddit command register cog is ready!
Sphinx is ready!
========================================
Sphinx is going to do something...
Activity set to: listening DOOM
Synced 10 commands!
```

Stop with `Ctrl+C`.

---

## Running with Docker

### Using `setup.py`

```bash
python setup.py --docker
```

The wizard will build the image and launch the container.

### Manual Docker Commands

```bash
# Build the image
docker compose build

# Run in foreground (see logs)
docker compose up

# Run in background
docker compose up -d

# Stop
docker compose down
```

### Container Details

| Setting | Value |
|---|---|
| Image | `python:3.14-slim-bookworm` |
| User | Non-root (`sphinx`) |
| Working Directory | `/projects/Sphinx` |
| Entrypoint | `python main.py` |
| Port | 5000 (FastAPI chat bridge on 3147) |

---

## Running with Kubernetes

See [`k8s/README.md`](k8s/README.md) for the full guide.

```bash
# 1. Build and push your Docker image
docker build -t ghcr.io/YOUR_USERNAME/project-sphinx:latest .
docker push ghcr.io/YOUR_USERNAME/project-sphinx:latest

# 2. Update image in k8s/deployment.yaml

# 3. Create secrets (fill in real values)
kubectl create secret generic sphinx-secrets \
  --namespace=sphinx-bot \
  --from-literal=DISCORD_TOKEN="your-token" \
  --from-literal=REDDIT_CLIENT_ID="your-client-id" \
  --from-literal=REDDIT_CLIENT_SECRET="your-client-secret"

# 4. Apply manifests
kubectl apply -f k8s/

# 5. Watch pods
kubectl get pods -n sphinx-bot -w

# 6. View logs
kubectl logs -n sphinx-bot -l app=sphinx -f
```

### K8s Files

| File | Purpose |
|---|---|
| `namespace.yaml` | Dedicated `sphinx-bot` namespace |
| `configmap.yaml` | Prefix, status interval |
| `bot-configmap.yaml` | Admin IDs, activities, themes |
| `secret.yaml` | Credentials template |
| `deployment.yaml` | Workload + HPA |
| `service.yaml` | ClusterIP + PodDisruptionBudget |
| `ingress.yaml` | Optional HTTP ingress |

---

## Commands

### Slash Commands

All slash commands sync **globally** on startup. Discord may take up to an hour to propagate new global commands.

| Command | Description | Auth |
|---|:---:|:---:|
| `/ping` | Bot gateway latency in ms | everyone |
| `/meme` | Random post from `r/memes` | everyone |
| `/cat` | Random post from `r/cat`, `r/cats`, `r/CatsBeingCats`, `r/Catmemes` | everyone |
| `/random_post sub:<name>` | Random post from any subreddit | everyone |
| `/get_banner member:<@user> scope:<global\|server>` | User's profile banner | everyone |
| `/my_card theme:<name> [member:<@user>]` | Rendered member card PNG | everyone |
| `/shutdown` | Close bot connection | **admin** |
| `/restart` | Spawn fresh `python main.py` process | **admin** |
| `/set_prefix prefix:<char>` | Change command prefix (single char) | **admin** |
| `/test_join [member:<@user>]` | Simulate member join event | **admin** |

### Prefix Commands

Legacy commands using `;` prefix (configurable via `/set_prefix`).

| Command | Aliases | Description |
|---|---|---|
| `;hello` | `;hi`, `;hey` | Greeting message |
| `;chat <query>` | — | Forward to FastAPI reasoning service on `:3147` |
| `;porn` | — | Easter egg |

---

## Cogs Overview

| Cog | File | Responsibility |
|---|---|---|
| `Basic` | `cogs/basic.py` | Prefix commands, `/ping` |
| `MemberJoin` | `cogs/member_join.py` | Welcome card generation on `on_member_join` |
| `Reddit` | `cogs/reddit.py` | Shared `asyncpraw.Reddit` instance |
| `StatusAndActivity` | `cogs/status_and_activities.py` | Rotating presence via `@tasks.loop(seconds=300)` |
| `KernelCommandRegister` | `registers/kernel_command_register.py` | Admin commands wiring |
| `MemberCommandRegister` | `registers/member_command_register.py` | `/get_banner`, `/my_card` wiring |
| `RedditCommandRegister` | `registers/reddit_command_register.py` | Reddit commands wiring |

To add a new cog, drop a `.py` file with `async def setup(bot)` into the appropriate folder — it loads automatically.

---

## Administration

Admins are loaded from `config/administrators.json` at runtime. Check: `utils/admins_handler.is_admin(interaction)`.

**To add an admin:**

1. Edit `config/administrators.json`:

   ```json
   "alice": { "userid": "123456789012345678", "username": "Alice" }
   ```

2. Restart the bot (`/restart` or restart the process).

**Under Kubernetes:**

```bash
kubectl apply -f k8s/bot-configmap.yaml
kubectl rollout restart deployment/sphinx-bot -n sphinx-bot
```

---

## Testing

**Offline smoke test** (no network, no `discord.py` required):

```bash
python test_offline.py
```

Uses `ast.parse` to syntax-check main entry point, image rendering modules, and the activities cog.

**Live validation:**

```bash
python -u main.py
```

**Manual package update check:**

```bash
python utils/package_updater.py --update
```

---

## Troubleshooting

| Symptom | Cause | Solution |
|---|---|---|
| `ModuleNotFoundError: No module named 'audioop'` | `discord.py` < 2.6.4 on Python 3.14 | Run `python setup.py` to reinstall dependencies |
| Dependency conflict | Wrong package versions | Run `python setup.py` to install correct versions |
| `DISCORD_TOKEN not found` | `.env` created but empty | Run `python setup.py` to configure credentials |
| Slash commands not appearing | Global sync delay (up to 1 hour) | Use guild-scoped sync for testing: `bot.tree.sync(guild=discord.Object(id=...))` |
| Welcome card never shows | No system channel set or missing intent | Set system channel in *Server Settings → Overview*; enable **Server Members Intent** in Discord developer portal |
| `;chat` fails | FastAPI service not running on `:3147` | Start the chat-bridge service or remove the `;chat` command |
| Reddit commands fail | Missing or invalid credentials | Verify `REDDIT_CLIENT_ID` / `REDDIT_CLIENT_SECRET` in `.env` |
| Docker build fails | Docker not running | Install Docker Desktop and ensure it's running |

---

## License

No license declared. Source is *all rights reserved* by the project owner until one is added.

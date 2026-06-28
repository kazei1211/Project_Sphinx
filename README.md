# Project Sphinx

> A general-purpose Discord bot with member welcome cards, Reddit content fetching, rotating presence, and auto-update — built on `discord.py` with a clean cog + register architecture. Supports Docker and Kubernetes deployment.

---

## Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Configuration](#configuration)
- [Running Locally](#running-locally)
- [Running with Docker](#running-with-docker)
- [Running with Kubernetes](#running-with-kubernetes)
- [Slash Commands](#slash-commands)
- [Prefix Commands](#prefix-commands)
- [Cogs Overview](#cogs-overview)
- [Administration](#administration)
- [Testing](#testing)
- [Troubleshooting](#troubleshooting)

---

## Features

- **Welcome cards** — Generates a custom PNG member card (with themeable colors) and posts it to the guild's system channel whenever a new member joins. The same render is used by the `/my_card` slash command.
- **Reddit content** — Slash commands to fetch random memes, random cat pictures, and random posts from any user-supplied subreddit via the Reddit API (`asyncpraw`).
- **Member banners** — `/get_banner` retrieves a user's global or server-specific profile banner.
- **Rotating presence** — The bot's status text cycles through entries in `config/activities.json` every 5 minutes (e.g., "listening to DOOM", "watching Memes").
- **Bot administration** — Admin-only slash commands to shut down, restart, change the prefix, and simulate a member-join event for testing.
- **Auto `.env` generation** — On first run, the bot creates `.env` from `credentials_handler.py` and prompts for missing values.
- **Auto dependency updates** — Automatically checks PyPI for newer package versions on startup and updates if `AUTO_UPDATE = True` in `dependency_handler.py`.
- **Hot-swappable cogs and registers** — Drop a `.py` file into `cogs/` or `registers/` and it is auto-loaded on the next boot.

---

## Architecture

```
main.py
  └─ validate_dependencies()          (requirements.txt validator)
  └─ check_and_update_packages()       (auto-update from PyPI)
  └─ loads prefix from config/bot_config.json
  └─ builds commands.Bot (intents.members = True)
  └─ load_cogs():
       ├─ cogs/*.py                    (event listeners & utility cogs)
       └─ registers/*.py               (slash-command registries)
  └─ bot.start(DISCORD_TOKEN)
       └─ on_ready → bot.tree.sync()  (10 commands pushed to Discord)

utils/credentials/credentials_handler.py
  └─ ensures .env exists, loads DISCORD_TOKEN / REDDIT_CLIENT_ID / REDDIT_CLIENT_SECRET

utils/admins_handler.py
  └─ loads config/administrators.json to gate admin-only commands

config/
  ├─ bot_config.json      {"prefix": ";"}
  ├─ administrators.json  master + tester user IDs
  ├─ activities.json      list of rotating status entries
  ├─ card_themes.json     theme palette for member cards
  └─ errors.json          exception → user-facing message map
```

The bot uses a hybrid command model: `commands.Bot` for legacy `;hello`/`;chat` commands, and `app_commands` for native Discord slash commands. Both coexist; the slash tree is synced globally on `on_ready`.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Discord API | [`discord.py`](https://discordpy.readthedocs.io/) ≥ 2.6.4 |
| Reddit API | [`asyncpraw`](https://asyncpraw.readthedocs.io/) 7.8.0 |
| Image rendering | [`easy-pil`](https://github.com/shahriyardx/easy-pil) ≥ 0.6.1 on top of `Pillow` ≥ 12.2.0 |
| Config / secrets | `python-dotenv` 1.0.1, JSON config files |
| Auto-update | Custom `utils/package_updater.py` (PyPI-based) |
| HTTP client | `requests` |
| Container | Docker (`python:3.14-slim-bookworm`) + `docker compose` |
| Orchestration | Kubernetes manifests under `k8s/` |
| CI/CD | GitHub Actions (`.github/workflows/`) |
| Runtime | Python 3.11+ |

---

## Project Structure

```
Project_Sphinx/
├── main.py                              # Entry point — boots bot, validates deps, loads cogs, syncs slash tree
├── requirements.txt                      # Python dependencies
├── Dockerfile                            # python:3.14-slim-bookworm, non-root user
├── docker-compose.yml                    # Compose service definition
├── deploy.sh                             # build + run via docker (git pull + docker build)
├── update.sh                             # rebuild via docker compose with an env file
├── start.sh                              # alternate compose-based launcher
├── test_offline.py                       # AST-based offline syntax/smoke tests
│
├── .github/
│   └── workflows/
│       └── deploy-k8s.yml                # CI/CD: build + push image, kubectl rollout
│
├── k8s/                                  # Kubernetes manifests
│   ├── README.md                         # Full Kubernetes deployment guide
│   ├── namespace.yaml                    # Dedicated sphinx-bot namespace
│   ├── configmap.yaml                   # Non-sensitive config (prefix, interval)
│   ├── bot-configmap.yaml                # Bot JSON configs (admin IDs, themes, activities)
│   ├── secret.yaml                       # Credentials template (fill in real values)
│   ├── deployment.yaml                   # Deployment + HorizontalPodAutoscaler
│   ├── service.yaml                      # ClusterIP service + PodDisruptionBudget
│   └── ingress.yaml                      # Optional: HTTP ingress for metrics endpoint
│
├── cogs/                                 # Auto-loaded event/listener cogs
│   ├── basic.py                          # ping, hello, chat bridge, easter egg
│   ├── member_join.py                    # on_member_join → welcome card
│   ├── reddit.py                         # holds shared asyncpraw Reddit instance
│   └── status_and_activities.py          # @tasks.loop rotating presence
│
├── registers/                             # Auto-loaded slash-command registries
│   ├── kernel_command_register.py       # /shutdown /restart /set_prefix /test_join
│   ├── member_command_register.py       # /get_banner /my_card
│   └── reddit_command_register.py       # /meme /cat /random_post
│
├── commands/
│   ├── slash_commands/                  # One subfolder per command group
│   │   ├── kernel/   {command_base, shutdown, restart, set_prefix, test_join}.py
│   │   ├── member/   {command_base, get_banner, get_card}.py
│   │   └── reddit/   {command_base, get_meme, get_cat_pic, get_random_post}.py
│   └── prefix_commands/
│       └── command_base.py              # base for legacy prefix commands
│
├── utils/
│   ├── package_updater.py               # Auto-check & update from PyPI
│   ├── admins_handler.py                # config/administrators.json → ID list
│   ├── card_theme_handler.py            # loads config/card_themes.json
│   ├── member_card_factory.py            # easy-pil card rendering pipeline
│   ├── get_banner_handler.py             # banner URL resolution (global vs server)
│   ├── get_reddit_post_handler.py       # asyncpraw fetch + Discord embed
│   ├── text_handler.py
│   ├── exceptions.py
│   ├── credentials/
│   │   ├── credentials_handler.py        # exports DISCORD_TOKEN / REDDIT_*
│   │   ├── env_handler.py               # .env generator & validator
│   │   └── dependency_handler.py        # requirements.txt validator + auto-update trigger
│   └── errors/
│       └── error_handler.py             # @error_wrapper decorator + config/errors.json
│
├── config/
│   ├── bot_config.json                  # {"prefix": ";"}
│   ├── administrators.json              # {"master": {"userid": "...", "username": "..."}}
│   ├── activities.json                  # [{"type": "listening", "name": "DOOM"}, ...]
│   ├── card_themes.json                 # theme palettes (default, dark, gundam)
│   └── errors.json                      # exception class → friendly message
│
└── data/                                 # runtime data (if any)
```

---

## Prerequisites

- **Python 3.11+** — The project requires Python 3.11 or newer. The Dockerfile uses `python:3.14-slim-bookworm`.
- **Discord application + bot token** — Create one at <https://discord.com/developers/applications> and enable:
  - **Server Members Intent**
  - **Message Content Intent**
  under *Bot → Privileged Gateway Intents*.
- **(Optional) Reddit application** — Create at <https://www.reddit.com/prefs/apps> (script-type app). Only `client_id` and `client_secret` are needed.
- **Docker + Docker Compose** — Only required for Docker workflow.
- **kubectl + Kubernetes cluster** — Only required for Kubernetes workflow.
- **py launcher (Windows)** — For local dev on Windows to fetch a specific Python version.

---

## Configuration

### Environment Variables

Create `.env` (or `.env.prod`) at the project root. On first launch the bot auto-generates it and prompts for missing values.

```ini
# Discord
DISCORD_TOKEN=your-bot-token-here

# Reddit (script-type app)
REDDIT_CLIENT_ID=your-reddit-client-id
REDDIT_CLIENT_SECRET=your-reddit-client-secret
```

`.env` and `.env.prod` are in `.gitignore` and will not be committed.

### `config/bot_config.json`

```json
{ "prefix": ";" }
```

The default prefix is `;`. It is loaded at boot and can be changed at runtime via `/set_prefix` (single non-word character only).

### `config/administrators.json`

```json
{
  "master":   { "userid": "700715322889601064", "username": "KVZ3I" },
  "master02": { "userid": "860537248147963934", "username": "Shiromaki" },
  "tester01": { "userid": "461895747890053131", "username": "Pezzy" }
}
```

Admin-only commands: `/shutdown`, `/restart`, `/set_prefix`, `/test_join`.

### `config/activities.json`

Array of presence entries. One is picked at random every 5 minutes. Supported `type` values: `playing`, `watching`, `listening`, `streaming`, `competing`.

### `config/card_themes.json`

Palettes consumed by `MemberCardFactory`. Shipped themes: `default`, `dark`, `gundam`. Add new entries to make them available to `/my_card` autocomplete.

### Auto-Update Configuration

In `utils/credentials/dependency_handler.py`:

```python
AUTO_UPDATE = True  # Set to False to disable auto-update on startup
```

When enabled, the bot checks PyPI for newer versions of all packages in `requirements.txt` on every startup and updates them automatically.

---

## Running Locally

### Windows (using the `py` launcher)

```powershell
cd h:\Projects\Dev\Discord-bot\Project_Sphinx
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -u main.py
```

### Linux / macOS

```bash
cd Project_Sphinx
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
python -u main.py
```

On first launch:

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

Updating...
...
Update complete!
========================================

.env found, checking for missing variables...
No missing variables found in .env, continuing...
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

### Manual Update Commands

```bash
# Check for updates only
python utils/package_updater.py

# Check and update
python utils/package_updater.py --update
```

---

## Running with Docker

### `deploy.sh` — Fresh deploy with `git pull`

```bash
./deploy.sh
```

Pulls latest `main`, builds the `sphinx` image, removes the old container, and runs a new one with `--env-file .env.prod` and `--restart unless-stopped`.

### `update.sh` — Rebuild via compose

```bash
./update.sh .env.prod   # or any env file
```

Stops the existing container and brings up a fresh one. Defaults to `.env` if no argument given.

### `start.sh` — Alternate compose launcher

Same flow as `update.sh` with a slightly different working-directory resolution.

### Container behaviour

- **Image:** `python:3.14-slim-bookworm`
- **User:** Non-root (`sphinx`)
- **Working directory:** `/projects/Sphinx`
- **Entrypoint:** `python main.py`
- **Port 5000** is published by `docker-compose.yml` (the FastAPI chat bridge inside `;chat` listens on `0.0.0.0:3147` — adjust `ports:` if you wire that service in).

---

## Running with Kubernetes

See [`k8s/README.md`](k8s/README.md) for the full guide. Quick start:

```bash
# 1. Build and push your Docker image
docker build -t ghcr.io/YOUR_USERNAME/project-sphinx:latest .
docker push ghcr.io/YOUR_USERNAME/project-sphinx:latest

# 2. Update image reference in k8s/deployment.yaml

# 3. Fill in credentials in k8s/secret.yaml (or use kubectl create secret)
kubectl create secret generic sphinx-secrets \
  --namespace=sphinx-bot \
  --from-literal=DISCORD_TOKEN="your-token" \
  --from-literal=REDDIT_CLIENT_ID="your-client-id" \
  --from-literal=REDDIT_CLIENT_SECRET="your-client-secret"

# 4. Apply all manifests
kubectl apply -f k8s/

# 5. Watch pods
kubectl get pods -n sphinx-bot -w

# 6. View logs
kubectl logs -n sphinx-bot -l app=sphinx -f
```

The `k8s/` directory contains:

| File | Purpose |
|---|---|
| `namespace.yaml` | Dedicated `sphinx-bot` namespace |
| `configmap.yaml` | Non-sensitive config (prefix, status interval) |
| `bot-configmap.yaml` | Bot JSON configs (admins, activities, themes) |
| `secret.yaml` | Credentials template (fill in real values) |
| `deployment.yaml` | Workload + HPA |
| `service.yaml` | ClusterIP service + PodDisruptionBudget |
| `ingress.yaml` | Optional HTTP ingress for metrics |

---

## Slash Commands

All commands are synced **globally** on `on_ready`. Discord may take up to an hour to propagate a brand-new global command; for instant testing, switch to a guild-scoped sync.

| Command | Description | Auth |
|---|---|---|
| `/ping` | Replies with the bot's gateway latency in ms (embed). | everyone |
| `/meme` | Fetches a random post from `r/memes`. | everyone |
| `/cat` | Fetches a random post from `r/cat`, `r/cats`, `r/CatsBeingCats`, or `r/Catmemes`. | everyone |
| `/random_post sub:<name>` | Fetches a random post from the supplied subreddit. | everyone |
| `/get_banner member:<@user> scope:<global\|server>` | Embeds the member's profile banner. Autocompletes `scope`. | everyone |
| `/my_card theme:<name> [member:<@user>]` | Renders and posts a member card PNG. Autocompletes `theme` from `card_themes.json`. | everyone |
| `/shutdown` | Closes the bot connection. | **admin only** |
| `/restart` | Spawns a fresh `python main.py` process. | **admin only** |
| `/set_prefix prefix:<char>` | Updates `config/bot_config.json` and reloads the prefix live. Single non-word character. | **admin only** |
| `/test_join [member:<@user>]` | Re-dispatches `member_join` to test the welcome-card pipeline. Defaults to the invoker. | **admin only** |

---

## Prefix Commands

Legacy `commands.Bot` commands, prefix is `;` by default (change with `/set_prefix`).

| Command | Aliases | Behaviour |
|---|---|---|
| `;hello` | `;hi`, `;hey` | Greeting. |
| `;chat <query>` | — | Forwards the query to `http://0.0.0.0:3147/query` and posts the response. Requires the external FastAPI reasoning module. |
| `;porn` | — | Easter egg. |

---

## Cogs Overview

| Cog | File | Purpose |
|---|---|---|
| `Basic` | `cogs/basic.py` | Prefix commands (`hello`, `chat`, `porn`) and the `/ping` slash command. |
| `MemberJoin` | `cogs/member_join.py` | `@commands.Cog.listener()` on `on_member_join` — builds a `MemberCardFactory` PNG and posts it to `guild.system_channel`. |
| `Reddit` | `cogs/reddit.py` | Owns the singleton `asyncpraw.Reddit` instance and exposes it to the Reddit slash commands. |
| `StatusAndActivity` | `cogs/status_and_activities.py` | `@tasks.loop(seconds=300)` randomly selects an entry from `config/activities.json` and calls `bot.change_presence(...)`. |
| `KernelCommandRegister` | `registers/kernel_command_register.py` | Wires `/shutdown`, `/restart`, `/set_prefix`, `/test_join`. |
| `MemberCommandRegister` | `registers/member_command_register.py` | Wires `/get_banner` and `/my_card`. |
| `RedditCommandRegister` | `registers/reddit_command_register.py` | Wires `/meme`, `/cat`, `/random_post`. |

To add a new cog, drop a `.py` file with `async def setup(bot)` into the appropriate folder.

---

## Administration

Bot admins are loaded from `config/administrators.json` at runtime. The check is in `utils/admins_handler.is_admin(interaction)`, which compares `interaction.user.id` against the listed `userid`s.

To promote a new admin:

1. Add an entry to `config/administrators.json`:

   ```json
   "alice": { "userid": "123456789012345678", "username": "Alice" }
   ```

2. Restart the bot (or invoke `/restart`).

Under Kubernetes, edit the `bot-configmap.yaml` and roll out the change:

```bash
kubectl apply -f k8s/bot-configmap.yaml
kubectl rollout restart deployment/sphinx-bot -n sphinx-bot
```

---

## Testing

A zero-dependency offline smoke test:

```bash
python test_offline.py
```

It uses `ast.parse` to syntax-check the main entry point, image-rendering modules, and the activities cog. No network or `discord.py` import required.

For live validation:

```bash
python -u main.py
```

---

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'audioop'` | Using `discord.py` < 2.6.4 on Python 3.14. | Upgrade to `discord.py>=2.6.4`. |
| Dependency conflict between `easy-pil` and `pillow` | Wrong versions pinned. | Use `easy-pil>=0.6.1` and `pillow>=12.2.0`. |
| `DISCORD_TOKEN not found in .env file!` | `.env` was created by the bot but left empty. | Fill in `DISCORD_TOKEN`, `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET` and rerun. |
| Slash commands don't appear in Discord | Global sync takes up to an hour. | Temporarily change `bot.tree.sync()` to `bot.tree.sync(guild=discord.Object(id=...))` for a guild-scoped sync during testing. |
| Welcome card never appears | Guild has no system channel, or bot lacks the *Server Members Intent*. | Set a system channel in *Server Settings → Overview*, and enable the privileged intent in the Discord developer portal. |
| `;chat` always says "Reasoning module not recognized" | The FastAPI service on `:3147` is not running. | Start the chat-bridge service or remove the `;chat` command. |
| `Failed to initialize Reddit instance` | Missing or invalid Reddit credentials. | Verify `REDDIT_CLIENT_ID` / `REDDIT_CLIENT_SECRET` in `.env`. |

---

## License

No license is currently declared. Treat the source as *all rights reserved* by the project owner until one is added.

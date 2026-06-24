# Project Sphinx

> A general-purpose Discord bot with member welcome cards, Reddit content fetching, and a rotating presence — built on `discord.py` with a clean cog + register architecture.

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
- [Slash Commands](#slash-commands)
- [Prefix Commands](#prefix-commands)
- [Cogs Overview](#cogs-overview)
- [Administration](#administration)
- [Testing](#testing)
- [Troubleshooting](#troubleshooting)

---

## Features

- **Welcome cards** — Generates a custom PNG member card (with themeable colors) and posts it to the guild's system channel whenever a new member joins. The same render is used by the `/my_card` slash command.
- **Reddit content** — Slash commands to fetch random memes, random cat pictures (from a curated pool of subreddits), and random posts from any user-supplied subreddit via the Reddit API (`asyncpraw`).
- **Member banners** — `/get_banner` retrieves a user's global or server-specific profile banner.
- **Rotating presence** — The bot's status text cycles through entries in `config/activities.json` every 5 minutes (e.g., "listening to DOOM", "watching Memes").
- **Bot administration** — Admin-only slash commands to shut down, restart, change the prefix, and simulate a member-join event for testing.
- **Auto `.env` generation** — On first run, the bot creates `.env` from a `# region: Credentials` block in `credentials_handler.py` and prompts for missing values.
- **Hot-swappable cogs and registers** — Drop a `.py` file into `cogs/` or `registers/` and it is auto-loaded on the next boot.

---

## Architecture

```
main.py
  └─ loads prefix from config/bot_config.json
  └─ builds commands.Bot (intents.members = True)
  └─ load_cogs():
       ├─ /cogs/*.py           (event listeners & utility cogs)
       └─ /registers/*.py      (slash-command registries)
  └─ bot.start(DISCORD_TOKEN)
       └─ on_ready → bot.tree.sync() (10 commands pushed to Discord)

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

The bot uses a hybrid command model: `commands.Bot(command_prefix=...)` for legacy `;hello`/`;chat` commands, and `app_commands` for native Discord slash commands. Both coexist; the slash tree is synced globally on `on_ready`.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Discord API | [`discord.py`](https://discordpy.readthedocs.io/) 2.4.0 |
| Reddit API | [`asyncpraw`](https://asyncpraw.readthedocs.io/) 7.8.0 |
| Image rendering | [`easy-pil`](https://github.com/sebkuip/easy-pil) 0.4.0 on top of `Pillow` 10.4.0 |
| Config / secrets | `python-dotenv` 1.0.1, JSON config files |
| HTTP client | `requests` (for the optional FastAPI chat bridge) |
| Container | Docker (`python:3.11-slim-bookworm`) + `docker compose` |
| Runtime | Python 3.11 (pinned via Dockerfile) |

---

## Project Structure

```
Project_Sphinx/
├── main.py                                # entry point — boots bot, loads cogs, syncs slash tree
├── requirements.txt                       # pinned Python deps
├── Dockerfile                             # python:3.11-slim-bookworm, non-root user
├── docker-compose.yml                     # compose service definition
├── deploy.sh                              # build + run via docker (git pull + docker build)
├── update.sh                              # rebuild via docker compose with an env file
├── start.sh                               # alternate compose-based launcher
├── test_offline.py                        # AST-based offline syntax/smoke tests
│
├── cogs/                                  # auto-loaded event/listener cogs
│   ├── basic.py                           # ping, hello, chat bridge, easter egg
│   ├── member_join.py                     # on_member_join → welcome card
│   ├── reddit.py                          # holds shared asyncpraw Reddit instance
│   └── status_and_activities.py           # @tasks.loop rotating presence
│
├── registers/                             # auto-loaded slash-command registries
│   ├── kernel_command_register.py         # /shutdown /restart /set_prefix /test_join
│   ├── member_command_register.py         # /get_banner /my_card
│   └── reddit_command_register.py         # /meme /cat /random_post
│
├── commands/
│   ├── slash_commands/                    # one subfolder per command group
│   │   ├── kernel/   {command_base, shutdown, restart, set_prefix, test_join}.py
│   │   ├── member/   {command_base, get_banner, get_card}.py
│   │   └── reddit/   {command_base, get_meme, get_cat_pic, get_random_post}.py
│   └── prefix_commands/command_base.py    # base for legacy prefix commands
│
├── utils/
│   ├── admins_handler.py                  # config/administrators.json → ID list
│   ├── card_theme_handler.py              # loads config/card_themes.json
│   ├── member_card_factory.py             # easy-pil card rendering pipeline
│   ├── get_banner_handler.py              # banner URL resolution (global vs server)
│   ├── get_reddit_post_handler.py         # asyncpraw fetch + Discord embed
│   ├── text_handler.py
│   ├── exceptions.py
│   ├── credentials/
│   │   ├── credentials_handler.py         # exports DISCORD_TOKEN / REDDIT_*
│   │   ├── env_handler.py                 # .env generator & validator
│   │   └── dependency_handler.py          # requirements.txt validator
│   └── errors/error_handler.py            # @error_wrapper decorator + config/errors.json
│
├── config/
│   ├── bot_config.json                    # {"prefix": ";"}
│   ├── administrators.json                # {"master": {"userid": "...", "username": "..."}}
│   ├── activities.json                    # [{"type": "listening", "name": "DOOM"}, ...]
│   ├── card_themes.json                   # theme palettes (default, dark, gundam)
│   └── errors.json                        # exception class → friendly message
│
└── data/                                  # runtime data (if any)
```

---

## Prerequisites

- Python **3.11** (the Dockerfile uses `python:3.11-slim-bookworm`; Pillow 10.4.0 will not build on 3.13+).
- A Discord application + bot token — create one at <https://discord.com/developers/applications> and enable the **Server Members Intent** and **Message Content Intent** under *Bot → Privileged Gateway Intents*.
- (Optional, for Reddit commands) A Reddit application at <https://www.reddit.com/prefs/apps> — only the `client_id` and `client_secret` are needed (script-type app).
- Docker + Docker Compose (only required for the Docker workflow).
- The `py` Windows launcher (only for local dev on Windows — used to fetch Python 3.11/3.12 if not installed).

---

## Configuration

### Environment variables

Create `.env` (or `.env.prod`) at the project root. On first run the bot will auto-generate this file from the `# region: Credentials` block in `utils/credentials/credentials_handler.py` and prompt for any missing values.

```ini
# Discord
DISCORD_TOKEN=your-bot-token-here

# Reddit (script-type app)
REDDIT_CLIENT_ID=your-reddit-client-id
REDDIT_CLIENT_SECRET=your-reddit-client-secret
```

`.env` and `.env.prod` are listed in `.gitignore` and will not be committed.

### `config/bot_config.json`

```json
{ "prefix": ";" }
```

The default prefix is `;`. It is loaded once at boot and can be changed at runtime via `/set_prefix` (single non-word character only).

### `config/administrators.json`

```json
{
  "master":   { "userid": "700715322889601064", "username": "KVZ3I" },
  "master02": { "userid": "860537248147963934", "username": "Shiromaki" },
  "tester01": { "userid": "461895747890053131", "username": "Pezzy" }
}
```

Every entry listed here is treated as a bot admin. Admin-only commands: `/shutdown`, `/restart`, `/set_prefix`, `/test_join`.

### `config/activities.json`

Array of presence entries. The cog picks one at random every 5 minutes. Supported `type` values: `playing`, `watching`, `listening`, `streaming`, `competing`.

### `config/card_themes.json`

Palettes consumed by `MemberCardFactory`. Shipped themes: `default`, `dark`, `gundam`. Add new entries to make them available to `/my_card` autocomplete.

---

## Running Locally

### Windows (using the `py` launcher)

The simplest path is to install Python 3.11 or 3.12 via the official launcher and create the venv from there. Pillow 10.4.0 cannot be built on Python 3.13+.

```powershell
py install 3.12
cd h:\_Projects\_dev\Discord-bot\Project_Sphinx
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -u main.py
```

The `-u` flag disables stdout buffering so you see log lines in real time.

### Linux / macOS

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
python -u main.py
```

On first launch, the bot will ensure `.env` exists, load the prefix, boot all cogs and registers, sync the slash command tree, and start rotating its presence. You should see output similar to:

```
All dependencies are satisfied!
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
=========================================
Sphinx is going to do something...
Activity set to: listening DOOM
Synced 10 commands!
```

Stop the bot with `Ctrl+C` (it will print `Yawwwn... Sphinx is going to sleep now... (´～`)`).

---

## Running with Docker

Three shell scripts ship in the repo; pick whichever matches your workflow.

### `deploy.sh` — fresh deploy with `git pull`

```bash
./deploy.sh
```

Pulls the latest `master`, builds the `sphinx` image from the local `Dockerfile`, removes the previous container, and runs a new one with `--env-file .env.prod` and `--restart unless-stopped`.

### `update.sh` — rebuild via compose

```bash
./update.sh .env.prod   # or any env file
```

Stops the existing container and brings up a fresh one using `docker-compose.yml` and the supplied env file. Defaults to `.env` if no argument is given.

### `start.sh` — alternate compose launcher

Same flow as `update.sh` with a slightly different working-directory resolution.

### Container behaviour

- Image: `python:3.11-slim-bookworm`
- Runs as a non-root user (`sphinx`)
- Working directory: `/projects/Sphinx`
- Entrypoint: `python main.py`
- Port `5000` is published by `docker-compose.yml` (the FastAPI chat bridge inside `;chat` listens on `0.0.0.0:3147`, so adjust `ports:` if you wire that service in).

---

## Slash Commands

All commands are synced **globally** on `on_ready`. Discord may take up to an hour to propagate a brand-new global command; for instant testing, switch to a guild-scoped sync or invite the bot to a test server.

| Command | Description | Auth |
|---|---|---|
| `/ping` | Replies with the bot's gateway latency in ms (embed). | everyone |
| `/meme` | Fetches a random post from `r/memes`. | everyone |
| `/cat` | Fetches a random post from `r/cat`, `r/cats`, `r/CatsBeingCats`, or `r/Catmemes`. | everyone |
| `/random_post sub:<name>` | Fetches a random post from the supplied subreddit. | everyone |
| `/get_banner member:<@user> scope:<global\|server>` | Embeds the member's profile banner. Autocompletes `scope`. | everyone |
| `/my_card theme:<name> [member:<@user>]` | Renders and posts a member card PNG. Autocompletes `theme` from `card_themes.json`. | everyone |
| `/shutdown` | Closes the bot connection. | **admin only** |
| `/restart` | Spawns a fresh `python main.py` process (Docker will not auto-recover — use `./update.sh`). | **admin only** |
| `/set_prefix prefix:<char>` | Updates `config/bot_config.json` and reloads the prefix live. Single non-word character. | **admin only** |
| `/test_join [member:<@user>]` | Re-dispatches `member_join` to test the welcome-card pipeline. Defaults to the inviter. | **admin only** |

---

## Prefix Commands

Legacy `commands.Bot` commands, prefix is `;` by default (change with `/set_prefix`).

| Command | Aliases | Behaviour |
|---|---|---|
| `;hello` | `;hi`, `;hey` | Greeting. |
| `;chat <query>` | — | Forwards the query to `http://0.0.0.0:3147/query` and posts the response. Requires the external FastAPI reasoning module to be running; otherwise the bot replies with one of three graceful error messages. |
| `;porn` | — | Easter egg. |

---

## Cogs Overview

| Cog | File | Purpose |
|---|---|---|
| `Basic` | `cogs/basic.py` | Prefix commands (`hello`, `chat`, `porn`) and the `/ping` slash command. |
| `MemberJoin` | `cogs/member_join.py` | `@commands.Cog.listener()` on `on_member_join` — builds a `MemberCardFactory` PNG and posts it to `guild.system_channel`. |
| `Reddit` | `cogs/reddit.py` | Owns the singleton `asyncpraw.Reddit` instance and exposes it to the Reddit slash commands. |
| `StatusAndActivity` | `cogs/status_and_activities.py` | `@tasks.loop(seconds=300)` randomly selects an entry from `config/activities.json` and calls `bot.change_presence(...)` with status `idle`. |
| `KernelCommandRegister` | `registers/kernel_command_register.py` | Wires `/shutdown`, `/restart`, `/set_prefix`, `/test_join`. |
| `MemberCommandRegister` | `registers/member_command_register.py` | Wires `/get_banner` (autocomplete for `scope`) and `/my_card` (autocomplete for `theme`). |
| `RedditCommandRegister` | `registers/reddit_command_register.py` | Wires `/meme`, `/cat`, `/random_post`. |

All cogs and registers are discovered by `main.py`'s `load_cogs()` — to add a new one, drop a `.py` file with an `async def setup(bot)` into the appropriate folder.

---

## Administration

Bot admins are loaded from `config/administrators.json` at runtime. The check is centralised in `utils/admins_handler.is_admin(interaction)`, which compares `interaction.user.id` against the listed `userid`s.

To promote a new admin:

1. Add an entry to `config/administrators.json`:

   ```json
   "alice": { "userid": "123456789012345678", "username": "Alice" }
   ```

2. Restart the bot (or invoke `/restart`).

`/restart` itself only spawns a new `python main.py` process; if you are running under Docker, prefer `./update.sh` to fully recycle the container.

---

## Testing

A zero-dependency offline smoke test is included:

```bash
python test_offline.py
```

It uses `ast.parse` to syntax-check the main entry point, image-rendering modules, and the activities cog, plus a handful of small structural assertions. It does **not** connect to Discord and does **not** require `PIL`, so it runs on any plain Python install.

For live validation, `python -u main.py` will exercise the full boot path: dependency validation, `.env` generation, cog loading, slash-command sync, and presence rotation.

---

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| `Failed building wheel for pillow` on `pip install` | Python 3.13 or newer; Pillow 10.4.0 has no prebuilt wheels and refuses to build from source. | Install Python 3.11 or 3.12 (`py install 3.12` on Windows) and recreate the venv. |
| `DISCORD_TOKEN not found in .env file!` | `.env` was created by the bot but left empty. | Fill in `DISCORD_TOKEN`, `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET` and rerun. |
| Slash commands don't appear in Discord | Global sync can take up to an hour. | Wait, or temporarily change `bot.tree.sync()` to `bot.tree.sync(guild=discord.Object(id=...))` for a guild-scoped sync during testing. |
| Welcome card never appears | The guild has no system channel set, or the bot lacks the *Server Members Intent*. | Set a system channel in *Server Settings → Overview*, and enable the privileged intent in the Discord developer portal. |
| `;chat` always says "Reasoning module not recognized" | The FastAPI service on `:3147` is not running. | Start the chat-bridge service or remove the `;chat` command. |
| `Failed to initialize Reddit instance` | Missing or invalid Reddit credentials. | Verify `REDDIT_CLIENT_ID` / `REDDIT_CLIENT_SECRET` in `.env`. |

---

## License

No license is currently declared. Treat the source as *all rights reserved* by the project owner until one is added.
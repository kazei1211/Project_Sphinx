# Project Sphinx — Kubernetes deployment

## What changed from the original `k8s/` directory

The original manifests were written for a generic bot and don't match what
`main.py` actually does. The rewritten manifest set is intentionally tiny:

| Original | Status | Reason |
|---|---|---|
| `namespace.yaml` | rewritten | Added Pod Security Standards `restricted` labels. |
| `deployment.yaml` | rewritten | Forced onto `etheriawrk01`, single replica, git-tag pinned, no port, exec-based probes (the bot has no HTTP server), non-root UID 1000, drop ALL caps. |
| `secret.yaml` | deleted | Tokens are baked into the image via `docker buildx build --secret`. No cluster-side secret needed. |
| `configmap.yaml` | deleted | `BOT_PREFIX`/`STATUS_INTERVAL` env vars were dead config — `main.py` reads `config/bot_config.json` from the image, not env vars. |
| `bot-configmap.yaml` | deleted | Files are baked into the image. No volume mount was ever wired up. |
| `service.yaml` | deleted | Discord bots connect outbound; no inbound traffic to load-balance. |
| `ingress.yaml` | deleted | No HTTP port to expose. |

## Files in this directory

- `Dockerfile` — copy over the original; supports `--secret id=sphinx_env,src=./.env`
- `deployment.yaml` — copy over the original; single manifest, applies cleanly

## How to deploy

### 1. Build and push the image

From the `Project_Sphinx` repo root on your dev box:

```bash
# Make sure .env exists locally (Discord token, Reddit creds)
test -f .env && grep -q DISCORD_TOKEN .env || echo "missing .env"

# Log in to GHCR
echo "$GITHUB_TOKEN" | docker login ghcr.io -u kazei1211 --password-stdin

# Build and push (pin a git tag, never :latest)
docker buildx build \
    --secret id=sphinx_env,src=./.env \
    -t ghcr.io/kazei1211/project-sphinx:1.0.0 \
    --push .
```

The `:1.0.0` tag is what `deployment.yaml` pins to. Bump it on every change.
The build host's `.env` file is mounted into the build context as a BuildKit
secret — it never lands in any image layer. `docker history` will show the
`RUN --mount=type=secret` command but not its contents.

### 2. Apply the manifests on `etheria`

```bash
# On etheria (your control plane, 192.168.1.100)
kubectl apply -f deployment.yaml

# Verify
kubectl -n sphinx-bot get pods -o wide -w
# Expect within ~30s:
#   sphinx-bot-<hash>  1/1  Running  0  30s  10.0.x.x  etheriawrk01

# Tail the bot's stdout (the connection banner will tell you if it worked)
kubectl -n sphinx-bot logs -l app=sphinx -f
# Expect:
#   .env found, checking for missing variables...
#   No missing variables found in .env, continuing...
#   Prefix loaded: ;
#   Loaded basic.py successfully!
#   Loaded reddit.py successfully!
#   Loaded member_join.py successfully!
#   Loaded status_and_activities.py successfully!
#   Loaded kernel_command_register.py successfully!
#   Loaded member_command_register.py successfully!
#   Loaded reddit_command_register.py successfully!
#   Waking Sphinx up...
#   Sphinx is ready!
#   =========================================
#   Synced N commands!
```

If the pod is stuck in `ImagePullBackOff`, the image wasn't pushed or the
GHCR package isn't set to public. Re-run `docker push` and verify visibility
with `docker pull ghcr.io/kazei1211/project-sphinx:1.0.0` from a fresh shell.

If the pod is `CrashLoopBackOff`, run:

```bash
kubectl -n sphinx-bot logs -l app=sphinx --previous
# Most common cause: .env wasn't injected at build time.
# Fix: rebuild with --secret id=sphinx_env,src=./.env and re-push.
```

### 3. Roll forward / backward

```bash
# Edit .env or main.py
docker buildx build \
    --secret id=sphinx_env,src=./.env \
    -t ghcr.io/kazei1211/project-sphinx:1.0.1 \
    --push .

# Update the deployment to point at the new tag
kubectl -n sphinx-bot set image deployment/sphinx-bot \
    sphinx-bot=ghcr.io/kazei1211/project-sphinx:1.0.1

# Roll back if 1.0.1 is broken
kubectl -n sphinx-bot rollout undo deployment/sphinx-bot
```

### 4. Tear down

```bash
kubectl delete -f deployment.yaml
```

## What this manifest deliberately doesn't do

- **No Service.** Discord bots open outbound WebSocket connections to
  `gateway.discord.gg`. They don't accept inbound HTTP.
- **No PersistentVolumeClaim.** `config/bot_config.json`, `data/fonts/*.ttf`
  etc. are all baked into the image. The bot has no SQLite or filesystem
  state that needs to survive a pod restart.
- **No HorizontalPodAutoscaler.** Discord rate-limits per token. Running more
  than one pod with the same `DISCORD_TOKEN` would cause cascading 429s.
- **No Prometheus scrape annotations.** The bot has no `/metrics` endpoint.
  If you want metrics later, add `prometheus_client.start_http_server(8080)`
  to `main.py`, then add `containerPort: 8080` and the annotations back.
- **No Sealed Secrets / External Secrets / Vault.** For a personal lab with
  a single bot, BuildKit `--secret` is the right primitive — the tokens are
  injected once at build time and never exist in plaintext on any running
  cluster resource. If you ever run this bot for someone else, switch to ESO
  so secrets can be rotated without rebuilding the image.
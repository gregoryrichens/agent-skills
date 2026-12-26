# OpenDesign setup and limits

How the design agent uses [OpenDesign](https://github.com/nexu-io/open-design) to create and edit mockups, and how the owner opens the same live designs in a desktop browser.

## Version and layout

- OpenDesign tag `open-design-v0.27.4`, commit `ed27ee546ea8a3a99e8842dbf118c4ecce8073e1`. The daemon reports its own version as `0.27.3`, because the workspace packages were not bumped for this tag.
- Node 24.24.0 (arm64 build), pnpm 10.33.2 through Corepack, as the project requires (`engines`: Node `~24`).
- All of it lives under the sandbox home directory, outside the repo:

| Path | Holds |
| --- | --- |
| `~/opendesign` | Source checkout |
| `~/opendesign-runtime` | Node, `env.sh`, `start.sh`, `stop.sh`, the pid file and `daemon.log` |
| `~/opendesign-data` | Daemon data: projects, design systems, SQLite, file revisions |
| `~/opendesign-secrets/od.env` | The API token (mode 600, directory mode 700) |

Screenshots use a Docker image, not anything installed in the sandbox: `mcr.microsoft.com/playwright:v1.60.0-noble`, pinned below by digest. The tag matches the `playwright@1.60.0` that this OpenDesign version ships.

## Step 0: run `od` by absolute path

`od` on PATH is `/usr/bin/od`, GNU coreutils (an octal dump tool). Never type bare `od` for OpenDesign. Use the absolute form, which also avoids depending on PATH:

```bash
. ~/opendesign-runtime/env.sh
export OD_DATA_DIR=$HOME/opendesign-data
node ~/opendesign/apps/daemon/bin/od.mjs <subcommand>
```

## Step 1: install

```bash
# Node 24 (the .tar.xz needs xz, which the sandbox lacks, so use the .tar.gz)
mkdir -p ~/opendesign-runtime && cd ~/opendesign-runtime
curl -O https://nodejs.org/dist/v24.24.0/node-v24.24.0-linux-arm64.tar.gz
curl -O https://nodejs.org/dist/v24.24.0/SHASUMS256.txt
grep linux-arm64.tar.gz SHASUMS256.txt | sha256sum -c -
tar -xzf node-v24.24.0-linux-arm64.tar.gz
cat > env.sh <<'EOF'
export PATH="$HOME/opendesign-runtime/node-v24.24.0-linux-arm64/bin:$PATH"
export COREPACK_HOME="$HOME/opendesign-runtime/corepack"
EOF

# Source, pinned to the tag
. ~/opendesign-runtime/env.sh
export COREPACK_ENABLE_DOWNLOAD_PROMPT=0
corepack enable --install-directory ~/opendesign-runtime/node-v24.24.0-linux-arm64/bin
git clone --depth 1 --branch open-design-v0.27.4 https://github.com/nexu-io/open-design.git ~/opendesign
cd ~/opendesign
pnpm install --frozen-lockfile            # about 40 s; builds the daemon in postinstall
pnpm --filter @open-design/web build      # about 30 s; writes apps/web/out, which the daemon serves
```

## Step 2: connect the agent

OpenDesign ships a stdio MCP server: `od mcp --daemon-url <url>`. It talks to a running daemon over HTTP and sends no credentials, so the daemon URL must be loopback (`http://127.0.0.1:7456`). Run the agent inside the sandbox, next to the daemon.

Register the server with each agent tool's own command:

```bash
. ~/opendesign-runtime/env.sh   # step 0: puts the pinned Node.js first on PATH
SERVER=("$(command -v node)" /home/agent/opendesign/apps/daemon/dist/cli.js mcp --daemon-url http://127.0.0.1:7456)
DATA=OD_DATA_DIR=/home/agent/opendesign-data
claude mcp add --scope user open-design -e "$DATA" -- "${SERVER[@]}"
codex mcp add open-design --env "$DATA" -- "${SERVER[@]}"
agy mcp add --env "$DATA" open-design "${SERVER[@]}"
```

Each command writes the tool's standard user configuration. Don't use `od mcp install antigravity`: it writes to `~/.gemini/antigravity/`, which Antigravity doesn't read.

Check with `claude mcp list`, `codex mcp list` or `agy mcp list`. Remove with `claude mcp remove --scope user open-design`, `codex mcp remove open-design` or `agy mcp remove open-design`. For an agent tool installed later, register the same server with its own MCP command.

What goes through MCP, and what does not:

| Task | Route |
| --- | --- |
| List and create projects (`create_project` accepts a design system id), list, search, read, create, overwrite and delete project files | MCP: `list_projects`, `create_project`, `list_files`, `search_files`, `get_file`, `get_artifact`, `create_artifact`, `write_file`, `delete_file` |
| Read the design guide prose | MCP resource `od://design-systems/<id>/DESIGN.md` (the id's colon is URL-encoded in the resource list) |
| Read `tokens.css` of a design system | Not through MCP: the `.../tokens.css` resource URI returns `DESIGN.md` again. Use `GET /api/design-systems/<id>/file?path=tokens.css` or the file on disk. |
| Install and publish a design system | Files plus HTTP: copy the folder, then `PATCH /api/design-systems/<id>` (see step 3) |
| File revisions: list, read, restore | HTTP: `/api/projects/<id>/files/<path>/versions[/<versionId>[/restore]]` |
| Comments | CLI: `od comment list\|create\|update\|status\|delete` |
| Export HTML | CLI: `od export <file> --project <id> --format html --out <path>` |
| Lint an artifact | CLI: `od lint <file.html> --json` (no model call) |
| Screenshot, PDF, image export | Not through OpenDesign (`od export` makes only HTML here). Render the exported HTML in the Playwright container (step 6). |
| `start_run`, `collect_brief`, `list_agents` | Make OpenDesign launch its own agent. Dieter doesn't use them and writes files himself. |

`get_active_context` only works while someone has a project open in the OpenDesign UI (it expires after about five minutes). Always pass `project` explicitly.

If the daemon is stopped, MCP returns "cannot reach the OpenDesign daemon". Project files stay readable on disk under `~/opendesign-data/projects/<id>/`.

## Step 3: design system

A package is a folder of `manifest.json`, `DESIGN.md` and `tokens.css`, with the folder name equal to `manifest.id`. `tokens.css` must declare every shared slot: 56 custom properties, listed in `packages/contracts/src/design-systems/token-schema.ts` of the OpenDesign source. `DESIGN.md` should have at least seven `##` sections.

Install and publish:

```bash
cp -a <guide-folder> ~/opendesign-data/design-systems/<slug>
curl -X PATCH -H 'content-type: application/json' -d '{"status":"published"}' \
  http://127.0.0.1:7456/api/design-systems/user:<slug>
```

- User packages are listed with the id `user:<slug>` and start as `draft`. `create_project` refuses a draft with `DESIGN_SYSTEM_NOT_PUBLISHED`, so publish first.
- The folder is re-scanned on every request, so overwriting `tokens.css` in the data directory shows in the API immediately, with no restart.
- **Never symlink the application's own guide folder into the data directory.** Publishing rewrites the folder (it edits `DESIGN.md` and generates other files in it). Copy instead.

How an application keeps one authoritative guide:

1. The guide (`DESIGN.md`, `manifest.json`, `tokens.css`) stays in the application repo and is the only copy anyone edits.
2. The agent copies it one way into `~/opendesign-data/design-systems/<slug>/`, overwriting the three files, and publishes once. The generated files in OpenDesign's copy are disposable.
3. Mockups paste the `:root` block from `tokens.css` into the artifact. After a guide change, the agent re-pastes it.
4. Any change made on the OpenDesign side to its copy of the guide is not synced back. Make guide changes in the application repo and re-copy.

## Step 4: drafts

A draft is one editable HTML file: the guide's `:root` block holds the tokens, and everything else uses `var(--token)`. Give every top-level section a `data-od-id`, because comment mode targets elements by it.

## Step 5: revisions

Every write (`create_artifact`, `write_file`) makes a version. Versions are stored in `.file-versions/` inside the project directory, so they live with the project data. List, read and restore them through the HTTP route in the step 2 table.

## Step 6: export and screenshots

`od export --format image` and `--format pdf` fail with "screenshot export is only available in the desktop runtime". Screenshots come from the exported HTML instead, rendered in Microsoft's official Playwright image, which ships Chromium and its system libraries. The container runs with networking off, and the exported HTML is self-contained, so the render needs nothing from the network.

Pull once, by digest (tag `v1.60.0-noble`, about 930 MB to download, 3.7 GB on disk):

```bash
IMG=mcr.microsoft.com/playwright@sha256:9bd26ad900bb5e0f4dee75839e957a89ae89c2b7ab1e76050e559790e946b948
docker pull "$IMG"
```

Export and capture, with the output folder outside the repo:

```bash
OUT=~/opendesign-work/shots && mkdir -p "$OUT"
OD=~/opendesign/apps/daemon/bin/od.mjs    # environment as in step 0, daemon running
node "$OD" export bookings/index.html --project bookings-list-test \
  --format html --out "$OUT/bookings.html"

CHROME=/ms-playwright/chromium-1223/chrome-linux/chrome   # folder number differs per tag
for size in 1280x800:desktop 390x844:narrow; do
  docker run --rm --network none -v "$OUT":/w "$IMG" "$CHROME" \
    --headless --no-sandbox --disable-gpu --hide-scrollbars \
    --screenshot=/w/bookings-${size#*:}.png --window-size=${size%:*} file:///w/bookings.html
done
```

- The Chromium folder number depends on the image. Find it with `docker run --rm --network none --entrypoint sh "$IMG" -c 'ls -d /ms-playwright/chromium-*'`. For this digest it is `chromium-1223`.
- The files the container writes belong to root.
- The `SharedImageManager::ProduceMemory` error line in the output is harmless: the PNG is still written.
- The daemon is needed only for `od export`. The saved file also sits on disk at `~/opendesign-data/projects/<id>/<path>`, byte-identical to the export, so a capture can run with the daemon stopped.
- `--screenshot` captures one viewport at the window size, so anything below the fold needs a taller `--window-size`.

Exports and screenshots are scratch files for a check or a review: keep them outside the repo and delete them when it is done. OpenDesign's version history is the record of each revision.

## Step 7: run it and open it in a desktop browser

The daemon serves the API and the web UI from one port. OpenDesign does not start with the sandbox: after the sandbox starts or restarts, run `~/opendesign-runtime/start.sh`.

### Token

When `OD_API_TOKEN` is set, requests from non-loopback addresses need either HTTP Basic auth (username `open-design`, password the token, which is what a browser prompts for) or `Authorization: Bearer <token>`. Requests from loopback addresses skip the token, so any process inside the sandbox can reach `http://127.0.0.1:7456` without it.

The token is in `~/opendesign-secrets/od.env` in the sandbox, one line, `OD_API_TOKEN=...`, generated with `openssl rand -hex 32`. Rotate it by replacing the value and restarting. Do not copy it into the repo, a PR or chat.

### Start and stop

`~/opendesign-runtime/start.sh`:

```bash
#!/usr/bin/env bash
# Start the OpenDesign daemon (+ bundled web UI) on 0.0.0.0:7456 with token auth.
# The daemon runs in its own session (setsid), so it outlives the shell that started it.
set -euo pipefail
. "$HOME/opendesign-runtime/env.sh"
set -a; . "$HOME/opendesign-secrets/od.env"; set +a   # exports OD_API_TOKEN
export OD_DATA_DIR="$HOME/opendesign-data"
export OD_BIND_HOST=0.0.0.0 OD_PORT=7456
export OD_ALLOWED_ORIGINS="http://127.0.0.1:7456"
export NODE_ENV=production
PIDFILE="$HOME/opendesign-runtime/daemon.pid"
LOG="$HOME/opendesign-runtime/daemon.log"
if [ -f "$PIDFILE" ] && kill -0 "$(cat "$PIDFILE")" 2>/dev/null; then echo "already running (pid $(cat "$PIDFILE"))"; exit 0; fi
cd "$HOME/opendesign"
# setsid: new session, so the caller ending its process group does not kill the daemon.
# The inner shell records its own pid, then becomes node (exec), so the pid file holds the daemon's pid.
setsid bash -c 'echo $$ > "$1"; exec node apps/daemon/dist/cli.js --no-open >> "$2" 2>&1' _ "$PIDFILE" "$LOG" < /dev/null &
for i in $(seq 1 60); do
  curl -fsS -m 2 http://127.0.0.1:7456/api/health >/dev/null 2>&1 && { echo "healthy (pid $(cat "$PIDFILE"))"; exit 0; }
  sleep 1
done
echo "not healthy after 60s; see $LOG" >&2; exit 1
```

`~/opendesign-runtime/stop.sh` reads the pid file, sends `kill`, waits up to ten seconds, then `kill -9`, and removes the pid file.

```bash
~/opendesign-runtime/start.sh     # start; prints "healthy (pid N)", or "already running"
~/opendesign-runtime/stop.sh      # stop
```

The script allows only the origin `http://127.0.0.1:7456`. A request from another origin is refused with 403 "Cross-origin requests are not allowed".

### First-run settings

A new data directory starts with `telemetry: {metrics: true, content: true}` and sends the browser from the home address to an onboarding screen that asks for an OpenDesign cloud account or an AI key. Dieter needs neither: the agent works through MCP, the CLI and files. Telemetry must be off. Set both once, from inside the sandbox, with the daemon running:

```bash
curl -fsS -X PUT -H 'content-type: application/json' \
  -d '{"onboardingCompleted":true,"telemetry":{"metrics":false,"content":false}}' \
  http://127.0.0.1:7456/api/app-config
```

### Host command and URL

The sandbox is named `dev` (`$SANDBOX_NAME`). Run this on the host, once:

```bash
sbx port publish dev 127.0.0.1:7456:7456
```

The command names `127.0.0.1` so the host side listens on loopback only. The port mapping persists across sandbox stops and restarts: forwarding resumes when the sandbox starts, and the server inside must be running.

Then open `http://127.0.0.1:7456/` in the desktop browser, and sign in with username `open-design` and the token from `od.env` when asked. A project file is at `http://127.0.0.1:7456/projects/<id>/files/<path>`.

Always use `127.0.0.1`, never `localhost`: OpenDesign reserves `localhost` as the origin for powered previews, so with the daemon bound to `0.0.0.0` it answers every `/api` call from `localhost` with 403 and the page hangs on "Loading OpenDesign..." or redirects to `/onboarding`.

Keep one live OpenDesign, the sandbox one. Don't install the desktop app: it has its own data directory, so two live copies would diverge. To share revisions with the host, send exported HTML (`od export ... --format html`) or the project archive, together with the screenshots from step 6.

## Known limits

- The MCP server cannot authenticate to a daemon behind the token, so the agent must run on the same machine as the daemon.
- Loopback requests to the daemon need no token, so any process inside the sandbox can reach it. Requests through the published port are not loopback, so the owner's browser is asked to sign in.
- Basic and Bearer credentials travel in clear text over HTTP. Do not publish the port on a shared network.
- The token is one shared secret, not per-user access.
- OpenDesign cannot export images or PDFs here. Screenshots come from rendering the exported HTML in the pinned Playwright container, so they show the file, not the OpenDesign UI, and use a fallback font where the guide names one the image lacks (Inter).
- OpenDesign does not start with the sandbox: start it by hand with `start.sh`.

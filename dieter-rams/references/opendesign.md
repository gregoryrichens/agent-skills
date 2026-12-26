# OpenDesign setup and limits

How the design agent uses [OpenDesign](https://github.com/nexu-io/open-design) to create and edit mockups, and how the owner opens the same live designs in a desktop browser. Everything here was tested on the version below, in the sandbox and, for desktop access, in the owner's own browser, except where marked **unverified**.

## Status at a glance

| Step | Result |
| --- | --- |
| 0 Inventory | No existing install. `od` on PATH is GNU coreutils, not OpenDesign. |
| 1 Install | Works from source, in the sandbox, outside the repo. |
| 2 Connect the agent | Works over MCP (stdio). The server is registered for every agent tool installed in the sandbox (Claude Code, Codex, Antigravity). Design-system install, preview capture and project publishing need the CLI, the HTTP API or files. |
| 3 Design system | Works. A user design system must be copied in and published, not symlinked. |
| 4 Draft | Works. Source-level checks pass. The exported HTML was captured at 1280 and 390 px in the Playwright container and checked by eye: desktop matches the guide, and the 390 px layout clips the status column. |
| 5 Edit and persist | Works. Both edits persist across a fresh session and a daemon restart. Earlier revisions remain and can be restored. |
| 6 Unattended use | Inspection and HTML export work with only the daemon running. `od export` cannot make images, so screenshots come from the exported HTML, rendered in Microsoft's Playwright Docker image with networking off. Works. Anything that renders only live in OpenDesign stays **unverified**. |
| 7 Desktop access | **Verified by the owner on 22 December.** The published port needs the token (the browser shows a sign-in prompt). Viewing, editing, commenting and the history list all work, and the edit, comment and older revision survive a server restart. The browser address must be `http://127.0.0.1:7456/`, not `localhost`. |
| Setup fixes found by that test | First-run settings (onboarding and telemetry), a start script that keeps the daemon running after the shell that started it exits, and the sandbox-start question are covered in step 7. |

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

## Step 0: inventory

Nothing was installed. There was no OpenDesign process, no Docker image or container for it, no data directory, and no `node`, `npm` or `pnpm`. The only Docker images were the lint tools (Vale, lychee).

`od` resolves to `/usr/bin/od`, GNU coreutils 9.7 (an octal dump tool). Never type bare `od` for OpenDesign. Use the absolute form, which also avoids depending on PATH:

```bash
. ~/opendesign-runtime/env.sh
export OD_DATA_DIR=$HOME/opendesign-data
node ~/opendesign/apps/daemon/bin/od.mjs <subcommand>
```

## Step 1: install

The Docker install was not used. The install guide says its MCP client snippets are stdio and local-path based, and need a local or source install, because the daemon runs inside the container. That limitation does not apply to a source install.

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

Notes:

- pnpm reports ignored build scripts for `node-pty`, `@ffmpeg-installer/*`, `@ffprobe-installer/*` and `@google/genai`. They were left unapproved. The in-app terminal and media features that need them are **unverified**.
- `deploy/` (Docker Compose) and `https://open-design.ai` were not used. `open-design.ai` returns 403 "Approval required" through the sandbox proxy. Nothing in this setup needs it.

## Step 2: connect the agent

OpenDesign ships a stdio MCP server: `od mcp --daemon-url <url>`. It talks to a running daemon over HTTP and sends no credentials, so the daemon URL must be loopback (`http://127.0.0.1:7456`). Run the agent inside the sandbox, next to the daemon.

**Decision (the owner's):** every Dieter session has the `open-design` server, whatever model or agent tool runs it. So it is registered in the user configuration of each agent tool installed in the sandbox, not passed to one session with a flag that someone has to remember. The change is global to the sandbox user: every session of those tools sees the server. It does not protect anything on its own: the daemon still trusts every loopback caller (see the known limits).

In the commands below, `od` means `/home/agent/opendesign-runtime/node-v24.24.0-linux-arm64/bin/node /home/agent/opendesign/apps/daemon/dist/cli.js`, run by absolute path because GNU coreutils also has an `od` (step 0). The daemon must be running when you register.

| Agent tool | How it was registered | Where the config lives |
| --- | --- | --- |
| Claude Code (`claude`) | `od mcp install claude --daemon-url http://127.0.0.1:7456`, which runs `claude mcp add --scope user open-design -e OD_DATA_DIR=/home/agent/opendesign-data -- <node> <cli.js> mcp --daemon-url http://127.0.0.1:7456` | Claude Code's user scope (`~/.claude.json`) |
| Codex (`codex`) | `od mcp install codex --daemon-url http://127.0.0.1:7456`, which runs `codex mcp add open-design --env OD_DATA_DIR=... -- <same command>` | Codex's user configuration |
| Antigravity (`agy`) | Added by hand with `jq` (below), not with `od mcp install` | `~/.gemini/config/mcp_config.json`, under `mcpServers.open-design` |

**Antigravity path mismatch.** `od mcp install antigravity` writes `~/.gemini/antigravity/mcp_config.json`, but the Antigravity CLI in this sandbox reads `~/.gemini/config/mcp_config.json`. (The sandbox's own start-up step registers its MCP gateway in that file.) A registration at the path `od` uses would never be read. So the entry was merged into the file the CLI reads, using this block (the same `command`, `args` and `env` that the other two tools got):

```json
{
  "mcpServers": {
    "open-design": {
      "command": "/home/agent/opendesign-runtime/node-v24.24.0-linux-arm64/bin/node",
      "args": ["/home/agent/opendesign/apps/daemon/dist/cli.js", "mcp", "--daemon-url", "http://127.0.0.1:7456"],
      "env": { "OD_DATA_DIR": "/home/agent/opendesign-data" }
    }
  }
}
```

Merge it into the existing file; do not overwrite the file, because it holds other servers. Save the block as `entry.json` outside the repo, then:

```bash
CFG=~/.gemini/config/mcp_config.json
jq --slurpfile e entry.json '.mcpServers["open-design"] = $e[0].mcpServers["open-design"]' "$CFG" > "$CFG.new" \
  && mv "$CFG.new" "$CFG"
```

**Checks (verified 22 December).** Each tool, from a fresh session asked to call `list_projects` and print the names, printed `Bookings list test`:

```bash
claude -p "<prompt>" --allowedTools mcp__open-design__list_projects
codex exec --skip-git-repo-check "<prompt>"
agy -p "<prompt>" --dangerously-skip-permissions
```

To list what is registered without starting a model session:

```bash
claude mcp list
codex mcp list
jq '.mcpServers|keys' ~/.gemini/config/mcp_config.json
```

**Undo:**

```bash
od mcp install claude --uninstall
od mcp install codex --uninstall
jq 'del(.mcpServers["open-design"])' ~/.gemini/config/mcp_config.json   # write the result back to the file
```

**Adding an agent tool installed later:**

1. Run `od mcp install --help` to see which agents `od` supports.
2. Run `od mcp install <agent> --print` (a dry run) to see where it would write.
3. Find where that tool actually reads its MCP config. If the two differ, as for Antigravity, add the same JSON block to the file the tool reads instead of using `od mcp install`.
4. Otherwise run `od mcp install <agent> --daemon-url http://127.0.0.1:7456`.
5. Run the tool's list command and a fresh-session `list_projects` check, as above, then add a row to the table.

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
| `start_run`, `collect_brief`, `list_agents` | Make OpenDesign launch its own agent. Not used and **unverified**. The design agent writes files itself. |

`get_active_context` only works while someone has a project open in the OpenDesign UI (it expires after about five minutes). Always pass `project` explicitly.

## Step 3: design system

A package is a folder of `manifest.json`, `DESIGN.md` and `tokens.css`, with the folder name equal to `manifest.id`. `tokens.css` must declare every shared slot: 56 custom properties, listed in `packages/contracts/src/design-systems/token-schema.ts` of the OpenDesign source. `DESIGN.md` should have at least seven `##` sections: the repository guard requires that for bundled packages, and whether the daemon checks it for user packages was not tested (the test guide has eight).

The test package was `synthetic-ledger`: a paper-white and teal theme with a 4px spacing grid, Inter, and one accent. It is kept outside the repo.

Installing it:

```bash
cp -a <guide-folder> ~/opendesign-data/design-systems/<slug>
curl -X PATCH -H 'content-type: application/json' -d '{"status":"published"}' \
  http://127.0.0.1:7456/api/design-systems/user:<slug>
```

- User packages are listed with the id `user:<slug>` and start as `draft`. `create_project` refuses a draft with `DESIGN_SYSTEM_NOT_PUBLISHED`, so publish first.
- The folder is re-scanned on every request. Overwriting `tokens.css` in the data directory showed in the API immediately, with no restart.
- **Never symlink the application's own guide folder into the data directory.** The `PATCH` rewrote the source folder: it inserted `> Surface: web` into `DESIGN.md` and generated `SKILL.md`, `README.md`, `index.html`, `colors_and_type.css`, `metadata.json`, `package.json`, `.od-generated.json`, `preview/`, `src/`, `ui_kits/`, `assets/` and `context/`. Copy instead.

How an application keeps one authoritative guide:

1. The guide (`DESIGN.md`, `manifest.json`, `tokens.css`) stays in the application repo and is the only copy anyone edits.
2. The agent copies it one way into `~/opendesign-data/design-systems/<slug>/`, overwriting the three files, and publishes once. The generated files in OpenDesign's copy are disposable.
3. Mockups paste the `:root` block from `tokens.css` into the artifact. After a guide change, the agent re-pastes it. The check in step 4 finds drift.
4. Any change made on the OpenDesign side to its copy of the guide is not synced back. Make guide changes in the application repo and re-copy.

`od design-systems import-local <path>` ("import a local project") was not run. It builds a package from a project's code and probably needs a model run. **Unverified.**

## Step 4: draft

The agent created project `bookings-list-test` (with `designSystem: user:synthetic-ledger`) and wrote `bookings/index.html` with `create_artifact`. It is one editable HTML file: the guide's `:root` block, then CSS that uses only `var(--token)` values, then the bookings table, status chips, filter pills and a primary button.

The source-level conformance check passed: the embedded `:root` equals `tokens.css` (56 of 56), every `var()` is declared, there are no literal colours or off-scale pixel values outside `:root`, and the fonts are the two font tokens. A short script did this; it is not in the repo. Chip tints use `color-mix()` of the status tokens because the guide has no tint tokens.

**Visual check (verified, exported HTML only).** The exported file was captured with the container from step 6 at 1280 px (desktop) and 390 px (narrow) wide, for the teal `v1` and the current blue revision, and the PNGs were opened and read. Chromium was 148.0.7778.0.

- **Colour:** warm off-white canvas, white card with a hairline border, teal accent (blue in the current revision) on the primary button and the active filter pill only, as the guide says. The status chips are green, amber and red tints with matching text. No gradients, no second accent.
- **Typography:** the title is large and tightly leaded, the column headings are small, uppercase and spaced, the body is smaller, and the dates and times line up in columns. The container has no Inter, so everything rendered in a fallback sans-serif. **Unverified:** the Inter letterforms, and whether weights 600 and 650 differ from regular, because the guest names and title look regular weight in the fallback. Sizes, case, tracking and alignment are verified.
- **Spacing:** at 1280 px the content is 976 px wide inside the 1040 px container, which puts the card's left edge at 152 px (120 px of margin plus the 32 px gutter). The card has 24 px padding, the header rule starts 24 px in and the cell text 16 px beyond that. Rows are about 47 px tall, which fits the guide's 12 px vertical cell padding plus one line of text and a hairline. Measured from the pixels, not read from computed styles.
- **Narrow (390 px):** the left and right gutters are 16 px, the title and button stay on one line and the filter pills fit. The table does not fit: the status column runs past the card's right edge and is clipped (`Confi…`, `Pendi…`), and the dates wrap onto three lines. The source check could not catch this and the guide gives no phone table rule. A draft needs a rule for narrow tables (scroll inside the card, or stack the cells) before it is approved.

The export of the current revision is byte-identical to the file on disk. Anything that renders only live inside OpenDesign (its preview frame, comment mode, the editor) is **unverified**, because the container renders the exported file, not the OpenDesign UI.

`od lint` found one P1 and one P2: the guide's own `0.04em` tracking on uppercase headings is below the linter's `0.06em` threshold, and a `<section>` lacks `data-od-id`. Give every top-level section a `data-od-id`, because comment mode targets elements by it.

## Step 5: edit and persist

Changed `New booking` to `Add booking` and `--accent` from `#0f766e` to `#0369a1` in `:root`, using `write_file`. Then stopped the daemon, started it, and read the project from a new MCP process.

- Both changes were present, and the file was identical to the edited copy: nothing else changed.
- OpenDesign keeps revisions: `create_artifact` made version 1, each `write_file` made another. Version 1 was still there after the restart with its original digest, and a restore created version 3 identical to version 1.
- Revisions are stored in `.file-versions/` inside the project directory, so they live with the project data.

## Step 6: unattended use

Works with only the daemon running (no browser, no UI session): every MCP read and write, revision listing, `od export --format html`, `od lint` and `od comment`. If the daemon is stopped, MCP returns "cannot reach the OpenDesign daemon"; the files are still readable on disk under `~/opendesign-data/projects/<id>/`.

`od export --format image` and `--format pdf` fail with "screenshot export is only available in the desktop runtime". Screenshots come from the exported HTML instead, rendered in Microsoft's official Playwright image, which ships Chromium and its system libraries. The sandbox pulls from `mcr.microsoft.com` with no further approval, and the container runs with networking off. The exported HTML is self-contained, so the render needs nothing from the network.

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

- The Chromium folder number depends on the image. Find it with `docker run --rm --network none --entrypoint sh "$IMG" -c 'ls -d /ms-playwright/chromium-*'`. For this digest it is `chromium-1223`, a Chromium 148.0.7778.0 build.
- The files the container writes belong to root.
- The `SharedImageManager::ProduceMemory` error line in the output is harmless: the PNG is still written. The image has no Inter font, so text renders in a fallback.
- The daemon is needed only for `od export`. The saved file also sits on disk at `~/opendesign-data/projects/<id>/<path>`, byte-identical to the export, so a capture can run with the daemon stopped.
- `--screenshot` captures one viewport at the window size, so anything below the fold needs a taller `--window-size`.

What this verifies and what it does not:

- Verified: source-level checks (token drift, undeclared variables, literal values, `od lint`), and visual checks of the exported HTML at the sizes captured (step 4).
- **Unverified:** anything that renders only live in OpenDesign (its preview frame, comment mode, the editor) and the Inter typeface itself.

Exports and screenshots are scratch files for a check or a review: keep them outside the repo and delete them when it is done. OpenDesign's version history is the record of each revision.

## Step 7: desktop access

**Verified by the owner on 22 December.** The setup below is the one they tested, apart from the fixes marked "after the test".

### Result of the owner's desktop test

The owner ran `sbx port publish dev 127.0.0.1:7456:7456` on the host and opened OpenDesign in their desktop browser.

- **Sign-in:** the browser showed a sign-in pop-up. Requests that arrive through the published port are therefore not treated as loopback, and the token is enforced. Nothing on the owner's computer can open the designs without it.
- **View, edit, comment, history:** the owner opened `bookings/index.html`, edited the heading (it now reads "Bookings LOLOLOL") and left the comment "why is this bold?". The history list worked.
- **Agent side:** from inside the sandbox the agent saw the edit in the file on disk and the comment in `od comment list <project> <conversationId>`.
- **Restart:** the server was stopped and started. The agent saw both again. The owner reloaded and confirmed the edit, the comment and the older teal revision all survived.

One finding came out of the test: with the daemon bound to `0.0.0.0`, the page works at `http://127.0.0.1:7456/` and **not** at `http://localhost:7456/`. OpenDesign reserves the other loopback name as the origin for "powered previews", so the daemon answers every `/api` call from it with 403 "Powered preview origin cannot access this API route", and the page hangs on "Loading OpenDesign..." or redirects to `/onboarding`. Always use `127.0.0.1`. (Reproduced in the Playwright container, where the browser's `/api` calls (such as `/api/version` and `/api/analytics/config`) all got 403 and the page redirected to `/onboarding`, while the same project page loaded at `127.0.0.1`. Plain `curl` calls with no `Origin` header are not affected. Source: `poweredPreviewHost()` and its middleware in `apps/daemon/src/server.ts`.)

### Server

The daemon serves the API and the web UI from one port. Authentication: when `OD_API_TOKEN` is set, requests from non-loopback addresses need either HTTP Basic auth (username `open-design`, password the token, which is what a browser prompts for) or `Authorization: Bearer <token>`. Requests from loopback addresses skip the token, so any process inside the sandbox can reach `http://127.0.0.1:7456` without it. By the daemon source and changelog, it refuses to bind a non-loopback host without a token (not tested).

Credential: `~/opendesign-secrets/od.env` in the sandbox, one line, `OD_API_TOKEN=...`, generated with `openssl rand -hex 32`. Rotate it by replacing the value and restarting. Do not copy it into the repo, a PR or chat.

### Start and stop

`~/opendesign-runtime/start.sh`, after the test (the daemon now starts in its own session, and the allowed origin is only `127.0.0.1`):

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

`~/opendesign-runtime/stop.sh` is unchanged: it reads the pid file, sends `kill`, waits up to ten seconds, then `kill -9`, and removes the pid file.

```bash
~/opendesign-runtime/start.sh     # start; prints "healthy (pid N)", or "already running"
~/opendesign-runtime/stop.sh      # stop
```

Why `setsid`: the original script used `nohup ... &`. When an agent's shell tool runs a command, it ends the whole process group when the command returns, and the daemon died seconds later. Under `setsid` the daemon is its own session leader. Tested on a throwaway copy (port 7457, a separate data directory): the script was run from a shell tool, and the daemon was still serving health checks 20 seconds and several tool calls later, with its pid equal to its session id. A stop and start of the same copy worked.

Allowed origins: the script now lists only `http://127.0.0.1:7456`, because `localhost` is not a usable address (see above). A request from another origin is refused with 403 "Cross-origin requests are not allowed" (tested before this change with `Origin: http://evil.example`).

### First-run settings

A new data directory starts with `telemetry: {metrics: true, content: true}` and sends the browser from the home address to an onboarding screen that asks for an OpenDesign cloud account or an AI key. Dieter needs neither: the agent works through MCP, the CLI and files. Set two things once, from inside the sandbox, with the daemon running:

```bash
curl -fsS -X PUT -H 'content-type: application/json' \
  -d '{"onboardingCompleted":true,"telemetry":{"metrics":false,"content":false}}' \
  http://127.0.0.1:7456/api/app-config
```

Tested on a throwaway data directory (separate `OD_DATA_DIR` and port, outside the repo), loading the page in the Playwright container at `http://127.0.0.1:<port>/`:

| Setting | Needed? | Result |
| --- | --- | --- |
| `onboardingCompleted: true` | Yes, for the home address | Without it, `/` redirects to `/onboarding`. With it, `/` shows the project list. A direct project address (`/projects/<id>`) opens without it. |
| `telemetry` off (`metrics` and `content` false) | Yes, as policy | Not needed to load the page. It stops anonymous metrics and conversation content from being shared. |
| `agentId` | No | The first request omitted it and the config showed `null`. The web UI filled in `claude` itself when it loaded the home page. |

Telemetry off is required. Nothing was sent in testing, and it does not depend on the setting alone:

- The daemon has no telemetry sink: its log says `effective run sink { kind: 'none' }`, and no `POSTHOG_*`, `LANGFUSE_*` or `OPEN_DESIGN_*` variable is set.
- `GET /api/analytics/config` returns `{"enabled":false,"key":null,"host":null}` even with the default telemetry setting, so the browser is given no analytics key either.
- The sandbox's network filter answers 403 "Approval required" for `open-design.ai`, `telemetry.open-design.ai` and `us.i.posthog.com`.

The privacy notes in the OpenDesign source say crash and reliability reports are not covered by these two switches. They use the same configured endpoints, and none is configured here (not tested). The owner's browser is outside the sandbox's network filter, so the empty analytics config is what keeps it quiet.

### Host command and URL

The sandbox is named `dev` (`$SANDBOX_NAME`). Run this on the host, once:

```bash
sbx port publish dev 127.0.0.1:7456:7456
```

Then open `http://127.0.0.1:7456/` in the desktop browser, and sign in with username `open-design` and the token from `od.env` when asked. The draft is at `http://127.0.0.1:7456/projects/bookings-list-test/files/bookings/index.html`. Do not use `localhost` (see above).

The command names `127.0.0.1` explicitly so the host side listens on loopback only, which is also Docker's documented default when no host address is given. Docker's usage page says port mappings persist across stops and restarts: forwarding resumes when the sandbox starts, and the server inside must be running.

### What was tested from inside the sandbox

Using the sandbox's non-loopback address and the `Host` and `Origin` headers a browser would send:

| Request | Result |
| --- | --- |
| `GET /api/health` | 200 without auth (health is open) |
| `GET /api/projects` without auth, or with a wrong token | 401 |
| Same with Bearer token | 200 |
| UI page with Basic auth `open-design:<token>` | 200; without or with wrong password 401 |
| `POST` to write a file, Basic auth, `Origin: http://127.0.0.1:7456` | 200 |
| Same with `Origin: http://evil.example` | 403 "Cross-origin requests are not allowed" |
| Write without auth | 401 |

(These ran against the earlier `localhost` allowed-origin list. The owner's browser test then confirmed the real path.)

Limits to know:

- Basic and Bearer credentials travel in clear text over HTTP. OpenDesign's deploy notes say they need TLS outside localhost. Here the only hop is the sandbox port forward to the owner's own machine, bound to the host's loopback. Do not publish the port on a shared network.
- The token is one shared secret, not per-user access.
- Live collaboration, presence and the in-app terminal were not tested.

### Start with the sandbox

**A supported way exists, but only for a sandbox that is created with it. It cannot be added to the existing `dev` sandbox. It was not tested.** Until then, start the daemon by hand.

What Docker's sandbox docs and this sandbox's own setup show:

- A kit can declare a lifecycle `startup` command (`com.docker.sandbox/lifecycle@1`, or `setup.startup` in the older kit format). It runs on every sandbox start, alongside the agent, non-interactively, and must be safe to run twice. `~/opendesign-runtime/start.sh` qualifies: it exits at once if the daemon is already running.
- This sandbox already works that way. Its start-up steps (the MCP gateway entries for Claude, Codex and Antigravity) are generated from kits at creation and listed in `/etc/durable-startup.d/`, owned by root. Their output goes to `/var/log/sbx-kit-startup.log`. Editing those files by hand would be a workaround, so it was not done.
- A sandbox keeps the kit configuration it was created with ("Reusing an existing sandbox keeps its recorded kit configuration"), so a kit cannot be added to `dev` afterwards. Using one means creating a new sandbox with the kit, and removing a sandbox deletes its filesystem, including `~/opendesign*`. The kit would also have to install OpenDesign (its `install` hooks) or keep it on a persistent volume.
- A local sandbox stops shortly after its last session ends, and the daemon stops with it. `sbx run -d --name dev` against the existing sandbox switches it to detached mode permanently, so it keeps running (documented, not tested). A kit can ask for the same with the `long-running@1` capability.
- `/etc/sandbox-persistent.sh` is not an option: it is sourced before every shell command and is meant only for `export` lines.

Manual start, after the sandbox has been started or restarted, from inside the sandbox:

```bash
~/opendesign-runtime/start.sh
```

From the host, `sbx exec dev -- ~/opendesign-runtime/start.sh` should do the same, since `setsid` keeps the daemon running after the command returns (**unverified**). The port mapping from the previous section does not need to be published again.

### Checking it again

After a change to the setup, repeat the part of the owner's test that the change could break:

1. In the sandbox, run `~/opendesign-runtime/start.sh`; expect "healthy" or "already running".
2. On the host, open `http://127.0.0.1:7456/`. A sign-in prompt must appear, and the home page must load without the onboarding screen.
3. Open project "Bookings list test", edit and comment, and confirm the agent sees both (`get_file` over MCP, `od comment list <project> <conversationId>`).
4. Run `stop.sh` then `start.sh`, reload, and confirm the edit, the comment and the earlier revisions remain.

### Native desktop install

Not needed: viewing, commenting and editing all worked in the owner's browser against the sandbox server. Screenshot, PDF and image export exist only in OpenDesign's desktop runtime, but that gap is closed another way: the sandbox renders exported HTML in the Playwright container (step 6). A native desktop install would have its own separate data directory, so two live copies would diverge.

Recommendation: keep one live OpenDesign, the sandbox one. Share revisions one way, from the sandbox to the host, as exported HTML (`od export ... --format html`) or the project archive, together with the screenshots from step 6. Do not run two live data directories for one design. Nothing was installed on the host.

## Known limits

- The MCP server cannot authenticate to a daemon behind the token, so the agent must run on the same machine as the daemon.
- Setup is source-only on Linux: the project publishes no Linux desktop build, and the Docker path was not tested.
- OpenDesign cannot export images or PDFs here. Screenshots come from rendering the exported HTML in the pinned Playwright container, so they show the file, not the OpenDesign UI, and use a fallback font where the guide names one the image lacks (Inter).
- Loopback requests to the daemon need no token. Requests through the published port are not loopback, so the owner's browser is asked to sign in (verified, step 7). Any process inside the sandbox can still reach the daemon without the token.
- The browser address must be `http://127.0.0.1:7456/`; `localhost` fails while the daemon is bound to `0.0.0.0` (step 7).
- OpenDesign does not start with the sandbox: no supported way can be added to the existing sandbox, so start it by hand (step 7).
- Features that start OpenDesign's own agent runs, media generation, importers and the terminal are untested.

# OpenDesign setup and limits

How the design agent uses [OpenDesign](https://github.com/nexu-io/open-design) to create and edit mockups, and how the owner opens the same live designs in a desktop browser. Everything here was tested in the sandbox on the version below, except where marked **unverified** or **pending owner verification**.

## Status at a glance

| Step | Result |
| --- | --- |
| 0 Inventory | No existing install. `od` on PATH is GNU coreutils, not OpenDesign. |
| 1 Install | Works from source, in the sandbox, outside the repo. |
| 2 Connect the agent | Works over MCP (stdio), per session, with no global config change. Design-system install, preview capture and project publishing need the CLI, the HTTP API or files. |
| 3 Design system | Works. A user design system must be copied in and published, not symlinked. |
| 4 Draft | Works. Source-level checks pass. Visual checks are **unverified**: no screenshot is possible in the sandbox. |
| 5 Edit and persist | Works. Both edits persist across a fresh session and a daemon restart. Earlier revisions remain and can be restored. |
| 6 Unattended use | Inspection works with only the daemon running. Preview capture does not work (desktop runtime only). |
| 7 Desktop access | Server runs on `0.0.0.0` with token auth. The desktop browser check is **pending owner verification**. |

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

Do not use `od mcp install <agent>`. It registers the server in the user's global agent configuration (for Claude Code: `claude mcp add --scope user`). `--print` is a dry run. Instead, give the server to one session only:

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

Save that outside the repo and pass it to the session, for example `claude -p --mcp-config <file> --strict-mcp-config`. This was tested: a fresh agent session listed the projects and found a string in a project file, and the user's `~/.claude.json` and `~/.claude/settings.json` were byte-identical afterwards.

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
| Screenshot, PDF, image export | Not available here (step 6) |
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

**Unverified: how it looks.** No screenshot could be captured (step 6), so typography, spacing and colour were checked against the guide in source only, not rendered. `od lint` found one P1 and one P2: the guide's own `0.04em` tracking on uppercase headings is below the linter's `0.06em` threshold, and a `<section>` lacks `data-od-id`. Give every top-level section a `data-od-id`, because comment mode targets elements by it.

## Step 5: edit and persist

Changed `New booking` to `Add booking` and `--accent` from `#0f766e` to `#0369a1` in `:root`, using `write_file`. Then stopped the daemon, started it, and read the project from a new MCP process.

- Both changes were present, and the file was identical to the edited copy: nothing else changed.
- OpenDesign keeps revisions: `create_artifact` made version 1, each `write_file` made another. Version 1 was still there after the restart with its original digest, and a restore created version 3 identical to version 1.
- Revisions are stored in `.file-versions/` inside the project directory, so they live with the project data.

## Step 6: unattended use

Works with only the daemon running (no browser, no UI session): every MCP read and write, revision listing, `od export --format html`, `od lint` and `od comment`. If the daemon is stopped, MCP returns "cannot reach the OpenDesign daemon"; the files are still readable on disk under `~/opendesign-data/projects/<id>/`.

Does not work: preview capture. `od export --format image` and `--format pdf` fail with "screenshot export is only available in the desktop runtime". A headless Chromium also cannot run in this sandbox: its system libraries (glib, nss, X11 and others) are missing, and `apt` is blocked, because `deb.debian.org` on port 80 returns 403 "Approval required". The harness's own preview browser fails for the same reason. I did not work around the block.

Constraint and recommendation:

- Treat the saved HTML as the revisioned record. Export it per review with `od export ... --format html` (or rely on file versions) and keep the exports with their commit or date.
- Source-level checks (token drift, undeclared variables, literal values, `od lint`) can run unattended and are verified.
- Visual checks (does the rendering match the guide) are **unverified** from captures alone, because no capture exists. For periodic review, have a person, or a machine with a browser, render the exported HTML and keep the screenshots beside the revision.
- Two ways to get captures in the sandbox, for the lead to choose: approve `deb.debian.org:80` (`sbx policy approval ls`) and install Chromium's libraries, or run the capture on the host from the exported HTML.

## Step 7: desktop access

Pending owner verification. Everything below was tested from the sandbox only. A health check or a request made from inside the sandbox does not show that the owner's browser can reach the server.

### Server

The daemon serves the API and the web UI from one port. Authentication: when `OD_API_TOKEN` is set, requests from non-loopback addresses need either HTTP Basic auth (username `open-design`, password the token, which is what a browser prompts for) or `Authorization: Bearer <token>`. Requests from loopback addresses skip the token. By the daemon source and changelog, it refuses to bind a non-loopback host without a token (not tested).

`~/opendesign-runtime/start.sh`:

```bash
#!/usr/bin/env bash
set -euo pipefail
. "$HOME/opendesign-runtime/env.sh"
set -a; . "$HOME/opendesign-secrets/od.env"; set +a   # exports OD_API_TOKEN
export OD_DATA_DIR="$HOME/opendesign-data"
export OD_BIND_HOST=0.0.0.0 OD_PORT=7456
export OD_ALLOWED_ORIGINS="http://localhost:7456,http://127.0.0.1:7456"
export NODE_ENV=production
PIDFILE="$HOME/opendesign-runtime/daemon.pid"
if [ -f "$PIDFILE" ] && kill -0 "$(cat "$PIDFILE")" 2>/dev/null; then echo "already running"; exit 0; fi
cd "$HOME/opendesign"
nohup node apps/daemon/dist/cli.js --no-open >> "$HOME/opendesign-runtime/daemon.log" 2>&1 &
echo $! > "$PIDFILE"
for i in $(seq 1 60); do
  curl -fsS -m 2 http://127.0.0.1:7456/api/health >/dev/null 2>&1 && { echo "healthy"; exit 0; }
  sleep 1
done
echo "not healthy after 60s; see daemon.log" >&2; exit 1
```

`~/opendesign-runtime/stop.sh` reads the pid file, sends `kill`, waits up to ten seconds, then `kill -9`, and removes the pid file.

```bash
~/opendesign-runtime/start.sh     # start
~/opendesign-runtime/stop.sh      # stop
```

Credential: `~/opendesign-secrets/od.env` in the sandbox, one line, `OD_API_TOKEN=...`, generated with `openssl rand -hex 32`. Rotate it by replacing the value and restarting. Do not copy it into the repo, a PR or chat.

### Host command and URL

The sandbox is named `dev` (`$SANDBOX_NAME`). Run this on the host:

```bash
sbx port publish dev 7456:7456
```

Then open `http://localhost:7456/` in the desktop browser. The draft is at `http://localhost:7456/projects/bookings-list-test/files/bookings/index.html`. The browser should show a sign-in prompt; use `open-design` and the token from `od.env`. Use `localhost` or `127.0.0.1`: `OD_ALLOWED_ORIGINS` allows only those two origins, so another host name needs adding there first.

### What was tested from inside the sandbox

Using the sandbox's non-loopback address and the `Host` and `Origin` headers a browser would send for `localhost:7456`:

| Request | Result |
| --- | --- |
| `GET /api/health` | 200 without auth (health is open) |
| `GET /api/projects` without auth, or with a wrong token | 401 |
| Same with Bearer token | 200 |
| UI page with Basic auth `open-design:<token>` | 200; without or with wrong password 401 |
| `POST` to write a file, Basic auth, `Origin: http://localhost:7456` | 200 |
| Same with `Origin: http://evil.example` | 403 "Cross-origin requests are not allowed" |
| Write without auth | 401 |

Limits to know:

- Basic and Bearer credentials travel in clear text over HTTP. OpenDesign's deploy notes say they need TLS outside localhost. Here the only hop is the sandbox port forward to the owner's own machine. Keep the published port bound to the host's loopback, and do not publish it on a shared network.
- The token is one shared secret, not per-user access.
- If the forwarded connection reaches the daemon as a loopback address, the token is skipped and no sign-in prompt appears. **Unverified.** If the owner sees no prompt, treat the port as open to anything on the host that can reach it.
- Live collaboration, presence and the in-app terminal were not tested.

### Owner steps (pending owner verification)

1. In the sandbox, run `~/opendesign-runtime/start.sh`; expect "healthy".
2. On the host, run `sbx port publish dev 7456:7456`.
3. Open `http://localhost:7456/` in the desktop browser. Note whether a sign-in prompt appears and sign in with `open-design` and the token.
4. Open project "Bookings list test" and its `bookings/index.html`. Check that the list, filters, chips and button render as the guide describes (teal accent in `v1`; the project now holds the blue-accent `Add booking` edit as its current revision).
5. Edit something in the browser (for example the page title text, or the file in the editor), and note whether the editor, the preview and the history list work.
6. Leave a comment on an element (the title has `data-od-id="page-title"`). In the sandbox, run `od comment list bookings-list-test <conversationId>` to confirm the agent can read it.
7. Confirm the edit appears in the same project in a second browser tab, and in the agent's view: `list_files` and `get_file` over MCP.
8. Run `~/opendesign-runtime/stop.sh` then `start.sh`, reload the browser, sign in again if asked, and confirm the edit and the comment are still there and the earlier revisions are listed.
9. Record which of view, comment and edit actions worked, and report any prompt, 401, 403 or blank page.

### Native desktop install

No sign that it is needed for viewing, commenting or editing: the web UI served from the sandbox covers them. The specific gap is capture: screenshot, PDF and image export exist only in the desktop runtime, and the agent in the sandbox cannot call it. A native desktop install would have its own separate data directory, so two live copies would diverge.

Recommendation: keep one live OpenDesign, the sandbox one. Share revisions one way, from the sandbox to the host, as exported HTML (`od export ... --format html`) or the project archive, and capture screenshots on the host from those exports. Do not run two live data directories for one design. Nothing was installed on the host.

## Known limits

- The MCP server cannot authenticate to a daemon behind the token, so the agent must run on the same machine as the daemon.
- Setup is source-only on Linux: the project publishes no Linux desktop build, and the Docker path was not tested.
- Preview capture and visual verification are not possible in the sandbox without approval of `deb.debian.org:80` (or another way to add browser libraries).
- Features that start OpenDesign's own agent runs, media generation, importers and the terminal are untested.

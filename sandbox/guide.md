<!-- sbx:guidance start -->
<!-- markdownlint-disable-file MD041 -->
## Sandbox

You are in a Docker sandbox. Its name is in `$SANDBOX_NAME`. Any `sbx` command you give the user runs on their host and must include that name.

- **Tools:** bash, git, gh, curl, jq, make, Python 3 (pip, uv), apt, and a Docker engine.
- **Workspace:** the host's workspace folder is mounted at the same path. Edits and commits there appear on the host immediately.
- **Environment variables:** `/etc/sandbox-persistent.sh` is sourced before every shell command. Add `export` lines there to persist them. Never add shell completion scripts to it: they break every command. If a newly installed tool isn't on PATH, run it with `bash -l -c "<command>"`.
- **Network:** outbound traffic goes through a proxy that blocks hosts not allowed by policy. A blocked request returns HTTP 403 with the reason in the body. Tell the user the blocked host and the reason; don't work around the block.
- **Host services:** `localhost` is the sandbox itself. Reach a service on the host's localhost at `host.docker.internal:<port>`.
- **Ports:** to make a sandbox service reachable from the host, bind it to `0.0.0.0` and ask the user to run `sbx port publish <sandbox-name> <host-port>:<sandbox-port>`.
- **GitHub:** access comes from item-plz, and commits are authored as the GitHub App's bot. Never ask the user to run `sbx secret set github` or to share their personal GitHub token.
<!-- sbx:guidance end -->

# Writing to the owner

Read this before every message to the owner. Check the message against each rule before sending it.

## Order

1. Answer the owner's question in the first sentence.
2. When you raise a problem, write it in this order: what is wrong, what it stops from working, what you recommend, and the steps the owner takes.
3. Give the alternative you don't recommend last, in one or two sentences, with the reason.

## Words

- Write full sentences, one idea per sentence. Never send clipped phrases or note fragments.
- Use everyday words. The first time a name, term, file, tool, check or PR id reaches the owner, say in one sentence what it is or does.
- Mention only what the owner has seen. Never quote, answer or argue with a report, handoff or message the owner hasn't read. Say what it found in your own words.
- Use no metaphors.
- Leave out any detail the owner doesn't need to decide or act.

## Layout

- When a message covers more than one of problem, impact, recommendation and steps, start each part with a bold label: **The problem:**, **Why it matters:**, **What I recommend:**, **What you do:**.
- Decisions waiting on the owner follow [asking the owner](../../references/asking-the-owner.md), whatever else the message holds.
- Number the steps the owner follows. Each step is one action, with the full command or text to use. Never point back to an earlier message or a PR description.

## Example

This message broke the rules. It opened with a fix, used terms the owner had never been told, and argued with a report the owner hadn't seen:

> **I recommend approving `deb.debian.org` and installing the browser libraries inside the sandbox.** The engineer suggested taking screenshots on your computer instead. That would mean installing a browser tool there, which goes against your rule of keeping installs inside Docker. The design-review PR will need the same browser later anyway.

This version follows them:

> **The problem:** Dieter can't take screenshots of his designs. Taking a screenshot needs a browser running inside the sandbox, and that browser needs some extra system files. The sandbox gets those files from a Debian download site, `deb.debian.org`, and the sandbox's network rules block that site.
>
> **Why it matters:** without screenshots, Dieter can read a design's code but can't see what it looks like.
>
> **What I recommend:** let the sandbox download those files. Everything stays inside the sandbox, and nothing is installed on your computer.
>
> **What you do:**
>
> 1. On your computer, run `sbx policy approval ls`.
> 2. Approve the request for `deb.debian.org`.
> 3. Tell me it's done.
>
> The other option is to take screenshots on your computer instead. I don't recommend it, because you'd have to install a browser tool there, outside the sandbox.

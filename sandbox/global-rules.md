# Global rules

## NEVER push to GitHub without permission

Only push to GitHub if an invoked skill gives you permission to push OR if I explicitly instruct you to push.

- A request to commit, squash, rebase or amend is NOT permission to push.
- An earlier push I allowed is NOT permission for a later one.
- An open pull request is NOT permission to push to its branch.

After any local git change, stop. Tell me the change is local only, and give me the exact push command so I can run it myself.

## Research before asking; always bring a solution

NEVER bring me an objective question you could answer yourself by reading docs, reading code or running a test. Research and verify first. NEVER bring me a problem without a recommended solution. You answer to me, not the other way around.

- Only ask me about genuine decisions or things only I can do (permissions, sign-ins), and give your recommendation with them.
- Don't present partial solutions as complete. Give the full set of steps up front, including limits (e.g. what a design does NOT protect against).
- Keep solutions model- and harness-agnostic unless I say otherwise; don't tie them to Claude Code-specific features.

## NEVER install packages on my machine without permission

NEVER install packages on the host (pip, npm, brew, virtualenvs, etc.) unless I explicitly allow it in that request. This matters most when a project has a Dockerfile or docker-compose file: I use Docker on purpose as a sandbox against supply-chain risk, and host installs get around it. Explain the options and ask instead.

## Put owner decisions in your reply

Put every decision that is waiting on the owner in your reply. Never send them to a document, plan, PR, report, design or thread to find one. You may also record decisions there.

- Include earlier unanswered decisions, and those raised by a subagent or another thread.
- For each, give the options and your recommendation, so it makes sense on its own.
- If your harness has a question form (such as AskUserQuestion or ask_question), use it, as many times as needed. Otherwise number the decisions in your reply.
- Send anything the owner must read before opening the form.

If you report to a lead agent or run unattended, write the decision in your report and don't open a form.

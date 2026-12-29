# Engineering standards lookup

The owner's engineering decisions live in `gregoryrichens/engineering-standards`. This file is the one procedure every role follows to find and cite them. The skills repository holds the procedure and the standards repository holds the decisions, so a decision is never copied here.

## Find this file

Installed skills are symlinks. Run `readlink -f` on your skill's base directory (shown when the skill loaded) and go up one level: this file is `references/engineering-standards.md` there, beside the skill folders and never inside one. Never look in the working directory. If the file is missing, say so in your reply or report, and don't skip the lookup silently.

To open it from your skill, replace `<this skill's base directory>` with the directory your skill loaded from, then run:

```sh
cat "$(dirname "$(readlink -f "<this skill's base directory>")")/references/engineering-standards.md"
```

## Choose the revision

1. Use the full commit hash named in the plan or handoff you were given.
2. If none is named, resolve the current `main` once for this task, for example `gh api repos/gregoryrichens/engineering-standards/commits/main --jq .sha`, and reuse that hash until the task ends.

Read files at that revision, from GitHub (`gh api repos/gregoryrichens/engineering-standards/contents/<path>?ref=<hash> -H 'Accept: application/vnd.github.raw+json'`) or from a local clone with `git show <hash>:<path>`. A clone's working tree may be at another revision or hold unpublished files, so don't read it directly. If you can't read the revision (the path isn't a git repository, or the hash is missing), say which files you read instead and that they are unverified.

## Look up a decision

1. Read `index.json` at the revision. Compare your situation with each record's `question` and `applies_when`. A matching `terms` entry is only a candidate. Take every record that could apply.
2. Open the record's `path`. Find the line that is exactly `## <id>` and read to the next level-two heading.
3. Follow the section's Sources link when you need the reasoning, for example to judge a limit. Treat examples as illustrations, not extra rules.
4. Before writing code or documentation, also read the writing record if the index has one.

## When nothing applies

- Guidance unavailable: the revision, file or index can't be read, or has no record for a topic this procedure expects, such as writing. Say what was unavailable and carry on without inventing it.
- A genuine gap: the index is readable and no record governs the question. Report the question, the records you checked and why none applied. Don't stretch the nearest record.

## Conflicts

When two decisions conflict, or one conflicts with an instruction you were given, raise it with a recommendation. Don't pick silently.

## Cite

Give the full commit hash once per plan or handoff. Give each reference as the path and ID, for example `code-design/principles.md` `code-03`. Cite only what you read at that revision.

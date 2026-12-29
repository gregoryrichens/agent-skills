# Engineering standards

The owner's engineering decisions are in the public repository [gregoryrichens/engineering-standards](https://github.com/gregoryrichens/engineering-standards). This file says how to find the ones that apply to a change. It doesn't copy them.

If you keep your own engineering standards, replace that repository with yours here.

## Look up relevant principles

1. **Choose a commit.** Use the full commit hash named in your plan or handoff. If none is named, take the latest commit on `main` with `gh api repos/gregoryrichens/engineering-standards/commits/main --jq .sha`, and use that same commit for the whole task. Using one commit keeps every decision you read from the same version of the standards.
2. **Read the index.** Read `index.json` at that commit with `gh api repos/gregoryrichens/engineering-standards/contents/index.json?ref=<hash> -H 'Accept: application/vnd.github.raw+json'`. Each record has a `question` and `applies_when`. Compare your change with them. A matching `terms` entry is only a candidate. Take every record that could apply.
3. **Read each matching record.** Open its `path` at the same commit and find the line that is exactly `## <id>`. Read down to the next level-two heading.
4. **Read the sources when the reasoning matters.** Follow the section's Sources link when you need to judge a limit. Treat examples as illustrations, not extra rules.
5. **Read the writing record first.** Before writing code or documentation, also read the writing record if the index has one.

If you can't read the commit, a file or the index, say which files you couldn't read and carry on without inventing guidance. If the index is readable and no record covers your question, report the question and the records you checked. Don't stretch the nearest record.

## Conflicts

When two decisions conflict, or one conflicts with an instruction you were given, raise it with a recommendation. Don't pick silently.

## Cite

Give the full commit hash once per plan or handoff. Give each reference as its path and ID, for example `code-design/principles.md` `code-03`. Cite only what you read at that commit.

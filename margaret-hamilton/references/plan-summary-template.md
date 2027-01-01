# Plan summary template

Send this for approval before writing any handoff. Keep each cell to a few words. Use `-` where a column doesn't apply.

## Plan: `<task name>`

| id | goal | module | kind | tier | depends on |
| --- | --- | --- | --- | --- | --- |
| `auth-api` | Add the login endpoint | auth | feature | sonnet | - |
| `auth-ui` | Add the login form | web | feature | sonnet | `auth-api` |

### Open questions

1. `<Question the human has to decide.>` Recommendation: `<your answer, and why in one line.>`

Write "None" if there are no open questions. Then ask each as [asking the owner](../../references/asking-the-owner.md) describes, instead of repeating this list, with the approval as the last question: approve the plan, or change it.

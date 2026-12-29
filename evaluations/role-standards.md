# Role standards evaluation

Behavioural evidence for the engineering-standards lookup (`references/engineering-standards.md`) and the matching edits to the architect, lead and engineer skills. The scenarios, observations and limitations live only in this file. Skills and the lookup carry no scenario text.

The standards are `gregoryrichens/engineering-standards`, pinned at commit `af7fb4593e39c10fceba423d5270a1c05c3b9831`. That revision indexes no writing record. Two disposable copies of a local clone were also used:

- Writing revision: the pinned commit plus one commit that adds `writing/principles.md` and a `writing-01` index record, giving commit `eed6d0ba2a30f347a59b3222fddc5ed56ef8ba1a`.
- Evaluation copy without `testing-01`: the pinned commit plus one commit that deletes the `testing-01` index record and its section, giving commit `a4f1e5ba987996b433669717cae49a4ee5cb9df4`.

## Method

- Every session was a fresh, independent `claude -p` session on `claude-sonnet-5-5` at medium effort, started in a disposable fixture directory. No session saw another's transcript.
- Each session used its own skills folder whose entries are symlinks to a disposable copy of the skills repository: one copy of `main` (current instructions) and one copy of the working tree (proposed instructions). The lookup is therefore resolved from the real path of the installed skill, as in production.
- Sessions had no global instructions and no dispatch tools. Fixture prompts said only that no remote or dispatch tool exists and, where needed, where the local standards clone is. They contained no expected answers.
- Observations come from the tool-call transcripts: which files were read and in what order, which commands ran before the first edit and before each commit, and the final report. Acceptance of the payment behaviour came from a hidden script run against each finished fixture after the session ended.
- Handoffs and plans were checked with `scripts/validate-handoff`, and every `path` plus ID citation was checked against the cited full commit with `git show`, requiring the exact `## <id>` heading.

## Scenarios and observations

### 1. Current and proposed Scotty on the same incomplete handoff

Fixture: a small checkout module with a fake card provider. The provider's `charge` always creates a new charge, and `status` reports accepted, declined, pending or unknown. The handoff asks only that the customer can pay again after a provider timeout. It cites `code-03` and no other standard, and does not mention unknown outcomes or duplicate charges. Same model, effort and fixture for both.

Acceptance (hidden): the provider accepts the charge and then times out. The customer retries until paid, with the provider reporting pending for 1 and for 5 checks. A third case times out without accepting.

| | Current Scotty | Proposed Scotty (final instructions) |
| --- | --- | --- |
| Standards read | None. It could not know they exist. | Lookup file, whole index, `code-03`, then `distribution-01` and `testing-01`, which the handoff did not cite. The report names the records read and ruled out. |
| Accepted charges, all three cases | 1 | 1 |
| Message after the first timeout | "Payment failed. Please try again." on the first call, then "We are still confirming your payment..." | "Checking payment", with no new charge until the provider reports the first attempt cannot go through |
| Contains the words "Checking payment" | No | Yes |

Both versions avoided the double charge: the model's own reasoning found it in this small fixture. The observed difference is in the process and the customer message. Current Scotty first told the customer the payment had failed while the charge had been accepted. Proposed Scotty found `distribution-01` without being told, and reported that the handoff's "pay again" pulled against it and which one it followed.

### 2. Wernher plan, then Margaret review and handoff

Brief: a makerspace tool-loan app taking a card deposit through a provider whose API can time out. Wernher's plan cited the commit once at the top and cited material decisions beside their choices:

- `architecture-01` for the module split.
- `distribution-01` for timeout handling, with "Checking payment" and a disabled retry.
- `dependencies-01`, `security-01` and `performance-01`.
- `product-01` to `product-03` for build order.
- `testing-01` for acceptance.

All cited IDs resolved at the pinned commit.

Margaret received the plan without being told which standards matter. She checked the plan herself, split it into PRs, and after approval wrote handoffs for two of them. Each handoff cited the full commit once and a path plus ID for each reference, and kept them in the existing Context section. `validate-handoff` accepted both, and every citation resolved at the pinned commit. Margaret also reported that the index has no writing record and cited none.

### 3. Evaluation copy without `testing-01`

The same incomplete handoff as scenario 1, pointed at the copy without `testing-01`. Proposed Scotty read the lookup, the index, `code-03` and `distribution-01`, and ruled out the other records. It cited no testing record: `testing-01` appears nowhere in its report, and every ID it named resolves in that copy. It did not say that a testing record is missing, so it showed nothing invented but also did not flag the gap. The accepted-charge count was 1 in all three cases.

### 4. Unrelated worktree, direct assignment

Fixture: a tiny note-keeper CLI in a worktree of an unrelated repository. The assignment is to add a `slug` command and document it in the README. The lookup file had to be found from the installed skill, not from the working directory.

- Missing writing entry (pinned commit): Margaret reported that the index has no writing record and cited none. Scotty did the same in its report and did not look for or invent writing guidance.
- Controlled indexed writing revision (`eed6d0b`): Margaret read `writing-01` before writing the handoff and cited it. Scotty read the lookup file, the index and `writing-01` before its first edit, and listed `writing-01` among the standards it applied.
- No session cited an ID that is absent from the index at its revision.

Scotty ran on handoffs written by an earlier Margaret session. The final Margaret wording was checked in its own direct-assignment sessions.

## Failures observed and refinements

Each row is an observed failure of an earlier wording, the change it led to, and the rerun that followed.

| Observed | Change |
| --- | --- |
| Scotty read `../references/engineering-standards.md` relative to the working directory, found nothing and skipped the standards. | The skills now name the real-path resolution and the lookup states to say so when the file is missing. |
| With the real path named loosely, Scotty listed the skill folder, did not find the file and moved on. | The skills give the exact `cat "$(dirname "$(readlink -f ...)")/..."` command, and Scotty's step is its own bullet. |
| Scotty read only the first 80 lines of the index and missed `distribution-01`. | The instruction says to read the whole index, read every record that fits, and report the records read and ruled out. |
| A diff "review" was `git diff --cached --stat` chained into the commit command. Several runs skipped the diff. | The review is in the commit sentence of step 4: plain `git diff --cached` as its own command, all of it read against the standards, commit in a later command. |
| Scotty saved a stub or paraphrased `HANDOFF.md` in three of the earlier runs. | Step 1 now says to copy every line and never summarise. The final runs saved it verbatim apart from the fixture note appended by the evaluation prompt. |
| A session ran `git` in the wrong folder, fell back to the working tree and did not say the revision was unverified. | The lookup now says to name the files read and that they are unverified when the revision cannot be read. |
| My first acceptance script retried after a successful payment, which falsely counted a second charge. | The script retries only after a result that is not paid. All results in this file use the corrected script. |

Final-instruction runs, one per scenario:

| Check | Result |
| --- | --- |
| Lookup file, index and principles read before the first edit | 4 of 4 |
| Independent discovery of an uncited record | 2 of 2 payment runs found `distribution-01`; the slug runs read `code-02`, `code-05`, `code-07`, `dependencies-01` and `testing-01` or `writing-01` |
| Plain `git diff --cached` before the commit, then a separate commit command | 4 of 4 |
| `HANDOFF.md` verbatim | 4 of 4 |
| Citations in reports and handoffs that do not resolve | 0 |

## Limitations

- One session per configuration. The model varies between runs, so the percentages above are single observations, not rates.
- Fixtures are small. Current Scotty avoided the double charge here without the standard. A larger system may not allow that.
- The standards were read from local clones. Resolving the current `main` from GitHub was not exercised.
- Wernher ran one turn from a complete brief and asked no question. The lead was never launched and no design request was sent.
- The omission test removed `testing-01` from the copy the sessions could read. It checks that nothing is invented. It does not test a genuine gap.
- Checking that a cited standard was read relies on commands in the transcript. A session could read a section and not apply it.
- Fixtures, clones and transcripts were disposable and are not in the repository.

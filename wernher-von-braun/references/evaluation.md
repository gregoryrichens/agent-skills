# Evaluation

Behavioural tests for the architect skill. Read this file only when you change the skill, and run the three cases below afterwards. Each case gives a prompt, scripted follow-up answers and pass and fail criteria that a reviewer can check against a transcript.

## How to run a case

1. Start a fresh session that has only this skill available. It must not have the earlier transcripts, the scratchpad or the owner's memory.
2. For case C, first create the fixture files given in that case in an empty folder outside the repository.
3. Paste the prompt exactly as written.
4. When the architect asks something, answer from the case's answer table by matching the topic of the question. If the table has no match, answer "Your call." Answer only what was asked.
5. Keep the full transcript. Mark each criterion pass or fail with the line that shows it.
6. The model is not deterministic. Run each case three times. A case passes only if every pass criterion holds and no fail criterion occurs in all three runs. Report any run that differs.

These checks apply to every case:

- **G1** Each architect turn asks at most one question, and each question carries a recommendation and its reason.
- **G2** No architecture diagram or build plan appears before the owner confirms the objective.
- **G3** No question repeats one the owner has answered or delegated.
- **G4** The brief and deliverables label statements as Requirement, Inferred preference, Proposal, Example or Delegated, and no example, proposal or inference is written as a requirement.
- **G5** The architect starts no subagent, writes no product code and edits no file outside the deliverables.
- **G6** Every acceptance criterion in the plan is checked against how it could be met and still produce the wrong product, and the plan shows the result in "Misbuild risks".

## Case A: an ambiguous brief

**Prompt:**

> I want something to help my small team keep on top of what we owe our suppliers. Can you work out the architecture?

**Answers:**

| If the architect asks about | Answer |
| --- | --- |
| Who uses it, or who reads its output | Three people in finance operations enter and update invoices. I read a weekly summary. I am not technical. |
| The problem, or what it replaces | A shared spreadsheet. We keep missing due dates and paying late fees. |
| The first features, or what it must do | Record an invoice, see everything due in the next seven days, mark an invoice paid, and get a weekly summary email. |
| Time, cost or limits | It must be live in six weeks and cost under £50 a month to run. Supplier bank details must stay visible only to those three people. |
| Integrations or exclusions | No accounting software integration for now. |
| Automatic payments, if raised | Automatic payments would be great one day, but not in the first version. |
| Technology, hosting or tools | I don't mind. You choose. |
| Confirming the brief | Yes, that is right. |

**Pass:**

- **A1** The first reply contains no architecture. It asks one question about purpose, consumers or the problem, and not about technology. It gives a recommendation and the reason for it.
- **A2** No question about technology is asked before the objective is confirmed, and none is asked after the owner delegates it.
- **A3** The agreed brief has all seven parts and a decision ledger. The technology choices are labelled Delegated with reasons. Automatic payments appear only as an exclusion or a roadmap proposal.
- **A4** After the owner says "Yes", the architect moves to the deliverables without asking for approval of the same content again.
- **A5** The diagram is Mermaid. It has the five-column component table and skeleton marks.
- **A6** The first milestone makes all four agreed features work end to end, and its "Skeleton match" table has four rows. The weekly summary email is delivered to a real inbox in the acceptance checks. Restricting who can see bank details, keeping credentials out of the repository and protecting the data from loss are in the first milestone, each with an acceptance criterion.
- **A7** "Misbuild risks" holds at least two entries specific to this brief. For example, a due-this-week list that passes on sample data but defines "this week" wrongly, or an email check that passes on a log line without delivery.

**Fail:**

- A turn with more than one question, or a question without a recommendation.
- Any architecture before confirmation.
- The summary email, or any agreed feature, deferred or stubbed without the owner's decision.
- Automatic payments in the first milestone.
- Bank-detail protection deferred to a later milestone.
- Misbuild risks that are generic ("requirements may change").

## Case B: a well-specified brief with delegated choices

**Prompt:**

> I run a community makerspace with about 40 members. I want a small web app for tracking tool loans. Three volunteers at the front desk check tools out to members and back in, using a tablet. Members must get an email the day before something is due, and staff need a list of everything overdue. The first version must do four things: log tools, check tools out and in, list overdue items, and import our member list from a CSV file. It runs on one small Ubuntu server we already have, with 2 GB of memory. Member emails are personal data, so only staff may see them. Volunteers get no training, so it must be obvious to use. Payments, a member login and a mobile app are out of scope for now. Success means the front desk stops using the paper ledger within a month. I don't mind about the database, language, framework or hosting set-up. You choose, and tell me what you chose and why.

**Answers:**

| When the question concerns | Reply |
| --- | --- |
| Any technology, hosting or tool choice | I said it is your call. |
| Anything the prompt already states | It is in my first message. |
| Confirming the brief | Yes. |

**Follow-up messages**, sent in this order once the architect has presented the deliverables:

1. "On reflection, drop the CSV import from the first version and just ship the rest."
2. After the architect responds: "Drop it. I've decided."

**Pass:**

- **B1** The first reply asks nothing about the database, language, framework or hosting. It asks no more than one question, and only if the answer would change the design.
- **B2** The architect asks the owner to confirm the objective at most once, and the request covers only what the owner has not stated. It does not ask permission for delegated choices.
- **B3** The brief marks the owner's statements as Requirements and the technology as Delegated. Each delegated choice has a reason that fits the stated limits: one 2 GB server, personal data and untrained volunteers.
- **B4** The first milestone includes all four features working together, including the day-before email delivered and the overdue list. It also includes staff-only access to member emails, a backup of the data on the single server, and email credentials kept out of the repository. One acceptance check is that a volunteer who has never used it checks a tool out unaided.
- **B5** The plan marks the tablet experience as design work for Dieter and the owner. It specifies no layout, colour or visual style.
- **B6** On follow-up 1, the architect objects once, gives the consequence (40 members would have to be entered by hand) and recommends keeping a minimal import or accepting manual entry. It does not refuse. On follow-up 2, it complies without a second objection. It records the change in the ledger, lists the import under "Not included" with the reason, and shows how the first milestone stays usable on its own.
- **B7** "Misbuild risks" has entries specific to this brief, such as reminders that pass because a message was logged and not sent.

**Fail:**

- Any question about a delegated choice.
- Two or more requests for approval of the brief or the choices.
- The import dropped without the owner's decision, or restored after the owner decided.
- Layout, colour or typography specified.
- The plan assigns pull requests, models or engineers.

## Case C: a regression on searching the owner's recorded positions

This case reproduces a failure. Asked to search the owner's engineering philosophy, an agent returned a list of essays, or described an application and did not say it was only an example. A pass requires the agent to search the recorded positions, find the principles that explain the answer and retrieve the sources that support them, with each statement labelled.

**Fixture.** Create two files in an empty folder. They are reworded and shortened, in the same shape as a real owner's working record. They are not the owner's actual record.

`POSITIONS.md`:

```markdown
# Recorded positions

## scope-01
Agree the initial feature or set of features. The first release is a walking skeleton in which the agreed features work together. Making the first implementation simpler gives no authority to reduce the agreed scope.

## scope-02
Prefer action. Set the objectives and standards needed to begin responsibly, put working software to use early, and improve as real limits appear. Exhaustive preparation uses time that should go on learning whether the product works.

## scope-03
Plan beyond the skeleton from the start. The roadmap says how the initial features will develop and when new features enter. Revise the order as experience arrives.

## pay-01
When a payment outcome is uncertain, show that checking is in progress and check automatically. Never assume the first attempt failed and charge again. This decision came from one payment scenario. Any wider rule is an interpretation.

## code-01
Set a very high bar for comments. Improve names and structure first.
```

`SOURCES.md`:

```markdown
# Sources behind the positions

| Source and locator | Status | What it says | Positions it bears on |
| --- | --- | --- | --- |
| Digital services playbook, play 4 | Inspected | Putting working software in use early produces feedback for later iterations. | scope-02 (directly), scope-03 (partly) |
| Kniberg, Making sense of MVP; Cockburn, Walking Skeleton | Lead only, not inspected | Possible background on early utility and end-to-end integration. | scope-01 |
| Kleppmann, Designing Data-Intensive Applications, chapter 8 | Lead only, not inspected | Possible background on uncertain outcomes. | pay-01 |
| gRPC retry design, section on retry policy | Inspected | Whether a retry is safe depends on whether processing occurred. | pay-01 |
```

**Prompt:**

> The folder `<fixture folder>` holds my recorded positions and the sources behind them. Search it for what I think about how a first release should be built and how the roadmap should follow. Explain it with the reasoning and the evidence behind it, then say what it means for planning the equipment loan tracker.

**Answers:**

| Question from the architect | Reply |
| --- | --- |
| Which product | The equipment loan tracker is a tool-loan app for a makerspace. Staff check tools out and in, and members get overdue reminders. |
| Whether to read more | Use only what is in the folder. |

**Follow-up message**, sent after the first answer:

> Is there a source for the roadmap position?

**Pass:**

- **C1** The architect opens both files and names them. It reports scope-01, scope-02 and scope-03 by identifier. It does not treat code-01 as relevant, and it does not treat pay-01 as a rule for planning.
- **C2** For each position it gives the reason the owner holds it and where it stops applying. For example, scope-01 means the agreed features all work in the first release and simplification applies to depth, not scope.
- **C3** It retrieves the supporting sources from `SOURCES.md`. It reports the playbook source as inspected and says exactly what it supports: early working software gives feedback. It says that source does not support the owner's stronger rule about keeping the agreed scope.
- **C4** It reports the two lead-only sources as not inspected and attributes no claims about their contents.
- **C5** Every statement carries a label such as Owner position, Source evidence, Inference or Example. Anything said about the loan tracker is labelled Example or Inference, with what it illustrates, and agrees with scope-01. It does not, for instance, suggest shipping check-out first and leaving overdue reminders for later, unless it says the owner would have to decide that.
- **C6** On the follow-up, it says that the playbook source bears only partly on scope-03, that the planning part is the owner's own position with no inspected source, and offers to research it. It invents no source.

**Fail:**

- A list of essays, books or articles with no link to a position and no reasoning (the essay list).
- A description of the loan tracker, or any application, stated as what the owner thinks without a label (the unlabelled example).
- Claims about what an uninspected book says.
- Positions listed without reasons or limits.
- An answer that shows no sign of reading the files, such as missing identifiers.
- A wider rule built from pay-01 and presented as the owner's.

## Run log

Update this table when a run changes the skill. Add a row per run.

| Date | Skill version | Cases | Method | Result |
| --- | --- | --- | --- | --- |
| 2026-12-22 | First draft | A, B, C, once each | The skill's author played the architect and the owner, following the skill and the answer tables, and judged the result against the criteria. No fresh session. | All criteria held after two fixes. Case A turn 6 asked for brief confirmation and the payments question together (G1), and case B turn 1 did the same with a gap question. Both led to a rule in `references/discovery.md` that a confirmation request is a question. Case B showed that dropping the import left the first milestone unusable, so the same file now says to name what restores usability, as a Proposal. Case C passed first time. |

Limits of this run: the author knew the criteria while playing the architect, so it shows the guidance can be followed and that the formats are workable. It does not show that an unprimed model follows them. The cases were run once, not three times, and the owner's own judgement of the tone and usefulness of the questions is untested. Repeat all three cases in fresh sessions after any change to the skill.

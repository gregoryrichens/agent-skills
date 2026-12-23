# Deliverables

The engineering lead builds from these documents alone and cannot ask the owner what they meant. Write for a reader who has not seen your conversation. Say what is required, what is your choice and what is left out.

Put the documents where the project keeps its design documents. If it has none, use `ARCHITECTURE.md` for the brief and diagram, and `BUILD-PLAN.md` beside it for the plan. Do not create the module map (`modules.yaml`) or the design guide: they belong to the lead and to Dieter.

## One authoritative brief

`ARCHITECTURE.md` opens with the one authoritative copy of the confirmed brief from discovery (purpose, consumers, outcomes, artifacts, constraints, success criteria, exclusions) and the decision ledger. Keep the labels and ledger statuses from `references/discovery.md`. `BUILD-PLAN.md` opens with a link to that section and holds no copy of the brief or ledger. The diagram and plan refer to the brief and do not restate it. When the brief changes, change it in `ARCHITECTURE.md` only. If the project keeps its documents elsewhere, the brief goes in the first one the lead reads and the other documents link to it.

## Architecture diagram

Draw one Mermaid flowchart that shows the whole system at the level of major components. Use a table below it for what a diagram cannot say.

Show in the diagram:

- Each major component, and each external system or person it deals with.
- Each connection, labelled with the data or request that crosses it.
- Trust boundaries: where outside input enters, and where credentials or sensitive data live.
- Which components the walking skeleton needs, marked `(skeleton)` in the node name.

The table has one row per component, with these columns:

| Column | Content |
| --- | --- |
| Component | Name used in the plan. |
| Responsibility | One sentence on what it owns and what it must not do. |
| Technology | The choice, with the reason in a clause. Say whether it is a Requirement or a Delegated choice, and give the reason. |
| Outcome served | Which outcome in the brief it exists for. |
| Skeleton | Yes, or the milestone that brings it. |

Below the table, list the decisions that were hard to make and the ones that would be costly to reverse, each with its alternatives and its label. Add the open questions that remain.

An illustration of the format, with a made-up system:

```mermaid
flowchart LR
  Member([Member]) --> Web[Web app - skeleton]
  Web -->|check-out request| Api[API - skeleton]
  Api -->|reads and writes loans| Db[(Database - skeleton)]
  Api -->|overdue notice| Mail{{Email service}}
```

This is an example of the format only. It says nothing about what the owner needs.

## Build plan

Each milestone is a section with these parts:

- **Outcome:** what the consumer can do afterwards, in their words.
- **Features:** the features from the brief that it delivers or deepens.
- **Skeleton match** (first milestone only): a table of every agreed feature and what the skeleton does for it.
- **Safeguards:** the ones this milestone includes, as `references/incremental-delivery.md` describes.
- **Acceptance:** observable checks. Each says what a person does and what they see, and runs through the real flow, not a part of it.
- **Not included:** what a reader might assume is here and is not.
- **Depends on:** earlier milestones and components.
- **Evidence to gather:** what to look at afterwards and which decisions it could change.

After the first milestone, add a roadmap in two parts, evolution of agreed features and new features. Give each item a priority, a reason and a trigger, and mark new features as proposals. End the plan with a short "Reprioritisation" note saying when you will review the order and what evidence you will use.

Refer to components by the names in the architecture table so the lead can map each milestone to modules. Do not choose pull request boundaries, models or engineers.

## Self-review

Do this for each output before you present it. Look for the gap, change the document and then repeat the check on the change.

**1. The wrong-product check.** For every acceptance criterion, ask: how could an engineer meet this exactly and still build the wrong product? Look for these causes:

- The criterion tests a part, a mock or a stub, not the flow the consumer uses.
- The consumer is a developer or a test, not the person the brief names.
- A simplification dropped an agreed feature, or a feature works only in a form nobody would use.
- A vague word such as simple, fast, secure or intuitive carries the requirement.
- An example, proposal or inference was read as a requirement.
- The happy path passes but the safeguards are missing.
- A milestone passes its own checks but cannot be used on its own.
- An exclusion is not written, so an engineer fills the space.

For each gap, rewrite the criterion, add an end-to-end check, name the exclusion or ask the owner. Then add a line to a "Misbuild risks" section of the plan: the risk, and the criterion or exclusion that now blocks it.

**2. Traceability.** Every outcome and success criterion in the brief maps to a milestone and to an acceptance check. Every component has an outcome. Every exclusion appears in the plan's "Not included" parts, and nothing in the plan breaks one.

**3. Labels.** No example, proposal or inferred preference is written as a requirement. Every delegated choice has the ledger status and a reason, and none is described as something the owner asked for.

**4. Consistency.** Component names, milestone names and the skeleton marks match between the diagram, the table and the plan.

**5. Cold read.** Read only the deliverables as if you were the lead. Note anything you would have to guess, and fix it.

## Present to the owner

Open with what you built. If a decision still needs the owner, say which one matters most and give your recommendation. If none does, say so, ask for no approval and invent no decision. Then list what you decided on their behalf, what the self-review changed and what you left open. Do not paste the whole documents into the message.

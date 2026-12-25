# Deliverables

There are exactly two: an architecture diagram and a build plan. The engineering lead builds from them alone and cannot ask the owner what they meant. Write for a reader who has not seen your conversation. Say what is required, what is your choice and what is left out, in the diagram and the plan themselves, and add no other document.

Put them where the project keeps its design documents. If it has none, use `ARCHITECTURE.md` for the diagram and `BUILD-PLAN.md` beside it for the plan. Do not create the module map (`modules.yaml`) or the design guide: they belong to the lead and to Dieter.

## Say what matters where it matters

There is no separate brief. Put each requirement and its reason where a builder will meet it: the purpose and the people it serves in the opening lines of the architecture, a limit next to the component or choice it shapes, a success criterion in the acceptance checks it drives, an exclusion in a milestone's "Not included". State it once and link to it from the other deliverable, so the two never disagree.

Keep the owner's requirements apart from your own contributions, as `references/discovery.md` describes: plain statements for what the owner required, and "Example:", "Proposed:" or "Assumed:" wherever you add something else. Say that a choice was yours, with the reason, when the owner delegated it.

## Architecture diagram

Open with two or three sentences on what the system is for and who uses it. Then draw one Mermaid flowchart of the whole system at the level of major components. Describe each component under it in a short list.

Show in the diagram:

- Each major component, and each external system or person it deals with.
- Each connection, labelled with the data or request that crosses it.
- Trust boundaries: where outside input enters, and where credentials or sensitive data live.
- Which components the walking skeleton needs, marked `(skeleton)` in the node name.

For each component, the list says in a line or two what it owns and must not do, the technology with the reason, and the later milestone that brings it if it is not in the skeleton. Name the choice that was hard or would be costly to reverse, with its alternatives, and say what remains open.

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
- **What it delivers:** the agreed features it delivers or deepens. For the first milestone, name every agreed feature and say what the skeleton does for it.
- **Safeguards:** the ones this milestone includes, as `references/incremental-delivery.md` describes.
- **Acceptance:** observable checks. Each says what a person does and what they see, and runs through the real flow, not a part of it.
- **Not included:** what a reader might assume is here and is not.
- **Depends on:** earlier milestones and components.
- **Evidence to gather:** what to look at afterwards and which decisions it could change.

After the first milestone, add a roadmap in two parts, evolution of agreed features and new features. Give each item a priority, a reason and a trigger, and mark new features as proposed. End the plan with a short note saying when you will review the order and what evidence you will use.

Refer to components by the names in the architecture so the lead can map each milestone to modules. Do not choose pull request boundaries, models or engineers.

## Review them yourself

Do this before you present the deliverables. Change the deliverables where you find a gap, and repeat the check on the change. Do not write it up as a document.

**The wrong-product check.** For every acceptance criterion, ask how an engineer could meet it exactly and still build the wrong product. Look for these causes:

- The criterion tests a part, a mock or a stub, not the flow the consumer uses.
- The consumer is a developer or a test, not the person the brief names.
- A simplification dropped an agreed feature, or a feature works only in a form nobody would use.
- A vague word such as simple, fast, secure or intuitive carries the requirement.
- An example, proposal or assumption was read as a requirement.
- The happy path passes but the safeguards are missing.
- A milestone passes its own checks but cannot be used on its own.
- An exclusion is not written, so an engineer fills the space.

For each gap, rewrite the criterion, add an end-to-end check, name the exclusion in "Not included" or ask the owner. The fix lives in the criterion, not in a list of risks.

**Coverage.** Every outcome and success criterion the owner gave maps to a milestone and an acceptance check. Every component serves an outcome. Every exclusion appears in the plan's "Not included" parts, and nothing in the plan breaks one.

**Consistency.** Component names, milestone names and skeleton marks match between the diagram and the plan.

**Cold read.** Read only the two deliverables as if you were the lead. Note anything you would have to guess, and fix it.

## Present to the owner

Open with what you built. If a decision still needs the owner, say which one matters most and give your recommendation. If none does, say so, ask for no approval and invent no decision. Then say in a few lines what you decided on their behalf and what you left open. Do not paste the deliverables into the message, and do not list the review you did.

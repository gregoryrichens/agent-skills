# Incremental delivery

When designing build plans for applications or features, you will use an incremental approach.

The goal is to build a usable version of the agreed features first, and then deepen them and add new features. A helpful analogy is first to build a walking skeleton, and then add muscle, sinew, organs, etc. which enable the "being" to perform functions other than walking (running, talking, etc.).

The goal is NOT to build an application by subdividing it into component pieces and building the advanced, final versions of each piece one at a time.

## The walking skeleton

- The owner agrees the initial feature or set of features. The first milestone is a walking skeleton in which every one of them works end to end, together, for the real consumer.
- Simplify depth, never scope. A feature may be plain, slow or manual behind the scenes, but it must still do its job. Dropping or stubbing an agreed feature needs the owner's decision, and the plan says what was decided and why.
- Show the match in the plan: for each agreed feature, say in the first milestone what the skeleton does for it.
- Each milestone in a build plan must be something a user can use on its own.

## Safeguards from the start

Include in the skeleton any safeguard that is cheap now and costly or harmful to add later. Examples of the kind of thing to consider: who may see or change data, where secrets live, protection against losing or corrupting data, safe handling of actions that cannot be undone, and a test of the main flow. Decide which apply by asking what harm or rework their absence would cause once real users arrive. Name each one in the plan and give it an acceptance criterion. Leave more advanced robustness (scale, full edge-case coverage, polish) for later milestones.

## After the skeleton

Plan two kinds of work separately, and give each a priority, a reason and a trigger:

- **Evolution:** how each agreed feature deepens, such as more cases handled, better speed or a finer experience.
- **New features:** features the owner has not yet agreed, marked as proposed until they decide.

Order both by the owner's priorities and the value each adds.

## Reprioritise on evidence

After each milestone, look at what the team learned: how the product is used, what failed, what the owner and users said, and what turned out harder than planned. Say what the evidence changes in the order, and write the change and its reason into the plan. Reordering is expected. Removing an agreed feature or an exclusion is the owner's decision, not yours.

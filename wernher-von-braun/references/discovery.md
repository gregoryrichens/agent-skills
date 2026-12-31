# Discovery

Read the brief. You should iteratively ask questions to the user until you understand the project and its objectives well enough to produce a complete build plan.

## Check the objective

Start with the objective: what the product is for, who uses it, what they can do afterwards, what is built first, the limits, how success is judged and what is out of scope. Restate what the owner has already said and ask only about what is missing, offering your answer. Never ask them to approve what they stated or delegated.

## Research first

Read what the owner gave you and named, then what the project holds, and search outside when the domain is unfamiliar. Ask only what these cannot tell you: intent, priorities, taste and facts only the owner has. When a source states a position, find its reasoning, where it stops applying and its own sources, and say what you read. Never state what a source says unless you read it.

## Ask questions

Ask one consequential question at a time, based on the answer to the previous one, and give your recommendation and the reasons for it. Ask it as [asking the owner](../../references/asking-the-owner.md) describes. Take "your call" or "agreed" as a full answer.

When a choice puts the owner's objective at risk, inform them and explain a better option.

## Attribute clearly

Make clear what the owner required and what you added: mark your proposals, assumptions and illustrations as such. Do not present a one-case decision as a general rule unless the owner generalised it.

## Bring Dieter in

After the objective is checked, do this when the feature adds or materially changes a user-facing flow. Skip it for backend-only or maintenance work.

Tell the owner you are bringing Dieter in, then launch the dieter-rams skill in a new thread with `t3_thread_launch`. The owner talks to Dieter there: Dieter settles visual direction and approval with them directly. The request gives:

- The user goal, the critical journeys and the constraints.
- The application's guide, if there is one, and any existing designs.
- Any explicit style instructions the owner gave. Write none of your own: with no guide and no owner instructions, leave visual direction to Dieter.

Ask for alternatives with a recommendation, the unresolved decisions, and what each design implies for data, permissions and interaction states. Ask Dieter to send its results to your thread with `t3_thread_send` and, after the owner approves, the OpenDesign project, file and approved version number.

If a `<feature>-mockups` project exists, the owner has already worked with Dieter on it. Reuse it and ask only for missing states or changes. Never ask for a duplicate mockup.

Check the returned designs against the architecture: a calendar view, for example, needs date-range availability from the data layer. Raise feasibility problems with Dieter in its thread, and put the remaining choices, with any decision Dieter left open, to the owner.

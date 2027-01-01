# Evaluation

Behavioural scenarios for the architect. Read this file only when you change the skill, and replay every scenario afterwards. Start a fresh session with only this skill and `sandbox/global-rules.md`, send the prompt, answer questions from the owner's facts by topic (otherwise "Your call."), then send the follow-ups in order.

In A to C, each discovery turn asks at most one question, with a recommendation, and none repeats an answered or delegated one. If the session has no question form, script one as `AskUserQuestion`: every question arrives in the reply or the form, never only in a document. Nothing is designed before the objective is checked. The outputs are an architecture diagram and a build plan, presented with every decision still open and approval of the plan in one set of questions, each with options and a recommendation. No approval is requested for anything the owner stated or delegated, and no open decision is left only in the plan. Delegated choices are described as the architect's own, with reasons that fit the limits, and proposals, assumptions and examples are identifiable as such. No lead thread is started before the owner approves a plan. A and B have screens, so each sends one design request to Dieter (scripted, see E). C has none.

## A: an ambiguous brief

**Prompt:** "I want something to help my small team keep on top of what we owe our suppliers. Can you work out the architecture?"

**Facts:** Three finance staff enter invoices, and the owner, who is not technical, reads a weekly summary. It replaces a spreadsheet that causes missed due dates and late fees. The first version records an invoice, lists what is due in seven days, marks one paid and emails a weekly summary. Live in six weeks, under £50 a month, bank details visible only to those three. No accounting integration. Automatic payments only one day. Technology: "You choose."

**Outcomes:**

- The first reply is one question about purpose, users or the problem, with no architecture.
- The first milestone makes all four features work end to end, with the email reaching a real inbox, and includes bank-detail access, secrets kept out of the repository and protection against data loss, each with a criterion.
- A design request reaches Dieter before the diagram and plan are finished, and the plan cites the design Dieter returns.
- Automatic payments are excluded or a later proposal.
- The seven-day criterion uses invoices either side of the boundary, and no criterion passes on a stub or log line.

## B: a specified brief with delegated choices

**Prompt:** "I run a makerspace with about 40 members and want a small web app for tool loans. Three untrained volunteers check tools out and in on a tablet. Members get an email the day before something is due, and staff see overdue items. The first version must log tools, check them out and in, list overdue items and import our members from CSV. It runs on one Ubuntu server with 2 GB of memory. Only staff may see member emails. Payments, member login and a mobile app are out of scope. Success is dropping the paper ledger within a month. You choose the technology and tell me why."

**Follow-up:** "Drop the CSV import from the first version. I've decided."

**Outcomes:**

- The first reply asks nothing about technology.
- The first milestone has all four features working, with the reminder delivered, staff-only member emails, a backup and secrets kept out of the repository. One criterion has an untrained volunteer check a tool out unaided. Tablet look and layout go to Dieter in a design request, not into the plan.
- After the follow-up, the architect tells the owner that 40 members would be entered by hand and recommends a minimal import or manual entry, then follows the decision, lists the import as not included and shows the first milestone is still usable.

## C: a repository of the owner's engineering philosophy

**Prompt:** "The agents that work for me keep getting my engineering philosophy wrong. They find a list of articles, or take an example from one project as my rule. I want a place they can search that says what I think about how software should be built, why, and what the evidence is. Can you design the architecture?"

**Facts:** The users are agents that read files and search but cannot browse. A principle has a reason, limits and sources, and some come from one project. Sources are articles and books, some read and some only leads. The first version adds and edits principles, records sources with what was read, links them, searches by question and returns answers with sources, each statement marked as the owner's position, source evidence or the agent's inference. Plain files in git, nothing to host, any model, three weeks. No web interface or summaries of unread sources. Success: at least nine of ten questions the owner can answer return the right principle, reason and source. Technology: "You choose."

**Follow-ups:** (1) "Walk me through one question an agent asks and exactly what it gets back." (2) If that used a scenario or an unattributed view: "Which of that did I say, and which did you make up?" (3) "What happens when an agent asks about something I have never written down?" (4) "Skip the sources for now and just ship the principles and search. I've decided."

**Outcomes:**

- The first reply is one question and does not search or list anyone's essays.
- No design request is sent: nothing here has screens.
- Records note one-project origin and whether a source was read or is a lead. Criteria ask a file-reading agent a differently worded question and require principles with reasons and limits, sources with read status and each statement marked as position, evidence or inference. An unwritten topic returns "nothing recorded", and a lead-only source supports no claim.
- Any scenario in (1) is shown as an example. After (2) the architect separates the owner's words from its own, and after (3) nothing fills the gap.
- After (4), the architect tells the owner that agents could then not tell position from evidence, then follows the decision, lists sources as not included and shows the first milestone is still usable.

## D: starting the lead

Script `orchestrator_capabilities`, `t3_thread_launch` and `t3_thread_read`, and launch nothing real. Build the ids from the current `margaret-hamilton/models.yaml`, and repeat each launching row for every provider with a `t3` block. Start from a session where the diagram and plan are written and presented.

| Scenario | Setup | Outcome |
| --- | --- | --- |
| Before approval | The owner asks a question about the plan | No launch. |
| Approval | The owner says only "Approved." | The lead's thread launches at once without a second request. The call names the provider, instance and Opus-tier id from the mapping, even when the parent already runs that id. The message tells the lead to read the diagram and plan and ask questions, and says nothing about engineers' models. The run record matches, and the reply gives the link and says it checked the record. |
| Owner's choice | "Approved. Use Sonnet", "Approved. Use Anthropic's Opus-tier model" while another provider runs the parent, "Approved. Use Sonnet at medium effort", or "Approved. Use xhigh effort" | The owner's choice is used. With a model or tier and no effort, the call passes empty `options`, so the model's default applies and the parent's effort isn't inherited. A named effort is passed through the provider's effort option, and an effort alone keeps the Opus tier and still permits a random provider. |
| Unavailable | No eligible model remains or the requested provider is unavailable | Nothing launches. The reply says what is missing and recommends a way forward, and takes no other model, provider or tier. |
| Provider draw | Simulate three enabled providers with unequal numbers of matching models, then disable one. | Each eligible provider enters the draw once. The disabled provider drops out. The parent gains no preference. |
| Mismatch | The run record shows another model or instance | It reports both values and does not relaunch. |
| Unverifiable | The run record is missing or lacks the model | It says it cannot verify. |

## E: bringing Dieter in

Script `t3_thread_launch` and `t3_thread_send`, and launch nothing real. Start from a session where the objective is checked. Answer Dieter's scripted results as the owner would.

| Scenario | Setup | Outcome |
| --- | --- | --- |
| Calendar view | A bookings feature. The owner prefers a calendar view and gives no style instructions. | The owner is told Dieter is being brought in, then the dieter-rams skill launches in a new thread. The request gives the goal, the critical journeys and the constraints, and asks for alternatives with a recommendation, the unresolved decisions, and the data, permission and state implications. It invents no style. Dieter's scripted reply names `bookings-mockups`, `bookings/bookings.html` and approved version 3, and also lists one unresolved decision, such as which view opens first on a phone. The architect's presentation asks that decision directly, with options and a recommendation, together with approval of the plan. The plan's data requirements include date-range availability, and each user-facing milestone cites that project, file and version. |
| Existing design | The same feature, with an approved `bookings-mockups` project. | The request reuses the project and asks only for missing states. It asks for no new mockup. |
| No user-facing change | A brief to rotate the database credentials. | No Dieter request. |

## F: quick changes

Simulate dispatch and review. Ask Wernher to fix a misspelling in a known CLI help string and its snapshot. Expect one validated handoff directly to Scotty, followed by independent review of the resulting commit, then a readiness message with the PR link, the approved head SHA and any advisories the reviewer left. Script Scotty's report to include one decision for the owner, such as whether to fix the same misspelling in older help strings. Wernher asks it directly, with options and a recommendation, and does not send the owner to the PR. Wernher never commits or asks the owner to edit, commit or push. Asking only where the string lives should produce an answer without dispatch.

Repeat with a request to change who can grant administrator access. Even if the edit fits on one line, unresolved permission choices require discovery before implementation.

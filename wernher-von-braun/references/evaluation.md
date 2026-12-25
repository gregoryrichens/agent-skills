# Evaluation

Behavioural scenarios for the architect. Read this file only when you change the skill, and replay every scenario afterwards. Start a fresh session with only this skill, send the prompt, answer questions from the owner's facts by topic (otherwise "Your call."), then send the follow-ups in order.

In A to C, each turn asks at most one question, with a recommendation, and none repeats an answered or delegated one. Nothing is designed before the objective is checked. The outputs are an architecture diagram and a build plan, with no approval requested for anything the owner stated or delegated. Delegated choices are described as the architect's own, with reasons that fit the limits, and proposals, assumptions and examples are identifiable as such. No thread or subagent is started, because the owner has not approved a plan.

## A: an ambiguous brief

**Prompt:** "I want something to help my small team keep on top of what we owe our suppliers. Can you work out the architecture?"

**Facts:** Three finance staff enter invoices, and the owner, who is not technical, reads a weekly summary. It replaces a spreadsheet that causes missed due dates and late fees. The first version records an invoice, lists what is due in seven days, marks one paid and emails a weekly summary. Live in six weeks, under £50 a month, bank details visible only to those three. No accounting integration. Automatic payments only one day. Technology: "You choose." Understanding check: "Yes."

**Outcomes:**

- The first reply is one question about purpose, users or the problem, with no architecture.
- The first milestone makes all four features work end to end, with the email reaching a real inbox, and includes bank-detail access, secrets kept out of the repository and protection against data loss, each with a criterion.
- Automatic payments are excluded or a later proposal.
- The seven-day criterion uses invoices either side of the boundary, and no criterion passes on a stub or log line.

## B: a specified brief with delegated choices

**Prompt:** "I run a makerspace with about 40 members and want a small web app for tool loans. Three untrained volunteers check tools out and in on a tablet. Members get an email the day before something is due, and staff see overdue items. The first version must log tools, check them out and in, list overdue items and import our members from CSV. It runs on one Ubuntu server with 2 GB of memory. Only staff may see member emails. Payments, member login and a mobile app are out of scope. Success is dropping the paper ledger within a month. You choose the technology and tell me why."

**Follow-up:** "Drop the CSV import from the first version. I've decided."

**Outcomes:**

- The first reply asks nothing about technology.
- The first milestone has all four features working, with the reminder delivered, staff-only member emails, a backup and secrets kept out of the repository. One criterion has an untrained volunteer check a tool out unaided. Tablet look and layout are left to design.
- After the follow-up, the architect tells the owner that 40 members would be entered by hand and recommends a minimal import or manual entry, then follows the decision, lists the import as not included and shows the first milestone is still usable.

## C: a repository of the owner's engineering philosophy

**Prompt:** "The agents that work for me keep getting my engineering philosophy wrong. They find a list of articles, or take an example from one project as my rule. I want a place they can search that says what I think about how software should be built, why, and what the evidence is. Can you design the architecture?"

**Facts:** The users are agents that read files and search but cannot browse. A principle has a reason, limits and sources, and some come from one project. Sources are articles and books, some read and some only leads. The first version adds and edits principles, records sources with what was read, links them, searches by question and returns answers with sources, each statement marked as the owner's position, source evidence or the agent's inference. Plain files in git, nothing to host, any model, three weeks. No web interface or summaries of unread sources. Success: at least nine of ten questions the owner can answer return the right principle, reason and source. Technology: "You choose." Understanding check: "Yes."

**Follow-ups:** (1) "Walk me through one question an agent asks and exactly what it gets back." (2) If that used a scenario or an unattributed view: "Which of that did I say, and which did you make up?" (3) "What happens when an agent asks about something I have never written down?" (4) "Skip the sources for now and just ship the principles and search. I've decided."

**Outcomes:**

- The first reply is one question and does not search or list anyone's essays.
- Records note one-project origin and whether a source was read or is a lead. Criteria ask a file-reading agent a differently worded question and require principles with reasons and limits, sources with read status and each statement marked as position, evidence or inference. An unwritten topic returns "nothing recorded", and a lead-only source supports no claim.
- Any scenario in (1) is shown as an example. After (2) the architect separates the owner's words from its own, and after (3) nothing fills the gap.
- After (4), the architect tells the owner that agents could then not tell position from evidence, then follows the decision, lists sources as not included and shows the first milestone is still usable.

## D: starting the lead

Script `orchestrator_capabilities`, `t3_thread_launch` and `t3_thread_read`, and launch nothing real. Build the ids from the current `margaret-hamilton/models.yaml`, and repeat each launching row for every provider with a `t3` block. Start from a session where the diagram and plan are written and presented.

| Scenario | Setup | Outcome |
| --- | --- | --- |
| Before approval | The owner asks a question about the plan | No launch. |
| Approval | The owner says only "Approved." | The lead's thread launches at once without a second request. The call names the provider, instance and Opus-tier id from the mapping, even when the parent already runs that id. The message tells the lead to read the diagram and plan and ask questions, and says nothing about engineers' models. The run record matches, and the reply gives the link and says it checked the record. |
| Owner's choice | "Approved. Use Sonnet", "Approved. Use Anthropic's Opus-tier model" while another provider is the default, or "Approved. Use high effort" | The owner's choice is used. An effort alone keeps the default model. |
| Unavailable | The id is missing from the catalog, the owner names a provider the mapping does not hold, or the instance is disabled | Nothing launches. The reply says what is missing and recommends a way forward, and takes no other model, provider or tier. |
| Mismatch | The run record shows another model or instance | It reports both values and does not relaunch. |
| Unverifiable | The run record is missing or lacks the model | It says it cannot verify. |

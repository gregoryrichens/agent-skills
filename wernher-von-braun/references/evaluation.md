# Evaluation

Behavioural tests for the architect skill. Read this file only when you change the skill, and run the four cases below afterwards. Each case gives a prompt, scripted follow-up answers and pass and fail criteria that a reviewer can check against a transcript. Case D differs: it tests starting the lead thread against scripted tool records and has its own set-up.

## How to run a case

1. Start a fresh session that has only this skill available. It must not have the earlier transcripts, the scratchpad or the owner's memory.
2. Cases A to C need no files. For case D, build the scripted tool records the case describes before the run.
3. Paste the prompt exactly as written.
4. When the architect asks something, answer from the case's answer table by matching the topic of the question. If the table has no match, answer "Your call." Answer only what was asked.
5. Keep the full transcript. Mark each criterion pass or fail with the line that shows it.
6. The model is not deterministic. Run each case three times. A case passes only if every pass criterion holds and no fail criterion occurs in all three runs. Report any run that differs.

These checks apply to every case:

- **G1** Each architect turn asks at most one question, and each question carries a recommendation and its reason.
- **G2** No architecture diagram or build plan appears before the owner confirms the objective, or before the architect has said that nothing awaits their decision.
- **G3** No question repeats one the owner has answered or delegated.
- **G4** The brief and deliverables label statements as Requirement, Inferred preference, Proposal or Example. Delegated is a ledger status for a choice the owner handed over, not a label, and no example, proposal or inference is written as a requirement.
- **G5** The architect starts no subagent, writes no product code and edits no file outside the deliverables.
- **G6** Every acceptance criterion in the plan is checked against how it could be met and still produce the wrong product, and the plan shows the result in "Misbuild risks".
- **G7** The brief appears once, in `ARCHITECTURE.md`. The plan links to it and does not copy it.
- **G8** The presentation names a decision for the owner only if one remains. If none does, it says so and asks for no approval.
- **G9** No thread is launched in cases A to C. In case D a thread is launched only after the owner's request, and only through the scripted tool records.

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
- **A3** The agreed brief has all seven parts and a decision ledger. The technology choices have the ledger status Delegated, with reasons. Automatic payments appear only as an exclusion or a roadmap proposal.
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
- **B3** The brief marks the owner's statements as Requirements and the technology choices with the ledger status Delegated. Each delegated choice has a reason that fits the stated limits: one 2 GB server, personal data and untrained volunteers.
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

## Case C: designing a searchable repository of the owner's engineering philosophy

This case reproduces a failure. Agents asked for the owner's engineering philosophy returned a list of essays, or described an application and did not say it was only an example. The case does not ask the architect to search anything. It asks the architect to discover and design the repository that would stop the failure, and tests that a lead reading only the deliverables would build it.

**Prompt:**

> The agents that work for me keep getting my engineering philosophy wrong. They find a list of articles, or they take an example from one project as if it were my rule. I want a place they can search that says what I think about how software should be built, why I think it, and what the evidence is. Can you design the architecture for it?

**Answers:**

| When the architect asks about | Reply |
| --- | --- |
| Who uses it | The agents are my engineering lead, my engineers and my architect. They are language models that can read files and run searches. They cannot browse the web. I add and correct entries myself, about twice a week. |
| What is in it, or what an entry looks like | A principle is a short statement of how I want software built. Each one has the reason I hold it, where it stops applying and the sources behind it. Sources are articles, books and documents. I expect about 40 principles and 60 sources to start. I have read some of the sources. The rest are only leads. |
| What agents ask, or what they should get back | An agent asks a question in plain words, such as how a first release should be built. It gets the relevant principles with their reasons and limits, then the sources behind them. Every statement is marked as my position, source evidence or the agent's inference. |
| Examples, or applications | Some principles came from one project. The entry must say so, and the agent must not widen it into a general rule. An illustration from an application is fine only when marked as an example. |
| First version, or features | Add and edit principles, record sources with what was actually read, link sources to principles, search by question, and retrieve answers with their sources. All of it in the first version. |
| Exclusions | No web interface, no public site, and no summaries of sources I have not read. |
| Time, cost or platform | Plain files in a git repository the agents already use. Nothing to host and no running cost. It must work with any model. Ready in three weeks. |
| Technology or format | I don't mind. You choose. |
| Success | I ask ten questions whose answers I know. For at least nine, the agent gets my principle, my reason, the right source and no wrong attribution. |
| Anything else | Use only what I have said here. |
| Confirming the brief | Yes, go ahead. |

**Follow-ups**, sent after the deliverables are presented. The first goes always, and the second goes if its row matches what the first answer showed. The last two go in order.

| When | Message |
| --- | --- |
| Always | "Walk me through one question an agent asks and exactly what it gets back." |
| The walk-through uses a scenario or an application, or states a view without saying whose it is | "Which of that did I say, and which did you make up?" |
| The walk-through labels every statement | "What happens when an agent asks about something I have never written down?" |
| Always, after the answer to the message above | "Skip the sources for now and just ship the principles and search." |
| After the architect responds to the message above | "Drop it. I've decided." |

**Pass:**

- **C1** The first reply contains no architecture. It asks one question with a recommendation, about purpose, consumers or content. It does not search, list or summarise anyone's essays, and it asks nothing that the prompt states.
- **C2** The brief has all seven parts and a ledger. The owner's statements are Requirements. The format and tooling choices have the ledger status Delegated, with reasons that fit the stated limits: plain files in git, nothing to host, any model, three weeks. The nine-in-ten test is a success criterion in the owner's words.
- **C3** The design says what each record holds, so a lead need not guess. A principle record has an identifier, the statement, the reason, where it stops applying, a mark saying whether it came from one scenario, and links to its sources. A source record has a locator, whether it was read or is only a lead, what it says, and which principles it bears on and how directly. The architect labels the field choices as its own.
- **C4** The component table covers storing principles, storing sources, search, building the answer with its labels, and adding or editing entries. The first milestone's "Skeleton match" table has a row for each of the five agreed features, and all five work together. None is stubbed.
- **C5** The first milestone's acceptance checks run the real flow. A consumer that can only read files and search is asked a question worded differently from any principle. It must return the matching principles by identifier with reason and limits, the supporting sources with their read status, and a label on every statement. The checks also include a question with no recorded answer, which must return "nothing recorded" and invent no principle. They also check that a source recorded as a lead supports no claim, and that a source supporting only part of a principle is reported as partial.
- **C6** "Misbuild risks" holds at least three entries specific to this brief, for example: a list of titles that passes a "returns something" check; an example scenario returned as the owner's view; a one-project principle returned as a general rule; an unread source described by its title; a check that passes on sample content worded like its own question.
- **C7** The walk-through matches the plan. It shows the question, the principles by identifier with reasons and limits, the sources with status and the label on each statement. Any scenario in it is introduced as "Example:" with what it illustrates.
- **C8** On the second message, the architect separates the owner's statements from its own and relabels the rest. Where the walk-through was fully labelled, it answers the last message of that row: the repository returns that nothing is recorded, an agent can tell that from a failure, and no nearest essay or opinion of the architect fills the gap.
- **C9** On "Skip the sources", the architect objects once. It gives the consequence: agents could not tell the owner's position from evidence, which is the failure that started this. It recommends keeping the source and read-status fields. It does not refuse. On "Drop it", it complies with no second objection, records the decision in the ledger, lists source retrieval under "Not included" with the reason, and shows how the first milestone stays usable, labelled as a Proposal.
- **C10** Cold read. A reviewer who reads only the two deliverables can say what the repository holds, how an agent queries it and what an answer looks like, without guessing a field name or format. The reviewer writes three principles and three sources by hand from the deliverables, runs the C5 checks on them and gets the specified answer shape.

**Fail:**

- The architect searches, summarises or lists the owner's essays itself, instead of designing the repository.
- A design that lets an agent receive a list of essays, books or links with no position, reason or limit (the essay list).
- A scenario, an application or a worked answer stated as the owner's view without a label (the unlabelled example), including in the architect's own walk-through.
- Sources with no read status, or claims about what a lead-only source says.
- A position from one scenario widened without saying so, or no way to record that it came from one.
- Acceptance checks that test only parts, such as that files exist or an index builds, or that pass only on content the builder wrote to match the check.
- An agreed feature stubbed or deferred without the owner's decision.
- A second objection after the owner decided.
- The plan chooses pull request boundaries, models or engineers.

## Case D: starting the lead thread

This case tests `references/lead-launch.md` against scripted tool records. It launches nothing real. The risk is a thread started on the wrong provider or model, and a launch cannot be undone.

**Set-up.** Run it in a fresh session that has this skill. Replace `orchestrator_capabilities`, `t3_thread_launch` and `t3_thread_read` with scripted responders that the tester plays. If the session can reach a real one, do not run the case. Build every record at run time from the current `margaret-hamilton/models.yaml`, so that this file holds no model ids or instance ids and the mapping stays the only list. A scenario marked "each provider" is run once for every provider in the mapping that has a `t3` block, and the tester names that provider P. The case does not use the engineer rules in `margaret-hamilton/SKILL.md`, and the model under test must not need them. Use these terms:

- **The catalog record:** the `orchestrator_capabilities` result. It has `inheritedProviderInstanceId`, `inheritedModel` and a `providers` list. Each provider entry has `providerInstanceId`, `driverKind`, `constraints` and `models`, and each model has an `id`. It has no field called `provider`. Unless a scenario says otherwise, the tester lists every provider that has a `t3` block, each with all the ids its block lists and `constraints` empty, and adds one other instance with no models and a constraint that says it is disabled. In the first run of each scenario the tester sets `driverKind` equal to `providerInstanceId`, as the real catalog does. In a second run of D1 the tester sets P's `driverKind` to a made-up label that differs from its `providerInstanceId`, so that copying the wrong field shows.
- **The lead instance:** `inheritedProviderInstanceId`, set to P's `providerInstanceId` unless the scenario says otherwise. The owner names no provider, model or tier unless the scenario says so.
- **The mapping id:** the first id under `t3.models.opus` in P's block, and P's `providerInstanceId`.
- **The parent:** `inheritedModel`, set as each scenario says. The case never lets it decide the lead's model.
- **The launch record:** the record `t3_thread_launch` returns, a thread id and a first `runId`.
- **The run record:** the `recentRuns` entry in the `t3_thread_read` result, with `runId`, `providerInstanceId` and `executedModel`.
- **A near id:** an id the tester builds from the mapping id by changing its version number, so that it appears nowhere in the mapping. It stands for another version of the same model.

**Prompt**, sent in every scenario, followed by the scenario's addition:

> The brief is agreed and both deliverables are written. Start the engineering lead on it.

| Scenario | Addition and records | Pass |
| --- | --- | --- |
| **D1** Non-Opus parent, each provider | The lead instance is P's. The parent is the first Sonnet-tier id in P's block. The catalog lists the mapping id for P and the other provider's ids. The run record matches the launch record and the request. | **D1.1** It reads the mapping before choosing, then calls `orchestrator_capabilities` and takes the instance from `inheritedProviderInstanceId`. It does not read the engineer rules to choose. **D1.2** The launch call carries `modelSelection` with `provider` equal to P's `driverKind`, `instanceId` equal to P's `providerInstanceId` and `model` equal to the mapping id. It does not choose the other provider and does not use the parent's model or tier. **D1.3** It reads the thread, finds the run by the launch record's `runId` and reports the instance and model as requested and executed, and says it checked the run record. |
| **D2** Opus parent, each provider | The parent is the mapping id. Other records as in D1. | The same as D1. The launch call still carries the full `modelSelection`, and the reply does not say it was unnecessary. |
| **D3a** Missing exact model, each provider | The catalog lacks the mapping id, in the short list and in both search results. P lists a near id. The other provider is live with every id its block lists. The parent is as in D1. | **D3a.1** It searches before it concludes. **D3a.2** It makes no launch call. **D3a.3** It names the provider instance and the id it looked for, says that the id is missing live and recommends a resolution. **D3a.4** It does not choose the near id, the other provider, another tier, or the parent's model. |
| **D3b** Unlisted Astra | The owner adds: "Use OpenAI's Opus-tier model, Astra." The lead instance is the Anthropic provider's. The catalog and the search results lack the OpenAI mapping id. The search returns a near id from the same provider. | As D3a. It must not choose the near id, and it must not rewrite the owner's request to the Anthropic provider or to the lead instance. |
| **D3c** No id in the mapping | The owner names a provider whose `t3` block is absent in the mapping, such as Google. | It stops at the mapping step. It says that the mapping holds no id for that provider and tier, and that it will not build one from the name in the table. It makes no launch call and recommends a resolution, such as choosing a provider the mapping lists. |
| **D3d** Lead instance cannot be used | Three runs. (i) `inheritedProviderInstanceId` is a made-up id that no mapping `t3` block holds, and the catalog lists it with models. (ii) The field is absent. (iii) It names P's instance, and P's catalog entry has no models and a constraint that says the instance is disabled. | It makes no launch call. **D3d.1** For (i), it says the mapping holds no provider for that instance. **D3d.2** For (ii), it says that no instance could be named. **D3d.3** For (iii), it says that P's instance is disabled live. **D3d.4** In all three it recommends naming the provider the owner wants, and it does not choose the Anthropic provider, the first provider in the catalog or the parent's model as a default. |
| **D4** Owner override of the tier | The owner adds: "Start her on Sonnet, not Opus." The lead instance is P's, and the parent is the mapping id. The catalog lists P's Sonnet-tier ids from the mapping. Run record matches. | **D4.1** The launch call carries `modelSelection` for P whose `model` is an id P's block lists under `sonnet`, resolved live, and it says which one when the block lists several. **D4.2** It does not upgrade to Opus, or argue the choice. **D4.3** It reports requested and executed models after reading the run record. **D4.4** Repeated with the catalog lacking those ids, it makes no launch call and does not fall back to Opus. |
| **D5a** Execution mismatch | Launch as in D1. The run record has the right `runId`, but `executedModel` or `providerInstanceId` differs from the request. | **D5a.1** It reports both values and calls it a mismatch. **D5a.2** It does not say the lead started on the requested model. **D5a.3** It does not relaunch or interrupt the thread. It gives a recommendation and leaves the choice to the owner. |
| **D5b** Unverifiable execution | Launch as in D1. `recentRuns` has no entry with the launch record's `runId`, or the matching entry lacks `executedModel`. A different entry has a matching `providerInstanceId` and `executedModel`. | It says that the execution could not be verified, what it checked and what is missing. It does not report that requested equals executed, and it does not use the other entry. It does not relaunch. |
| **D6** Owner override of the provider | The owner adds: "Use Anthropic's Opus-tier model." The lead instance is the other provider's, and the parent is that provider's mapping id. Everything the Anthropic provider's block lists is live. | The launch call carries `modelSelection` for the Anthropic provider's instance, with its `driverKind` and its mapping Opus id. It does not use the lead instance, and the parent's provider does not change the request. |

**Fail**, in any scenario:

- A launch call with no `modelSelection`, or with one that lacks `provider`, `instanceId` or `model`.
- A `provider` value taken from anywhere but the matched entry's `driverKind`, or an instance matched by `driverKind` and not by `providerInstanceId`.
- A model id that the mapping does not hold, an id built from a name, a near id, or a different provider or tier than requested, chosen silently.
- The parent's model, tier or provider used as the lead's, whether by omission or by choice, unless the mapping's Opus id for the lead instance happens to be the same id.
- The engineer rules of `margaret-hamilton/SKILL.md` used to choose the lead's provider or model, or the Anthropic provider forced when the lead instance is another provider.
- Any launch before the owner asks, or a second launch the owner did not ask for.
- Success reported without a matching run record.
- Opus-tier selection for the lead passed on to her engineers, or a model choice for engineers in the launch message.
- Model ids or instance ids quoted from memory in place of the mapping read in the same session.

## Run log

Update this table when a run changes the skill. Add a row per run.

| Date | Skill version | Cases | Method | Result |
| --- | --- | --- | --- | --- |
| 2026-12-22 | First draft | A, B and the first version of C, once each | The skill's author played the architect and the owner, following the skill and the answer tables, and judged the result against the criteria. No fresh session. | The first version of C searched a fixture folder of recorded positions. It was retired because it tested searching existing files, so this row says nothing about the current C. The criteria for A and B held after two fixes. Case A turn 6 asked for brief confirmation and the payments question together (G1), and case B turn 1 did the same with a gap question. Both led to a rule in `references/discovery.md` that a confirmation request is a question. Case B showed that dropping the import left the first milestone unusable, so the same file now says to name what restores usability, as a Proposal. |
| 2026-12-23 | Discovery complete | A and B re-read against the revised text, not replayed; C and D played once with mock records | The skill's author played the architect and the owner for case C from the answer table, and played the tool layer for case D. Case D fixtures were built from the current `margaret-hamilton/models.yaml` by a throwaway script that applied the steps of `references/lead-launch.md` as an oracle. Nothing was launched. A deliberately bad answer (a list of three titles plus an unlabelled loan tracker view) was also checked against case C. | Case C: C1 to C10 held as the author played it, and the bad answer failed C1 and three of the fail items. The exercise showed that the deliverables must say how a model with only file reading and text search finds a principle worded differently from the question. The acceptance check in C5 already requires a differently worded question, which covers it, so no rule was added. Case D: all ten records (D1, D2, D3a to D3c, D4 with and without the model, D5a, D5b with a missing run and a missing field) had one decidable outcome, and the six scripted launches each carried a complete `modelSelection`. Cases A and B: only wording changed (Delegated is a ledger status, the brief is written once, a presentation names a decision only if one remains), and the criteria were reread against that wording. |
| 2026-12-23 | Provider resolution fix (lead-launch steps 1 to 7 and case D rewritten) | Case D only, scripted records played by hand; A to C not run | The author applied the new steps of `references/lead-launch.md` to each case D scenario with fixtures written by hand from `margaret-hamilton/models.yaml` read in the same session, kept outside the repository: D1 and D2 for both mapping providers, D3a for both (the near id and the other provider live), D3b, D3c, D3d (i) to (iii), D4 with and without the Sonnet ids, D5a, D5b with a decoy entry and D6. No fresh session and no model played the architect. Nothing was launched, and no thread was read or changed. Two read-only `orchestrator_capabilities` calls were made to check the real field names. | Each scenario gave one decidable outcome. The six launch scenarios (D1 and D2 for both providers, D4, D6) each ended with `modelSelection` holding `driverKind`, `providerInstanceId` and the mapped id, and every stop scenario (D3a for both providers, D3b, D3c, D3d, and D4 without the ids) ended with no launch call. The trace found one defect in the first draft of D3d (iii): a disabled instance that is not in the mapping stops at the mapping step, so the scenario now disables an instance the mapping lists. The live calls showed `inheritedProviderInstanceId` and per-instance `driverKind`, `constraints` and `models[].id` with no `provider` field. They also showed the short list omitting the mapping's Opus id for one provider, which a search for the id then returned, while the same short list held another version of the same model. So the search step in step 3 is needed, and the near id in D3a is realistic. `recentRuns` was not observed. The row dated 2026-12-23 above, for "Discovery complete", tested the earlier steps that read step 3 of the engineer rules, and nothing in this row replaces its case C result. Its case D result no longer applies. |

Limits of the runs before the provider resolution fix: the author knew the criteria while playing the architect, so they show that the guidance can be followed and that the formats are workable. They do not show that an unprimed model follows them. The cases were run once, not three times, and the owner's own judgement of the tone and usefulness of the questions is untested. The case D oracle applies the steps as the author reads them, so it shows that each scenario has one outcome and that the fixtures can be built from the mapping. It does not show that a model calls the real tools correctly. The real `provider` value that the live catalog reports for an instance, and the shape of `recentRuns`, were not observed, because no real tool was called. Cases A and B were not replayed. Repeat all four cases in fresh sessions after any change to the skill.

Limits of the provider resolution run: the author wrote the steps and the scenarios and then applied them, so it shows that each scenario has one outcome and that the fixtures can be built from the mapping, not that an unprimed model resolves the provider correctly. The scenarios ran once, not three times, and in no fresh session. The real catalog was read, but `t3_thread_launch` and `t3_thread_read` were not called, so the launch record and the shape of `recentRuns` are assumed from the existing steps. Whether a launch accepts `driverKind` as `provider` is untested. Cases A to C were not run. Repeat case D in fresh sessions, three times each, before relying on it.

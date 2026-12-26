# Mockups

The procedure for producing mockups in OpenDesign, with the approval-record template. The repo gets files only when the owner approves a design (step 9). `SKILL.md` has the decision rules. `references/opendesign.md` has the setup, the exact commands and the limits of each route. This file doesn't repeat them.

## 1. Check OpenDesign is running

Before any OpenDesign work, including reading a project:

```bash
curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:7456/api/health
```

If it isn't `200`, run `~/opendesign-runtime/start.sh`, then check again. If it still isn't `200`, stop and tell the owner. The session also needs the `open-design` MCP server. If its tools are missing, stop and say so: the setup is in step 2 of `references/opendesign.md`.

## 2. Settle the visual direction

Do this before creating anything in OpenDesign, even a draft.

1. **Look for a guide.** Check `design-systems/<slug>/DESIGN.md` and the application's own documentation. Read the whole guide, its tokens and its component catalogue.
2. **Look for style instructions.** Wernher's request or brief may carry explicit style instructions: colours, type, density, references. Only explicit instructions count. A feature description is not one, and nor is anything OpenDesign supplies by default (its default design system, a template, a starter style).
3. **Pick the case:**

| Found | Do |
| --- | --- |
| A guide | Follow it, including its usage limits (for example, how often the accent may appear on one screen). Use its tokens and components. Ask only about what it leaves open, and where it has no rule (for example, tables on narrow screens), record an open proposal instead of inventing one. If Wernher also gave style instructions, compare them with the guide and flag any difference. |
| Only Wernher's style instructions | Apply them. Don't ask what they already answer. Ask only about gaps that would change the design. |
| Neither | Go to step 3. This holds even when the request came from Wernher: Wernher has no visual direction to give. |

Flag a conflict between guide and instructions, or between either and a shared standard (for example, text contrast below 4.5:1), and put it to the owner with your recommendation. Don't pick a side. Carry on with everything the conflict doesn't touch. Show each element that depends on it as held: a dashed outline labelled with what is pending (for example, "colour pending"), so the owner sees where the decision lands.

## 3. Agree a direction with the owner

When there is neither a guide nor style instructions:

1. Collect what the owner has already said: earlier messages, the request, any brand material they pointed to.
2. Ask only about choices still open: tone, visual density, references they like or dislike. Ask them together, in one message, each with your recommendation.
3. In the same message, write the proposed direction in words, concrete enough to build from, and ask the owner to confirm it:

   ```markdown
   Proposed visual direction for <feature>:
   - Tone: <two or three adjectives, and what to avoid>.
   - Colour: <canvas, surface, text, muted text, border, one accent, status colours, as actual values>.
   - Type: <family, sizes for title, body and labels>.
   - Density and spacing: <row padding, spacing grid>.
   - Components: <the few controls the mockups will use>.
   - Reference: <any named reference, or none>.
   Confirm this and I'll start the alternatives, or tell me what to change.
   ```

4. **Stop.** Create nothing in OpenDesign until the owner confirms. If the owner is unavailable, say the mockups are pending and what you are waiting for.
5. After confirmation, save the agreed text in the OpenDesign project as `<feature>/direction.md`, with `write_file`. Nothing goes in the repo yet: at approval, copy it into the record's "Visual direction" section (step 9). A confirmed verbal brief is enough to proceed. Offer a full guide afterwards; don't require one.

## 4. Set up the project

1. One OpenDesign project per feature, with id `<feature>-mockups`. Create it with `create_project`. Pass `designSystem` only when a guide exists and has been installed as in step 3 of `references/opendesign.md`. Keep the `conversationId` in the result: `od comment list` needs it (step 8).
2. One HTML file per alternative: `<feature>/a-<name>.html`, `<feature>/b-<name>.html`, `<feature>/c-<name>.html`. Create them with `create_artifact`.
3. Each file starts with a `:root` block of tokens. With a guide, paste its `tokens.css` block unchanged. With a brief or Wernher's instructions, declare only the values they state. Everything below `:root` uses `var(--token)`. Check the source: the embedded `:root` matches the guide, every `var()` is declared, and no colour is written literally outside `:root`.
4. Give every top-level section a `data-od-id`.
5. Run `od lint` on the file as it sits on disk, at `~/opendesign-data/projects/<project>/<path>`: it takes a file path, not a project path. Fix what it reports. Note any finding the guide's own rules cause.
6. Design a way to show each state of a refined file without clicking, for example `#state=empty` on the file's address. The screenshots in step 7 need it.

## 5. Alternatives

For a substantial feature, make three different approaches to the same task. They must differ in structure, not in colour. Example for a bookings feature: a filterable list, a calendar and a task queue.

For each, write four lines, then a recommendation:

```markdown
### B. Calendar
- Favours: seeing the week's load at a glance.
- Build cost: high. A calendar grid, date maths and a tap target for each slot.
- Narrow screens: the week becomes a day view with a date strip.
- Accessibility: grid semantics, keyboard moves between days, and text alternatives for colour-coded slots.
```

End with one recommended alternative and the reason in a sentence. A small correction (a label, a spacing fix, one component) can use a single proposal with no alternatives.

## 6. Refine the selected alternative

Start when the owner selects one. Selection is not approval. Copy the chosen file to `<feature>/<name>-r1.html`, so the alternative stays as it was, and refine the copy. Answer the owner's comments in it. The refinement covers:

- **Desktop (1280 px) and narrow (390 px).** Say what each part does on narrow screens: a table that doesn't fit scrolls inside its card or stacks into cards. Never clip.
- **Keyboard and focus.** The tab order, the visible focus ring, and where focus goes after each action (a dialog, a filter change, a dismissed message).
- **States where they apply:** loading, empty, error and success. Each shows its message, what the user can do next, and how they leave the state. Include the empty search, not only the empty list: say what the user sees, which control restores the full list, and where focus lands.
- **Interaction notes.** A short list per control: what it does, what changes, what a screen reader announces.
- **Acceptance criteria.** Each is observable by someone who has the page open and the notes beside it, with no guessing:

```markdown
- Typing "zzz" in the search shows "No bookings match ‘zzz’" and a "Clear search" button.
- "Clear search" empties the field, restores the full list and moves focus to the search field.
```

Put the interaction notes and acceptance criteria in `<feature>/<name>-r1.md` in the OpenDesign project, next to the HTML, and link it from the page so the owner finds both together. At approval, copy its contents into the record (step 9), so an engineer finds the acceptance criteria in `approval.md`.

## 7. Self-check before showing the owner

1. Export each file as step 6 of `references/opendesign.md` describes, and capture it at 1280 px and 390 px in the Playwright container. Capture every state of the refined file too (`.../file.html#state=empty`). Keep the exports and screenshots outside the repo, always. Keep the screenshots to present to the owner in step 8. Use a taller `--window-size` for content below the fold. Add `2>/dev/null` to the container command: Chromium prints many harmless `dbus` errors. A line such as `68972 bytes written to file` confirms the PNG exists.
2. Open each screenshot and look at it. Fix layout problems (a clipped or overlapping column, wrapped dates, overflow, text on a low-contrast background) in the source, export again and recapture. Repeat until none is left.
3. Where a flow matters, such as recovering from an empty search, run it. Copy the exported file outside the repo, add a script that clicks through the flow and writes what it observes into the page, and load it with `chrome --dump-dom` in the same container. Never edit the real file for this.
4. State anything you couldn't check. The container renders the exported file, not OpenDesign, so the editor and comment mode are **unchecked**, and a missing font (Inter, for example) renders as a fallback.

## 8. Present to the owner

Send, in one message:

- the link to each alternative, as `http://127.0.0.1:7456/projects/<project>/files/<feature>/<file>.html` (never `localhost`);
- the desktop and narrow screenshots;
- the comparison and your recommendation;
- what is unchecked.

The owner's comments in OpenDesign are feedback. Read them with `od comment list <project> <conversationId>`. If you lost the id, `GET /api/projects/<project>/conversations` lists it. Answer each comment in your summary of changes. Make a change as a new revision of the file, and say so.

## 9. Record the approval

Write nothing in the repo until the owner says they approve a specific revision. Choosing an alternative, asking for changes or commenting is not approval. Until then everything stays in OpenDesign or outside the repo.

The application owns its approved designs, and OpenDesign's files live only inside the sandbox, which isn't backed up. So at approval, write exactly two files in the application's repo:

```text
design/features/<feature>/
  approval.md          # the record, below
  <feature>.html       # one exported copy of the approved OpenDesign file
```

List the revisions with `curl -s http://127.0.0.1:7456/api/projects/<project>/files/<path>/versions | jq '.versions[] | {version, id, current}'`. Record the approved revision's number and its id. Write `approval.md` from the template, with the owner's name and the date. Export the approved file to `<feature>.html` as step 6 of `references/opendesign.md` describes, and compare it with the OpenDesign file on disk. Copy `<feature>/direction.md` into "Visual direction" and the contents of `<feature>/<name>-r1.md` into "Interaction notes and acceptance criteria". Leave committing the files to the application's normal workflow.

Template:

```markdown
# Approval record: <feature>

- Owner: <name of the approving owner>
- Date approved: <YYYY-MM-DD>
- Guide: <guide path and commit or revision> | none: visual direction below, confirmed by the owner on <date>
- Selected alternative: <letter and name>, chosen by the owner on <date>
- OpenDesign: project `<project>`, file `<path>`, revision `v<number>` (`<versionId>`)
- Export: `<repo path of the exported HTML>`
- Approved states: <desktop, narrow, focus, loading, empty, empty search, error, success: list each one that applies>

## Visual direction
<The confirmed brief or Wernher's instructions, as agreed. Omit when a guide applies.>

## Interaction notes and acceptance criteria
<Copied from the notes file in the OpenDesign project.>

## Open items
<Anything the owner left undecided, any unchecked item, any flagged conflict.>
```

## 10. Later changes, and an example

A later exploration starts from a copy of the approved file in OpenDesign, in a new file or project, never from an edit of the approved revision. When the owner approves the new revision, update the same `approval.md` and replace `<feature>.html`. Git keeps the history.

Example of a finished record:

```markdown
# Approval record: bookings

- Owner: Alex Example
- Date approved: 2026-12-23
- Guide: none: visual direction below, confirmed by the owner on 2026-12-22
- Selected alternative: A, filterable list, chosen by the owner on 2026-12-22
- OpenDesign: project `bookings-mockups`, file `bookings/a-filterable-list-r1.html`, revision `v2` (`d63068cd-efbc-4844-94cb-e32caceda306`)
- Export: `design/features/bookings/bookings.html`
- Approved states: desktop, narrow, keyboard focus, loading, empty list, empty search, error, success

## Visual direction
Calm, data-first, quiet. Canvas #f6f5f1, surface #ffffff, text #1b1f23, one teal accent #0f766e for the primary action and the active filter. Inter at 14 px for body. 4 px spacing grid, dense rows. No gradients, no second accent.

## Interaction notes and acceptance criteria
- Typing "xyz" in the search shows "No bookings match ‘xyz’" and a "Clear search" button.
- Pressing "Clear search" empties the field, brings back the full list and puts focus on the search field.

## Open items
- Inter is not installed in the capture image, so type was checked in a fallback face.
- The editor and comment mode were not checked.
```

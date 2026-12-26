# Mockups

The procedure for producing mockups in OpenDesign. The application's repo gets nothing: approval is a label on a version in OpenDesign (step 9). `SKILL.md` has the decision rules. `references/opendesign.md` has the setup, the exact commands and the limits of each route. This file doesn't repeat them.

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
5. After confirmation, save the agreed text in the OpenDesign project as `<feature>/direction.html`, with `write_file`. On a later change, edit it in place. A confirmed verbal brief is enough to proceed. Offer a full guide afterwards; don't require one.

## 4. Set up the project

1. Name the feature: lowercase words joined by hyphens, naming the screen or task (for example `bookings`, `booking-filters`). Run `list_projects` before creating anything and reuse `<feature>-mockups` if it exists. A change to an existing feature always goes into its project, never a new one.
2. One OpenDesign project per feature, with id `<feature>-mockups`. Create it with `create_project` only if it doesn't exist. Pass `designSystem` only when a guide exists and has been installed as in step 3 of `references/opendesign.md`. Keep the `conversationId` in the result: `od comment list` needs it (step 8).
3. One HTML file per alternative: `<feature>/a.html`, `<feature>/b.html`, `<feature>/c.html`. Create them with `create_artifact`, and give each a title that names its approach.
4. Each file starts with a `:root` block of tokens. With a guide, paste its `tokens.css` block unchanged. With a brief or Wernher's instructions, declare only the values they state. Everything below `:root` uses `var(--token)`. Check the source: the embedded `:root` matches the guide, every `var()` is declared, and no colour is written literally outside `:root`.
5. Give every top-level section a `data-od-id`.
6. Run `od lint` on the file as it sits on disk, at `~/opendesign-data/projects/<project>/<path>`: it takes a file path, not a project path. Fix what it reports. Note any finding the guide's own rules cause.
7. Design a way to show each state of a refined file without clicking, for example `#state=empty` on the file's address. The screenshots in step 7 need it.
8. Keep the notes and the direction as HTML pages too: `<feature>/<feature>-notes.html` and `<feature>/direction.html`, both written with `write_file`. OpenDesign keeps versions only for HTML files, and only versioned files can be labelled or restored. Keep both pages plain: headings, lists and the same `:root` tokens, no layout work.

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

End with one recommended alternative and the reason in a sentence. A new round of alternatives overwrites `a`, `b` and `c`; OpenDesign keeps the earlier versions. A small correction (a label, a spacing fix, one component) needs no alternatives: edit `<feature>/<feature>.html` directly.

## 6. Refine the selected alternative

Start when the owner selects one. Selection is not approval. Copy the chosen alternative into `<feature>/<feature>.html` (if it exists from an earlier round, overwrite it: a new version, not a new file) and refine it there. Answer the owner's comments in it. The refinement covers:

- **Desktop (1280 px) and narrow (390 px).** Say what each part does on narrow screens: a table that doesn't fit scrolls inside its card or stacks into cards. Never clip.
- **Keyboard and focus.** The tab order, the visible focus ring, and where focus goes after each action (a dialog, a filter change, a dismissed message).
- **States where they apply:** loading, empty, error and success. Each shows its message, what the user can do next, and how they leave the state. Include the empty search, not only the empty list: say what the user sees, which control restores the full list, and where focus lands.
- **Interaction notes.** A short list per control: what it does, what changes, what a screen reader announces.
- **Acceptance criteria.** Each is observable by someone who has the page open and the notes beside it, with no guessing:

```markdown
- Typing "zzz" in the search shows "No bookings match ‘zzz’" and a "Clear search" button.
- "Clear search" empties the field, restores the full list and moves focus to the search field.
```

Keep the interaction notes and acceptance criteria in `<feature>/<feature>-notes.html` in the OpenDesign project, next to the design, and link it from the page so the owner finds both together. Engineers read it from OpenDesign.

## 7. Self-check before showing the owner

1. Export each file as step 6 of `references/opendesign.md` describes, and capture it at 1280 px and 390 px in the Playwright container. Capture every state of the refined file too (`.../file.html#state=empty`). Exports and screenshots are scratch files for this check and for presenting (step 8): keep them outside the repo, always. Use a taller `--window-size` for content below the fold. Add `2>/dev/null` to the container command: Chromium prints many harmless `dbus` errors. A line such as `68972 bytes written to file` confirms the PNG exists.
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

Nothing goes in the application's repo, ever. Approval is a label on a version in OpenDesign. Choosing an alternative, asking for changes or commenting is not approval: only the owner saying they approve a specific version is.

Every write in OpenDesign creates a version. List them (`<path>` is, for example, `bookings/bookings.html`):

```bash
curl -s http://127.0.0.1:7456/api/projects/<project>/files/<path>/versions | jq '.versions[] | {version, id, label, current}'
```

1. Confirm which version the owner means. If it isn't the current one, restore it first. It becomes a new current version. Use the `id`, not the number:

   ```bash
   curl -s -X POST http://127.0.0.1:7456/api/projects/<project>/files/<path>/versions/<id>/restore
   ```

   To read an earlier version's content before restoring, `curl -s .../versions/<id> | jq -r .content`.
2. Label the current version of `<feature>/<feature>.html` first. Labelling saves the current content as a new version with that label, and the response gives its number. Then update the approval summary at the top of `<feature>/<feature>-notes.html`: that version number, the owner and date, the guide path and revision (or "none: see direction.html"), the selected alternative, the approved states and the open items. Then label `<feature>/<feature>-notes.html` with the same label:

   ```bash
   curl -s -X POST -H 'content-type: application/json' -d '{"label":"Approved by <owner> on <YYYY-MM-DD>"}' \
     http://127.0.0.1:7456/api/projects/<project>/files/<path>/versions
   ```

3. Tell the owner the version numbers you labelled, one per file.
4. Give the command that finds the approved version, so Wernher, reviewers and engineers can locate it. It returns the newest version whose label starts with `Approved by`:

   ```bash
   curl -s http://127.0.0.1:7456/api/projects/<project>/files/<path>/versions \
     | jq '[.versions[] | select((.label // "") | startswith("Approved by"))] | last'
   ```

## 10. Later changes, and an example

A later change edits the same files in place: `<feature>/<feature>.html`, `<feature>/<feature>-notes.html` and, when it applies, `<feature>/direction.html`. A new round of alternatives overwrites `a`, `b` and `c`. OpenDesign's version history keeps every earlier version, so nothing is copied to a new file or project. When the owner approves again, label the new versions (step 9). Earlier approved versions keep their labels. The newest `Approved by` label is the current approval.

Example: the version list for `bookings/bookings.html` after two approvals:

```json
{"version":1,"label":"Version 1","current":false}
{"version":2,"label":"Version 2","current":false}
{"version":3,"label":"Approved by Alex Example on 2026-12-23","current":false}
{"version":4,"label":"Version 4","current":false}
{"version":5,"label":"Approved by Alex Example on 2027-01-08","current":true}
```

Example: the approval summary at the top of `bookings/bookings-notes.html`:

```html
<h1>Bookings: approval summary</h1>
<ul>
  <li>Approved: version 5, by Alex Example on 2027-01-08</li>
  <li>Guide: none: see direction.html</li>
  <li>Selected alternative: A, filterable list, chosen on 2026-12-22</li>
  <li>Approved states: desktop, narrow, keyboard focus, loading, empty list, empty search, error, success</li>
  <li>Open items: Inter is not installed in the capture image, so type was checked in a fallback face. The editor and comment mode were not checked.</li>
</ul>
<h2>Interaction notes and acceptance criteria</h2>
<ul>
  <li>Typing "xyz" in the search shows "No bookings match ‘xyz’" and a "Clear search" button.</li>
  <li>Pressing "Clear search" empties the field, brings back the full list and puts focus on the search field.</li>
</ul>
```

## Limits

- Designs live only in the sandbox. Deleting the sandbox deletes them and their history. A backup is tracked in [issue 32](https://github.com/gregoryrichens/agent-skills/issues/32).
- OpenDesign must be running for anyone to read a design.
- Whether a label shows in OpenDesign's own version-history panel in the browser is unchecked. The commands above read it from the API.

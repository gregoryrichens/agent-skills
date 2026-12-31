# Audit

The procedure for repeating the same review across an application's critical journeys and comparing it with the previous audit, so each finding is new, recurring, resolved or unverified. Every check, the finding format and the identifier rule (`<screen>/<state>/<rule>`) are in `references/review.md`: use them as written. An audit changes nothing in the application. Its only write is the audit page in OpenDesign.

## 1. When to run

On request, from the owner or the engineering lead. During active development the owner may ask for one every week.

Running it unattended is not set up. Before any scheduled run, the owner agrees the scheduler, a read-only identity, the preview environment to audit, where the report goes and how long it is kept.

## 2. Set up

1. Follow step 1 of `references/review.md`: a fresh session, scratch space outside the repo, and the same inputs. The build is the one named by the owner or the lead.
2. **Guide and designs.** Read the guide. For each feature, find its newest `Approved by` version with the command in step 9 of `references/mockups.md`, and read the design and its notes file at that version.
3. **The audit page.** One OpenDesign project per application, `<app>-audits`, holds one page, `audit.html`. Create the project and page on the first audit (step 4 of `references/mockups.md` shows how projects are made). Edit the page in place on every run: OpenDesign keeps every earlier version, so nothing is copied to a new file or project.
4. **Previous audit.** Before writing, read the current `audit.html` with `get_file`: that is the previous audit, and your write makes the next version. On the first audit there is none, and every finding is new.

## 3. The audit page

Write it with `write_file`, as `mockups.md` does for the notes page: plain HTML, headings, lists and tables, the same `:root` tokens, no layout work. It holds, in this order:

- **Run record:** run number, build id, guide revision, the approved version of each design, viewports, themes, and whether the run is complete.
- **State matrix:** one row per entry: journey, screen, state, viewport, theme, `core` or `secondary`, and the run it was last checked in.
- **Findings:** every open finding by identifier, with its status (new, recurring or unverified), severity and evidence path. Resolved findings are not kept, so the next audit compares against what is open.
- **Latest report:** the report of step 6.

**Critical journeys.** Take them from the approved designs' notes (their acceptance criteria) and the guide: the tasks people must complete, each screen on the way, and each state of it. On the first audit, write the matrix into the page, put its list of screens and states in your message, and ask the owner to confirm it before checking anything. On later audits, run the same matrix every time. Check all `core` rows, and rotate the `secondary` ones: check a different few each run, and record which in the matrix.

## 4. Run

For every matrix row in scope, check the running build as step 3 of `references/review.md` describes, and run its step 2 once for each approved design version the previous audit hadn't seen. Record each finding as step 4 of `references/review.md` describes, with the same identifier a later audit will use for the same problem.

## 5. Compare

Compare identifiers with the previous audit. Mark a change only where this run's evidence supports it.

- **New:** not in the previous audit.
- **Recurring:** in both.
- **Resolved:** in the previous audit, its screen and state were checked this time, and it wasn't found.
- **Unverified:** in the previous audit, but its screen or state couldn't be reached or wasn't in this run's rows. It stays in the findings table. Never mark it resolved.
- **Coverage gaps:** every matrix row not checked this run, with the reason (rotated out, state not reachable, screen failed to load, theme not built).

## 6. Report and update

1. **Incomplete runs.** If the build, OpenDesign or the capture container can't be reached, say the report is incomplete and why, check only what you still can, and mark nothing resolved. Every previous finding that wasn't checked is unverified and stays in the findings table.
2. Write the page with the new run record, matrix, findings and report.
3. Send the report in one message to the engineering lead, who triages it through the normal change process, or to the owner if they asked. Order: new findings that block a task, other new findings, recurring, resolved, unverified, then coverage gaps. Say plainly when a section is empty.
4. Keep credentials and private captures out of the report and the page. Screenshots stay in scratch space outside the repo; the evidence is a path or a measured value.

Example, the second audit of an application:

```markdown
**Audit 2: bookings** (build `8d41c7e` at https://staging.example, guide `design-systems/seedlings/DESIGN.md`, bookings design version 5)
Previous audit: run 1, build `3f9c2a1`. Complete. Viewports 1280 and 390 px. Theme: light.

### New, blocks a task
**checkout/error/focus-return** (both viewports)
- Breaks: design version 5 notes ("Retry returns focus to Pay").
- Expected: focus on "Pay" after "Retry".
- Observed: focus is on `body`.
- Evidence: `document.activeElement` is `body`.
- Correction: call `pay.focus()` in the retry handler.

### New, other
None.

### Recurring
- **bookings/success/clipped-control**: right edge still at 437 px in a 390 px viewport.

### Resolved
- **bookings/empty-search/focus-return**: focus lands on the search field after "Clear search".

### Unverified
- **settings/success/low-contrast**: `/settings` returned 404, so the screen wasn't reached. Not resolved.

### Coverage gaps
- settings, all states: 404.
- profile, success (secondary): rotated out this run.
```

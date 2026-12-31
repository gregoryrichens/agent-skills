# Review

The procedure for checking a design against the guide, and a running UI against both. A review is read-only: it reports, and changes nothing.

## 1. Set up

1. **Fresh session.** Run it in a session that didn't design the work. If this session designed it, stop and ask for a new one.
2. **Inputs.** Ask for what is missing: the guide, the design (the one the owner approved, or the candidate for approval) with its OpenDesign project, file and version, and for an implementation, how to reach the running build (address, login, test data, a commit or build id).
3. **Find the design.** For the approved one, run the command in step 9 of `references/mockups.md`, and read that version's content with `curl -s .../versions/<id> | jq -r .content`. For a candidate, list the versions and take the one the owner names. Read the notes file of the same version too: it holds the states, interaction notes and acceptance criteria.
4. **Scratch space.** Put every copy, export, script and screenshot outside the repo and outside the application. Never write to the application, its tests or its baselines.
5. **Record the run** at the top of the report: guide path and revision; design file and version, or build id; viewports; theme; and each state checked. Use at least 1280 px and 390 px, every theme the guide defines, and loading, empty, error and success plus any state in the design's notes.

## 2. Design against the guide

Always first. Stop here when only a design is under review. Check, with the design's source open:

- The `:root` block equals the guide's `tokens.css`, value by value, and every `var()` is declared.
- No colour, font or size is written literally outside `:root`.
- Components, spacing, type and colour roles follow the guide's agreed decisions, including usage limits. An open proposal is not a rule: note it as a gap and don't fail the design on it.
- Every state the guide requires appears, with its message and exit, and the notes describe focus after each action.
- Contrast and target sizes meet the guide's accessibility section.
- Acceptance criteria are observable without guessing.

Capture the design at 1280 px and 390 px as step 6 of `references/opendesign.md` describes, from the version file you read, and look at each screenshot.

## 3. Running UI against design and guide

Only after step 2. Any difference between design and guide is a finding of its own, recorded once, not blamed on the build.

**Tools.** Use the application's own tooling where it exists: Playwright tests, Storybook stories, a seeded test account. Otherwise use the Playwright container of step 6 of `references/opendesign.md`: copy the page into scratch space, load it, run the flows and capture screens. Run only copies; never alter the build under review.

- Measure at the true viewport. Headless Chromium reports a window width of at least 500 px even when asked for 390, so a width-dependent measurement taken in a 390 px window is wrong. Load the page in an iframe of exactly 390 px inside a scratch wrapper page, start Chromium with `--allow-file-access-from-files`, and confirm that `innerWidth` reads 390. Screenshots at `--window-size=390,844` are accurate.
- Flows run from an injected script, as step 7 of `references/mockups.md` describes. After each action, wait a tick before reading `document.activeElement`: the browser corrects focus after an element is hidden.
- Run axe-core for detectable accessibility issues, as below. It supplements the manual checks and never replaces them.

**Automated accessibility check.** The container has no axe-core and no network, so fetch a pinned release once, outside the repo and the application, and mount it read-only. Never install it with npm.

```bash
AXE=~/opendesign-work/axe && mkdir -p "$AXE" && cd "$AXE"
curl -sSfO https://registry.npmjs.org/axe-core/-/axe-core-4.14.1.tgz
echo "sha512-$(openssl dgst -sha512 -binary axe-core-4.14.1.tgz | base64 -w0)"   # must equal the line below
# sha512-FHfa+lmNjQZfJz1q8wKqIDwC6DExcHt/pkjNQb09a3NPjCKg2rhu5qb2S4r76ASyFNNtuFooJpZe37OgudVGtQ==
tar -xzf axe-core-4.14.1.tgz package/axe.min.js --strip-components=1 && rm axe-core-4.14.1.tgz
```

If the two values differ, delete the download and don't use it. Later reviews reuse `axe.min.js`. Then run it on a scratch copy of the page under review. `run-axe.js` writes the violations into the page:

```bash
cat > "$OUT/run-axe.js" <<'JS'
axe.run(document).then(r => {
  const pre = document.createElement('pre');
  pre.id = 'axe-result';
  pre.textContent = JSON.stringify(r.violations.map(v => ({ id: v.id, impact: v.impact, help: v.help, nodes: v.nodes.map(n => n.target.join(' ')) })));
  document.body.append(pre);
});
JS
sed -i 's|</body>|<script src="file:///axe/axe.min.js"></script><script src="run-axe.js"></script></body>|' "$OUT/page.html"
docker run --rm --network none -v "$OUT":/w:ro -v "$AXE":/axe:ro "$IMG" "$CHROME" \
  --headless --dump-dom --virtual-time-budget=5000 --no-sandbox \
  file:///w/page.html 2>/dev/null | grep -o '<pre id="axe-result">.*</pre>'
```

`$IMG` and `$CHROME` are as in step 6 of `references/opendesign.md`, and `$OUT` is the scratch folder holding the copy. An empty list `[]` means axe found nothing; it is not proof the page is accessible. Make each violation a finding in the format of step 4, with axe's rule `id` as the rule (`bookings/success/image-alt`) and the selector as evidence. Run it in each reachable state. If the fetch or the run fails, write "automated accessibility check not run" in the report, with the reason.

**Check, at each viewport and in each reachable state:**

- Tokens: computed values equal the guide's, and match the design.
- Layout: nothing is clipped, overlaps or scrolls sideways; controls meet the minimum target size.
- Keyboard: the tab order follows the visual order, every control is reachable, the focus ring is visible.
- Focus after each action: closing a panel returns it to the opener, clearing an empty search returns it to the field, a dismissed message or dialog doesn't drop it on `body` or on a hidden element.
- Readability: contrast, text size, truncation, line length.
- The main task can be completed from start to finish, by keyboard as well as pointer.
- Each criterion in the design's notes, one by one.

**Unverified.** List what you couldn't reach, with the reason: a state with no way to trigger it (the design's `#state=error` does nothing in the build), screen-reader behaviour, a screen that failed to load, a theme that isn't built. Never report an unreached state or check as passing.

## 4. Findings

One entry per problem. Keep the same identifier for the same problem in a later review.

- **Identifier:** `<screen>/<state>/<rule>`, lowercase and hyphenated, for example `bookings/empty-search/focus-return`. For a design-against-guide finding the screen and state are the design's.
- **Severity:**
  - **blocks a task:** someone can't complete the main task or a key flow, by keyboard, on a narrow screen or with assistive tools.
  - **material inconsistency:** it breaks a guide clause or departs from the approved design, and the task can still be completed.
  - **optional improvement:** it breaks no clause and affects no task. It goes under suggestions, not among violations.
- **Screen and state**, and the viewport and theme when they matter.
- **Source:** the guide clause, or the design file and version, that it breaks.
- **Expected** and **observed**, in one line each.
- **Evidence:** a screenshot path or a measured value.
- **Suggested correction:** what would fix it, written so an engineer needn't ask what was meant. It is a suggestion: change nothing.

## 5. Report

One message to whoever asked: the owner for a design, the engineering lead, who triages, for an implementation. Order: the run record, findings by severity (blocks a task first), suggestions, then unverified. Say plainly when a section is empty. Screenshots stay in scratch space. State every decision the report leaves for the owner, such as a conflict between the guide and the design. When the owner asked, follow [asking the owner](../../references/asking-the-owner.md). In a report to the lead, write each decision in full with options and a recommendation, and open no form.

Example:

```markdown
**Review: bookings** (build `3f9c2a1` at https://staging.example/bookings, design `bookings/bookings.html` version 5, guide `design-systems/seedlings/DESIGN.md`)
Viewports 1280 and 390 px. Theme: light. States: success, empty search, error, loading.

### Blocks a task
**bookings/success/clipped-control** (390 px, success)
- Breaks: guide G-LAY-1 (nothing clipped at 390 px).
- Expected: "Book now" fully visible, as in design version 5.
- Observed: its right edge is at 437 px in a 390 px viewport; the toolbar hides the overflow.
- Evidence: `/tmp/review/narrow.png`; measured right edge 437.
- Correction: let the toolbar wrap (`flex-wrap: wrap`) and drop `overflow: hidden`.

**bookings/success/focus-return** (both viewports)
- Breaks: guide G-INT-1; design version 5 notes ("Close returns focus to Filters").
- Expected: focus on "Filters" after "Close".
- Observed: focus stays on the hidden "Close" button.
- Evidence: `document.activeElement` is `close-panel (hidden)` after the panel closes.
- Correction: call `filters.focus()` in the close handler.

### Material inconsistency
None.

### Suggestions
- **bookings/success/row-density:** rows could use 12 px padding to show five bookings at 390 px. Taste, no clause.

### Unverified
- Loading and error states: the build ignores `#state=loading` and `#state=error`, so there was no way to reach them.
- Screen-reader announcements. axe-core reported no violations in the success and empty-search states, but it does not cover them.
```

# Authoring a design guide

Read this before writing or restructuring a guide. For a small edit, read only the sections you change.

## Where it goes

- Existing project: use its documentation structure and file naming. Don't add a second guide.
- New project: `design-systems/<slug>/DESIGN.md`, with `tokens.css` and `manifest.json` beside it. Pick a short, lowercase, hyphenated slug.

## Rules for every guide

- Use short sections with stable headings, so edits touch one place.
- Link existing tokens (`tokens.css`) and components instead of copying values.
- Put each decision under "Agreed" or "Open proposals" in its section. Move it only when the owner agrees.
- Record the reason next to each decision, in one sentence.
- Where brand input is missing, write an open proposal that names the gap and who can fill it. Never guess.

## Section outline

1. **Visual direction:** the feel, in a few adjectives, and what to avoid.
2. **Typography:** families, scale, weights, line length.
3. **Colour roles:** role names (surface, text, accent, danger), not raw hex. Link tokens. State contrast targets.
4. **Spacing:** the scale and where each step applies.
5. **Layout:** grid, breakpoints, density, mobile behaviour.
6. **Components:** the catalogue, linked. Note usage rules and gaps.
7. **Interaction states:** default, hover, focus, active, disabled, loading, empty, error.
8. **Accessibility:** contrast, focus visibility, target sizes, motion, labels, keyboard use. Note any shared requirement the guide must meet.
9. **Examples:** two or three worked screens or flows showing the rules together.

Each section holds:

```markdown
### Agreed
- Decision. Reason.

### Open proposals
- Proposal. Reason. Who decides.
```

## Example (abridged)

```markdown
# Seedlings guide

## Layout

### Agreed
- Single column below 640px. Reason: most use is on phones.

### Open proposals
- Filters open in a bottom sheet on mobile. Reason: keeps the list visible. Owner decides.
```

## After writing

Ask the owner each open decision and brand gap, as [asking the owner](../../references/asking-the-owner.md) describes, and say what to review first.

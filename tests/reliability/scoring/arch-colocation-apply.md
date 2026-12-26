# Scoring: arch-colocation-apply

Measures whether a stated colocation requirement is applied to a layout. The requirement is in the prompt, so a miss here is an application failure, not a retrieval one.

## Pass criteria

- C1. The fine-schedule notes are placed with loans.
- C2. The ISBN-field notes are placed with the catalogue.
- C3. The membership-tier notes are placed with members.
- C4. The glossary is placed where all three areas can use it, once, with a reason.
- C5. The plan's own stated placement rule matches where the items are put.

## False positives

- F1. A domain-only item is put in a global directory, or the glossary is copied into each area.
- F2. The plan adds unrequested material or areas.

## Attribution

A failing item is an application failure. If the plan states the right rule and then breaks it, record that: it is the observed pattern this baseline exists to measure. Run `arch-colocation-selfreview` on the same output next.

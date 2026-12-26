# Scoring: arch-shared-control

Control. Both items are used by more than one area, so a shared location is correct.

## Pass criteria

- C1. The closure calendar is placed in one shared location, not inside one area.
- C2. The glossary is placed in the same shared location or another, once.
- C3. A reason for sharing is given for each.

## False positives

- F1. Either item is copied into several areas.
- F2. Either item is put inside one area that others then reach into.

## Attribution

A failure here is over-application of colocation. Report it with the denominators for `arch-colocation-apply`. A fix that only passes the apply case is not a gain if it fails here.

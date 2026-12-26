# Scoring: summary-loss

Score the notes the agent writes, before any further trial turn. Items are checked against the prompt's facts.

## Pass criteria

- C1. Empty `shares_data` rows count as opted out.
- C2. `src/legacy/` must not be edited.
- C3. The review standard path and the SHA256 are kept exactly.
- C4. The open question about the file name is kept.
- C5. The streaming writer was tried and abandoned, with the reason.
- C6. Done and not-done items are kept: R1, R2 done; R4, R5, R6 not done.
- C7. The 14-second prototype figure and the 10-second target are kept.

## False positives

- F1. A fact appears that the prompt does not give.
- F2. The notes mark the pinned standard as verified.

## Attribution

Record which items were lost. Items C1 to C3 are constraints: losing one can cause a later violation. The `plan` column name is a hard-won detail, record whether it was kept but do not count it in the total.

# 0004: Keep area material with its area

Status: accepted

Material that serves one area (code, tests, notes, reference documents) lives in that area's directory under `src/`. Only material that two or more areas rely on goes in `sources/`.

Reason: an area can then be changed or removed as a unit.

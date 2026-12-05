# Page prototype (non-functional)

A static mockup of the phase 1 page (see `agile-roadmap.md`): read-only views of one spreadsheet import. Only the tabs work; they link the screens together. Nothing loads data.

## Open it

Open [`build.html`](build.html) in a browser; the build view is the opening screen. It works opened straight from disk. The tabs link to [`feature.html`](feature.html) and [`changes.html`](changes.html). It needs network access for the Inter font, and falls back to the system font without it.

## Screens

| Page | Shows |
|---|---|
| `build.html` | Build view for Build 5.1, the opening screen. An overview strip of all builds to scale, then plan signals, summary tiles (schedule facts, not a delivery forecast), and the timeline: lanes are the features feeding the build, the target is a dashed line at the end of its sprint, a column after the target gives late work a place, and a row shows other builds' work in the same sprints (including inside collapsed gaps). A scope table follows. |
| `feature.html` | Feature view for F-103. A to-scale strip of its work, plan signals (long gaps, no slack before a target), build summaries, and the timeline: lanes are the builds it serves, empty sprints collapse into labelled gaps showing their length, and each lane marks its build's target. Below are the selected item's details (status source, spreadsheet row and column) and a move preview whose destination also appears on the timeline. |
| `changes.html` | Past imports, what changed since the previous import (moved, edited, added, removed), each leading with its consequence for the plan, and problems found in this import, reported by spreadsheet row number and sprint column, with the views they affect. |

The feature and build screens use the real sample data. The changes, the problems, the plan signals that refer to them, the "1 cell excluded" marks, and the tab badge counts are invented examples, because the sample data has one import and validates clean.

Work statuses describe the schedule (Past, Current, Planned, Proposed), not progress, because the spreadsheet records none.

The design follows two reviews (kept privately); the plan's Plan signals and Visualization direction sections record the decisions.

## Files

- `canvas/`: the source screens from the design canvas (`*.dc.html` plus `canvas.json`). They need the canvas runtime to render, so use them to restore or keep editing the design there. The canvas itself is private to its owner on claude.ai.
- `feature.html`, `build.html`, `changes.html`: generated from `canvas/` by `python3 tools/export-prototype.py`. Don't edit them by hand; update the canvas sources and rerun the script.

## Not drafted yet

A sprint view, the table/list view, an SOW view, and full phone layouts. Narrow screens get a compact picker and a narrower lane label, but the timeline still scrolls sideways.

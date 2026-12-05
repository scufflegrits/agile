# Page prototype (non-functional)

The working views built from this design are in [`app/`](../app/), served by `tools/serve.py`. This prototype stays as the design reference.

A static mockup of the phase 1 page (see `agile-roadmap.md`): read-only views of one spreadsheet import. Only the tabs work; they link the screens together. Nothing loads data.

## Open it

Open [`build.html`](build.html) in a browser; the build view is the opening screen. It works opened straight from disk. The tabs link to [`feature.html`](feature.html) and [`changes.html`](changes.html). It needs network access for the Inter font, and falls back to the system font without it.

## Screens

| Page | Shows |
|---|---|
| `build.html` | Build view for Build 5.1, the opening screen. A summary of schedule facts (target, scheduled by target, last scheduled work and slack, changes since the last import, unknown delivery outlook), then plan signals with collapsed "checks found nothing", a collapsed to-scale strip of all builds, and the timeline: lanes are the features feeding the build, the target is a dashed line at the end of its sprint, a column after the target gives late work a place, and a row shows other builds' work in the same sprints (including inside collapsed gaps). A scope table follows. |
| `feature.html` | Feature view for F-103. Build summaries with each build's scope, plan signals (a move into a target sprint, long gaps between items), a to-scale strip of its work, and the timeline: lanes are the builds it serves, empty sprints collapse into labelled gaps showing their length, and each lane marks its build's target. Below are the selected item's details (status source, spreadsheet row and column) and a move preview whose destination also appears on the timeline. |
| `list.html` | Build 5.1 as a list, reached by the Timeline/List switch: the timeline's items by sprint, with gap, today and after-target rows, sprints before target, signals and changes, other builds' work in each sprint, and the source cell. Items are buttons that open the same details and move preview as the timeline (W-015 selected, its preview shown as a row in S-27.7). |
| `feature-list.html` | F-103 as a list, grouped by build, with its long gaps as rows, the same item buttons, and the same details and move preview. |
| `states.html` | Marks and missing data, four examples: an excluded cell on Build 5.2 and on F-104 (notice under the facts, placeholder on the timeline, its build shown as a possible match), a scoped feature with no work on Build 8.1 ("to review"), and Build 6.1 with no target date or status ("Unknown", "not checked"). The last is invented for this page only. |
| `changes.html` | An example import history: what changed since the previous import (moved, edited, added, removed), each leading with its consequence for the plan, and problems found in this import (an excluded cell, and a scoped slice with no work "to review"), with the builds and features they affect. |

The feature and build screens use the real sample data. The changes, the problems, the plan signals and marks that refer to them ("1 cell excluded", "1 to review"), and the tab badge counts are invented examples, because the sample data has one import and validates clean. The Changes screen says it shows an example import history.

Work statuses describe the schedule (Past, Current, Planned, Proposed), not progress, because the spreadsheet records none.

**Desktop only:** the pages are designed for desktop browsers at about 1360px; phone and tablet layouts are out of scope. The layout stacks and wraps when zoomed, but WCAG conformance and zoom levels are not requirements (decided December 5, 2026).

The design follows eight reviews (kept privately); the sixth signed it off for building the phase 1 views and asked for the list view and the states page first, which reviews 7 and 8 signed off; the plan's Plan signals and Visualization direction sections record the decisions. Check changes with `tools/screenshot-prototype.py`, `tools/check-focus.py` and `tools/check-reflow.py`.

## Files

- `canvas/`: the source screens from the design canvas (`*.dc.html` plus `canvas.json`). They need the canvas runtime to render, so use them to restore or keep editing the design there. The canvas itself is private to its owner on claude.ai.
- `feature.html`, `build.html`, `changes.html`, `list.html`, `feature-list.html`, `states.html`: generated from `canvas/` by `python3 tools/export-prototype.py`. Don't edit them by hand; update the canvas sources and rerun the script.

## Not drafted yet

A sprint view and an SOW view, which can wait until after phase 1.

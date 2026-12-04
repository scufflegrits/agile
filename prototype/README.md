# Page prototype (non-functional)

A static mockup of the phase 1 page (see `agile-roadmap.md`): read-only views of one spreadsheet import. Only the tabs work; they link the screens together. Nothing loads data.

## Open it

Open [`feature.html`](feature.html) in a browser. It works opened straight from disk. The tabs link to [`build.html`](build.html) and [`changes.html`](changes.html). It needs network access for the Inter font, and falls back to the system font without it.

## Screens

| Page | Shows |
|---|---|
| `feature.html` | Feature view for F-103. Lanes are the builds it serves, columns are sprints, and empty sprints collapse. Below the grid are the selected item's details with its source row and column, and a move preview with warnings. |
| `build.html` | Build view for Build 5.1. Lanes are the features feeding it, with summary tiles, a row for other builds in the same sprints, and a scope table. |
| `changes.html` | Past imports, what changed since the previous import, and problems found in this import, reported by spreadsheet row and sprint column. |

The feature and build screens use the real sample data. The changes, the problems, and the tab badge counts are invented examples, because the sample data has one import and validates clean.

## Files

- `canvas/`: the source screens from the design canvas (`*.dc.html` plus `canvas.json`). They need the canvas runtime to render, so use them to restore or keep editing the design there. The canvas itself is private to its owner on claude.ai.
- `feature.html`, `build.html`, `changes.html`: generated from `canvas/` by `python3 tools/export-prototype.py`. Don't edit them by hand; update the canvas sources and rerun the script.

## Not drafted yet

A sprint view, the table view, and phone layouts.

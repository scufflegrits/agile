# Visuals

Visual explorations of the roadmap as a river, a trail or a metro map, kept apart from the tool itself. They are illustrative: none is part of the Roadmap Explorer views (`app/`), and none reads live snapshot data.

## Layout

| Folder | What it holds |
|---|---|
| [`concepts/confluence/`](concepts/confluence/README.md) | **The Confluence**: a presentation poster (HTML, SVG, PNG). Three product streams run through four sprints and a HIP sprint, then merge into one integrated build. The groups, work and SOW references are invented. |
| [`concepts/river/`](concepts/river/README.md) | A river-map sketch of the sample Build 5.1: F-103 as the main river, F-101 as a tributary, merging at the target. |
| [`concepts/trail/`](concepts/trail/README.md) | A trail-map sketch of the same build: one route from the first sprint with work to the target, with a waypoint per sprint. |
| [`references/`](references/README.md) | Generated inspiration images (trail, metro and river maps) and the notes that came with them. |

Each concept folder has the same shape: a `README.md`, the source (`fragment.html` or `confluence.py`), the built page, a `build.py` (or the generator itself) to rebuild it with the standard library, and a `preview.py` that screenshots it (needs Playwright for Python and Chromium).

## Status

These are concepts for discussion, not designs to build. Things to know before showing them:

- **They show things the data doesn't have.** SOW links (exploratory, outside phase 1), HIP sprints and plan/build/test/review phases are invented, and a merge can suggest dependencies the spreadsheet doesn't record.
- **The sketches use the sample plan's work item IDs** (`sample-sprint-plan.md`, e.g. W-074). The importer assigns its own IDs on each import, so the same work has different IDs in the app (W-007).
- **A possible future use** is a one-page summary export of one build from a real snapshot (features as streams flowing to the build's target), next to the static export. Worth revisiting after the pilot, once real data shows whether builds have this shape.

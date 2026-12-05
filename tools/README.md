# Tools

The Roadmap Explorer's importer, validator and local server, plus helper scripts for the fixtures and the prototype. They need only Python 3 (standard library); the prototype checks also need `chromium`.

| Script | Purpose |
|---|---|
| `validate.py` | Parses the build document and sprint plan (Markdown tables) and checks the integrity rules from `agile-roadmap.md`. Reports `file:line: level: [rule] message`. |
| `import-grid.py` | The phase 1 importer. Reads a sprint grid CSV, splits cells into work items, assigns IDs, derives schedule statuses as of a date, and writes a snapshot in the sprint plan's Markdown format, with each item's source cell. Cells it can't read are excluded and reported by spreadsheet row and column (an unknown build gets its closest build name as a possible match, never assigned). |
| `serve.py` | The phase 1 read-only views. A standard-library server bound to 127.0.0.1: imports the grid into a snapshot folder (`snapshots/<timestamp>/`: `snapshot.md`, a copy of the build document and of the source CSV; git-ignored, as it holds real planning data) and serves the page in `app/` (build view, feature view, list views, Changes, validation report). Compares each import with the one before it, and exports a self-contained static page for sharing (`--export`, or the page's Export button). `--grid`, `--build`, `--as-of` and `--port` point it at other inputs. |
| `compare.py` | Compares two imports: moved, edited (closest text in the same feature, build and sprint), added, removed, with sprints before target before and after. The grid has no stable IDs, so items match on feature, build and description; matching on a Jira key or ID column is still to add when the data has one. |
| `roadmap.py` | Works out what the views show from one snapshot and its build document: schedule facts per build and feature, ranked plan signals, and which checks ran with no findings or couldn't run. Used by `serve.py`. |
| `generate-fixtures.py` | Source of truth for the fictional sample data. Checks it and writes `sample-build-plan.md`, `sample-sprint-plan.md`, and `sample-sprint-grid.csv` (the same work shaped like the real spreadsheet). The importer reads the grid; `validate.py` checks its snapshot. |
| `make-changed-fixture.py` | Builds `fixtures/changed/`: the sample grid at a later import, with one move into a target sprint, one other move, one edit, one addition and one removal, for the comparison and the Changes page. |
| `make-broken-fixture.py` | Builds `fixtures/broken/` by applying deliberate mistakes to the valid fixtures. Each mistake is listed with the rule it should trigger. |
| `export-prototype.py` | Turns the prototype's canvas sources (`prototype/canvas/`) into standalone pages (`prototype/*.html`). |
| `shoot-pages.mjs` | Screenshots pages after running a little JavaScript on each (a click, opening a section, scrolling), from a JSON list of shots. Drives headless Chromium over the DevTools protocol with Node's built-in WebSocket; no packages needed (Node 22+). Used for the briefing's images in `briefings/images/`. |
| `screenshot-prototype.py` | Screenshots the standalone prototype pages with headless Chromium (desktop width) for a quick visual check. |
| `check-focus.py` | Tabs through every sideways-scrolling region of the prototype pages (the timelines and the list) in headless Chromium and reports any focused card or link that isn't fully visible (outside the scroll area or under the sticky lane). |
| `check-reflow.py` | Loads each prototype page at the 100% and 200% browser-zoom widths (1360 and 680px) as a layout sanity check (not a WCAG test: conformance isn't a project goal) in headless Chromium and reports sideways page scrolling and content spilling out of its box, outside the timeline and scope table. In the to-scale strips it also reports clipped year labels and gap labels that cover a marker. |
| `inspect-grid.py` | Summarizes a sprint grid CSV: items and builds per row, sprints with more than one build in flight, and cells missing a `<build> \| ` prefix. A quick look-around aid, not the importer. |
| `check-links.py` | Checks relative links and `#anchors` in the project's Markdown files (skipping `private/`). |
| `list-dependencies.py` | Prints each work item's dependencies side by side for a manual check that they make sense. |
| `test_validate.py`, `test_import_grid.py`, `test_serve.py` | Tests for the validator, the grid importer, and the views' data and server. |

## Usage

```sh
python3 tools/validate.py                          # validate the project fixtures
python3 tools/validate.py tools/fixtures/broken    # see every kind of report
python3 tools/validate.py --today 2027-02-10       # check statuses against another date
python3 tools/validate.py --strict                 # fail on warnings too
python3 tools/import-grid.py --as-of 2026-12-04 -o /tmp/snapshot.md   # import the sample grid
python3 tools/validate.py --sprint /tmp/snapshot.md                     # check the snapshot against the build document
python3 tools/import-grid.py tools/fixtures/broken/sample-sprint-grid.csv  # see every kind of import report
python3 tools/serve.py                             # open the views at http://127.0.0.1:8000/
python3 tools/serve.py --grid tools/fixtures/broken/sample-sprint-grid.csv --snapshots /tmp/snaps  # see excluded cells in the views
python3 tools/serve.py --snapshots /tmp/snaps --import-now --grid tools/fixtures/changed/sample-sprint-grid.csv  # a second import, to see Changes
python3 tools/serve.py --export /tmp/roadmap.html  # static page for the latest snapshot (real data: share only with access control)
python3 -m unittest discover tools                 # run the tests

python3 tools/generate-fixtures.py --force         # regenerate the fixtures in the project root
python3 tools/make-broken-fixture.py               # then refresh the broken copy
python3 tools/export-prototype.py                  # rebuild prototype/*.html from prototype/canvas/
python3 tools/screenshot-prototype.py               # then look at them (needs chromium)
python3 tools/check-focus.py                       # and check keyboard focus stays visible
node tools/shoot-pages.mjs SHOTS.json OUT_DIR       # screenshots after clicks; see the script's header for the JSON
python3 tools/check-reflow.py                      # and check the layout holds at 200% zoom

python3 tools/inspect-grid.py                      # summarize the sprint grid
python3 tools/list-dependencies.py                 # review dependency pairs
python3 tools/check-links.py                       # check links in the docs
```

## Importer rules

`import-grid.py` reports `GRID.csv, row N, column C: level: [rule] message`. Rows are spreadsheet rows (the header is row 1). **Errors** exclude a cell from the snapshot: exit status 1. Everything else in the grid is still imported.

| Rule | Level | Checks |
|---|---|---|
| `structure` | error | The grid has a `Feature ID` column. |
| `column-header` | warning / error | Sprint columns are headed with sprint IDs (`S-27.4`). A bare label (`27.4`) is read as that sprint with a warning, since spreadsheet apps turn `27.10` into `27.1`. A second column for the same sprint is an error and its cells are excluded. Other unknown columns are ignored with a warning. |
| `sprint-calendar` | error | Every sprint column has dates in the sprint calendar; otherwise its cells are excluded. |
| `feature-id` | error / warning | A row with cells has a Feature ID (otherwise its cells are excluded). Warnings for an ID that doesn't look like `F-123`, and for a feature with more than one row (both are imported). |
| `build-prefix` | error | Each line of a cell reads `<build> \| <description>`, and the build is named in the build document. An unknown build is reported with its closest build name as a possible match, which is never assigned. |
| `description` | error | Each line has a description after the build. |

Cell problems go in the snapshot's Excluded cells table; problems that aren't about one cell (a column header, a sprint with no dates) go in its Import problems table. The views show both on the Validation page.

The snapshot keeps the source of every item (`row 5, S-27.9`), and `validate.py` adds it to work item reports (`(grid row 5, S-27.9)`), so problems can be fixed in the spreadsheet. Work item IDs are assigned in sprint order, then row order, and are local to one snapshot. Statuses describe the schedule: Past, Current, Planned, Proposed, or `Unknown` for future work whose build has no status in the build document.

## Validator rules

**Errors** mean the data is inconsistent: exit status 1.

| Rule | Checks |
|---|---|
| `structure` | Required tables and columns exist; each row has as many cells as the header. |
| `id-format`, `duplicate-id` | IDs look like `Build 5.0`, `F-101`, `S-27.1`, `W-001` and are unique. Each build/feature scope pair is listed once. |
| `unknown-ref` | Sprints, features, builds, and dependencies refer to rows that exist. |
| `date` | Dates are valid ISO dates; a sprint does not end before it starts. |
| `sprint-label`, `sprint-overlap` | The label matches the ID, the label year matches the start year, numbering is consecutive within a year, and sprints don't overlap. |
| `build-target` | A build's target date equals its final sprint's end date. |
| `name-mismatch`, `feature-builds` | Build scope uses the Features table's name. The Features table's Builds column matches Build scope. |
| `scope` | A work item's feature is scoped in its build. |
| `work-after-build` | Scheduled work ends on or before its build's target date. |
| `dependency`, `dependency-cycle` | No self-dependencies. Scheduled work depends only on work in earlier sprints. There are no cycles. |
| `status` | Statuses come from the vocabulary in `agile-roadmap.md`. |
| `status-date`, `status-build` | Nothing is Past, Current, Done, or In progress before its sprint starts or without a sprint. A Released build has passed its target date, and all its work is Past (or Done, if a source reports progress). |

**Warnings** flag things to review: exit status 0 unless `--strict`.

| Rule | Checks |
|---|---|
| `cadence` | Sprints are 4 weeks (Monday–Friday) and start 28 days apart. This is the sample convention; real plans may differ. |
| `sprint-order` | Rows are listed in date order. |
| `build-order` | Build versions increase with target date. |
| `work-before-prev-build` | Work finishes before the feature's previous build, so it may belong to that build. |
| `status-date`, `status-build` | Statuses are stale for the as-of date (e.g. Planned in a sprint that has ended, where Past is expected), or work is more committed than its build (e.g. Planned work in a Proposed build). |
| `coverage`, `empty-sprint` | Missing goals and descriptions; scope with no scheduled work; sprints with no work. |

Statuses are checked against `--today`, else the sprint plan's `As of` date, else the current date. Rows with errors are still checked where possible. Reports that would only repeat an earlier problem are suppressed. For example, a sprint with an invalid date does not also trigger numbering or dependency-order errors.

## Notes

- The generator is the source of truth for the sample data. Make changes there and regenerate rather than editing the Markdown by hand, or the next `--force` run will overwrite your edits. Run `validate.py` afterwards. `test_validate.py` fails if `fixtures/broken/` is out of date.
- Sprint dates follow the calendar rule in the generator (4-week sprints anchored on 2026-01-05). Statuses are computed against a fixed as-of date (2026-12-04).
- Work statuses describe the **schedule**, not progress: `Past`, `Current`, `Planned`, `Proposed`. The spreadsheet records no progress, so `Done` and `In progress` are accepted only for data from a source that reports it, such as a Jira export.

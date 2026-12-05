# Agile Roadmap Explorer — Handoff

## Goal

Help planners and management see how sprint work adds up to builds: follow one feature's path, or see everything feeding one build, and find inconsistencies in the plan. The sources today are a management build/version document and a sprint spreadsheet grid. The tool starts by reading the spreadsheet and aims to become the authoritative plan later.

## Current artifacts

- [`agile-roadmap.md`](agile-roadmap.md): project plan, covering the phased approach, scope, spreadsheet changes, data model, technical approach, implementation outline, risks, and open questions.
- [`research-jira.md`](research-jira.md): questions for management and the Jira admin, plus desk research on what Jira Plans does and doesn't do well.
- [`sample-build-plan.md`](sample-build-plan.md): fictional build document with Builds, Features, and Build scope tables (9 builds, 9 features).
- [`sample-sprint-plan.md`](sample-sprint-plan.md): fictional normalized sprint data, the snapshot format. It has a Sprints sheet (51 four-week sprints, S-26.10 to S-30.7) and a Work items sheet (78 items, 3 unscheduled, with dependencies; builds overlap in six sprints).
- [`sample-sprint-grid.csv`](sample-sprint-grid.csv): the same work shaped like the real planning spreadsheet, and the test input for the phase 1 importer. One row per feature (Feature ID, Feature, Project, Team), one column per sprint plus Unscheduled, with cells reading `Build 5.0 | description`. Open it in Excel or LibreOffice.
- [`prototype/`](prototype/README.md): a non-functional mockup of the phase 1 page, with feature view, build view, and changes and validation. Open `prototype/build.html` in a browser. `prototype/canvas/` holds the design canvas sources.
- [`visuals/`](visuals/README.md): illustrative river, trail and metro concepts (the Confluence poster, two sketches of the sample Build 5.1) and reference images. Not part of the tool.
- [`app/`](app/): the phase 1 read-only views (plain HTML/JS), served by `tools/serve.py`: build and feature views with Timeline/List, Changes, Validation, and a static page export.
- [`briefings/`](briefings/2026-12-pilot-review.md): the management briefing asking to start the pilot (December 2026), with screenshots from the sample data.
- [`tools/`](tools/README.md): `validate.py` checks the Markdown files and reports problems by file and line. `generate-fixtures.py` is the source of truth for the sample data. `fixtures/broken/` is a deliberately broken copy for exercising error display. Tests: `python3 -m unittest discover tools`.

## Decisions so far

- **A roadmap view, not a work tracker:** visualize the plan to surface problems and show strengths and direction. Day-to-day tracking stays in Jira.
- **Hybrid with Jira, spreadsheet first.** Management builds Jira from the spreadsheet, and Jira holds only near-term work, because budgets and SOW revisions make multi-year Jira entries impractical. The spreadsheet is the source. An optional import of a manual Jira CSV export can corroborate the near term; the REST API is likely unavailable.
- **SOW traceability is exploratory.** Management would like to see which SOW sections a sprint works on. Links are many-to-many and either direct or supporting, kept in a separate mapping file at feature level. Not in phase 1 scope until explored with management.
- **No dependencies in the real grid,** as far as known. Dependency warnings apply only when the data includes them.
- **Matching between imports:** match on IDs (such as Jira keys) when present, otherwise on feature, build, and description, classified as moved, edited, added, or removed.
- **Phased approach.**
  - **Phase 1:** read-only import of the spreadsheet (exported as CSV) into snapshots, with feature, build, and sprint views, a validation report, comparison between imports, and a move preview that isn't saved. The spreadsheet stays authoritative.
  - **Phase 2:** scenario workspaces with saved moves, then a deliberate one-time switch to the tool being authoritative. No two-way sync.
- **Spreadsheet change:** add only a **Feature ID** column (a dropdown; use Jira keys if features exist in Jira). The build already lives in each cell as `Build 5.0 | text`; keep that prefix exact. Start with near-term sprints.
- **Builds** are identified by version as written in the spreadsheet (`Build 5.0`). Builds overlap across teams within a sprint; a feature works toward one build per sprint.
- **Views:** a feature view and a **build view** ("everything feeding Build 5.1"). Every marker carries a text build label. Today marker, status legend, Unscheduled area, and a table/list alternative.
- **Formats:** the grid CSV is the phase 1 input. Markdown tables are the snapshot and fixture format.
- **Hosting:** a local standard-library Python server (opening the page from disk can't load data, save, or run the validator). For sharing, a static page exported per snapshot, behind nginx or Caddy with access control.
- **CodeMirror moves to phase 2,** as a secondary source pane once the tool's files are the source of truth. Structured controls make changes. Tabulator is held in reserve for bulk edits. Markdown visual editors and Monaco are rejected (see the plan's editor table).
- **Status vocabulary:** builds `Released / In progress / Planned / Proposed`. Work statuses describe the schedule, not progress: `Past / Current / Planned / Proposed`. Future work is Planned when its build is Planned or In progress, otherwise Proposed. `Done` and `In progress` only when a source reports progress (e.g. Jira).
- **Roadmap emphasis (from the second prototype review):** open on the build view with an overview strip of all builds; a ranked list of plan signals above each view (rules in the plan; a gap of 6 or more sprints is the agreed default); targets on the time axis; wording that states schedule facts, never delivery forecasts. Build targets always fall on sprint ends (confirmed).
- **After the third review:** "last work in the target sprint" is a schedule fact (slack = how many sprints the last work's sprint comes before the target sprint; 0 in the target sprint), not a signal; a move into the target sprint is. Signals are ranked (excluded cells and missing data first), checks that couldn't run say "not checked", and scoped-with-no-work is a neutral "to review" mark. **Desktop only**: phone and tablet layouts are out of scope.
- **No WCAG conformance target (December 5, 2026).** Browser zoom (200%/400%) and accessibility criteria are not requirements; reviews shouldn't hold the work to them. Existing zoom-friendly layout stays; `check-reflow.py` checks only 100% and 200%, as a layout sanity check.
- **Prototype signed off (sixth review):** ready to guide the phase 1 build, feature and changes views, after one fix (the to-scale strips at 400% zoom, now done). Before building them, design the table/list view, the Unknown and "not checked" states, and the in-view notices; the sprint and SOW views can wait. The reviewer's "carry into implementation" rules are already in the plan's Plan signals and Visualization direction sections.
- **Positioning against Jira:** don't compete on capacity, dependencies, or scenarios. The edge is a simple feature-to-build view with explicit sprints, consistency checks, and access without Jira licenses.

## Sample data caveats

The sample feature themes are loosely inspired by public Visual Studio Code areas such as workspace setup, diagnostics, extensions, and remote development. All sample feature names, IDs, sprint dates, assignments, build targets, and future work are invented. They are not VS Code commitments or a copy of its roadmap. The public references used for inspiration are the [VS Code releases](https://github.com/microsoft/vscode/releases), [milestones](https://github.com/microsoft/vscode/milestones), and [release notes archive](https://code.visualstudio.com/updates/archive).

The fixtures are generated, internally consistent, and pass the validator with no reports. Statuses are a snapshot as of 2026-12-04, the last day of S-26.12. They exercise the views; they don't validate real planning conventions. The real source documents have not been provided yet.

## Recommended next steps

Built so far (plan steps 5–8 and 10): the signed-off prototype, the grid importer, the read-only views, snapshot comparison and the static export. Review 10 found the views ready with listed fixes, now made. Run them with `python3 tools/serve.py` (http://127.0.0.1:8000/).

1. **Management review** of [`briefings/2026-12-pilot-review.md`](briefings/2026-12-pilot-review.md). It asks for approval of the pilot, starting with a dry run on a redacted copy of the spreadsheet (kickoff is set once a planner has reconciled one build, accounted for every excluded cell, and resolved any discrepancy that affects the build's totals or target checks), plus Feature IDs, the build list (IDs, names, targets, final sprints, statuses) and sprint calendar, participants, and answers to the questions in `research-jira.md` (record them there). Also ask the Jira admin the section 2 questions, and for a redacted Jira CSV export of one team and a few sprints.
2. **Run the importer on the real sample** and adjust for what it finds (header names, cell format, sprint dates, colour-coded meaning lost in CSV).
3. **Move preview** (plan step 9): preview one move with warnings, without saving. The briefing presents it as a possible follow-on, outside the pilot request; build it if management wants it after the pilot.
4. **Optional Jira corroboration** (step 11), once a Jira export is available.
5. **Pilot** with real data (step 12), then decide on phase 2 and on the deferred one-page build summary.

## Open questions

See the plan's Open questions. The most important:

- What specifically does management dislike about Jira's views?
- Do features have Jira keys to use as Feature IDs?
- Where do sprint dates, build target dates, and build statuses live in the real documents?
- Does cell color or formatting carry meaning that CSV export would lose?

## Out of scope for now

Live integrations, multi-user collaboration, two-way sync, elaborate dependency graphs, capacity planning, automated rescheduling, portfolio analytics, and detailed long-range forecasts. Revisit these only after the pilot shows a concrete need.

# Agile Roadmap Explorer — Project Plan

## Project idea

Build a lightweight roadmap that connects management's build-level view to the sprint-level work underneath it. A user should be able to pick a **feature** and see every sprint that contributes to it, or pick a **build** and see all the work feeding it, with a visual path that makes timing, handoffs, and gaps easy to understand.

It is a **roadmap view, not a work tracker.** The aim is to visualize the plan so that problems surface (gaps, slips, overloaded builds, inconsistencies) and its strengths and direction are easy to see. Day-to-day tracking of work stays where it is.

The tool starts by **reading** the existing planning spreadsheet. The spreadsheet stays authoritative while the tool proves itself. The long-term goal is for the tool to **become the authoritative plan**, through a deliberate, one-time switch (see Phased approach). It runs as a local web page for now.

The repository includes fictional sample data (see Sample files). Its feature themes are loosely inspired by public Visual Studio Code areas such as workspace setup, diagnostics, extensions, and remote development. The sample dates, labels, assignments, and future work are invented and are not statements about VS Code. Public project references are available from the [VS Code releases](https://github.com/microsoft/vscode/releases), [milestones](https://github.com/microsoft/vscode/milestones), and [release notes archive](https://code.visualstudio.com/updates/archive).

## Problem to solve

Today, build/version plans and sprint plans live in separate documents. The sprint plan is a spreadsheet grid: one row per feature (with its project and team), one column per sprint, and each cell naming the build it serves, e.g. `Build 5.0 | Build the cog`. **Builds overlap.** In the same sprint, one team may work toward Build 5.0 while another researches Build 6.0. A feature's path, or everything feeding one build, is hard to follow across the grid. The impact of moving work is hard to see.

**Why the spreadsheet is the source, with Jira alongside (a hybrid).** Management builds out Jira *from* the spreadsheet, not the other way round. Jira holds only near-term work. The next three years aren't entered there on purpose: budgets change, and a revised Statement of Work (SOW) can shift course, which would mean deleting or rewriting many Jira items each time. So the spreadsheet is the multi-year plan and this project's source. Jira can **corroborate** the near term: an optional import of a manual Jira export shows where the two disagree. Jira's REST API is almost certainly not available, so every Jira import is a manual export.

Management is disappointed with Jira's roadmap and planning views. Desk research suggests one likely reason: Jira Plans shows releases but reportedly has no sprint row, so the build-to-sprint link this project centers on isn't visible. The specific complaints are still to be confirmed; see [`research-jira.md`](research-jira.md). This project should not compete with Jira on capacity planning, dependencies, or scenarios. Its edge is a simple feature-to-build view with explicit sprints, consistency checking across documents, and access without a Jira license.

The tool should answer:

- What is the planned path for this feature, and which builds does it serve?
- What work, across all teams, feeds this build, and will it finish by the target date?
- What changed since the last import?
- Where is the plan inconsistent (unknown builds, work after a build's target date, typos)?
- If a piece of work moved, how would the feature's path and the build change?

## Phased approach

### Phase 1: Read-only import (the spreadsheet is authoritative)

- Import the spreadsheet (exported as CSV) into a **snapshot**: the normalized tables described under Data model, plus a record of the source file and import date. Each re-import creates a new snapshot. Nothing is ever written back to the spreadsheet.
- **Views** of a snapshot: feature view, build view, sprint view, and the validation report. Views are page features, not copies of data.
- **What changed since the last import:** compare two snapshots, e.g. "3 items moved out of Build 5.1" or "F-104 slipped two sprints".
- **Move preview:** try moving one work item and see the changed path and warnings. The preview is not saved.
- **Optional Jira corroboration:** import a manual Jira CSV export for the near-term sprints and compare it with the spreadsheet: work in one but not the other, a different sprint, or a different build (fix version). Matching is easiest if the spreadsheet's Feature IDs are Jira keys. Jira never overrides the spreadsheet.

### Phase 2: Scenarios, then becoming authoritative

- **Scenario workspaces:** copies of a snapshot where moves are saved, like Jira's scenarios. Each is clearly labeled *scenario, not the plan*, and can be compared against its baseline snapshot.
- **The switch to authoritative** is deliberate and one-time. One workspace is declared the plan, and spreadsheet imports stop. That's a migration, not ongoing two-way sync, which is the most fragile option and should be avoided.
- **Editing the tool's own files:** a CodeMirror source pane and structured controls (see Technical approach).

**Gate between phases:** go to phase 2 only when planners trust the phase 1 views, the importer handles the real spreadsheet without manual fixes, and management agrees the tool can hold the plan.

## Proposed experience (phase 1)

1. **Start from the builds.** The page opens on the build view: an overview strip of all builds against time, then the selected build in detail. Management's questions usually start with a build or a change, not a feature.
2. **Read the plan signals first.** Above the timeline, a short list of things worth a look (see Plan signals), each stating the rule that raised it.
3. **Follow the path.** Show contributions on a sprint timeline, each labeled with its build (builds overlap, so color alone is not enough). Include a today marker, a compact status legend, the build's target date on the time axis, and an Unscheduled area. Switch between a build and its features, or a feature and its builds, keeping the selection and time range.
4. **Preview a move.** Move one work item to another sprint and see the changed path and any warnings, such as missing the build's target date. Nothing is saved in phase 1.

Supporting views: what changed since the last import, the validation report, a sprint view (what each sprint works on across builds, without implying team load), and a table/list alternative for accessibility. Avoid growing it into a dashboard.

## MVP scope (phase 1)

### Include

- **A grid importer:** CSV export of the sprint spreadsheet to a snapshot, splitting cells into build and description.
- **Validation of every import,** with problems reported by sprint column and feature row (for example, unknown build or malformed cell).
- **Build view (the default) and feature view** on a sprint timeline, with build labels, a today marker, a status legend, the target on the time axis, and an Unscheduled area, plus an overview strip of all builds.
- **Plan signals** above each view (see Plan signals).
- **Snapshots** kept per import, plus a comparison of any two.
- **A move preview** with warnings; not saved.
- **A table/list view** as an accessible alternative.
- **A local Python server.** For sharing, a static page that can be exported (see Technical approach).

### Defer

- Scenario workspaces, saved edits, and becoming authoritative (phase 2).
- The CodeMirror source pane and direct editing (phase 2).
- Live synchronization with Jira (its REST API is likely unavailable; manual exports only), Azure DevOps, or other systems.
- Multi-user editing, permissions, and approval workflows.
- Capacity planning, automated rescheduling, forecasting, portfolio analytics, and complex dependency graphs.
- **A one-page build summary for managers:** a poster-style export of one build from a real snapshot, each feature drawn as a stream running sprint by sprint toward the build's target, alongside the static export. Inspired by the river and trail concepts in [`visuals/`](visuals/README.md). Revisit after the pilot (step 12), once real data shows whether builds have this shape; it must keep the views' rules (schedule facts only, no invented SOW links or dependencies).

## Changes to the real spreadsheet

The spreadsheet already records the build per cell (`Build 5.0 | text`). One addition makes import reliable:

- **Add a Feature ID column** to each row, as a dropdown (the spreadsheet's data validation feature) restricted to known IDs. If features already exist in Jira (for example as epics), use the **Jira keys** as Feature IDs rather than inventing a new scheme.
- **Keep the build prefix exact.** Write `Build 5.0 | …` exactly as the build document names the build. The importer flags any variation.
- **Use sprint IDs in column headers** if possible (`S-27.10` rather than `27.10`). Spreadsheet apps read `27.10` as the number 27.1, which collides with sprint 27.1.
- **Start with the near term:** fill IDs for current and upcoming sprints first, not everything through 2030.
- **Check with the sheet's owner** before changing a shared sheet, and add columns rather than restructuring.

## Data model

Keep entities separate and connect them with stable IDs. A feature may appear in multiple builds and sprints, and a sprint may contain work for many features and builds. A snapshot holds these tables as Markdown, which is also the fixture format.

- **Build:** `id` (the version as written, e.g. `Build 5.0`), `name`, `final_sprint_id`, `target_date`, `status`, `goal`. *(Builds table)*
- **Feature:** `id`, `name`, `project`, `owner_team`, `summary`. *(Features table)* Status is derived from builds and work, not stored.
- **Build scope:** `build_id`, `feature_id`, `scope`. *(Build scope table)* One row per feature slice delivered in a build.
- **Sprint:** `id`, `label`, `start_date`, `end_date`, `goal`. *(Sprints sheet)*
- **Work item:** `id`, `sprint_id` (blank = unscheduled), `feature_id`, `build_id`, `description`, `status`, `depends_on`. *(Work items sheet)* Imported items also keep their **source**: spreadsheet row number, column header, and the original cell text. The row number locates the cell even when a Feature ID is missing or duplicated.
- **Snapshot:** `source_file`, `imported_at`, `as_of`. Phase 1 addition. A snapshot also lists its **excluded cells** (row, column, feature, cell text, problem, possible build) and its **import problems** that aren't about one cell (such as a column header that isn't a sprint).

**Grid-to-model mapping.**

| Grid | Model |
|---|---|
| Row's Feature ID, Project, Team | Feature `id`, `project`, `owner_team` |
| Column header (`S-27.4`) | Sprint `id` |
| Cell `Build 5.1 \| Define dashboard measures` | One work item: `build_id` = `Build 5.1`, `description` = the text. A cell may hold several items, one per line; the sample has one per cell. |
| Unscheduled column | Work items with no sprint |

The grid carries no work item IDs, statuses, or dependencies:

- **IDs:** the importer assigns them.
- **Statuses:** derived on import from the import date, sprint dates, and build status. They describe the schedule, not progress (see Status vocabulary).
- **Dependencies:** the real spreadsheet isn't known to record any. Dependency rules and warnings apply only when the data includes them. The sample data does, to exercise them. Without them, the move preview warns about build target dates, and SOW dates if SOW mapping is added.

**Matching items between imports.** Match on a stable ID whenever the data has one (a Jira key, or an ID column if the spreadsheet gains one). Otherwise match on feature, build, and description. Each item is then classified as:

- **moved:** found in a different sprint;
- **edited:** same feature, build, and sprint, but different text (paired by closest text), rather than counted as removed plus added;
- **added** or **removed:** anything left unmatched.

**Builds and sprints come from elsewhere.** The grid doesn't hold build target dates or sprint dates. Builds come from the management build document. Sprint dates come from the spreadsheet if it has them, or from an agreed calendar rule.

**Status vocabulary.**

- **Builds:** `Released`, `In progress`, `Planned`, or `Proposed`.
- **Work items** describe the **schedule**, not progress, because the spreadsheet records no progress:
  - `Past`: its sprint has ended. This does not mean the work was done.
  - `Current`: its sprint includes the import date.
  - `Planned`: future work for a build that is Planned or In progress.
  - `Proposed`: future work for a Proposed build, and all unscheduled work.

`Done` and `In progress` are reserved for a source that actually reports progress, such as the optional Jira corroboration. The views say where each status comes from, and show `Unknown` where nothing supplies one, for example for future work when the build document gives no build status (Planned or Proposed can't be told). Past, Current and unscheduled work keep their statuses, which don't depend on it. Its mark is a dotted square, with the word "Unknown".

**Sample calendar rule.** Sprints are 4 weeks long and run back to back (Monday start, Friday end of week 4), anchored on 2026-01-05. The label `YY.N` uses the year of the sprint's start date: usually 13 sprints per year, but 14 in 2029. A build's target date is the end date of its final sprint; **this part is confirmed for the real build document** (Dec 4, 2026). Build versions are unrelated to sprint labels. The rest of the rule is a stand-in until the real convention is confirmed.

**Integrity rules** (enforced by [`tools/validate.py`](tools/README.md#validator-rules)):

- IDs are unique, and every reference points to something that exists.
- Every work item's feature is scoped in its build.
- Scheduled work ends on or before its build's target date.
- Dependencies point to earlier sprints, with no cycles.
- A feature works toward one build per sprint.
- Statuses agree with dates.
- Gaps in coverage and empty sprints are reported as warnings.

## Exploration: SOW traceability

*Exploratory, not in phase 1 scope.* Management would like to say "this sprint is working on SOW sections 3.2.1 and 5.4.3", or see it on the roadmap.

- **Many-to-many links.** A piece of work can feed several SOW sections, and a section is fed by many pieces of work. Each link is either **direct** (the work delivers that section) or **supporting** (it feeds into one or more sections without delivering them).
- **Keep the mapping out of the spreadsheet cells.** Use a small separate file, e.g. a `sow-map.md` table with columns SOW section, title, feature, build (optional), and link type (direct or supporting). Map at the feature level, optionally narrowed to a build, and let work items inherit. A revised SOW then means editing one file, not hundreds of cells. Add per-item links only if feature level proves too coarse.
- **What it would show:**
  - the SOW sections each sprint works on, e.g. "S-27.5: 3.2.1 (direct), 5.4.3 (supporting)";
  - an SOW view: each section with the features, builds, and sprints feeding it, direct and supporting shown apart;
  - coverage checks: sections with no work, and work linked to no section (a warning, since some work legitimately has none).
- **Inherited or assigned.** Wherever a section link appears on an item or sprint, say whether it is inherited from the feature (or feature and build) or assigned to that specific item, so nobody reads a feature-level mapping as a claim about one cell.
- **Where it would appear:** a collapsible "SOW coverage" line on the sprint view (e.g. "3.2.1 direct; 5.4.3 supporting", with links to the contributing work), the sections listed in an item's detail panel, and a separate SOW view. Not on every timeline card.
- **Contract dates.** If SOW sections carry due dates, the validator and move preview can flag work landing after them: a second deadline beside build targets.
- **Revisions.** Each snapshot records which version of the SOW map it used. A revised SOW shows up as a change, like any other.

## Plan signals

A roadmap view should surface what deserves a look, ahead of individual work items. Each view starts with a short **summary of schedule facts**, then a short, ranked list of **plan signals**. Each signal states the rule that raised it and links to the items involved. Signals are **informational**, not risks: planners may have intended a gap or a late sprint, and the view must not call it a problem automatically.

**Schedule facts, always shown, never signals by themselves:**

- target date and target sprint;
- "N of N scheduled by target";
- last scheduled work, and **slack**: how many sprints the sprint holding the last scheduled work comes **before the target sprint**, counted in sprint steps. Worked in the target sprint, slack is 0; one sprint earlier (S-27.5 for an S-27.6 target), 1; S-29.13 for an S-30.5 target, 6 (S-29.13 → S-29.14 → S-30.1 … S-30.5). On screen it is always worded "N sprints before target" (with "in the target sprint" for 0), and changes as "sprints before target: 1 → 0". The word "slack" stays out of the interface, and "between" is never used, since it would undercount by one. The spreadsheet can't say how long work takes, so slack is a schedule fact, not a buffer estimate;
- changes since the compared import **to the selected build or feature**, labelled as such ("1 change to Build 5.1"), with the import-wide count beside it ("5 across all builds");
- delivery outlook: always "unknown" from spreadsheet data.

**Signals, in rank order:**

| Signal | Rule |
|---|---|
| Excluded cells | Cells in this import couldn't be read (e.g. a misspelled build) and are missing until fixed. Marked on every build and feature they affect, so nothing looks more complete than it is. |
| Missing data | A target date, build status or sprint dates are unknown, so checks that need them can't run. Facts that need them say "Unknown", and items whose status depends on them show status Unknown. Data completeness, not a forecast. |
| Work after target | Scheduled work ends after its build's target date. |
| Moved into or past the target sprint | Since the compared import, an item moved into its build's target sprint or later. |
| Scoped, no work | A feature is scoped in a build but has no scheduled work for it. A neutral "to review" mark, distinct from an exclusion: the slice may be intentionally empty. |
| Unscheduled | Work for the build or feature with no sprint yet. |
| Long gap | 6 or more sprints in a row with no work for a feature, **between two of its scheduled items** (a setting; 6 is the agreed default). Sprints after its last item aren't counted. |
| Other changes | Items moved, edited, added, or removed since the compared import that don't meet the rules above. Listed on the Changes screen, summarized as a count on the views. |

"Last work in the target sprint" (slack 0) is deliberately **not** a signal: in the sample, every build ends that way, so it wouldn't distinguish anything. It is a schedule fact in the summary. A move that *reduces* slack to 0 is a signal (above). On the feature view, slack and last work are stated for that feature within each build ("F-103's last work here"), not for the whole build.

**Where marks appear.** An excluded cell or a "to review" item is marked on the build and feature pickers, and in the affected view it appears as a notice directly under the schedule facts: orange with ⚠ for an excluded cell, grey with ◇ for a to-review item. The notice names the cell or the feature, says what isn't counted, and links to Validation. An excluded cell's row and sprint are certain, but its build is not, since the build name is what couldn't be read: a close match ("Buld 5.2") makes it a **possible** association, shown as "possibly Build 5.2" and never assigned. Every summary keeps that distinction: the build picker and overview say "1 possible excluded cell", the feature (known from the row) says "1 cell excluded", and Validation says it affects F-104 and possibly Build 5.2. With no close match, it appears only on its feature's view and in Validation ("1 cell couldn't be matched to a build"). When the build name is readable but the cell was excluded for another reason (a row with no Feature ID, a sprint with no dates, no description), the cell **names** that build: it is marked there ("7 excluded cells") and placed on its timeline and list, but never assigned to a feature it can't be traced to, and a "to review" notice on that build no longer claims that no cell was skipped. On the timeline, an excluded cell keeps a dashed placeholder in its sprint (not an item, not counted), and a scoped feature with no work keeps an empty lane. The facts count only what was read ("4 of 4 items + 1 excluded cell, possibly for Build 5.2, not counted"). See `prototype/states.html`.

**Checked, not checked.** Each view lists the checks that ran with no findings, collapsed by default. On the feature view, data is missing build by build: a build with no target is named under Missing data and its late-work check stays "not checked", while builds with known targets are still checked. A check that couldn't run because data is missing says "not checked", never "nothing found", and stays open above the collapsed checks, naming what it needs ("2 not checked · need the target date").

Wording is careful about what the data can say. "6 of 6 scheduled by target" is a schedule fact; the spreadsheet can't tell whether the work will be finished, so the views never say "will make its target".

## Visualization direction

- **Desktop only.** The page is for desktop browsers; phone and tablet layouts are out of scope. **WCAG conformance is not a goal** (decided December 5, 2026), so browser zoom levels and accessibility criteria aren't requirements. The layout still stacks and wraps when zoomed, and `tools/check-reflow.py` keeps a quick check at 100% and 200%, as a layout sanity check rather than a conformance test.
- **Layout:** a horizontal time axis with sprints as columns. The build view is the default.
- **Contrast:** keep text and the marks people rely on (bars, card borders, focus outlines) clearly legible; the current palette is high-contrast.
- **Overview strip:** all builds to scale, each bar running from first to last scheduled work (gaps possible inside it), with its target. It is collapsed by default on the build view, with a one-line summary of builds that have marks, so the selected build's facts stay above the fold.
- **Targets on the time axis:** a labeled vertical marker at the target date, which is always a sprint end. Keep columns after the target, so work scheduled after it appears in context with a text warning ("Scheduled after target").
- **Collapsed gaps:** runs of sprints with no work for the selection collapse into narrow columns, but the duration is prominent ("No F-103 work · 17 sprints"), they can expand, and they still show today, targets, and other builds' work that falls inside them.
- **Feature view:** the selected feature is a highlighted path. Its builds and their target dates are shown above the sprints.
- **Build view:** all rows' contributions to the selected build, grouped by feature or team, with the target date as a vertical line.
- **Markers:** each contribution is a card or marker with a **text build label**, and status is never shown by color alone. Clicking one shows the sprint goal and the work.
- **Today and Unscheduled:** mark today; work with no sprint goes in a visible Unscheduled area.
- **Long range:** keep near-term detail useful, and show far-future work as lightweight proposed placeholders.
- **Changes:** lead with the planning consequence ("moved one sprint later; now in the target sprint"), then the detail.
- **Other builds' work** in the same sprints is context, not a capacity warning, and says so.
- **List view:** a keyboard-accessible table/list view with the same dates, signals, and source details, reached by a Timeline/List switch. It lists items by sprint (rows for collapsed gaps, today's sprint and the sprint after the target included), with sprints before target, signals and changes, other builds' work in every sprint (context only), and the source cell (`prototype/list.html`). Each item is a button that opens the same details and move preview as a timeline card, and a previewed move appears as a row in its new sprint. The feature view's list groups items by build, with long gaps as rows (`prototype/feature-list.html`). "Sprints before target" is a schedule position, not spare time; work after the target reads "1 sprint after target", never a negative number. Each card's accessible name includes its item, feature, build, sprint, and status. The timeline uses table semantics (column headers for sprints, row headers for lanes). Focused cards scroll fully into view, clear of the sticky lane labels (checked by `tools/check-focus.py`). When dates are missing, use sprint order and say the dates are unknown rather than inventing them.
- **Legibility:** test early. 50+ sprint columns need zoom levels (build overview, sprint overview, feature detail).

## Technical approach

**A local web page with a small Python server.** Opening the HTML file directly from disk isn't enough:

- Browsers block a page opened from disk from reading local data files, and from loading module scripts.
- It can't save.
- It can't run the Python validator.

A standard-library Python server (`python3 tools/serve.py`), bound to your own machine only, will:

- serve the page;
- import the spreadsheet CSV into a snapshot, reusing the parsing and checks in `tools/validate.py` so they live in one place;
- return snapshot data, validation reports, and comparisons to the page.

The front end is plain HTML and JavaScript with no build step. The timeline is drawn in HTML/SVG.

**Snapshots** are folders (for example `snapshots/2026-12-04T10-30-00/`). Each holds `snapshot.md` (the normalized Markdown tables and the import metadata), a copy of the build document it was checked against, and a copy of the source CSV. The `snapshots/` folder is git-ignored, since it holds real planning data. They are plain files that are easy to inspect, compare, and back up.

**Sharing.**

- The server can export a **static page** for a chosen snapshot, with the views and validation report baked in. It needs no server to run and works opened from disk.
- When others need access, serve that static page with nginx or Caddy, **with access control**. It's real planning data.
- Jira has no guest access, so a page like this can reach people without Jira licenses.
- Hosting the interactive server for several users waits until multi-user editing is in scope.

### Phase 2: editing and the CodeMirror source pane

Once the tool's own files become the source of truth, **CodeMirror** sits beside the timeline as a secondary source pane, not the main view. Its jobs:

- **Showing problems in place.** Validator reports appear as gutter markers on the offending rows.
- **Tracing to source.** Click-to-jump between timeline items and source rows.
- **Showing what changed.** A move made with a **structured control** (such as a sprint picker) is highlighted in the source, and CodeMirror's undo history reverses it.

Raw table editing is tedious and error-prone, so structured controls make changes and CodeMirror shows them. Bundle CodeMirror 6 into a single vendored file so it works offline. If planners need bulk edits, add a **Tabulator** grid view first, before relying on raw text editing.

#### Editor options considered (December 2026)

The deciding requirement is **source fidelity**. Line numbers must match the validator's reports, and an edit must change only the affected cell, never reformat the file. Other requirements: reports shown on the offending line, offline use with no build step, and a free license.

| Option | Decision | Reason |
|---|---|---|
| **CodeMirror 6** | **Chosen** for the source pane | Modular and lightweight; its lint extension maps directly onto the validator's reports. Needs a one-time bundle to vendor. |
| **Ace** | Fallback | Ships prebuilt (one `<script>` tag, no bundling) and has built-in line annotations. Older, with a smaller community. |
| Monaco | Rejected | Full IDE features the project doesn't need; about 5 MB and relies on background web workers. |
| CodeJar, prism-code-editor | Rejected | Syntax highlighting only; no way to show reports on lines. |
| Markdown visual editors (Milkdown, Tiptap, Toast UI Editor) | Rejected | They rewrite the whole file on save, which can reformat tables and shift lines. That breaks traceability, "highlight what changed", and clean diffs. Toast UI Editor's maintenance status is also unclear. |
| **Tabulator** | **Held in reserve** | An MIT-licensed spreadsheet-style grid with no paid edition, loaded as a single prebuilt file. Use it as a table view if planners need bulk edits; the server rewrites only changed cells. |
| Jspreadsheet CE, AG Grid Community | Alternatives to Tabulator | Free MIT editions, but their useful extras are in paid editions. |

Re-check licenses and maintenance status before adopting any of these.

## Implementation outline

### Before building

1. **Ask management and the Jira admin** the questions in [`research-jira.md`](research-jira.md). Their specific complaints become this plan's success criteria.
2. **Update the real spreadsheet** as described under Changes to the real spreadsheet, near-term first. Get a redacted sample (even 20 rows) to confirm the grid shape, cell format, and how sprint dates are recorded.
3. **Confirm the vocabulary and calendar:** sprint labels and dates, build version naming, and where the management build document keeps target dates and statuses.
4. **Explore SOW traceability with management** (see Exploration: SOW traceability). Confirm section granularity, whether contract dates matter, and who would maintain the mapping, before adding it to scope.
5. **Finish the three designs the prototype sign-off asked for** (review 6), before building the views. *Done:* drafted in `prototype/list.html`, `prototype/feature-list.html` and `prototype/states.html`, and signed off in reviews 7 and 8:
   - the keyboard-accessible table/list view, with the same dates, signals and source details as the timeline;
   - the Unknown status and "not checked" states, so missing inputs never look like a clean schedule or a completed check;
   - the in-view notice for an excluded cell or a "to review" item, under the schedule facts.

   The sprint view and an SOW view can wait.

### Phase 1

6. **Grid importer and validation.** Read the CSV, split cells, assign IDs, derive statuses, and write a snapshot. Extend the validator to report problems by sprint column and feature row. Add a deliberately broken grid fixture. Test against the redacted sample as soon as it arrives. *Built:* `tools/import-grid.py` imports the sample grid into a snapshot that validates clean, reports unreadable cells by row and column (and problems that aren't about one cell, such as a column header), and has a broken grid fixture and tests. Still to do: the redacted real sample.
7. **Read-only views.** Add the local server, the feature view, the build view, the table/list view, and the validation report. Confirm the views answer the core questions before adding anything else. *Built:* `python3 tools/serve.py` imports the grid into `snapshots/<timestamp>/` and serves `app/` on 127.0.0.1, following the prototype. Review 10 found it ready with listed fixes, now made. Still to do: confirm with planners that the views answer the core questions (the pilot; see [`briefings/2026-12-pilot-review.md`](briefings/2026-12-pilot-review.md)).
8. **Snapshot comparison.** Show what changed between two imports: moved, edited, added, and removed, matching on IDs where they exist. *Built:* `tools/compare.py` and the Changes page; each import is compared with the one before it, and a move into the target sprint is a plan signal. Still to do: matching on a stable ID once the data has one.
9. **Move preview.** Preview one move with warnings, without saving.
10. **Static export** for sharing a snapshot. *Built:* `python3 tools/serve.py --export PAGE.html` (or the page's Export button) writes one self-contained page that works opened from disk.
11. **Optional Jira corroboration.** Import a manual Jira CSV export and report near-term disagreements with the spreadsheet.
12. **Pilot with real plans.** Planners verify the views against their understanding, and the importer is adjusted for exceptions found. Decide whether to pass the gate to phase 2. Also decide whether the deferred one-page build summary is worth building.

### Phase 2

13. **Scenario workspaces** with saved moves, undo of the last move, and comparison against the baseline.
14. **Editing surface:** structured controls plus the CodeMirror source pane, and Tabulator if bulk edits are needed.
15. **The switch to authoritative:** a one-time migration, then spreadsheet imports stop. Defer history, permissions, and approvals until the pilot shows they are needed.

## Risks and decisions to resolve

- **Matching items across imports.** Work items have no IDs in the grid, so without Jira keys or an ID column, matching relies on feature, build, and description. Descriptions are edited often during refinement. The "edited" pairing (closest text in the same feature, build, and sprint) reduces false removed-plus-added pairs but can mispair similar items; show the pairing so people can judge it.
- **Jira corroboration noise.** Jira holds only the near term and may name or split work differently. Compare only near-term sprints, match on keys where possible, and present disagreements as questions to check, not errors.
- **SOW mapping upkeep** (if adopted). A stale mapping is worse than none. Keep it at feature level in one file, and report sections with no work and work with no section.
- **Spreadsheet text conventions.** Cells are assumed to be consistently `Build N.N | text`. Treat any deviation as a validation report, never guess.
- **Sprint labels and dates.** Real labels like `27.1` may mean something other than the sample rule. Confirm before deriving dates. Always sort by start date, not label text (`27.10` sorts before `27.2` as text).
- **Overlapping builds.** One feature's path may mix work for several builds. Timeline markers must carry build labels, and rules that assume builds happen one after another are warnings at most.
- **Missing data in the grid.** Statuses, dependencies, and build target dates aren't in the grid. Derive what can be derived, show what's unknown, and don't invent it.
- **Two sources of truth during transition.** Phase 2 must not start a second place to edit while the spreadsheet is still authoritative. The switch must be explicit.
- **Adoption.** Planners already have the spreadsheet open. The views must be clearly better at answering their questions, or they won't be used.
- **Timeline meaning.** A line between markers can imply continuous work. Markers represent explicit planned contributions only.

## Success criteria

These are provisional; refine them with management's answers from `research-jira.md`.

- A planner can pick a feature and see all its sprint contributions and the builds they serve, at a glance.
- A manager can pick a build and see all work feeding it across teams, and whether it is all scheduled by the target date (a schedule fact, not a delivery forecast).
- The plan signals point to real questions planners want to discuss, not noise.
- After a re-import, anyone can see what changed since the last import.
- Inconsistencies in the spreadsheet (unknown builds, malformed cells, work after a build's target) are reported with their row and sprint.
- A planner can preview a move and understand its effect from a short summary.
- Each item traces back to its spreadsheet row and sprint column.
- A pilot user can use the views without learning any file format.

## Sample files

The fixtures are fictional, internally consistent, and generated by `tools/generate-fixtures.py`:

- [`sample-build-plan.md`](sample-build-plan.md) stands in for the management build document. It holds 9 builds (Build 5.0 to Build 8.1), 9 features (F-101 to F-109, each with a project and owner team), and 21 build-scope rows.
- [`sample-sprint-plan.md`](sample-sprint-plan.md) is the normalized form, what a snapshot looks like. It holds 51 sprints (S-26.10 to S-30.7) and 78 work items, including 3 unscheduled items and cross-feature dependencies. It also includes early research toward later builds, so six sprints have work for two builds at once.
- [`sample-sprint-grid.csv`](sample-sprint-grid.csv) is the same work shaped like the real planning spreadsheet: one row per feature (Feature ID, Feature, Project, Team), one column per sprint plus Unscheduled, and cells reading `Build 5.0 | description`. It is the test input for the phase 1 importer.

Statuses are a snapshot as of 2026-12-04: work in sprints 26.10 and 26.11 is Past, 26.12 is Current, and future work is Planned or Proposed according to its build. Replace the fixtures with a validated slice of real planning data before using the views for decisions.

## Open questions

1. What do management dislike about Jira's views, specifically? (See `research-jira.md`.)
2. Do features already have Jira keys that the spreadsheet's Feature ID column should use?
3. Where are sprint dates recorded in the real spreadsheet, and do labels like `27.1` follow the sample's calendar rule?
4. Where does the management build document keep build target dates and statuses, and is its version naming exactly what the cells use?
5. Do grid cells carry meaning through color or formatting, such as status? CSV export loses it.
6. Is a feature the primary thing to follow, or should projects and teams also be selectable views?
7. What would management need to see before accepting the tool as authoritative (the phase 2 gate)?
8. Which fields can a manual Jira CSV export include (key, summary, status, sprint, fix version, parent or epic), and how far ahead does Jira currently hold work?
9. SOW traceability: what section granularity (3.2 or 3.2.1), do sections have contract due dates, and who would maintain the mapping?

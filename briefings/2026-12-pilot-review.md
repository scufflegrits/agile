# Roadmap Explorer: ready for a pilot

**Management briefing · December 2026**

## In brief

- **What it is.** Roadmap Explorer is a read-only roadmap built from the planning spreadsheet. Pick a **build** to see all the work feeding it across teams, sprint by sprint, up to its target date. Pick a **feature** to follow its path across builds.
- **Where it stands.** The first version works, on invented sample data:
  - the build and feature views;
  - a list of points worth discussing;
  - what changed since the last import;
  - a report of spreadsheet problems;
  - a shareable one-file export.
- **What it needs next.** A short pilot with the **real spreadsheet**, to show whether the views answer your questions better than the spreadsheet and Jira do today.
- **What we're asking for.** Five decisions, listed under [Decisions we need](#decisions-we-need): a redacted copy of the spreadsheet, agreement to one new column, where build targets live, who takes part, and 30 minutes of your time on what you need from a roadmap.

## The problem it addresses

- **Two documents.** Build plans and sprint plans live in separate documents. The sprint spreadsheet has one row per feature and one column per sprint, and each cell names the build it serves ("Build 5.1 | …").
- **Builds overlap.** In the same sprint, one team works toward one build while another prepares the next. Following everything that feeds one build, or one feature's path, means reading across dozens of columns.
- **Jira shows only part of the plan.** It holds the near-term work, on purpose: the multi-year plan stays in the spreadsheet because budgets and SOW revisions change it. Jira's roadmap views also don't show how sprint work adds up to a build.

Roadmap Explorer **reads** the spreadsheet and never writes to it. The spreadsheet stays the plan.

## What you can see today

All screens below use invented sample data.

### A build: all the work feeding it

![The build view for Build 5.1](images/build-view.png)

At the top are **schedule facts**: the target date, how much work is scheduled by the target, the last sprint with work, and changes since the previous import. Then come **plan signals**: things worth a look, most important first, each with the rule that raised it. The timeline shows each feature's work by sprint, with today's sprint and the target marked. Long stretches with no work for the build are folded away, and other builds' work in the same sprints is shown as context.

### A feature: its path across builds

![The feature view for F-103](images/feature-view.png)

The same layout for one feature: the builds it serves, its last work in each, and signals such as long gaps (here, 17 sprints with no work between two builds).

### What changed since the last import

![The Changes page](images/changes.png)

Each re-import is kept, so the tool can say what moved, was reworded, added or removed. Each change leads with what it means for the plan, for example "One sprint later; now in Build 5.1's target sprint".

### Problems in the spreadsheet, shown where they matter

![A misspelt build name flagged on Build 5.2](images/problem-notice.png)

A cell the tool can't read is **left out and flagged**, never guessed. Here "Buld 5.2" is reported with its row and sprint, marked as *possibly* Build 5.2, and not counted in the build's figures, so nothing looks more complete than it is.

## What it deliberately doesn't do

- **No delivery forecasts.** The spreadsheet records plans, not progress. The tool can say "6 of 6 items are scheduled by the target", never "will make its target".
- **No capacity, dependency or what-if planning.** Jira already does these; we don't compete with it.
- **No editing.** The spreadsheet stays authoritative. Previewing a single move ("what if this slips a sprint?") is planned but not yet built.
- **No guessing.** Missing target dates, unknown build names and unreadable cells are shown as unknown or excluded.

## The pilot we propose

**Who:** one or two planners, plus the managers who review builds.

**What:**
- Import the real spreadsheet, near-term sprints first, at least twice during the pilot, so the change report can be tried.
- Use the build and feature views in your usual planning conversations.
- Planners check the views against what they know of the plan.

**How long:** about one sprint (4 weeks). This is a proposal for you to adjust.

**Data handling:**
- The tool runs on one machine and is reachable only from that machine.
- Imports stay on that machine.
- Shared exports contain real planning data, so they go only to agreed people, through an access-controlled location.

**How we'll judge it.** These are provisional; your answers to the questions in the appendix will sharpen them.
- Can a manager pick a build and see all the work feeding it, and whether it is all scheduled by the target, faster than in the spreadsheet or Jira?
- Can a planner follow one feature's path across builds at a glance?
- Do the plan signals raise questions planners actually want to discuss, rather than noise?
- After a re-import, can anyone see what changed?
- Does the importer handle the real spreadsheet, with any problems reported by row and sprint?

**After the pilot,** we decide together whether to continue. The options are to stop, to keep the read-only views, or later to move toward scenarios and making the tool the plan. Moving the plan out of the spreadsheet would be a separate, deliberate decision, not a side effect of the pilot.

## Decisions we need

| # | Decision or input | Why it matters |
|---|---|---|
| 1 | **A redacted copy of the real spreadsheet** (even 20 rows), exported as CSV | Confirms the layout, the cell wording and how sprint dates are recorded. Until then, everything has been tested on invented data only. |
| 2 | **Agreement to add a Feature ID column** to the spreadsheet, starting with near-term rows, from the sheet's owner | The only change the spreadsheet needs. It keeps each feature identifiable across imports. If features already exist in Jira, we'd use their Jira keys. |
| 3 | **Where build target dates and statuses are kept**, and who maintains them | The tool compares work against each build's target. Without it, those checks show "not checked". |
| 4 | **Pilot participants** and a start date | One or two planners, plus the reviewing managers. |
| 5 | **30 minutes on what you need from a roadmap** (questions in the appendix) | Your specific complaints about today's views become the pilot's success measures. |

## Risks to watch

- **The real spreadsheet may differ from our assumptions**, for example in cell wording, sprint labels, or colour-coded meaning that a CSV export loses. Decision 1 tests this first. Problems are reported, never guessed around.
- **Matching work between imports depends on wording.** Without IDs for individual work items, a rewritten description can be mistaken for removed-and-added work. The tool shows how it matched items, so people can judge.
- **Adoption.** Planners already have the spreadsheet open. If the views aren't clearly better at answering real questions, they won't be used. That is exactly what the pilot tests.

## Appendix: questions for you

From the project's [Jira research](../research-jira.md). Your answers decide how the pilot is judged.

1. What were you trying to find out the last time you opened the Jira roadmap, and did you get the answer?
2. Which comes closest to the problem with today's views: hard to read; doesn't show how sprint work adds up to a build; can't follow one feature across teams; out of date; not everyone's work is in Jira; hard to share with people without Jira; other?
3. What question do you most need answered in under a minute (for example, "Is everything for Build 5.1 scheduled by its target?")?
4. Do you think first in builds, features, or sprints?
5. Who should see the roadmap, and do they all have Jira licenses?
6. What would make you trust the view: links back to the spreadsheet cell, a "last imported" date, a named owner?
7. Six months from now, what would make you say this was worth building, and what would make you stop using it?

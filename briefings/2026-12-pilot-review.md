# Roadmap Explorer: ready for a pilot

**Management briefing · December 2026**

## In brief

- **What it is.** Roadmap Explorer is a read-only roadmap built from the planning spreadsheet. Pick a **build** to see all the work feeding it across teams, sprint by sprint, up to its target date. Pick a **feature** to follow its path across builds.
- **Where it stands.** The first version works, on invented sample data. [A tour of the tool](#a-tour-of-the-tool) walks through it screen by screen:
  - the build and feature views;
  - a list of points worth discussing;
  - what changed since the last import;
  - a report of spreadsheet problems;
  - a shareable one-file export.
- **What it needs next.** A short pilot with the **real spreadsheet**, to show whether the views answer your questions better than the spreadsheet and what the team keeps in Jira do today.
- **What we're asking for now.** Approval of the pilot, starting with a **dry run** on a redacted copy of the spreadsheet: a planner checks one build in the tool against the spreadsheet and reviews what the import left out. The kickoff date is set once that check passes. The inputs are listed under [Decisions we need](#decisions-we-need).

## The problem it addresses

- **Two documents.** Build plans and sprint plans live in separate documents. The sprint spreadsheet has one row per feature and one column per sprint, and each cell names the build it serves ("Build 5.1 | …").
- **Builds overlap.** In the same sprint, one team works toward one build while another prepares the next. Following everything that feeds one build, or one feature's path, means reading across dozens of columns.
- **Jira holds only part of the plan.** The team keeps near-term work in Jira, on purpose: the multi-year plan stays in the spreadsheet because budgets and SOW revisions change it. So no Jira view can show the whole path to a build. Which Jira views you've used, and where they fall short, is one of the questions in the appendix.

Roadmap Explorer **reads** the spreadsheet and never writes to it. The spreadsheet stays the plan.

## A tour of the tool

The screens below use **invented sample data** (9 builds, 9 features, about four years of sprints), so the numbers are illustrations. Each stop ends with **Needs from the real data**: what the real spreadsheet or build document must provide for it to work as shown. [What each capability depends on](#what-each-capability-depends-on) sums these up in one table.

### 1. All builds at a glance

![All builds to scale](images/overview.png)

The build view opens with the list of builds and, one click away, **all builds to scale**. Each bar runs from a build's first to its last scheduled work, with its target (black tick) and today (blue line). Overlapping builds, such as early research for a later build, show up immediately.

*Needs from the real data:* each build's **target date** and status, from the management build document.

### 2. One build: the facts, then what's worth a look

![The build view for Build 5.1](images/build-view.png)

- **Schedule facts:** the target, how much work is scheduled by it ("6 of 6 items"), the last sprint with work and how far it sits before the target, and changes since the previous import.
- **Plan signals:** the points worth discussing, most important first, each with the rule that raised it. In this example, an item moved into the target sprint since the last import. Signals are prompts for a conversation, not verdicts.
- **The timeline:** each feature's work by sprint, with today and the target marked. Long stretches with no work for this build fold away. Other builds' work in the same sprints is shown as context, not as a capacity warning.

*Needs from the real data:* the build's **target date and final sprint**, and **sprint dates**. Without a target, the facts and checks say "Unknown" and "not checked" (stop 8).

### 3. The same work as a list

![Build 5.1 as a list](images/build-list.png)

A **Timeline / List** switch shows the same work as a table, sprint by sprint, with how many sprints each item sits before the target, any signal or change on it, and the spreadsheet cell it came from. Some people find this easier to scan or to paste into notes.

*Needs from the real data:* nothing beyond stop 2.

### 4. Every item traces back to its spreadsheet cell

![Details of one item](images/item-details.png)

Selecting any item opens its details: its sprint and the sprint's goal, its feature and build, why it has its status, and the **exact spreadsheet row, column and cell text** it was read from. Anyone can check the tool against the spreadsheet.

*Needs from the real data:* nothing special. Sprint goals appear if the calendar records them.

### 5. One feature: its path across builds

![The feature view for F-103](images/feature-view.png)

Pick a feature to see the builds it serves, its last work in each, and signals such as **long gaps**: here, 17 sprints with no work for this feature between two builds. That may be intended, but it's worth a word with the team.

*Needs from the real data:* nothing beyond the Feature ID column that every view needs (decision 2).

### 6. What changed since the last import

![The Changes page](images/changes.png)

Each import of the spreadsheet is kept, so the tool can say what **moved, was reworded, added or removed** between any two, leading with what it means for the plan ("One sprint later; now in Build 5.1's target sprint"). When a reworded item might really be two different items, the page says how it paired them and lets you split them.

*Needs from the real data:* **at least two imports**. Item-level matching relies on the feature, build and wording, because the spreadsheet has no IDs for individual work items. Frequent rewording makes the pairing less certain.

### 7. Problems in the spreadsheet, shown where they matter

![A misspelt build name flagged on Build 5.2](images/problem-notice.png)

A cell the tool can't read is **left out and flagged, never guessed**. Here "Buld 5.2" is reported with its row and sprint, marked as *possibly* Build 5.2, and not counted in the build's figures.

![A scoped feature with no work on Build 8.1](images/to-review.png)

The same build view also flags a feature that the build document scopes into a build but that has **no work scheduled for it**. It is marked "to review", not as an error, since the gap may be intentional. Here the notice also points out cells naming Build 8.1 that couldn't be read, so the work may exist in the spreadsheet.

![The Validation page](images/validation.png)

The **Validation** page lists every problem in one place: cells left out, with their row, column, text and reason, and wider problems such as a column header that isn't a sprint.

*Needs from the real data:* consistent cell wording ("Build 5.1 | description"). Every variation is reported, so the first real import may produce a list to tidy up.

### 8. What the tool doesn't know, it says

![Build 5.1 with its target missing](images/unknown.png)

Here the build document has no target or status for Build 5.1. Instead of showing a clean schedule, the facts say **Unknown**, a "Missing data" signal names what's missing, and the checks that need it are listed as **not checked**, never as "nothing found".

*Needs from the real data:* nothing. This is how gaps in the real documents will look.

### 9. Sharing without Jira licenses

**Export static page** saves the views for one import, with its comparison and problem report, as a single file that opens in a desktop browser, from a local file, without the tool or a server. It can go to people without Jira licenses, through an access-controlled location, since it contains real planning data.

### 10. A possible follow-on: previewing a move (design, not built)

![The move preview design from the prototype](images/move-preview-design.png)

This is from the design prototype; **it isn't in the working tool and isn't part of this request**. Pick an item, choose another sprint, and see the consequences before anything changes, for example "scheduled after the target". Nothing is saved, and the spreadsheet stays the plan. It is shown so you can say whether it's worth building after the pilot.

*Needs from the real data:* the build's **target dates** (stop 2). Dependency warnings would need dependency data, which the real spreadsheet isn't known to have.

### What each capability depends on

| Capability | Works on the real data once we have |
|---|---|
| Any import at all | The spreadsheet as CSV **with a Feature ID column** (decision 2): the importer leaves out rows without one. For the dry run, IDs can be added to the redacted copy. Plus the **build list and sprint calendar** (decision 3): cells naming an unlisted build, or in a sprint with no dates, are left out. |
| Build and feature views, list, item details | Nothing more |
| Scheduled by target, sprints before target, work after target | Build **target dates and final sprints** (decision 3) |
| What changed since the last import | **Two or more imports**; item matching depends on wording |
| Problem report | Nothing extra; expect a first list to tidy up |
| Move preview (follow-on, not in this request) | To be built; build targets (decision 3) |

## What it deliberately doesn't do

- **No delivery forecasts.** The spreadsheet records plans, not progress. The tool can say "6 of 6 items are scheduled by the target", never "will make its target".
- **No capacity, dependency or what-if planning.** Jira already does these; we don't compete with it.
- **No editing.** The spreadsheet stays authoritative. Previewing a single move ("what if this slips a sprint?") is a possible follow-on (stop 10), not part of this request.
- **No guessing.** Missing target dates, unknown build names and unreadable cells are shown as unknown or excluded.

## The pilot we propose

**Step 1: a dry run, before any kickoff.** Import the redacted copy of the spreadsheet (decision 1), with Feature IDs added to the copy if the real sheet doesn't have them yet. A planner then:
- picks one build and checks the tool's view of it against the spreadsheet, item by item;
- reviews every cell the import left out, and why.

This tells us whether the importer reads the real sheet and what, if anything, the spreadsheet must change. We expect the Feature ID column to be the only change; the dry run confirms it.

**The dry run passes when** the planner confirms that the selected build matches the spreadsheet, accounts for every excluded cell in the sample, and flags any unresolved discrepancy. **The kickoff date is set after that.**

**Step 2: the pilot.**
- **Who:** one or two planners, plus the managers who review builds.
- **What:** import the real spreadsheet, near-term sprints first, at least twice, so the change report can be tried. Use the build and feature views in your usual planning conversations.
- **How long:** about one sprint (4 weeks). This is a proposal for you to adjust.

**Data handling:**
- The tool runs on one machine and is reachable only from that machine.
- Imports stay on that machine.
- Shared exports contain real planning data, so they go only to agreed people, through an access-controlled location.

**How we'll judge it:** three tasks, done without coaching, with what we observe recorded.

| Task | Who | What we record |
|---|---|---|
| Reconcile one build: is all its work scheduled by the target, and is anything missing compared with the spreadsheet? | A manager | Time taken; any mismatch with the spreadsheet. **Once, the same question answered today's way** (spreadsheet and Jira): the time taken, and what the manager could verify in each workflow. |
| Follow one feature across its builds and describe its path | A planner | Time taken; any mismatch |
| After the second import, explain one change and what it means for its build | Either | Whether the explanation was right |

Across the pilot we also note whether an answer from the tool was **used in a real planning conversation**, and which plan signals people found worth discussing and which were noise. Your answers to the questions in the appendix may add tasks or change them.

**After the pilot,** we decide together whether to continue, based on those records. The options are to stop, to keep the read-only views, or later to move toward scenarios and making the tool the plan. Moving the plan out of the spreadsheet would be a separate, deliberate decision, not a side effect of the pilot.

## Decisions we need

| # | Decision or input | Why it matters |
|---|---|---|
| 1 | **Approval of the pilot**, starting with the dry run, and **a redacted copy of the real spreadsheet** (even 20 rows), exported as CSV | The dry run is the first step. The copy confirms the layout, the cell wording and how sprints are labelled. Until then, everything has been tested on invented data only. |
| 2 | **Feature IDs:** agreement from the sheet's owner to add a Feature ID column, starting with near-term rows | Every row needs one to be imported, and it keeps each feature identifiable across imports. For the dry run we can add IDs to the redacted copy. If features already exist in Jira, we'd use their Jira keys. |
| 3 | **The build list and sprint calendar:** each build's ID and name, with its target date, final sprint and status where available; each sprint's dates; and who maintains them | The importer recognizes the build named in each spreadsheet cell from the build list; cells naming an unlisted build are left out. Cells in sprints with no dates can't be placed on the timeline. Without build targets, the checks against them show "not checked". |
| 4 | **Pilot participants**, including the planner for the dry run | One or two planners, plus the reviewing managers. The start date follows the dry run. |
| 5 | **30 minutes on what you need from a roadmap** (questions in the appendix) | Your specific complaints about today's views shape the pilot's tasks. |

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

# Jira Research and Questions for Management

## Purpose

Management is disappointed with Jira's roadmap and "delivery plan" views. Before building an alternative, we need to know **what specifically falls short**. That tells us whether this project fixes the real problem, or would repeat the same failure with a different tool.

**What we know so far (Dec 4, 2026):**

- Management builds out Jira *from* the planning spreadsheet. Jira holds only near-term work. The next three years are deliberately not entered, because budgets and SOW revisions shift course, and reworking many Jira items each time isn't practical.
- With so many sprints, teams, and tasks, the whole picture is hard to see in Jira.
- Jira's REST API is almost certainly not exposed, so any Jira data must come from **manual exports**.

So the spreadsheet stays the source, and Jira at most **corroborates** the near term (see section 5).

This file has four parts:

1. Questions for management.
2. Questions for the Jira admin about how Jira is set up.
3. What Jira does and doesn't do well, from public sources (December 2026), plus hands-on checks to confirm it.
4. Getting data out of Jira by manual export, for corroborating the spreadsheet (section 5).

Record answers inline under each question, with the date and the source (who said it, or where it was observed).

## 0. Terminology check (ask first)

"Delivery plan" is the name of an **Azure DevOps** feature. Jira's equivalents are the **Timeline** (on every project) and **Plans** (formerly Advanced Roadmaps; a cross-team planning view in the Premium and Enterprise editions).

- [ ] Which views has management actually used: Jira Timeline, Jira Plans, Azure DevOps Delivery Plans, or something else?
- [ ] Which edition of Jira does the organization have? Plans is reportedly available only in Premium and Enterprise. If the organization is on Standard, management may never have seen Plans.

## 1. Questions for management

### What disappoints them

- [ ] What were you trying to find out the last time you opened the Jira roadmap? Did you get the answer?
- [ ] Which is closest to the problem? (Pick any.)
  - Too complex or slow to read.
  - Doesn't show how sprint work adds up to a build or release.
  - Can't see a single feature's path across teams or sprints.
  - The data shown is wrong or out of date.
  - Not everyone's work is in Jira (some lives in the spreadsheet).
  - Hard to share with people who don't use Jira.
  - Can't try out "what if" changes safely.
  - Too much setup or maintenance to keep it useful.
- [ ] Can you show one example where the Jira view misled you or failed to answer a question?

### What they want to see

- [ ] What question do you most need answered in under a minute? (For example: "Will feature X make build Y?")
- [ ] Do you think in **features**, **builds/releases**, or **sprints**? Which should be the starting point of the view?
- [ ] How far ahead do you need detail? Beyond that, is a rough placeholder enough?
- [ ] What would make you trust the view: source references, a "last updated" date, a named owner?
- [ ] Do you need to see what changed since the last review (for example, "3 items moved out of Build 5.1")?

### Audience and access

- [ ] Who will look at it: management only, planners, team leads, people outside the organization?
- [ ] Do all of them have Jira licenses? (Jira has no guest access, so every viewer needs one.)
- [ ] Is a read-only page enough for management, with only planners making changes?

### Source of truth

- [ ] Today, is the spreadsheet or Jira the authority for sprint plans? For build plans?
- [ ] Is the long-term goal for this tool to become the authoritative plan? What would have to be true before management accepts that?
- [ ] Who owns the build document and the sprint spreadsheet, and would they accept new Feature ID and Build columns?

### Success

- [ ] Six months from now, what would make you say this was worth building?
- [ ] What would make you stop using it?

## 2. Questions for the Jira admin or a Jira power user

These decide how this project could connect to Jira later, and whether existing IDs can be reused.

- [ ] **Features:** Are features represented in Jira, for example as epics or a custom issue type? If so, the **Jira issue key** (e.g. `PROJ-123`) could be the Feature ID in the spreadsheet, rather than inventing `F-101` style IDs.
- [ ] **Builds:** Are builds represented as Jira **releases (fix versions)**? Are they per project, or cross-project releases (which exist only inside Plans)?
- [ ] **Sprints:** Are the spreadsheet's sprints (e.g. `27.1`) the same sprints as in Jira? Do the names and dates match?
- [ ] **Coverage:** Which teams plan in Jira and which only in the spreadsheet?
- [ ] **Hierarchy:** Is there a level above epic (initiative, theme) that management uses?
- [ ] **Size:** About how many issues and projects would a full plan cover? (See plan limits below.)
- [ ] **Export:** Can we get a CSV export of epics, fix versions, and sprints for a small slice, to compare against the spreadsheet? (Manual export only; the REST API is likely unavailable. See section 5.)
- [ ] **Horizon:** How far ahead does Jira currently hold work: one sprint, a quarter, the current build?

## 3. What Jira does and doesn't do well (desk research)

Public sources, December 2026. Atlassian pages are marketing; vendor reviews have their own interests. Confidence is noted where it matters, and every item should be checked hands-on (section 4).

### What Jira Plans does

- **Cross-team timeline** of work items across many projects, with releases shown along the top.
- **Releases (fix versions).** A single-project release syncs back to Jira work items. A **cross-project release** spans several projects but exists only inside Plans.
- **Capacity.** Tracked in hours or days, or story points for Scrum teams; overbooked sprints are flagged.
- **Dependencies.** A Dependencies view filters by team, sprint, or release. Dependencies show on the timeline as badges or lines, with warnings when dependent work is scheduled in the same period.
- **Scenarios.** Plans works as a sandbox over Jira data, so you can try alternative schedules (e.g. best and worst case) before committing them.

### Known gaps and complaints

| Gap | Why it matters for this project | Confidence |
|---|---|---|
| **No sprint row on the Plans timeline.** Releases show along the top, but sprint boundaries aren't visible. You have to infer them from dates or switch to a board's timeline. A feature request reportedly asks for this. | This is the **build-to-sprint link** this project centers on. If it's management's complaint, the project targets it directly. | Medium: a 2026 guide cites feature request JRACLOUD-98061; not yet checked directly |
| **Viewers need Jira licenses.** There's no guest access for sharing roadmaps. | A read-only static page (see the hosting discussion) can reach people without licenses. | Medium: vendor review |
| **Edition.** Plans reportedly requires Premium or Enterprise. | If the organization is on Standard, "Jira's roadmap" means the simpler Timeline. | Medium: conflicting secondary sources |
| **No native milestones.** A popular request; teams use workarounds. | Builds with target dates act as milestones in this project. | Medium: 2026 guide |
| **Plan sprawl.** Any user can create plans, and there's no permission to restrict it. | Suggests "one shared, trusted view" is valuable. | High: open Atlassian suggestion |
| **Size limits.** About 10,000 issues per plan (raised from 5,000 in 2026; a 30,000 figure is unconfirmed) and up to 100 projects per plan. | Unlikely to matter for one organization's feature path. Worth knowing if Plans was abandoned for this reason. | Medium: Atlassian tickets; numbers conflict |
| **Limited rollups and styling.** Custom-field rollups reportedly don't work, and bar colors are limited. | Minor. Status should never rely on color alone anyway. | Low: one vendor review |

### Implications for this project

- **Don't compete with Jira on capacity, dependencies, or scenarios.** Plans already has them, and the MVP rightly defers them. The project's edge is a **simple feature-to-build view with explicit sprints**, a **consistency check across documents**, and **access without a Jira license**.
- **Reuse Jira's IDs if features and builds already exist there.** Use Jira issue keys for features and fix versions for builds in the spreadsheet's new columns. That keeps a later Jira import possible, and avoids a third ID scheme.
- **"Workspaces" with different views resemble Jira's scenarios.** If we build them, learn from Plans: let users compare a scenario against the baseline, and make clear which view is authoritative.

## 4. Hands-on checks (if we have Jira access)

- [ ] Recreate one real feature in Jira Plans: its epic, its fix version, and its sprints. Can you see its sprint path toward the build on one screen?
- [ ] Note every click and setting needed. Is the difficulty in the tool or in the data?
- [ ] Check whether sprints can be shown on the Plans timeline in the organization's current version.
- [ ] Try sharing the view with someone who has no Jira license.
- [ ] Compare the Jira data for that feature with the spreadsheet. Do they agree?

## 5. Getting data out of Jira (manual export only)

The use is **corroboration**: does Jira's near-term picture agree with the spreadsheet? Jira never overrides the spreadsheet.

- **How:** save an issue search (JQL filter) covering the near-term sprints, choose the columns, and export it as CSV.
- **Fields to include:** issue key, summary, issue type, status, sprint, fix version(s), parent or epic, team or component, and any field holding a Feature ID or SOW reference.
- **Expect flattening:** multi-value fields such as Sprint and Fix versions typically come out as repeated columns with the same header, so the importer must gather them. Hierarchies and rich text flatten too. Confirm against a real export before writing the importer.
- **What a corroboration report would show:**
  - near-term spreadsheet work with no Jira item;
  - Jira items with no spreadsheet cell;
  - work in a different sprint;
  - a different build (fix version against the cell's `Build N.N` prefix).

  These are questions to check, not errors: Jira may name or split work differently.
- **Other exports**, such as sharing a plan or exporting an image or PDF, are for people to look at, not for import.

Checks:

- [ ] Get a redacted CSV export for one team and two or three sprints.
- [ ] Note the exact column names, and how sprints and fix versions appear.
- [ ] Check whether any Jira field already holds a reference back to the spreadsheet, such as a feature name or ID.

## Sources

- [Atlassian: Overview of Jira Plans](https://www.atlassian.com/software/jira/guides/advanced-roadmaps/overview)
- [Atlassian Support: Limits on plan size](https://support.atlassian.com/jira-software-cloud/docs/limits-on-plan-size-in-advanced-roadmaps)
- [JSWCLOUD-19536: Increase the project and issue limit](https://jira.atlassian.com/browse/JSWCLOUD-19536)
- [JSWCLOUD-25353: Ability to disable creating new plans](https://jira.atlassian.com/browse/JSWCLOUD-25353)
- [Atlassian Community: 30,000 work items for Plans in Jira Premium?](https://community.atlassian.com/forums/Jira-Service-Management/30-000-work-items-for-Plans-in-Jira-Premium/qaq-p/3210411)
- [Atlassian Community: Plan holding over 5,000 issues](https://community.atlassian.com/forums/Advanced-Planning-in-Jira/Advanced-roadmaps-plan-appears-to-hold-over-5000-issues/td-p/2523230)
- [Atlassian Community: Jira Plans roadmap for 2026?](https://community.atlassian.com/forums/Advanced-Planning-in-Jira/Jira-Plans-roadmap-for-2026/td-p/3178912)
- [Atlassian Community: When you need Jira Plans and when you don't](https://community.atlassian.com/forums/App-Central-articles/When-you-need-Jira-Plans-and-when-you-don-t-6-scenarios/ba-p/3255157)
- [Visor: Jira Advanced Roadmaps guide](https://www.visor.us/blog/jira-advanced-roadmaps/)
- [Roadmap in Jira: A Practical Guide for 2026](https://whatpulse.pro/blog/2026-04-22-roadmap-in-jira)
- [How to set up Jira Plans in 2026](https://workmanagementhub.com/how-to-set-up-jira-plans-advanced-roadmaps-2026/)
- [Advanced Roadmaps in Jira: Practical Planning Guide 2026](https://jiraalternatives.com/guides/advanced-roadmaps-in-jira-practical-planning-guide-2026)
- [Jira Review (2026)](https://saasprobe.com/reviews/jira-review-2026/)
- [Seibert: Jira Standard vs Premium vs Enterprise](https://us.seibert.group/blog/jira-cloud-premium-vs-standard-vs-enterprise)
- [Atlassian: Jira vs Azure DevOps](https://www.atlassian.com/software/jira/comparison/jira-vs-azure-devops)

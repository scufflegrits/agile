# Sample Build Plan

> Fictional example data for the Agile Roadmap Explorer prototype. It stands in for the management build/version document. Build names, dates, scope, and commitments are invented and do not represent a real organization or product.

## Conventions

- **Build IDs** are the version as written in the sprint spreadsheet, e.g. `Build 5.0`. Versions increase with target date. Build versions are unrelated to sprint labels.
- **Builds overlap.** In one sprint, one team may work toward `Build 5.1` while another does early research for `Build 5.2`.
- **Final sprint** is the last sprint that delivers work for the build. The **target date** is that sprint's end date, so every contributing sprint finishes on or before the target.
- **Status** is one of `Released`, `In progress`, `Planned`, or `Proposed`. Builds through 2028 are `Planned`; builds from 2029 on are `Proposed` placeholders.
- A feature can appear in several builds. Each build lists the slice of the feature it delivers.
- Sprint dates and work items are in [`sample-sprint-plan.md`](sample-sprint-plan.md).

## Builds

| Build | Name | Final sprint | Target date | Status | Goal |
|---|---|---|---|---|---|
| Build 5.0 | Foundation release | S-27.3 | 2027-03-26 | In progress | Establish reliable team access and project setup flows. |
| Build 5.1 | Planning insights | S-27.6 | 2027-06-18 | Planned | Help teams understand planned work and spot delivery risks earlier. |
| Build 5.2 | Roadmap sharing | S-27.10 | 2027-10-08 | Planned | Make plans easier to communicate across teams. |
| Build 6.0 | Workspace productivity | S-28.3 | 2028-03-24 | Planned | Make workspace layout and diagnostics more consistent. |
| Build 6.1 | Team configuration | S-28.9 | 2028-09-08 | Planned | Improve reusable configuration and extension governance. |
| Build 7.0 | Remote development | S-29.3 | 2029-03-23 | Proposed | Make remote sessions easier to recover and delivery risk easier to explain. |
| Build 7.1 | Team workflow scale | S-29.9 | 2029-09-07 | Proposed | Improve shared workflows and governance for larger teams. |
| Build 8.0 | Long-range planning | S-30.5 | 2030-06-14 | Proposed | Improve roadmap traceability and remote workflow observability. |
| Build 8.1 | Workspace automation | S-30.7 | 2030-08-09 | Proposed | Explore reviewable automation and extension lifecycle management. |

## Features

| Feature | Name | Project | Owner team | Summary | Builds |
|---|---|---|---|---|---|
| F-101 | Team access controls | Platform | Identity | Give workspace admins predictable ways to manage team access. | Build 5.0, Build 5.1 |
| F-102 | Project setup wizard | Platform | Onboarding | Help new teams configure a project with fewer manual steps. | Build 5.0, Build 6.1, Build 7.1 |
| F-103 | Delivery health dashboard | Planning | Insights | Summarize milestone progress, blockers, and risk signals. | Build 5.1, Build 7.0, Build 8.0 |
| F-104 | Shared roadmap view | Planning | Planning | Let stakeholders explore a read-only view of planned work. | Build 5.2, Build 8.0 |
| F-105 | Workspace views | Workspace | Workspace | Save and share editor layouts and workspace views. | Build 6.0, Build 7.1, Build 8.1 |
| F-106 | Diagnostic workflow | Workspace | Diagnostics | Group, filter, and act on diagnostics across a workspace. | Build 6.0, Build 7.1 |
| F-107 | Extension policy controls | Platform | Extensions | Help teams review and manage extension trust policies. | Build 6.1, Build 7.1, Build 8.1 |
| F-108 | Remote session resilience | Remote | Remote | Improve remote session recovery and environment profiles. | Build 7.0, Build 8.0 |
| F-109 | Reviewable workspace automation | Workspace | Automation | Suggest common workspace changes with preview, approval, and undo. | Build 8.1 |

## Build scope

Each row is one feature's contribution to one build.

| Build | Feature | Scope in this build |
|---|---|---|
| Build 5.0 | F-101 — Team access controls | Role assignment, team member list, and policy checks. |
| Build 5.0 | F-102 — Project setup wizard | Guided first-run project configuration with defaults. |
| Build 5.1 | F-101 — Team access controls | Access change audit history and policy review. |
| Build 5.1 | F-103 — Delivery health dashboard | Milestone progress, blocker summaries, and risk signals. |
| Build 5.2 | F-104 — Shared roadmap view | Read-only roadmap with filters, details, and share mode. |
| Build 6.0 | F-105 — Workspace views | Saved workspace views and layout presets. |
| Build 6.0 | F-106 — Diagnostic workflow | Diagnostic grouping and filtering. |
| Build 6.1 | F-102 — Project setup wizard | Reusable, exportable setup profiles with extension recommendations. |
| Build 6.1 | F-107 — Extension policy controls | Extension allowlist, trust indicators, and policy reporting. |
| Build 7.0 | F-103 — Delivery health dashboard | Trend history and explainable risk factors. |
| Build 7.0 | F-108 — Remote session resilience | Reconnect recovery and session health indicators. |
| Build 7.1 | F-102 — Project setup wizard | Profile recommendations and drift detection. |
| Build 7.1 | F-105 — Workspace views | Workspace search and role-based saved views. |
| Build 7.1 | F-106 — Diagnostic workflow | Editor-linked actions, cross-project triage, and quick fixes. |
| Build 7.1 | F-107 — Extension policy controls | Policy exceptions and compliance summaries. |
| Build 8.0 | F-103 — Delivery health dashboard | Retire stale health indicators. |
| Build 8.0 | F-104 — Shared roadmap view | Dependency links, change-impact preview, and source references. |
| Build 8.0 | F-108 — Remote session resilience | Reusable remote environments and session diagnostics. |
| Build 8.1 | F-105 — Workspace views | Team-level workspace view templates. |
| Build 8.1 | F-107 — Extension policy controls | Policy change history and extension update controls. |
| Build 8.1 | F-109 — Reviewable workspace automation | Automation suggestions with preview, approval, and undo. |

> All build dates, feature IDs, scope, and commitments in this sample are invented. The feature themes are loosely inspired by public developer-tool work areas such as workspace setup, diagnostics, extensions, and remote development, but nothing here describes a real roadmap.

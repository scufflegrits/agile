# Sample Sprint Plan

> Fictional example data for the Agile Roadmap Explorer prototype. It stands in for the sprint planning spreadsheet: each table below is one sheet. Labels, dates, and assignments are invented.

## Conventions

- **Cadence:** sprints are 4 weeks long and run back to back. Each starts on a Monday and ends on the Friday of its fourth week. The cadence is anchored on Monday 2026-01-05 (sprint `26.1`).
- **Labels:** `YY.N`, where *YY* is the two-digit year of the sprint's **start date** and *N* counts sprints starting in that year. Most years have 13 sprints. 2029 has 14 because sprint `29.14` starts on 2029-12-31.
- **Sprint IDs** are `S-` plus the label, e.g. `S-27.4`.
- **Range:** this sheet covers `26.10` through `30.7`. Earlier 2026 sprints are omitted.
- **As of:** 2026-12-04. Statuses are a snapshot taken on this date.
- **Status** describes the schedule, not progress (the spreadsheet records no progress): `Past` (sprint ended), `Current` (sprint includes the as-of date), `Planned` (future work for a Planned or In progress build), `Proposed` (future work for a Proposed build, and all unscheduled work). `Done` and `In progress` are reserved for a source that reports progress, such as Jira.
- **Work items** each name a feature and the build they deliver toward. A blank sprint means the item is **unscheduled**. Rows are in sprint order; IDs are stable and need not be sequential.
- **Spreadsheet view:** [`sample-sprint-grid.csv`](sample-sprint-grid.csv) shows the same work shaped like the planning spreadsheet.
- **Depends on** lists work item IDs that must finish in an earlier sprint.

## Sheet 1: Sprints

| Sprint | Label | Start | End | Goal |
|---|---|---|---|---|
| S-26.10 | 26.10 | 2026-09-14 | 2026-10-09 | Agree the shared identity foundation. |
| S-26.11 | 26.11 | 2026-10-12 | 2026-11-06 | Test the team administration model with users. |
| S-26.12 | 26.12 | 2026-11-09 | 2026-12-04 | Confirm the access model and first-run setup scope. |
| S-26.13 | 26.13 | 2026-12-07 | 2027-01-01 | Lay technical groundwork for the foundation release. |
| S-27.1 | 27.1 | 2027-01-04 | 2027-01-29 | Build the first team access and setup experience. |
| S-27.2 | 27.2 | 2027-02-01 | 2027-02-26 | Connect access controls to project setup. |
| S-27.3 | 27.3 | 2027-03-01 | 2027-03-26 | Stabilize and release the foundation build. |
| S-27.4 | 27.4 | 2027-03-29 | 2027-04-23 | Start planning insights work. |
| S-27.5 | 27.5 | 2027-04-26 | 2027-05-21 | Implement the first planning insights. |
| S-27.6 | 27.6 | 2027-05-24 | 2027-06-18 | Stabilize and release planning insights. |
| S-27.7 | 27.7 | 2027-06-21 | 2027-07-16 | Explore roadmap sharing. |
| S-27.8 | 27.8 | 2027-07-19 | 2027-08-13 | Build the first shared roadmap prototype. |
| S-27.9 | 27.9 | 2027-08-16 | 2027-09-10 | Improve roadmap navigation and sharing controls. |
| S-27.10 | 27.10 | 2027-09-13 | 2027-10-08 | Stabilize and release roadmap sharing. |
| S-27.11 | 27.11 | 2027-10-11 | 2027-11-05 | Explore saved workspace views. |
| S-27.12 | 27.12 | 2027-11-08 | 2027-12-03 | Validate workspace views; scope diagnostics work. |
| S-27.13 | 27.13 | 2027-12-06 | 2027-12-31 | Improve diagnostic grouping (reduced holiday capacity). |
| S-28.1 | 28.1 | 2028-01-03 | 2028-01-28 | Define workspace view format and diagnostic filters. |
| S-28.2 | 28.2 | 2028-01-31 | 2028-02-25 | Make editor customization easier to preview. |
| S-28.3 | 28.3 | 2028-02-28 | 2028-03-24 | Stabilize and release workspace productivity. |
| S-28.4 | 28.4 | 2028-03-27 | 2028-04-21 | Start reusable setup profiles and extension policy design. |
| S-28.5 | 28.5 | 2028-04-24 | 2028-05-19 | Prototype extension policy controls. |
| S-28.6 | 28.6 | 2028-05-22 | 2028-06-16 | Connect extension policy to project setup. |
| S-28.7 | 28.7 | 2028-06-19 | 2028-07-14 | Review extension policy with administrators. |
| S-28.8 | 28.8 | 2028-07-17 | 2028-08-11 | Make setup profiles shareable and verifiable. |
| S-28.9 | 28.9 | 2028-08-14 | 2028-09-08 | Stabilize and release team configuration. |
| S-28.10 | 28.10 | 2028-09-11 | 2028-10-06 | Explore remote session recovery. |
| S-28.11 | 28.11 | 2028-10-09 | 2028-11-03 | Add delivery health trends. |
| S-28.12 | 28.12 | 2028-11-06 | 2028-12-01 | Validate remote recovery with pilot teams. |
| S-28.13 | 28.13 | 2028-12-04 | 2028-12-29 | Explain delivery risk signals (reduced holiday capacity). |
| S-29.1 | 29.1 | 2029-01-01 | 2029-01-26 | Implement remote reconnect recovery. |
| S-29.2 | 29.2 | 2029-01-29 | 2029-02-23 | Validate risk explanations with pilot teams. |
| S-29.3 | 29.3 | 2029-02-26 | 2029-03-23 | Stabilize and release remote development. |
| S-29.4 | 29.4 | 2029-03-26 | 2029-04-20 | Start team workflow scale work. |
| S-29.5 | 29.5 | 2029-04-23 | 2029-05-18 | Add auditable extension policy exceptions. |
| S-29.6 | 29.6 | 2029-05-21 | 2029-06-15 | Extend diagnostics and setup across projects. |
| S-29.7 | 29.7 | 2029-06-18 | 2029-07-13 | Tailor saved views by role. |
| S-29.8 | 29.8 | 2029-07-16 | 2029-08-10 | Add governance reporting and quick fixes. |
| S-29.9 | 29.9 | 2029-08-13 | 2029-09-07 | Stabilize and release team workflow scale. |
| S-29.10 | 29.10 | 2029-09-10 | 2029-10-05 | Add dependency visibility to the roadmap. |
| S-29.11 | 29.11 | 2029-10-08 | 2029-11-02 | Make remote environments reusable. |
| S-29.12 | 29.12 | 2029-11-05 | 2029-11-30 | Improve roadmap traceability. |
| S-29.13 | 29.13 | 2029-12-03 | 2029-12-28 | Review delivery health measures. |
| S-29.14 | 29.14 | 2029-12-31 | 2030-01-25 | Review remote profile adoption (reduced holiday capacity). |
| S-30.1 | 30.1 | 2030-01-28 | 2030-02-22 | Improve remote workflow observability. |
| S-30.2 | 30.2 | 2030-02-25 | 2030-03-22 | Explore reviewable workspace automation. |
| S-30.3 | 30.3 | 2030-03-25 | 2030-04-19 | Validate long-range planning improvements. |
| S-30.4 | 30.4 | 2030-04-22 | 2030-05-17 | Make automation reversible; add team view templates. |
| S-30.5 | 30.5 | 2030-05-20 | 2030-06-14 | Stabilize and release the long-range planning build. |
| S-30.6 | 30.6 | 2030-06-17 | 2030-07-12 | Pilot workspace automation. |
| S-30.7 | 30.7 | 2030-07-15 | 2030-08-09 | Evaluate the automation pilot and release extension lifecycle work. |

## Sheet 2: Work items

| Work item | Sprint | Feature | Build | Description | Status | Depends on |
|---|---|---|---|---|---|---|
| W-001 | S-26.10 | F-101 | Build 5.0 | Map team roles and access rules; agree on the initial policy model. | Past |  |
| W-002 | S-26.11 | F-101 | Build 5.0 | Test role names and permission boundaries with workspace administrators. | Past | W-001 |
| W-003 | S-26.11 | F-102 | Build 5.0 | Interview new teams about first-run project setup. | Past |  |
| W-004 | S-26.12 | F-101 | Build 5.0 | Document access decisions, edge cases, and acceptance criteria. | Current | W-002 |
| W-005 | S-26.12 | F-102 | Build 5.0 | Sketch first-run project setup and identify required defaults. | Current | W-003 |
| W-006 | S-26.13 | F-101 | Build 5.0 | Add role and policy foundations behind a feature flag. | Planned | W-004 |
| W-074 | S-26.13 | F-103 | Build 5.1 | Inventory existing delivery health reports. | Planned |  |
| W-007 | S-27.1 | F-101 | Build 5.0 | Implement role assignment and the team member list. | Planned | W-006 |
| W-008 | S-27.1 | F-102 | Build 5.0 | Define project setup steps and collect usability feedback. | Planned | W-005 |
| W-009 | S-27.2 | F-101 | Build 5.0 | Add policy checks to project operations. | Planned | W-007 |
| W-010 | S-27.2 | F-102 | Build 5.0 | Implement the project configuration flow and defaults. | Planned | W-008, W-007 |
| W-011 | S-27.3 | F-101 | Build 5.0 | Close policy gaps and complete release readiness fixes. | Planned | W-009 |
| W-012 | S-27.3 | F-102 | Build 5.0 | Add validation, error recovery, and release readiness fixes. | Planned | W-010 |
| W-013 | S-27.4 | F-101 | Build 5.1 | Add access change audit history. | Planned | W-011 |
| W-014 | S-27.4 | F-103 | Build 5.1 | Define dashboard measures and draft the summary layout. | Planned | W-074 |
| W-075 | S-27.4 | F-104 | Build 5.2 | Interview stakeholders about how they read roadmaps today. | Planned |  |
| W-015 | S-27.5 | F-103 | Build 5.1 | Build milestone progress and blocker summaries. | Planned | W-014 |
| W-016 | S-27.5 | F-101 | Build 5.1 | Review access policies with administrators. | Planned | W-013 |
| W-017 | S-27.6 | F-103 | Build 5.1 | Add risk signals and complete dashboard review fixes. | Planned | W-015 |
| W-018 | S-27.7 | F-104 | Build 5.2 | Sketch a read-only roadmap view and validate stakeholder needs. | Planned | W-075 |
| W-019 | S-27.8 | F-104 | Build 5.2 | Render build and sprint milestones from linked planning data. | Planned | W-018 |
| W-076 | S-27.8 | F-106 | Build 6.0 | Collect diagnostic triage examples from pilot teams. | Planned |  |
| W-020 | S-27.9 | F-104 | Build 5.2 | Add feature filters, detail panels, and a read-only share mode. | Planned | W-019, W-009 |
| W-021 | S-27.10 | F-104 | Build 5.2 | Add keyboard navigation, empty states, and accessibility review fixes. | Planned | W-020 |
| W-022 | S-27.11 | F-105 | Build 6.0 | Prototype customizable editor layouts and saved workspace views. | Planned |  |
| W-023 | S-27.12 | F-105 | Build 6.0 | Validate saved workspace views with pilot teams. | Planned | W-022 |
| W-024 | S-27.12 | F-106 | Build 6.0 | Audit current diagnostic triage pain points. | Planned | W-076 |
| W-025 | S-27.13 | F-106 | Build 6.0 | Group related diagnostics and clarify source locations. | Planned | W-024 |
| W-026 | S-28.1 | F-105 | Build 6.0 | Define a shareable workspace view format. | Planned | W-023 |
| W-027 | S-28.1 | F-106 | Build 6.0 | Prototype diagnostic filtering by workspace and severity. | Planned | W-025 |
| W-028 | S-28.2 | F-105 | Build 6.0 | Build layout presets and a preview-before-apply flow. | Planned | W-026 |
| W-029 | S-28.3 | F-106 | Build 6.0 | Ship diagnostic grouping to pilot users and fix release issues. | Planned | W-027 |
| W-030 | S-28.3 | F-105 | Build 6.0 | Complete workspace view release readiness fixes. | Planned | W-028 |
| W-031 | S-28.4 | F-102 | Build 6.1 | Support reusable project setup profiles. | Planned | W-012 |
| W-032 | S-28.4 | F-107 | Build 6.1 | Design extension policy controls and trust indicators. | Planned |  |
| W-033 | S-28.5 | F-107 | Build 6.1 | Implement the extension allowlist and policy reporting prototype. | Planned | W-032 |
| W-034 | S-28.6 | F-102 | Build 6.1 | Add guided extension recommendations during project setup. | Planned | W-031, W-033 |
| W-077 | S-28.6 | F-108 | Build 7.0 | Research remote session failure modes with support data. | Proposed |  |
| W-035 | S-28.7 | F-107 | Build 6.1 | Review the extension policy prototype with administrators. | Planned | W-033 |
| W-036 | S-28.8 | F-102 | Build 6.1 | Export and validate reusable setup profiles. | Planned | W-034 |
| W-037 | S-28.9 | F-102 | Build 6.1 | Complete setup profile release readiness fixes. | Planned | W-036 |
| W-038 | S-28.9 | F-107 | Build 6.1 | Complete extension policy release readiness fixes. | Planned | W-035 |
| W-039 | S-28.10 | F-108 | Build 7.0 | Prototype reconnect recovery and remote session status. | Proposed | W-077 |
| W-040 | S-28.11 | F-103 | Build 7.0 | Add trend history and configurable risk thresholds. | Proposed | W-017 |
| W-041 | S-28.12 | F-108 | Build 7.0 | Validate the remote recovery prototype with pilot teams. | Proposed | W-039 |
| W-042 | S-28.13 | F-103 | Build 7.0 | Add explainable risk factors and links to contributing work. | Proposed | W-040 |
| W-043 | S-29.1 | F-108 | Build 7.0 | Implement reconnect recovery and clear session health indicators. | Proposed | W-041 |
| W-044 | S-29.2 | F-103 | Build 7.0 | Validate risk explanations with pilot teams. | Proposed | W-042 |
| W-045 | S-29.3 | F-108 | Build 7.0 | Complete remote recovery release readiness fixes. | Proposed | W-043 |
| W-046 | S-29.3 | F-103 | Build 7.0 | Complete delivery health release readiness fixes. | Proposed | W-044 |
| W-047 | S-29.4 | F-106 | Build 7.1 | Add diagnostic actions that open the relevant editor context. | Proposed | W-029 |
| W-048 | S-29.4 | F-105 | Build 7.1 | Add workspace view search and recently used layouts. | Proposed | W-030 |
| W-049 | S-29.5 | F-107 | Build 7.1 | Add policy exceptions with audit records. | Proposed | W-038 |
| W-078 | S-29.5 | F-109 | Build 8.1 | Survey teams about repetitive workspace setup tasks. | Proposed |  |
| W-050 | S-29.6 | F-106 | Build 7.1 | Add cross-project diagnostic grouping and filters. | Proposed | W-047 |
| W-051 | S-29.6 | F-102 | Build 7.1 | Recommend setup profiles based on repository configuration. | Proposed | W-037 |
| W-052 | S-29.7 | F-105 | Build 7.1 | Add role-based saved views for maintainers and contributors. | Proposed | W-048 |
| W-053 | S-29.8 | F-107 | Build 7.1 | Add policy compliance summaries for workspace owners. | Proposed | W-049 |
| W-054 | S-29.8 | F-106 | Build 7.1 | Add configurable quick-fix recommendations for frequent diagnostics. | Proposed | W-050 |
| W-055 | S-29.9 | F-102 | Build 7.1 | Detect outdated setup profiles and suggest safe updates. | Proposed | W-051 |
| W-056 | S-29.10 | F-104 | Build 8.0 | Add dependency links and change-impact preview to the roadmap view. | Proposed | W-021 |
| W-057 | S-29.11 | F-108 | Build 8.0 | Support reusable remote environment profiles. | Proposed | W-045 |
| W-058 | S-29.12 | F-104 | Build 8.0 | Add source references and stale-plan warnings to roadmap items. | Proposed | W-056 |
| W-059 | S-29.13 | F-103 | Build 8.0 | Review delivery health measures and retire stale indicators. | Proposed | W-046 |
| W-060 | S-29.14 | F-108 | Build 8.0 | Review remote profile adoption and reliability. | Proposed | W-057 |
| W-061 | S-30.1 | F-108 | Build 8.0 | Add session diagnostics and actionable recovery guidance. | Proposed | W-060 |
| W-062 | S-30.2 | F-109 | Build 8.1 | Prototype reviewable workspace automation suggestions. | Proposed | W-078 |
| W-063 | S-30.3 | F-104 | Build 8.0 | Validate dependency and traceability features with planners. | Proposed | W-058 |
| W-064 | S-30.4 | F-109 | Build 8.1 | Add preview, approval, and undo for suggested workspace changes. | Proposed | W-062 |
| W-065 | S-30.4 | F-105 | Build 8.1 | Add team-level workspace view templates and ownership. | Proposed | W-052 |
| W-066 | S-30.5 | F-104 | Build 8.0 | Complete roadmap release readiness fixes. | Proposed | W-063 |
| W-067 | S-30.5 | F-107 | Build 8.1 | Add policy change history and extension update controls. | Proposed | W-053 |
| W-068 | S-30.6 | F-109 | Build 8.1 | Pilot automation suggestions with selected teams. | Proposed | W-064 |
| W-069 | S-30.7 | F-109 | Build 8.1 | Evaluate the automation pilot and define follow-up scope. | Proposed | W-068 |
| W-070 | S-30.7 | F-107 | Build 8.1 | Complete extension lifecycle release readiness fixes. | Proposed | W-067 |
| W-071 |  | F-104 | Build 8.0 | Export a roadmap snapshot for leadership reviews. | Proposed |  |
| W-072 |  | F-106 | Build 7.1 | Add keyboard shortcuts for diagnostic triage. | Proposed |  |
| W-073 |  | F-109 | Build 8.1 | Review automation usage signals with privacy reviewers. | Proposed | W-062 |

> All sprint dates, assignments, and future work are invented for the roadmap prototype and are not statements about any real project.

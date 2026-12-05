"""Generate the fictional sample fixtures and check their integrity.

Writes sample-build-plan.md, sample-sprint-plan.md, and sample-sprint-grid.csv
(a spreadsheet-shaped view of the same work). The data lives in this
script; edit it here, rerun, and the validation runs before anything is written.

Usage: python3 tools/generate-fixtures.py [OUTDIR] [--force]
  OUTDIR defaults to the project root. Existing files are only overwritten with
  --force, so hand edits to the fixtures are not lost by accident.
"""
import argparse, csv, datetime as dt, os, sys
_ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
_ap.add_argument("outdir", nargs="?", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
_ap.add_argument("--force", action="store_true", help="overwrite existing fixture files")
_args = _ap.parse_args()
OUT = os.path.normpath(_args.outdir)
for _f in ("sample-build-plan.md", "sample-sprint-plan.md", "sample-sprint-grid.csv"):
    if os.path.exists(os.path.join(OUT, _f)) and not _args.force:
        sys.exit(f"{OUT}/{_f} exists; rerun with --force to overwrite it")
D = dt.date
# ---- Sprint calendar: back-to-back 4-week sprints, Mon start, Fri end of week 4.
ANCHOR = D(2026, 1, 5)  # first Monday of 2026; cadence anchor
FIRST, LAST = "26.10", "30.7"
sprints, s, counts = [], ANCHOR, {}
while True:
    yy = s.year % 100; counts[yy] = counts.get(yy, 0) + 1
    label = f"{yy}.{counts[yy]}"
    sprints.append([label, s, s + dt.timedelta(days=25)])
    if label == LAST: break
    s += dt.timedelta(days=28)
i0 = [x[0] for x in sprints].index(FIRST); sprints = sprints[i0:]
SP = {l: (a, b) for l, a, b in sprints}
ORDER = [l for l, *_ in sprints]

goals = {
"26.10":"Agree the shared identity foundation.",
"26.11":"Test the team administration model with users.",
"26.12":"Confirm the access model and first-run setup scope.",
"26.13":"Lay technical groundwork for the foundation release.",
"27.1":"Build the first team access and setup experience.",
"27.2":"Connect access controls to project setup.",
"27.3":"Stabilize and release the foundation build.",
"27.4":"Start planning insights work.",
"27.5":"Implement the first planning insights.",
"27.6":"Stabilize and release planning insights.",
"27.7":"Explore roadmap sharing.",
"27.8":"Build the first shared roadmap prototype.",
"27.9":"Improve roadmap navigation and sharing controls.",
"27.10":"Stabilize and release roadmap sharing.",
"27.11":"Explore saved workspace views.",
"27.12":"Validate workspace views; scope diagnostics work.",
"27.13":"Improve diagnostic grouping (reduced holiday capacity).",
"28.1":"Define workspace view format and diagnostic filters.",
"28.2":"Make editor customization easier to preview.",
"28.3":"Stabilize and release workspace productivity.",
"28.4":"Start reusable setup profiles and extension policy design.",
"28.5":"Prototype extension policy controls.",
"28.6":"Connect extension policy to project setup.",
"28.7":"Review extension policy with administrators.",
"28.8":"Make setup profiles shareable and verifiable.",
"28.9":"Stabilize and release team configuration.",
"28.10":"Explore remote session recovery.",
"28.11":"Add delivery health trends.",
"28.12":"Validate remote recovery with pilot teams.",
"28.13":"Explain delivery risk signals (reduced holiday capacity).",
"29.1":"Implement remote reconnect recovery.",
"29.2":"Validate risk explanations with pilot teams.",
"29.3":"Stabilize and release remote development.",
"29.4":"Start team workflow scale work.",
"29.5":"Add auditable extension policy exceptions.",
"29.6":"Extend diagnostics and setup across projects.",
"29.7":"Tailor saved views by role.",
"29.8":"Add governance reporting and quick fixes.",
"29.9":"Stabilize and release team workflow scale.",
"29.10":"Add dependency visibility to the roadmap.",
"29.11":"Make remote environments reusable.",
"29.12":"Improve roadmap traceability.",
"29.13":"Review delivery health measures.",
"29.14":"Review remote profile adoption (reduced holiday capacity).",
"30.1":"Improve remote workflow observability.",
"30.2":"Explore reviewable workspace automation.",
"30.3":"Validate long-range planning improvements.",
"30.4":"Make automation reversible; add team view templates.",
"30.5":"Stabilize and release the long-range planning build.",
"30.6":"Pilot workspace automation.",
"30.7":"Evaluate the automation pilot and release extension lifecycle work.",
}

features = [
("F-101","Team access controls","Platform","Identity","Give workspace admins predictable ways to manage team access."),
("F-102","Project setup wizard","Platform","Onboarding","Help new teams configure a project with fewer manual steps."),
("F-103","Delivery health dashboard","Planning","Insights","Summarize milestone progress, blockers, and risk signals."),
("F-104","Shared roadmap view","Planning","Planning","Let stakeholders explore a read-only view of planned work."),
("F-105","Workspace views","Workspace","Workspace","Save and share editor layouts and workspace views."),
("F-106","Diagnostic workflow","Workspace","Diagnostics","Group, filter, and act on diagnostics across a workspace."),
("F-107","Extension policy controls","Platform","Extensions","Help teams review and manage extension trust policies."),
("F-108","Remote session resilience","Remote","Remote","Improve remote session recovery and environment profiles."),
("F-109","Reviewable workspace automation","Workspace","Automation","Suggest common workspace changes with preview, approval, and undo."),
]
FN = {f[0]: f[1] for f in features}
FP = {f[0]: (f[2], f[3]) for f in features}  # project, team

# build id, name, final sprint, status, goal, [(feature, scope)]
builds = [
("Build 5.0","Foundation release","27.3","In progress","Establish reliable team access and project setup flows.",
 [("F-101","Role assignment, team member list, and policy checks."),("F-102","Guided first-run project configuration with defaults.")]),
("Build 5.1","Planning insights","27.6","Planned","Help teams understand planned work and spot delivery risks earlier.",
 [("F-101","Access change audit history and policy review."),("F-103","Milestone progress, blocker summaries, and risk signals.")]),
("Build 5.2","Roadmap sharing","27.10","Planned","Make plans easier to communicate across teams.",
 [("F-104","Read-only roadmap with filters, details, and share mode.")]),
("Build 6.0","Workspace productivity","28.3","Planned","Make workspace layout and diagnostics more consistent.",
 [("F-105","Saved workspace views and layout presets."),("F-106","Diagnostic grouping and filtering.")]),
("Build 6.1","Team configuration","28.9","Planned","Improve reusable configuration and extension governance.",
 [("F-102","Reusable, exportable setup profiles with extension recommendations."),("F-107","Extension allowlist, trust indicators, and policy reporting.")]),
("Build 7.0","Remote development","29.3","Proposed","Make remote sessions easier to recover and delivery risk easier to explain.",
 [("F-103","Trend history and explainable risk factors."),("F-108","Reconnect recovery and session health indicators.")]),
("Build 7.1","Team workflow scale","29.9","Proposed","Improve shared workflows and governance for larger teams.",
 [("F-102","Profile recommendations and drift detection."),("F-105","Workspace search and role-based saved views."),
  ("F-106","Editor-linked actions, cross-project triage, and quick fixes."),("F-107","Policy exceptions and compliance summaries.")]),
("Build 8.0","Long-range planning","30.5","Proposed","Improve roadmap traceability and remote workflow observability.",
 [("F-103","Retire stale health indicators."),("F-104","Dependency links, change-impact preview, and source references."),
  ("F-108","Reusable remote environments and session diagnostics.")]),
("Build 8.1","Workspace automation","30.7","Proposed","Explore reviewable automation and extension lifecycle management.",
 [("F-105","Team-level workspace view templates."),("F-107","Policy change history and extension update controls."),
  ("F-109","Automation suggestions with preview, approval, and undo.")]),
]
BF = {(b[0], f) for b in builds for f, _ in b[5]}
BEND = {b[0]: SP[b[2]][1] for b in builds}

# sprint, feature, build, description, depends-on (work ids)
W = [
("26.10","F-101","Build 5.0","Map team roles and access rules; agree on the initial policy model.",[]),
("26.11","F-101","Build 5.0","Test role names and permission boundaries with workspace administrators.",["W-001"]),
("26.11","F-102","Build 5.0","Interview new teams about first-run project setup.",[]),
("26.12","F-101","Build 5.0","Document access decisions, edge cases, and acceptance criteria.",["W-002"]),
("26.12","F-102","Build 5.0","Sketch first-run project setup and identify required defaults.",["W-003"]),
("26.13","F-101","Build 5.0","Add role and policy foundations behind a feature flag.",["W-004"]),
("27.1","F-101","Build 5.0","Implement role assignment and the team member list.",["W-006"]),
("27.1","F-102","Build 5.0","Define project setup steps and collect usability feedback.",["W-005"]),
("27.2","F-101","Build 5.0","Add policy checks to project operations.",["W-007"]),
("27.2","F-102","Build 5.0","Implement the project configuration flow and defaults.",["W-008","W-007"]),
("27.3","F-101","Build 5.0","Close policy gaps and complete release readiness fixes.",["W-009"]),
("27.3","F-102","Build 5.0","Add validation, error recovery, and release readiness fixes.",["W-010"]),
("27.4","F-101","Build 5.1","Add access change audit history.",["W-011"]),
("27.4","F-103","Build 5.1","Define dashboard measures and draft the summary layout.",["W-074"]),
("27.5","F-103","Build 5.1","Build milestone progress and blocker summaries.",["W-014"]),
("27.5","F-101","Build 5.1","Review access policies with administrators.",["W-013"]),
("27.6","F-103","Build 5.1","Add risk signals and complete dashboard review fixes.",["W-015"]),
("27.7","F-104","Build 5.2","Sketch a read-only roadmap view and validate stakeholder needs.",["W-075"]),
("27.8","F-104","Build 5.2","Render build and sprint milestones from linked planning data.",["W-018"]),
("27.9","F-104","Build 5.2","Add feature filters, detail panels, and a read-only share mode.",["W-019","W-009"]),
("27.10","F-104","Build 5.2","Add keyboard navigation, empty states, and accessibility review fixes.",["W-020"]),
("27.11","F-105","Build 6.0","Prototype customizable editor layouts and saved workspace views.",[]),
("27.12","F-105","Build 6.0","Validate saved workspace views with pilot teams.",["W-022"]),
("27.12","F-106","Build 6.0","Audit current diagnostic triage pain points.",["W-076"]),
("27.13","F-106","Build 6.0","Group related diagnostics and clarify source locations.",["W-024"]),
("28.1","F-105","Build 6.0","Define a shareable workspace view format.",["W-023"]),
("28.1","F-106","Build 6.0","Prototype diagnostic filtering by workspace and severity.",["W-025"]),
("28.2","F-105","Build 6.0","Build layout presets and a preview-before-apply flow.",["W-026"]),
("28.3","F-106","Build 6.0","Ship diagnostic grouping to pilot users and fix release issues.",["W-027"]),
("28.3","F-105","Build 6.0","Complete workspace view release readiness fixes.",["W-028"]),
("28.4","F-102","Build 6.1","Support reusable project setup profiles.",["W-012"]),
("28.4","F-107","Build 6.1","Design extension policy controls and trust indicators.",[]),
("28.5","F-107","Build 6.1","Implement the extension allowlist and policy reporting prototype.",["W-032"]),
("28.6","F-102","Build 6.1","Add guided extension recommendations during project setup.",["W-031","W-033"]),
("28.7","F-107","Build 6.1","Review the extension policy prototype with administrators.",["W-033"]),
("28.8","F-102","Build 6.1","Export and validate reusable setup profiles.",["W-034"]),
("28.9","F-102","Build 6.1","Complete setup profile release readiness fixes.",["W-036"]),
("28.9","F-107","Build 6.1","Complete extension policy release readiness fixes.",["W-035"]),
("28.10","F-108","Build 7.0","Prototype reconnect recovery and remote session status.",["W-077"]),
("28.11","F-103","Build 7.0","Add trend history and configurable risk thresholds.",["W-017"]),
("28.12","F-108","Build 7.0","Validate the remote recovery prototype with pilot teams.",["W-039"]),
("28.13","F-103","Build 7.0","Add explainable risk factors and links to contributing work.",["W-040"]),
("29.1","F-108","Build 7.0","Implement reconnect recovery and clear session health indicators.",["W-041"]),
("29.2","F-103","Build 7.0","Validate risk explanations with pilot teams.",["W-042"]),
("29.3","F-108","Build 7.0","Complete remote recovery release readiness fixes.",["W-043"]),
("29.3","F-103","Build 7.0","Complete delivery health release readiness fixes.",["W-044"]),
("29.4","F-106","Build 7.1","Add diagnostic actions that open the relevant editor context.",["W-029"]),
("29.4","F-105","Build 7.1","Add workspace view search and recently used layouts.",["W-030"]),
("29.5","F-107","Build 7.1","Add policy exceptions with audit records.",["W-038"]),
("29.6","F-106","Build 7.1","Add cross-project diagnostic grouping and filters.",["W-047"]),
("29.6","F-102","Build 7.1","Recommend setup profiles based on repository configuration.",["W-037"]),
("29.7","F-105","Build 7.1","Add role-based saved views for maintainers and contributors.",["W-048"]),
("29.8","F-107","Build 7.1","Add policy compliance summaries for workspace owners.",["W-049"]),
("29.8","F-106","Build 7.1","Add configurable quick-fix recommendations for frequent diagnostics.",["W-050"]),
("29.9","F-102","Build 7.1","Detect outdated setup profiles and suggest safe updates.",["W-051"]),
("29.10","F-104","Build 8.0","Add dependency links and change-impact preview to the roadmap view.",["W-021"]),
("29.11","F-108","Build 8.0","Support reusable remote environment profiles.",["W-045"]),
("29.12","F-104","Build 8.0","Add source references and stale-plan warnings to roadmap items.",["W-056"]),
("29.13","F-103","Build 8.0","Review delivery health measures and retire stale indicators.",["W-046"]),
("29.14","F-108","Build 8.0","Review remote profile adoption and reliability.",["W-057"]),
("30.1","F-108","Build 8.0","Add session diagnostics and actionable recovery guidance.",["W-060"]),
("30.2","F-109","Build 8.1","Prototype reviewable workspace automation suggestions.",["W-078"]),
("30.3","F-104","Build 8.0","Validate dependency and traceability features with planners.",["W-058"]),
("30.4","F-109","Build 8.1","Add preview, approval, and undo for suggested workspace changes.",["W-062"]),
("30.4","F-105","Build 8.1","Add team-level workspace view templates and ownership.",["W-052"]),
("30.5","F-104","Build 8.0","Complete roadmap release readiness fixes.",["W-063"]),
("30.5","F-107","Build 8.1","Add policy change history and extension update controls.",["W-053"]),
("30.6","F-109","Build 8.1","Pilot automation suggestions with selected teams.",["W-064"]),
("30.7","F-109","Build 8.1","Evaluate the automation pilot and define follow-up scope.",["W-068"]),
("30.7","F-107","Build 8.1","Complete extension lifecycle release readiness fixes.",["W-067"]),
(None,"F-104","Build 8.0","Export a roadmap snapshot for leadership reviews.",[]),
(None,"F-106","Build 7.1","Add keyboard shortcuts for diagnostic triage.",[]),
(None,"F-109","Build 8.1","Review automation usage signals with privacy reviewers.",["W-062"]),
# Early research toward a later build while other teams finish the current one.
("26.13","F-103","Build 5.1","Inventory existing delivery health reports.",[]),               # W-074
("27.4","F-104","Build 5.2","Interview stakeholders about how they read roadmaps today.",[]),  # W-075
("27.8","F-106","Build 6.0","Collect diagnostic triage examples from pilot teams.",[]),        # W-076
("28.6","F-108","Build 7.0","Research remote session failure modes with support data.",[]),   # W-077
("29.5","F-109","Build 8.1","Survey teams about repetitive workspace setup tasks.",[]),        # W-078
]
TODAY = D(2026, 12, 4)
BSTATUS = {b[0]: b[3] for b in builds}
BORDER = [b[0] for b in builds]  # builds in version order
def status(sp, build):
    if sp is None: return "Proposed"
    a, b = SP[sp]
    if b < TODAY: return "Past"
    if a <= TODAY <= b: return "Current"
    return "Planned" if BSTATUS[build] in ("Planned", "In progress") else "Proposed"
work = []
for n, (sp, f, b, d, deps) in enumerate(W, 1):
    work.append((f"W-{n:03d}", sp, f, b, d, status(sp, b), deps))
# List work in sprint order (unscheduled last); IDs stay as assigned.
work.sort(key=lambda w: (w[1] is None, ORDER.index(w[1]) if w[1] else 0, w[0]))
WI = {w[0]: w for w in work}

# ---- validation
err = []
for wid, sp, f, b, d, st, deps in work:
    if (b, f) not in BF: err.append(f"{wid}: {f} not scoped in {b}")
    if sp and SP[sp][1] > BEND[b]: err.append(f"{wid}: sprint {sp} ends after {b} target")
    prev = [x for x in builds if BORDER.index(x[0]) < BORDER.index(b) and (x[0], f) in BF]
    if sp and prev and SP[sp][1] <= BEND[prev[-1][0]]: err.append(f"{wid}: {sp} before previous {f} build {prev[-1][0]}")
    for dpd in deps:
        if dpd not in WI: err.append(f"{wid}: unknown dep {dpd}"); continue
        ds = WI[dpd][1]
        if sp and (ds is None or ORDER.index(ds) >= ORDER.index(sp)): err.append(f"{wid}: dep {dpd} not earlier")
for b in builds:
    for f, _ in b[5]:
        if not any(w[3] == b[0] and w[2] == f and w[1] for w in work): err.append(f"{b[0]}/{f} has no scheduled work")
for l in ORDER:
    if not any(w[1] == l for w in work): err.append(f"sprint {l} empty")
    if l not in goals: err.append(f"sprint {l} no goal")
# A feature works toward one build per sprint (cells hold one build).
seen = {}
for wid, sp, f, b, d, st, deps in work:
    if sp and seen.setdefault((f, sp), b) != b: err.append(f"{wid}: {f} has two builds in {sp}")
print("\n".join(err) or "VALID", file=sys.stderr)
if err: sys.exit(1)

fmt = lambda x: x.isoformat()
# ---- build doc
L = ["# Sample Build Plan", "",
"> Fictional example data for the Agile Roadmap Explorer prototype. It stands in for the management build/version document. Build names, dates, scope, and commitments are invented and do not represent a real organization or product.", "",
"## Conventions", "",
"- **Build IDs** are the version as written in the sprint spreadsheet, e.g. `Build 5.0`. Versions increase with target date. Build versions are unrelated to sprint labels.",
"- **Builds overlap.** In one sprint, one team may work toward `Build 5.1` while another does early research for `Build 5.2`.",
"- **Final sprint** is the last sprint that delivers work for the build. The **target date** is that sprint's end date, so every contributing sprint finishes on or before the target.",
"- **Status** is one of `Released`, `In progress`, `Planned`, or `Proposed`. Builds through 2028 are `Planned`; builds from 2029 on are `Proposed` placeholders.",
"- A feature can appear in several builds. Each build lists the slice of the feature it delivers.",
"- Sprint dates and work items are in [`sample-sprint-plan.md`](sample-sprint-plan.md).", "",
"## Builds", "",
"| Build | Name | Final sprint | Target date | Status | Goal |",
"|---|---|---|---|---|---|"]
for b in builds:
    L.append(f"| {b[0]} | {b[1]} | S-{b[2]} | {fmt(BEND[b[0]])} | {b[3]} | {b[4]} |")
L += ["", "## Features", "",
"| Feature | Name | Project | Owner team | Summary | Builds |", "|---|---|---|---|---|---|"]
for fid, name, proj, team, summ in features:
    bl = ", ".join(b[0] for b in builds if (b[0], fid) in BF)
    L.append(f"| {fid} | {name} | {proj} | {team} | {summ} | {bl} |")
L += ["", "## Build scope", "", "Each row is one feature's contribution to one build.", "",
"| Build | Feature | Scope in this build |", "|---|---|---|"]
for b in builds:
    for f, scope in b[5]:
        L.append(f"| {b[0]} | {f} — {FN[f]} | {scope} |")
L += ["", "> All build dates, feature IDs, scope, and commitments in this sample are invented. The feature themes are loosely inspired by public developer-tool work areas such as workspace setup, diagnostics, extensions, and remote development, but nothing here describes a real roadmap.", ""]
open(f"{OUT}/sample-build-plan.md", "w").write("\n".join(L))

# ---- sprint spreadsheet
L = ["# Sample Sprint Plan", "",
"> Fictional example data for the Agile Roadmap Explorer prototype. It stands in for the sprint planning spreadsheet: each table below is one sheet. Labels, dates, and assignments are invented.", "",
"## Conventions", "",
f"- **Cadence:** sprints are 4 weeks long and run back to back. Each starts on a Monday and ends on the Friday of its fourth week. The cadence is anchored on Monday {fmt(ANCHOR)} (sprint `26.1`).",
"- **Labels:** `YY.N`, where *YY* is the two-digit year of the sprint's **start date** and *N* counts sprints starting in that year. Most years have 13 sprints. 2029 has 14 because sprint `29.14` starts on 2029-12-31.",
"- **Sprint IDs** are `S-` plus the label, e.g. `S-27.4`.",
f"- **Range:** this sheet covers `{FIRST}` through `{LAST}`. Earlier 2026 sprints are omitted.",
f"- **As of:** {fmt(TODAY)}. Statuses are a snapshot taken on this date.",
f"- **Status** describes the schedule, not progress (the spreadsheet records no progress): `Past` (sprint ended), `Current` (sprint includes the as-of date), `Planned` (future work for a Planned or In progress build), `Proposed` (future work for a Proposed build, and all unscheduled work). `Done` and `In progress` are reserved for a source that reports progress, such as Jira.",
"- **Work items** each name a feature and the build they deliver toward. A blank sprint means the item is **unscheduled**. Rows are in sprint order; IDs are stable and need not be sequential.",
"- **Spreadsheet view:** [`sample-sprint-grid.csv`](sample-sprint-grid.csv) shows the same work shaped like the planning spreadsheet.",
"- **Depends on** lists work item IDs that must finish in an earlier sprint.", "",
"## Sheet 1: Sprints", "",
"| Sprint | Label | Start | End | Goal |", "|---|---|---|---|---|"]
for l, a, b in sprints:
    L.append(f"| S-{l} | {l} | {fmt(a)} | {fmt(b)} | {goals[l]} |")
L += ["", "## Sheet 2: Work items", "",
"| Work item | Sprint | Feature | Build | Description | Status | Depends on |", "|---|---|---|---|---|---|---|"]
for wid, sp, f, b, d, st, deps in work:
    L.append(f"| {wid} | {'S-'+sp if sp else ''} | {f} | {b} | {d} | {st} | {', '.join(deps)} |")
L += ["", "> All sprint dates, assignments, and future work are invented for the roadmap prototype and are not statements about any real project.", ""]
open(f"{OUT}/sample-sprint-plan.md", "w").write("\n".join(L))
# ---- sprint grid: the shape of the real planning spreadsheet
# One row per feature (with its project and team); one column per sprint; each
# cell reads "<build> | <description>", e.g. "Build 5.0 | Implement role
# assignment". A feature works toward one build per sprint. "Unscheduled"
# collects work with no sprint. Headers use sprint IDs ("S-27.10") rather than
# bare labels, because spreadsheet apps read "27.10" as the number 27.1.
cells = {}
for wid, sp, f, b, d, st, deps in work:
    cells.setdefault((f, f"S-{sp}" if sp else "Unscheduled"), []).append(f"{b} | {d}")
assert all(len(v) == 1 for (f, c), v in cells.items() if c != "Unscheduled")
columns = [f"S-{l}" for l in ORDER] + ["Unscheduled"]
with open(f"{OUT}/sample-sprint-grid.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["Feature ID", "Feature", "Project", "Team"] + columns)
    for fid, name, proj, team, _ in features:
        w.writerow([fid, name, proj, team] + ["\n".join(cells.get((fid, c), [])) for c in columns])
assert sum(len(v) for v in cells.values()) == len(work), "every work item must appear in exactly one grid cell"
print(f"{len(sprints)} sprints, {len(work)} work items, {len(builds)} builds; "
      f"grid {len(features)} rows x {len(columns)} sprint columns", file=sys.stderr)

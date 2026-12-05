#!/usr/bin/env python3
"""Import a sprint grid spreadsheet (CSV) into a snapshot (Markdown tables).

The grid is management's planning spreadsheet: one row per feature (a Feature
ID column, optionally Feature, Project and Team), one column per sprint
(headers like S-27.4) plus an optional Unscheduled column, and cells reading
"<build> | <description>". A cell may hold several items, one per line.

The importer:

- splits cells into work items and assigns each an ID (W-001, ... in sprint
  order, then spreadsheet row order); IDs are local to one snapshot;
- derives each item's status from the as-of date, the sprint dates and the
  build's status. Statuses describe the schedule, not progress: Past, Current,
  Planned, Proposed, or Unknown when the build document gives no build status;
- keeps each item's source: spreadsheet row, column and original cell text;
- excludes only what it can't read, and reports it by row and column: a
  line with no "<build> | " prefix, a build the build document doesn't name
  (with the closest build name as a possible match, never assigned), an empty
  description, a row with no Feature ID, or a sprint column with no dates in
  the sprint calendar.

It writes the snapshot in the sprint plan's format (Sheet 1: Sprints, Sheet 2:
Work items, plus an Excluded cells table), so tools/validate.py can check it
against the build document:

  python3 tools/validate.py --sprint SNAPSHOT.md

Usage:
  python3 tools/import-grid.py [GRID.csv] [-o SNAPSHOT.md] [--build FILE]
                               [--sprints FILE] [--as-of YYYY-MM-DD]

Defaults: the project's sample grid, build document and sprint plan (whose
Sprints table serves as the sprint calendar); as-of today. Without -o the
snapshot is not written, only the report. Exit status: 0 when every cell was
read, 1 when any cell was excluded, 2 when a file can't be read.
"""
import argparse
import csv
import datetime as dt
import difflib
import importlib.util
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))

_spec = importlib.util.spec_from_file_location("validate", os.path.join(HERE, "validate.py"))
validate = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(validate)

RE_SPRINT = validate.RE_SPRINT
RE_BARE_LABEL = re.compile(r"^(\d{2})\.(\d+)$")
ID_COLUMN = "Feature ID"
ROW_COLUMNS = ("Feature ID", "Feature", "Project", "Team")
UNSCHEDULED = "Unscheduled"


class Problem:
    def __init__(self, level, row, column, rule, message, cell="", feature="", possible=""):
        self.level, self.row, self.column, self.rule, self.message = level, row, column, rule, message
        self.cell, self.feature, self.possible = cell, feature, possible

    def where(self, path):
        parts = [path]
        if self.row:
            parts.append(f"row {self.row}")
        if self.column:
            parts.append(f"column {self.column}")
        return ", ".join(parts)


def read_tables(path, headings):
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    notes = []
    tables = validate.parse_tables(path, text, lambda *a: notes.append(a))
    return {h: (tables[h].rows if h in tables else []) for h in headings}


def md(value):
    return str(value).replace("|", "\\|").replace("\n", " ").strip()


def import_grid(grid_path, build_path, sprints_path, as_of):
    """Return (sprints, items, problems). Each item is a dict."""
    problems = []

    builds = {r["Build"]: r for r in read_tables(build_path, ["Builds"])["Builds"] if r["Build"]}
    calendar = {}
    for r in read_tables(sprints_path, ["Sheet 1: Sprints"])["Sheet 1: Sprints"]:
        start, end = validate.parse_date(r["Start"]), validate.parse_date(r["End"])
        if r["Sprint"] and start and end:
            calendar[r["Sprint"]] = r

    with open(grid_path, newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.reader(fh))
    if not rows:
        problems.append(Problem("error", None, None, "structure", "the grid is empty"))
        return [], [], problems
    header = [h.strip() for h in rows[0]]

    # ---- Columns ---------------------------------------------------------
    if ID_COLUMN not in header:
        problems.append(Problem("error", 1, None, "structure",
                                f"no '{ID_COLUMN}' column; every row needs a Feature ID to be imported"))
        return [], [], problems
    col_sprint = {}  # column index -> sprint id ("" for Unscheduled)
    seen = {}
    for i, h in enumerate(header):
        if h in ROW_COLUMNS or not h:
            continue
        if h == UNSCHEDULED:
            col_sprint[i] = ""
            continue
        sid = h if RE_SPRINT.match(h) else None
        m = RE_BARE_LABEL.match(h)
        if m and sid is None:
            sid = f"S-{h}"
            problems.append(Problem("warning", 1, h, "column-header",
                                    f"header '{h}' read as sprint {sid}; prefer sprint IDs (S-{h}): "
                                    "spreadsheet apps can turn 27.10 into 27.1"))
        if sid is None:
            problems.append(Problem("warning", 1, h, "column-header",
                                    f"column '{h}' is not a sprint or a known row column; ignored"))
            continue
        if sid in seen:
            problems.append(Problem("error", 1, h, "column-header",
                                    f"column '{h}' is sprint {sid} again (also column {header[seen[sid]]}); "
                                    "its cells are excluded"))
            col_sprint[i] = None
            continue
        seen[sid] = i
        if sid not in calendar:
            problems.append(Problem("error", 1, h, "sprint-calendar",
                                    f"sprint {sid} has no dates in the sprint calendar; its cells are excluded"))
            col_sprint[i] = None
            continue
        col_sprint[i] = sid

    # ---- Rows and cells --------------------------------------------------
    idx = {h: header.index(h) for h in ROW_COLUMNS if h in header}
    feature_rows = {}
    raw = []  # (sprint, row number, line position, feature, build, description, column, cell text)
    for n, row in enumerate(rows[1:], 2):
        row = row + [""] * (len(header) - len(row))
        fid = row[idx[ID_COLUMN]].strip()
        filled = [(i, row[i]) for i in col_sprint if row[i].strip()]
        if not fid:
            if filled:
                for i, cell in filled:
                    problems.append(Problem("error", n, header[i], "feature-id",
                                            "row has no Feature ID; cell excluded", cell=cell.strip()))
            continue
        if not validate.RE_FEATURE.match(fid):
            problems.append(Problem("warning", n, ID_COLUMN, "feature-id",
                                    f"Feature ID '{fid}' does not look like F-123"))
        if fid in feature_rows:
            problems.append(Problem("warning", n, ID_COLUMN, "feature-id",
                                    f"{fid} also has row {feature_rows[fid]}; both rows are imported"))
        else:
            feature_rows[fid] = n
        for i, cell in filled:
            sid = col_sprint[i]
            if sid is None:
                problems.append(Problem("error", n, header[i], "excluded", "cell in an excluded column",
                                        cell=cell.strip(), feature=fid))
                continue
            for pos, line in enumerate(l.strip() for l in cell.splitlines()):
                if not line:
                    continue
                build, sep, desc = (part.strip() for part in line.partition("|"))
                if not sep:
                    problems.append(Problem("error", n, header[i], "build-prefix",
                                            "no '<build> | ' prefix; cell excluded", cell=line, feature=fid))
                    continue
                if build not in builds:
                    close = difflib.get_close_matches(build, list(builds), n=1, cutoff=0.75)
                    hint = f" (possibly {close[0]}, a close match; not assigned)" if close else " (no close match)"
                    problems.append(Problem("error", n, header[i], "build-prefix",
                                            f"'{build}' is not a build in the build document{hint}; cell excluded",
                                            cell=line, feature=fid, possible=close[0] if close else ""))
                    continue
                if not desc:
                    problems.append(Problem("error", n, header[i], "description",
                                            "no description after the build; cell excluded", cell=line, feature=fid))
                    continue
                raw.append((sid, n, pos, fid, build, desc, header[i], line))

    # ---- IDs and statuses ------------------------------------------------
    order = sorted(calendar, key=lambda s: validate.parse_date(calendar[s]["Start"]))
    rank = {s: k for k, s in enumerate(order)}
    raw.sort(key=lambda r: (r[0] == "", rank.get(r[0], 0), r[1], r[2]))
    items = []
    for k, (sid, n, pos, fid, build, desc, column, line) in enumerate(raw, 1):
        items.append({"id": f"W-{k:03d}", "sprint": sid, "feature": fid, "build": build,
                      "description": desc, "status": derive_status(sid, calendar, builds[build]["Status"], as_of),
                      "source": f"row {n}, {column}", "cell": line})
    # The snapshot's calendar covers every sprint column the grid has, and every
    # build's final sprint, so a build's target can be checked even when its
    # last sprint has no readable work.
    needed = {sid for sid in col_sprint.values() if sid} | {
        r["Final sprint"] for r in builds.values() if r["Final sprint"] in calendar}
    lo = min((rank[s] for s in needed), default=0)
    hi = max((rank[s] for s in needed), default=-1)
    sprints = [calendar[s] for s in order if lo <= rank[s] <= hi]
    return sprints, items, problems


def derive_status(sid, calendar, build_status, as_of):
    """Schedule status, not progress (see the plan's Status vocabulary)."""
    if sid:
        start, end = validate.parse_date(calendar[sid]["Start"]), validate.parse_date(calendar[sid]["End"])
        if end < as_of:
            return "Past"
        if start <= as_of:
            return "Current"
    else:
        return "Proposed"
    if build_status in ("Planned", "In progress", "Released"):
        return "Planned"
    if build_status == "Proposed":
        return "Proposed"
    return "Unknown"


def write_snapshot(path, grid_path, sprints, items, problems, as_of, imported_at):
    excluded = [p for p in problems if p.cell]
    out = [
        "# Snapshot",
        "",
        f"> Imported from `{os.path.basename(grid_path)}` by tools/import-grid.py. Read-only: the spreadsheet stays the source of truth.",
        "",
        "## Snapshot",
        "",
        f"- **Source file:** {os.path.basename(grid_path)}",
        f"- **Imported at:** {imported_at}",
        f"- **As of:** {as_of.isoformat()}",
        f"- **Items:** {len(items)} read; {len(excluded)} cell line(s) excluded (see Excluded cells).",
        "- **Status** describes the schedule, not progress: Past, Current, Planned, Proposed, or Unknown when the build document gives no build status.",
        "- **Work item IDs** are assigned on import and are local to this snapshot.",
        "",
        "## Sheet 1: Sprints",
        "",
        "| Sprint | Label | Start | End | Goal |",
        "|---|---|---|---|---|",
    ]
    out += [f"| {s['Sprint']} | {s['Label']} | {s['Start']} | {s['End']} | {md(s['Goal'])} |" for s in sprints]
    out += ["", "## Sheet 2: Work items", "",
            "| Work item | Sprint | Feature | Build | Description | Status | Depends on | Source |",
            "|---|---|---|---|---|---|---|---|"]
    out += [f"| {i['id']} | {i['sprint']} | {i['feature']} | {i['build']} | {md(i['description'])} | {i['status']} |  | {i['source']} |"
            for i in items]
    out += ["", "## Excluded cells", "",
            "| Row | Column | Feature | Cell text | Problem | Possible build |", "|---|---|---|---|---|---|"]
    out += [f"| {p.row or ''} | {md(p.column or '')} | {p.feature} | {md(p.cell)} | {md(p.message)} | {p.possible} |"
            for p in excluded]
    out += ["", "## Import problems", "",
            "Problems that are not about one cell, such as a column header that isn't a sprint.", "",
            "| Level | Row | Column | Rule | Problem |", "|---|---|---|---|---|"]
    out += [f"| {p.level} | {p.row or ''} | {md(p.column or '')} | {p.rule} | {md(p.message)} |"
            for p in problems if not p.cell]
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("grid", nargs="?", default=os.path.join(ROOT, "sample-sprint-grid.csv"))
    ap.add_argument("-o", "--output", help="write the snapshot here")
    ap.add_argument("--build", default=os.path.join(ROOT, "sample-build-plan.md"), help="build document")
    ap.add_argument("--sprints", default=os.path.join(ROOT, "sample-sprint-plan.md"),
                    help="file whose 'Sheet 1: Sprints' table is the sprint calendar")
    ap.add_argument("--as-of", type=dt.date.fromisoformat, default=dt.date.today(),
                    help="date statuses are derived for (default: today)")
    args = ap.parse_args(argv)
    grid = os.path.relpath(args.grid)
    try:
        sprints, items, problems = import_grid(args.grid, args.build, args.sprints, args.as_of)
    except OSError as e:
        print(f"cannot read {e.filename}: {e.strerror}", file=sys.stderr)
        return 2
    for p in problems:
        print(f"{p.where(grid)}: {p.level}: [{p.rule}] {p.message}" + (f": {p.cell!r}" if p.cell else ""))
    excluded = sum(1 for p in problems if p.cell)
    features = len({i["feature"] for i in items})
    print(f"{len(items)} item(s) from {features} feature row(s); {excluded} cell line(s) excluded; "
          f"statuses as of {args.as_of}")
    if args.output:
        write_snapshot(args.output, args.grid, sprints, items, problems, args.as_of,
                       dt.datetime.now().strftime("%Y-%m-%d %H:%M"))
        print(f"wrote {os.path.relpath(args.output)}")
    return 1 if excluded else 0


if __name__ == "__main__":
    sys.exit(main())

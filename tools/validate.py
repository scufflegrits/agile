#!/usr/bin/env python3
"""Validate the build document and sprint spreadsheet (Markdown tables).

Parses sample-build-plan.md and sample-sprint-plan.md the way the prototype
will, checks the integrity rules from agile-roadmap.md, and reports each
problem with its file and line.

Usage:
  python3 tools/validate.py [DIR] [--build FILE] [--sprint FILE]
                            [--today YYYY-MM-DD] [--strict] [--quiet]

DIR defaults to the project root. Statuses are checked against --today, else
the sprint plan's "As of" date, else the current date. Exit status: 0 when
there are no errors, 1 on errors (or on warnings with --strict), 2 when a
file cannot be read.
"""
import argparse
import datetime as dt
import os
import re
import sys
from collections import defaultdict

BUILD_STATUSES = ("Released", "In progress", "Planned", "Proposed")
# Schedule statuses (Past, Current, Planned, Proposed) are derived from sprint
# dates and the build's status; they say nothing about progress. Done and In
# progress are allowed only when a source actually reports progress (e.g. Jira).
# Unknown: nothing supplies a status (e.g. the build document gives no build status).
WORK_STATUSES = ("Past", "Current", "Planned", "Proposed", "Unknown", "Done", "In progress")
SCHEDULED_OR_DONE = ("Past", "Current", "Done", "In progress")
# How committed a status is; work should not be more committed than its build.
COMMITMENT = {"Proposed": 0, "Planned": 1, "Past": 2, "Current": 2, "In progress": 2, "Done": 2, "Released": 2}

BUILD_FILE, SPRINT_FILE = "sample-build-plan.md", "sample-sprint-plan.md"

# heading -> required columns
BUILD_TABLES = {
    "Builds": ["Build", "Name", "Final sprint", "Target date", "Status", "Goal"],
    "Features": ["Feature", "Name", "Project", "Owner team", "Summary", "Builds"],
    "Build scope": ["Build", "Feature", "Scope in this build"],
}
SPRINT_TABLES = {
    "Sheet 1: Sprints": ["Sprint", "Label", "Start", "End", "Goal"],
    "Sheet 2: Work items": ["Work item", "Sprint", "Feature", "Build", "Description", "Status", "Depends on"],
}

RE_BUILD = re.compile(r"^Build (\d+)\.(\d+)$")
RE_FEATURE = re.compile(r"^F-\d{3,}$")
RE_SPRINT = re.compile(r"^S-(\d{2})\.(\d+)$")
RE_LABEL = re.compile(r"^(\d{2})\.(\d+)$")
RE_WORK = re.compile(r"^W-\d{3,}$")
RE_FEATURE_CELL = re.compile(r"^(F-\d+)(?:\s+[—-]\s+(.+))?$")
RE_AS_OF = re.compile(r"\*\*As of:\*\*\s*(\d{4}-\d{2}-\d{2})")


class Issue:
    def __init__(self, level, path, line, rule, message):
        self.level, self.path, self.line, self.rule, self.message = level, path, line, rule, message

    def __str__(self):
        loc = f"{self.path}:{self.line}" if self.line else self.path
        return f"{loc}: {self.level}: [{self.rule}] {self.message}"


class Row:
    def __init__(self, path, line, cells):
        self.path, self.line, self.cells = path, line, cells

    def __getitem__(self, column):
        return self.cells.get(column, "")


class Table:
    def __init__(self, path, heading, line, header):
        self.path, self.heading, self.line, self.header = path, heading, line, header
        self.rows = []


def split_row(line):
    """Split a Markdown table row into stripped cells; supports escaped pipes."""
    body = line.strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|") and not body.endswith("\\|"):
        body = body[:-1]
    cells = re.split(r"(?<!\\)\|", body)
    return [c.strip().replace("\\|", "|") for c in cells]


def parse_tables(path, text, report):
    """Return {heading: Table} for the first table under each '## ' heading."""
    tables, heading, current, state = {}, None, None, None
    for n, raw in enumerate(text.splitlines(), 1):
        s = raw.strip()
        if s.startswith("## "):
            heading, current = s[3:].strip(), None
            continue
        if not s.startswith("|"):
            current = None
            continue
        cells = split_row(s)
        if current is None:
            current, state = Table(path, heading, n, cells), "separator"
            if heading in tables:
                report("warning", path, n, "structure", f"second table under '## {heading}' is ignored")
                current = Table(path, None, n, cells)  # parsed but discarded
            else:
                tables[heading] = current
        elif state == "separator":
            if not all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
                report("error", path, n, "structure", "table header is not followed by a |---| separator row")
            state = "rows"
        else:
            if len(cells) != len(current.header):
                report("error", path, n, "structure",
                       f"row has {len(cells)} cells, header has {len(current.header)}")
                cells = (cells + [""] * len(current.header))[:len(current.header)]
            current.rows.append(Row(path, n, dict(zip(current.header, cells))))
    return tables


def parse_date(value):
    try:
        return dt.date.fromisoformat(value)
    except ValueError:
        return None


def split_ids(value):
    return [v.strip() for v in value.split(",") if v.strip()]


def validate(build_path, sprint_path, today=None):
    """Validate the two files. Returns (issues, as_of_date, as_of_source)."""
    issues = []

    def report(level, path, line, rule, message):
        issues.append(Issue(level, path, line, rule, message))

    def located(row, message):
        # Imported snapshots keep each item's spreadsheet cell; name it, so a
        # problem can be fixed in the grid, not only in the snapshot.
        return f"{message} (grid {row['Source']})" if row["Source"] else message

    def err(row, rule, message):
        report("error", row.path, row.line, rule, located(row, message))

    def warn(row, rule, message):
        report("warning", row.path, row.line, rule, located(row, message))

    texts = {}
    for path in (build_path, sprint_path):
        with open(path, encoding="utf-8") as fh:
            texts[path] = fh.read()

    as_of_source = "--today"
    if today is None:
        m = RE_AS_OF.search(texts[sprint_path])
        if m and parse_date(m.group(1)):
            today, as_of_source = parse_date(m.group(1)), "As of date in sprint plan"
        else:
            today, as_of_source = dt.date.today(), "current date"

    def load(path, required):
        tables = parse_tables(path, texts[path], report)
        out = {}
        for heading, columns in required.items():
            t = tables.get(heading)
            if t is None:
                report("error", path, None, "structure", f"missing table under '## {heading}'")
                out[heading] = []
                continue
            missing = [c for c in columns if c not in t.header]
            if missing:
                report("error", path, t.line, "structure",
                       f"'{heading}' table is missing column(s): {', '.join(missing)}")
            out[heading] = t.rows
        return out

    bt = load(build_path, BUILD_TABLES)
    st = load(sprint_path, SPRINT_TABLES)

    def index(rows, column, pattern, kind):
        """Map id -> first row; report bad formats and duplicates."""
        seen = {}
        for r in rows:
            rid = r[column]
            if not pattern.match(rid):
                err(r, "id-format", f"{kind} ID '{rid}' does not match the expected format")
            if rid in seen:
                err(r, "duplicate-id", f"{kind} {rid} is already defined on line {seen[rid].line}")
            else:
                seen[rid] = r
        return seen

    # ---- Sprints ---------------------------------------------------------
    sprints = index(st["Sheet 1: Sprints"], "Sprint", RE_SPRINT, "sprint")
    span = {}  # sprint id -> (start, end)
    for sid, r in sprints.items():
        start, end = parse_date(r["Start"]), parse_date(r["End"])
        if start is None:
            err(r, "date", f"{sid} start '{r['Start']}' is not a valid YYYY-MM-DD date")
        if end is None:
            err(r, "date", f"{sid} end '{r['End']}' is not a valid YYYY-MM-DD date")
        if start and end and end < start:
            err(r, "date", f"{sid} ends ({end}) before it starts ({start})")
            continue
        if start and end:
            span[sid] = (start, end)
        if r["Label"] and sid != f"S-{r['Label']}":
            err(r, "sprint-label", f"{sid} has label '{r['Label']}'; expected ID S-{r['Label']}")
        if not r["Goal"]:
            warn(r, "coverage", f"{sid} has no goal")
        if start and end:
            if start.weekday() != 0:
                warn(r, "cadence", f"{sid} starts on {start:%A}, not Monday")
            if end.weekday() != 4:
                warn(r, "cadence", f"{sid} ends on {end:%A}, not Friday")
            if (end - start).days != 25:
                warn(r, "cadence", f"{sid} lasts {(end - start).days + 1} days, not 4 weeks (26 days, Mon-Fri)")

    file_order = [sid for sid in sprints if sid in span]
    order = sorted(file_order, key=lambda s: span[s][0])
    if file_order != order:
        for a, b in zip(file_order, file_order[1:]):
            if span[b][0] < span[a][0]:
                warn(sprints[b], "sprint-order",
                     f"{b} starts before {a}, which is listed above it; keep sprints in date order")
    for i, sid in enumerate(order):
        r, (start, end) = sprints[sid], span[sid]
        m = RE_SPRINT.match(sid)
        if m and int(m.group(1)) != start.year % 100:
            err(r, "sprint-label", f"{sid} starts in {start.year}; its label year should be {start.year % 100:02d}")
        if i == 0:
            continue
        prev = order[i - 1]
        p_start, p_end = span[prev]
        pm = RE_SPRINT.match(prev)
        # Sprints whose dates are invalid were left out of the ordering; don't
        # report the gap they leave as a second problem.
        skipped = False
        if m and pm and m.group(1) == pm.group(1):
            between = [f"S-{m.group(1)}.{n}" for n in range(int(pm.group(2)) + 1, int(m.group(2)))]
            skipped = bool(between) and all(b in sprints and b not in span for b in between)
        if start <= p_end:
            err(r, "sprint-overlap", f"{sid} ({start}..{end}) overlaps {prev} ({p_start}..{p_end})")
        elif start != p_start + dt.timedelta(days=28) and not skipped:
            warn(r, "cadence", f"{sid} starts {(start - p_start).days} days after {prev}; expected 28")
        if m and pm and not skipped:
            same_year = m.group(1) == pm.group(1)
            expected = int(pm.group(2)) + 1 if same_year else 1
            if int(m.group(2)) != expected:
                err(r, "sprint-label", f"{sid} follows {prev}; expected sprint number {expected}")

    def sprint_index(sid):
        return order.index(sid) if sid in span else None

    # ---- Builds ----------------------------------------------------------
    builds = index(bt["Builds"], "Build", RE_BUILD, "build")
    target = {}
    for bid, r in builds.items():
        t = parse_date(r["Target date"])
        if t is None:
            err(r, "date", f"{bid} target date '{r['Target date']}' is not a valid YYYY-MM-DD date")
        else:
            target[bid] = t
        if r["Status"] not in BUILD_STATUSES:
            err(r, "status", f"{bid} status '{r['Status']}' is not one of {', '.join(BUILD_STATUSES)}")
        final = r["Final sprint"]
        if final not in sprints:
            err(r, "unknown-ref", f"{bid} final sprint '{final}' is not in the sprint plan")
        elif t and final in span and span[final][1] != t:
            err(r, "build-target", f"{bid} target date {t} should equal the end of its final sprint {final} ({span[final][1]})")
        if t and r["Status"] == "Released" and t > today:
            err(r, "status-date", f"{bid} is Released but its target date {t} is after {today}")
        if t and r["Status"] in ("Planned", "Proposed") and t < today:
            warn(r, "status-date", f"{bid} target date {t} has passed but status is still {r['Status']}")
    def version(bid):
        m = RE_BUILD.match(bid)
        return (int(m.group(1)), int(m.group(2))) if m else None

    by_target = sorted((b for b in builds if b in target and version(b)), key=lambda b: (target[b], version(b)))
    for earlier, later in zip(by_target, by_target[1:]):
        if version(later) < version(earlier):
            warn(builds[later], "build-order",
                 f"{later} targets {target[later]}, after {earlier} ({target[earlier]}); "
                 f"versions should increase with target date")

    # ---- Features and build scope ----------------------------------------
    features = index(bt["Features"], "Feature", RE_FEATURE, "feature")
    scope = {}  # (build, feature) -> row
    for r in bt["Build scope"]:
        bid = r["Build"]
        m = RE_FEATURE_CELL.match(r["Feature"])
        fid = m.group(1) if m else r["Feature"]
        if bid not in builds:
            err(r, "unknown-ref", f"build scope refers to unknown build '{bid}'")
        if fid not in features:
            err(r, "unknown-ref", f"build scope refers to unknown feature '{fid}'")
        elif m and m.group(2) and m.group(2) != features[fid]["Name"]:
            err(r, "name-mismatch", f"{fid} is named '{m.group(2)}' here but '{features[fid]['Name']}' in Features")
        if (bid, fid) in scope:
            err(r, "duplicate-id", f"{bid} / {fid} is already scoped on line {scope[(bid, fid)].line}")
        else:
            scope[(bid, fid)] = r
        if not r["Scope in this build"]:
            warn(r, "coverage", f"{bid} / {fid} has no scope description")
    feature_builds = defaultdict(set)
    for bid, fid in scope:
        feature_builds[fid].add(bid)
    for fid, r in features.items():
        listed = set(split_ids(r["Builds"]))
        for b in sorted(listed - set(builds)):
            err(r, "unknown-ref", f"{fid} lists unknown build '{b}'")
        if listed != feature_builds[fid]:
            err(r, "feature-builds",
                f"{fid} lists builds {', '.join(sorted(listed)) or 'none'} but Build scope has "
                f"{', '.join(sorted(feature_builds[fid])) or 'none'}")
        if not feature_builds[fid]:
            warn(r, "coverage", f"{fid} is not scoped in any build")

    # ---- Work items ------------------------------------------------------
    work = index(st["Sheet 2: Work items"], "Work item", RE_WORK, "work item")
    scheduled_pairs = set()
    for wid, r in work.items():
        sid, fid, bid, status = r["Sprint"], r["Feature"], r["Build"], r["Status"]
        if sid and sid not in sprints:
            err(r, "unknown-ref", f"{wid} refers to unknown sprint '{sid}'")
        if fid not in features:
            err(r, "unknown-ref", f"{wid} refers to unknown feature '{fid}'")
        if bid not in builds:
            err(r, "unknown-ref", f"{wid} refers to unknown build '{bid}'")
        if fid in features and bid in builds and (bid, fid) not in scope:
            err(r, "scope", f"{wid} delivers {fid} toward {bid}, but {bid} does not scope {fid}")
        if status not in WORK_STATUSES:
            err(r, "status", f"{wid} status '{status}' is not one of {', '.join(WORK_STATUSES)}")
        if not r["Description"]:
            warn(r, "coverage", f"{wid} has no description")

        if sid in span:
            scheduled_pairs.add((bid, fid))
            start, end = span[sid]
            if bid in target and end > target[bid]:
                err(r, "work-after-build", f"{wid} is in {sid} (ends {end}), after {bid}'s target date {target[bid]}")
            if bid in target:
                earlier = [b for b in feature_builds.get(fid, ()) if b in target and target[b] < target[bid]]
                # Builds overlap across teams, but one feature's work for a later
                # build should not finish before its previous build ships.
                if earlier:
                    prev = max(earlier, key=lambda b: target[b])
                    if end <= target[prev]:
                        warn(r, "work-before-prev-build",
                             f"{wid} finishes in {sid} (ends {end}), before {fid}'s previous build, {prev} "
                             f"({target[prev]}); should it count toward {prev}?")
            if end < today and status in ("Planned", "Proposed", "Current", "In progress"):
                warn(r, "status-date", f"{wid} is {status} but {sid} ended on {end}; expected Past (or Done, if progress is known)")
            elif start <= today <= end and status in ("Planned", "Proposed", "Past"):
                warn(r, "status-date", f"{wid} is {status} but {sid} is the current sprint; expected Current")
            elif start > today and status in SCHEDULED_OR_DONE:
                err(r, "status-date", f"{wid} is {status} but {sid} has not started (starts {start})")
        elif not sid and status in SCHEDULED_OR_DONE:
            err(r, "status-date", f"{wid} is {status} but has no sprint")

        b = builds.get(bid)
        if b and status in COMMITMENT and b["Status"] in COMMITMENT:
            if COMMITMENT[status] > COMMITMENT[b["Status"]]:
                warn(r, "status-build", f"{wid} is {status} but {bid} is only {b['Status']}")
            if b["Status"] == "Released" and status not in ("Done", "Past"):
                err(r, "status-build", f"{wid} is {status} but {bid} is Released")

    # Dependencies: known, not self, earlier sprint, acyclic.
    deps = {}
    for wid, r in work.items():
        deps[wid] = []
        for d in split_ids(r["Depends on"]):
            if d == wid:
                err(r, "dependency", f"{wid} depends on itself")
            elif d not in work:
                err(r, "unknown-ref", f"{wid} depends on unknown work item '{d}'")
            else:
                deps[wid].append(d)
                # Sprints that are unknown or have invalid dates are reported
                # elsewhere; only order-check work whose sprints are both usable.
                mine, theirs = sprint_index(r["Sprint"]), sprint_index(work[d]["Sprint"])
                if mine is not None and not work[d]["Sprint"]:
                    err(r, "dependency", f"{wid} is in {r['Sprint']} but depends on unscheduled {d}")
                elif mine is not None and theirs is not None and theirs >= mine:
                    err(r, "dependency",
                        f"{wid} is in {r['Sprint']} but depends on {d} in {work[d]['Sprint']}, which is not earlier")
    state = {}

    def visit(node, path):
        state[node] = "active"
        for d in deps[node]:
            if state.get(d) == "active":
                cycle = path[path.index(d):] + [d]
                err(work[d], "dependency-cycle", "dependency cycle: " + " -> ".join(cycle))
            elif d not in state:
                visit(d, path + [d])
        state[node] = "done"

    for wid in work:
        if wid not in state:
            visit(wid, [wid])

    # ---- Coverage --------------------------------------------------------
    for (bid, fid), r in scope.items():
        if bid in builds and fid in features and (bid, fid) not in scheduled_pairs:
            warn(r, "coverage", f"{bid} / {fid} has no scheduled work items")
    used = {r["Sprint"] for r in work.values()}
    for sid, r in sprints.items():
        if sid not in used:
            warn(r, "empty-sprint", f"{sid} has no work items")

    issues.sort(key=lambda i: (i.path != build_path, i.line or 0))
    return issues, today, as_of_source


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("dir", nargs="?",
                    default=os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."),
                    help="folder holding both files (default: project root)")
    ap.add_argument("--build", help=f"build document (default: DIR/{BUILD_FILE})")
    ap.add_argument("--sprint", help=f"sprint plan (default: DIR/{SPRINT_FILE})")
    ap.add_argument("--today", type=dt.date.fromisoformat, help="date to check statuses against")
    ap.add_argument("--strict", action="store_true", help="treat warnings as errors")
    ap.add_argument("--quiet", action="store_true", help="print only the summary line")
    args = ap.parse_args(argv)
    build = os.path.relpath(args.build or os.path.join(args.dir, BUILD_FILE))
    sprint = os.path.relpath(args.sprint or os.path.join(args.dir, SPRINT_FILE))
    try:
        issues, today, source = validate(build, sprint, args.today)
    except OSError as e:
        print(f"cannot read {e.filename}: {e.strerror}", file=sys.stderr)
        return 2
    if not args.quiet:
        for i in issues:
            print(i)
    errors = sum(i.level == "error" for i in issues)
    warnings = len(issues) - errors
    print(f"{errors} error(s), {warnings} warning(s); statuses checked as of {today} ({source})")
    return 1 if errors or (args.strict and warnings) else 0


if __name__ == "__main__":
    sys.exit(main())

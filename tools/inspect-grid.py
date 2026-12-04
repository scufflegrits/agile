#!/usr/bin/env python3
"""Summarize a sprint grid spreadsheet (CSV), for a quick look at its shape.

Expects the grid layout of sample-sprint-grid.csv: one row per feature with
Feature ID, Feature, Project and Team columns, then one column per sprint
(plus Unscheduled), and cells reading "<build> | <description>". Several items
in one cell are separated by line breaks.

Prints each row's filled cells and builds, the sprints where more than one
build is in flight, and any cells without a "<build> | " prefix. This is a
look-around aid, not the importer or the validator.

Usage: python3 tools/inspect-grid.py [GRID.csv]
"""
import csv
import os
import sys
from collections import defaultdict

ROW_COLUMNS = 4  # Feature ID, Feature, Project, Team


def main(argv):
    path = argv[1] if len(argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sample-sprint-grid.csv")
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.reader(fh))
    header, body = rows[0], rows[1:]
    sprints = header[ROW_COLUMNS:]
    print(f"{os.path.relpath(path)}: {len(body)} rows x {len(sprints)} sprint columns")
    print(f"row columns: {', '.join(header[:ROW_COLUMNS])}\n")

    builds_by_sprint = defaultdict(set)
    malformed = []
    for row in body:
        fid, name, project, team = row[:ROW_COLUMNS]
        builds, filled = set(), 0
        for column, cell in zip(sprints, row[ROW_COLUMNS:]):
            for item in filter(None, (line.strip() for line in cell.splitlines())):
                filled += 1
                build, sep, _ = item.partition(" | ")
                if not sep:
                    malformed.append((fid, column, item))
                    continue
                builds.add(build)
                if column != "Unscheduled":
                    builds_by_sprint[column].add(build)
        print(f"{fid} {name} ({project} / {team}): {filled} items; {', '.join(sorted(builds)) or 'no builds'}")

    overlap = {s: sorted(b) for s, b in builds_by_sprint.items() if len(b) > 1}
    print(f"\nsprints with more than one build in flight: {len(overlap)}")
    for sprint in (s for s in sprints if s in overlap):
        print(f"  {sprint}: {', '.join(overlap[sprint])}")
    if malformed:
        print(f"\ncells without a '<build> | ' prefix: {len(malformed)}")
        for fid, column, item in malformed:
            print(f"  row {fid}, column {column}: {item!r}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

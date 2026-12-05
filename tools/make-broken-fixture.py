#!/usr/bin/env python3
"""Build tools/fixtures/broken/ from the valid fixtures by applying deliberate
mistakes, each expected to trigger one validator rule, or (for the grid) one
importer rule.

The broken copies exercise the validator and the grid importer, and give the
prototype realistic errors to display. The broken grid is imported against the
valid build document and sprint plan. Rerun after regenerating the valid fixtures:

  python3 tools/make-broken-fixture.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(HERE, "fixtures", "broken")
B, S, G = "sample-build-plan.md", "sample-sprint-plan.md", "sample-sprint-grid.csv"

# (file, old text, new text, level, rule, what the mistake is)
MUTATIONS = [
    (B, "| Build 5.1 | Planning insights | S-27.6 | 2027-06-18 |",
        "| Build 5.1 | Planning insights | S-27.6 | 2027-06-25 |",
        "error", "build-target", "Build 5.1 target date is not the end of its final sprint"),
    (B, "| Planned | Make plans easier to communicate across teams. |",
        "| Shipping | Make plans easier to communicate across teams. |",
        "error", "status", "Build 5.2 uses a status outside the vocabulary"),
    (B, "| F-109 | Reviewable workspace automation | Workspace |",
        "| F-108 | Duplicate remote row | Remote | Remote | Accidentally pasted twice. | Build 7.0, Build 8.0 |\n"
        "| F-109 | Reviewable workspace automation | Workspace |",
        "error", "duplicate-id", "F-108 appears twice in Features"),
    (B, "| Build 8.1 | F-109 — Reviewable workspace automation |",
        "| Build 8.1 | F-110 — Unknown feature | Scope for a feature nobody defined. |\n"
        "| Build 8.1 | F-109 — Reviewable workspace automation |",
        "error", "unknown-ref", "Build scope names undefined feature F-110"),
    (B, "| Build 5.2 | F-104 — Shared roadmap view |",
        "| Build 5.2 | F-104 — Shared roadmaps |",
        "error", "name-mismatch", "Build scope spells F-104's name differently"),
    (S, "| S-27.5 | 27.5 | 2027-04-26 |",
        "| S-27.5 | 27.5 | 2027-04-31 |",
        "error", "date", "S-27.5 start date does not exist"),
    (S, "| S-28.2 | 28.2 | 2028-01-31 | 2028-02-25 |",
        "| S-28.2 | 28.2 | 2028-01-31 | 2028-03-03 |",
        "error", "sprint-overlap", "S-28.2 runs into S-28.3"),
    (S, "| W-021 | S-27.10 |",
        "| W-021 | S-27.11 |",
        "error", "work-after-build", "W-021 moved past Build 5.2's target date"),
    (S, "| W-040 | S-28.11 | F-103 | Build 7.0 |",
        "| W-040 | S-28.11 | F-103 | Build 6.1 |",
        "error", "scope", "W-040 points at a build that does not scope F-103"),
    (S, "Add guided extension recommendations during project setup. | Planned | W-031, W-033 |",
        "Add guided extension recommendations during project setup. | Planned | W-031, W-036 |",
        "error", "dependency", "W-034 depends on work in a later sprint"),
    (S, "| W-055 | S-29.9 | F-102 | Build 7.1 | Detect outdated setup profiles and suggest safe updates. | Proposed | W-051 |",
        "| W-055 | S-29.9 | F-102 | Build 7.1 | Detect outdated setup profiles and suggest safe updates. | Proposed | W-999 |",
        "error", "unknown-ref", "W-055 depends on a work item that does not exist"),
    (S, "Export a roadmap snapshot for leadership reviews. | Proposed |  |",
        "Export a roadmap snapshot for leadership reviews. | Proposed | W-072 |",
        "error", "dependency-cycle", "W-071 and W-072 depend on each other (part 1)"),
    (S, "Add keyboard shortcuts for diagnostic triage. | Proposed |  |",
        "Add keyboard shortcuts for diagnostic triage. | Proposed | W-071 |",
        None, None, "W-071 and W-072 depend on each other (part 2)"),
    (S, "| W-009 | S-27.2 | F-101 | Build 5.0 | Add policy checks to project operations. | Planned |",
        "| W-009 | S-27.2 | F-101 | Build 5.0 | Add policy checks to project operations. | Past |",
        "error", "status-date", "W-009 is Past in a sprint that has not started"),
    (S, "| W-003 | S-26.11 | F-102 | Build 5.0 | Interview new teams about first-run project setup. | Past |",
        "| W-003 | S-26.11 | F-102 | Build 5.0 | Interview new teams about first-run project setup. | Planned |",
        "warning", "status-date", "W-003 is still Planned in a sprint that has ended"),
    (S, "| W-011 | S-27.3 |",
        "| W-010 | S-27.3 |",
        "error", "duplicate-id", "W-010 is used twice (W-011 was renumbered)"),
    (S, "| W-070 | S-30.7 | F-107 | Build 8.1 | Complete extension lifecycle release readiness fixes. | Proposed | W-067 |",
        "| W-070 | S-30.7 | F-107 | Build 8.1 | Complete extension lifecycle release readiness fixes. | Proposed |",
        "error", "structure", "W-070 row is missing a cell"),
]

# Grid mistakes for tools/import-grid.py: (old text, new text, level, rule,
# text expected in the report, what the mistake is)
GRID_MUTATIONS = [
    ("Build 5.2 | Add feature filters", "Buld 5.2 | Add feature filters",
        "error", "build-prefix", "possibly Build 5.2", "Row 5 (F-104), S-27.9: build misspelled; a close match, not assigned"),
    ("Version 9 |", "Version 9 |", None, None, None, "(placeholder, replaced below)"),
    ("Build 7.1 | Recommend setup profiles based on repository configuration.",
        "Recommend setup profiles based on repository configuration.",
        "error", "build-prefix", "no '<build> | ' prefix", "F-102: a cell with no build prefix"),
    ("Build 7.1 | Add workspace view search and recently used layouts.", "Build 7.1 | ",
        "error", "description", "no description", "F-105: a cell with a build but no description"),
    ("\nF-109,Reviewable workspace automation,", "\n,Reviewable workspace automation,",
        "error", "feature-id", "no Feature ID", "Row 10 (F-109) lost its Feature ID; all its cells are excluded"),
    (",S-27.4,", ",27.4,",
        "warning", "column-header", "read as sprint S-27.4", "Header S-27.4 written as 27.4 (read as S-27.4)"),
    (",S-30.7,", ",S-31.1,",
        "error", "sprint-calendar", "S-31.1 has no dates", "Header S-30.7 changed to S-31.1, a sprint with no dates; its cells are excluded"),
]
# A build name with no close match (replaces the placeholder above).
GRID_MUTATIONS[1] = ("Build 8.0 | Complete roadmap release readiness fixes.",
                     "Version 9 | Complete roadmap release readiness fixes.",
                     "error", "build-prefix", "no close match", "F-104: a build name the build document doesn't know")


def build(out=OUT):
    texts = {}
    for f in (B, S):
        with open(os.path.join(ROOT, f), encoding="utf-8") as fh:
            texts[f] = fh.read()
    for f, old, new, *_ in MUTATIONS:
        if texts[f].count(old) != 1:
            sys.exit(f"mutation no longer applies cleanly in {f}: {old!r}")
        texts[f] = texts[f].replace(old, new)
    note = ("> **Deliberately broken copy** for exercising the validator and error display. "
            "Generated by `tools/make-broken-fixture.py`; see `tools/fixtures/broken/README.md`.\n\n")
    # The grid isn't copied here; point its link back to the project root.
    texts[S] = texts[S].replace("](sample-sprint-grid.csv)", "](../../../sample-sprint-grid.csv)")
    os.makedirs(out, exist_ok=True)
    for f, text in texts.items():
        title, rest = text.split("\n", 1)
        with open(os.path.join(out, f), "w", encoding="utf-8") as fh:
            fh.write(f"{title}\n\n{note}{rest.lstrip()}")
    with open(os.path.join(ROOT, G), encoding="utf-8", newline="") as fh:
        grid = fh.read()
    for old, new, *_ in GRID_MUTATIONS:
        if grid.count(old) != 1:
            sys.exit(f"mutation no longer applies cleanly in {G}: {old!r}")
        grid = grid.replace(old, new)
    with open(os.path.join(out, G), "w", encoding="utf-8", newline="") as fh:
        fh.write(grid)
    with open(os.path.join(out, "README.md"), "w", encoding="utf-8") as fh:
        fh.write("# Broken fixture\n\n"
                 "A copy of the sample build and sprint plans, and of the sprint grid, with deliberate mistakes. "
                 "Generated by `tools/make-broken-fixture.py`; do not edit by hand. "
                 "The plans are checked by `tools/validate.py`; the grid by `tools/import-grid.py`, "
                 "against the project's valid plans.\n\n"
                 "| File | Expected | Rule | Mistake |\n|---|---|---|---|\n")
        for f, _, _, level, rule, what in MUTATIONS:
            fh.write(f"| {f} | {level or '(same)'} | {rule or '(same)'} | {what} |\n")
        for _, _, level, rule, _, what in GRID_MUTATIONS:
            fh.write(f"| {G} | {level} | {rule} | {what} |\n")
        fh.write("\nCascading reports are expected too. For example, renumbering W-011 also "
                 "breaks the dependencies that pointed at it.\n")


if __name__ == "__main__":
    build()
    print(f"wrote {os.path.relpath(OUT)}")

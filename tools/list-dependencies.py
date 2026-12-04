"""List each work item dependency pair from the sprint plan, for a by-eye check
that every dependency is the right item (the generator only checks that it
exists and is in an earlier sprint).

Usage: python3 tools/list-dependencies.py [sample-sprint-plan.md]
"""
import os, sys

path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "sample-sprint-plan.md")
rows = [l.split("|")[1:-1] for l in open(path) if l.startswith("| W-")]
by_id = {r[0].strip(): r for r in rows}
for r in rows:
    for dep in (x.strip() for x in r[6].split(",") if x.strip()):
        if dep not in by_id:
            print(f"{r[0].strip()}: UNKNOWN dependency {dep}")
            continue
        d = by_id[dep]
        print(f"{r[0].strip()} {r[2].strip()} {r[4].strip()[:45]:45} <- "
              f"{dep} {d[2].strip()} {d[4].strip()[:45]}")

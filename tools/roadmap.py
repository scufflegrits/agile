"""Roadmap facts and plan signals for the read-only views.

Loads one snapshot (written by tools/import-grid.py) and its build document,
and works out what the views show: schedule facts per build and per feature,
ranked plan signals, and which checks ran with no findings or couldn't run.
The rules are the plan's (agile-roadmap.md, "Plan signals"); the wording is
left to the page, so this module returns data, not sentences.

Used by tools/serve.py. Standard library only.
"""
import datetime as dt
import importlib.util
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("validate", os.path.join(HERE, "validate.py"))
validate = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(validate)
_spec = importlib.util.spec_from_file_location("compare", os.path.join(HERE, "compare.py"))
compare = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(compare)

LONG_GAP = 6  # sprints in a row with no work for a feature, between two of its items (a setting)
RE_META = re.compile(r"^- \*\*(Source file|Imported at|As of):\*\*\s*(.+)$", re.M)
RE_SOURCE = re.compile(r"^row (\d+), (.+)$")


def _tables(path, headings):
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    tables = validate.parse_tables(path, text, lambda *a: None)
    return text, {h: (tables[h].rows if h in tables else []) for h in headings}


def read_items(rows):
    items = []
    for r in rows:
        m = RE_SOURCE.match(r["Source"])
        items.append({"id": r["Work item"], "sprint": r["Sprint"], "feature": r["Feature"], "build": r["Build"],
                      "description": r["Description"], "status": r["Status"],
                      "row": int(m.group(1)) if m else None, "column": m.group(2) if m else r["Sprint"],
                      "cell": f"{r['Build']} | {r['Description']}"})
    return items


def read_sprints(rows):
    sprints = []
    for r in rows:
        start, end = validate.parse_date(r["Start"]), validate.parse_date(r["End"])
        if start and end:
            sprints.append({"id": r["Sprint"], "label": r["Label"], "start": start, "end": end, "goal": r["Goal"]})
    return sorted(sprints, key=lambda s: s["start"])


def load(snapshot_path, build_path, previous_path=None):
    """Return the view data for one snapshot, as plain JSON-able dicts. With
    previous_path (an earlier snapshot), also what changed since it."""
    text, st = _tables(snapshot_path, ["Sheet 1: Sprints", "Sheet 2: Work items", "Excluded cells",
                                              "Import problems"])
    _, bt = _tables(build_path, ["Builds", "Features", "Build scope"])
    meta = dict(RE_META.findall(text))
    as_of = validate.parse_date(meta.get("As of", "")) or dt.date.today()

    sprints = read_sprints(st["Sheet 1: Sprints"])
    rank = {s["id"]: k for k, s in enumerate(sprints)}
    today = next((s["id"] for s in sprints if s["start"] <= as_of <= s["end"]), None)

    items = read_items(st["Sheet 2: Work items"])
    excluded = [{"row": int(r["Row"]) if r["Row"].isdigit() else None, "column": r["Column"],
                 "feature": r["Feature"], "cell": r["Cell text"], "problem": r["Problem"],
                 "possible_build": r["Possible build"]} for r in st["Excluded cells"]]

    import_problems = [{"level": r["Level"], "row": int(r["Row"]) if r["Row"].isdigit() else None,
                        "column": r["Column"], "rule": r["Rule"], "message": r["Problem"]}
                       for r in st["Import problems"]]

    features = {r["Feature"]: {"id": r["Feature"], "name": r["Name"], "project": r["Project"],
                               "team": r["Owner team"], "summary": r["Summary"]} for r in bt["Features"]}
    scope = []
    for r in bt["Build scope"]:
        m = validate.RE_FEATURE_CELL.match(r["Feature"])
        scope.append({"build": r["Build"], "feature": m.group(1) if m else r["Feature"],
                      "scope": r["Scope in this build"]})
    builds = []
    for r in bt["Builds"]:
        target = validate.parse_date(r["Target date"])
        final = r["Final sprint"] if r["Final sprint"] in rank else None
        builds.append({"id": r["Build"], "name": r["Name"], "status": r["Status"] or None,
                       "target_date": target, "target_sprint": final, "goal": r["Goal"]})

    # An excluded cell is linked to a build two ways, kept apart: "possible" (a
    # misspelt name close to a build; never assigned) and "named" (the build is
    # readable, but the cell was excluded for another reason, such as a row with
    # no Feature ID or a sprint with no dates).
    known = {b["id"] for b in builds}
    for e in excluded:
        prefix = e["cell"].split("|", 1)[0].strip() if "|" in e["cell"] else ""
        e["named_build"] = prefix if prefix in known else ""
        e["sprint"] = e["column"] if e["column"] in rank else None

    issues, _, _ = validate.validate(build_path, snapshot_path, today=as_of)

    changes = None
    if previous_path:
        ptext, pt = _tables(previous_path, ["Sheet 1: Sprints", "Sheet 2: Work items"])
        both = {s["id"]: s for s in read_sprints(pt["Sheet 1: Sprints"]) + sprints}
        crank = {sid: k for k, sid in enumerate(sorted(both, key=lambda x: both[x]["start"]))}
        changes = compare.compare(read_items(pt["Sheet 2: Work items"]), items, crank,
                                  {b["id"]: b["target_sprint"] for b in builds})
        pmeta = dict(RE_META.findall(ptext))

    data = {
        "snapshot": {"source_file": meta.get("Source file", ""), "imported_at": meta.get("Imported at", ""),
                     "as_of": as_of},
        "today": {"date": as_of, "sprint": today},
        "sprints": sprints, "items": items, "excluded": excluded, "import_problems": import_problems, "scope": scope,
        "compared": {"imported_at": pmeta.get("Imported at", ""), "changes": changes} if changes is not None else None,
        "issues": [{"level": i.level, "rule": i.rule, "message": i.message,
                    "file": os.path.basename(i.path), "line": i.line} for i in issues],
    }
    data["builds"] = [build_view(b, items, scope, excluded, rank, as_of, changes) for b in builds]
    data["features"] = [feature_view(f, items, scope, excluded, builds, rank, changes)
                        for f in sorted(features.values(), key=lambda f: f["id"])]
    return jsonable(data)


def steps(rank, sprint, target):
    """Sprint steps from sprint to the target sprint (0 in the target sprint, negative after it)."""
    return rank[target] - rank[sprint]


def long_gaps(items, rank, by_id):
    """Runs of LONG_GAP or more sprints with no work, between two scheduled items."""
    positions = sorted({rank[i["sprint"]] for i in items if i["sprint"] in rank})
    gaps = []
    for a, b in zip(positions, positions[1:]):
        if b - a - 1 >= LONG_GAP:
            before = sorted({i["build"] for i in items if rank.get(i["sprint"]) == a})
            after = sorted({i["build"] for i in items if rank.get(i["sprint"]) == b})
            gaps.append({"from": by_id[a + 1], "to": by_id[b - 1], "length": b - a - 1,
                         "after_builds": before, "before_builds": after})
    return gaps


def change_checks(check, mine, changes):
    """The two change signals: moved into or past the target sprint, and the rest."""
    if changes is None:
        check("moved-into-target", [], needs="an earlier import to compare")
        return
    into = [c for c in mine if c["affects_target"]]
    check("moved-into-target", into, signal={"changes": into})
    check("other-changes", [c for c in mine if not c["affects_target"]],
          signal={"count": len(mine) - len(into), "by_kind": {k: sum(1 for c in mine if c["kind"] == k and not c["affects_target"])
                                                           for k in ("moved", "edited", "added", "removed")}})


def build_view(b, items, scope, excluded, rank, as_of, changes=None):
    by_id = sorted(rank, key=rank.get)
    mine = [i for i in items if i["build"] == b["id"]]
    scheduled = [i for i in mine if i["sprint"] in rank]
    unscheduled = [i for i in mine if not i["sprint"]]
    target = b["target_sprint"]
    scoped = [s["feature"] for s in scope if s["build"] == b["id"]]
    with_work = {i["feature"] for i in scheduled}
    possible = [e for e in excluded if e["possible_build"] == b["id"]]
    named = [e for e in excluded if e["named_build"] == b["id"]]
    missing = [k for k, v in (("target date", b["target_date"]), ("target sprint", target), ("status", b["status"]))
               if not v]
    facts = {
        "items": len(mine), "features": len({i["feature"] for i in mine} | set(scoped)),
        "unscheduled": len(unscheduled),
        "scheduled_by_target": len([i for i in scheduled if target and rank[i["sprint"]] <= rank[target]])
        if target else None,
        "last_sprint": max((i["sprint"] for i in scheduled), key=rank.get, default=None),
        "weeks_away": (b["target_date"] - as_of).days // 7 if b["target_date"] else None,
    }
    facts["last_steps"] = steps(rank, facts["last_sprint"], target) if target and facts["last_sprint"] else None
    facts["changes"] = None if changes is None else len([c for c in changes if c["build"] == b["id"]])
    facts["first_sprint"] = min((i["sprint"] for i in scheduled), key=rank.get, default=None)

    signals, checks = [], []

    def check(key, findings, needs=None, signal=None):
        if needs:
            checks.append({"check": key, "state": "not-checked", "needs": needs})
        elif findings:
            checks.append({"check": key, "state": "finding"})
            signals.append(dict(signal or {}, kind=key))
        else:
            checks.append({"check": key, "state": "ok"})

    check("excluded", possible + named, signal={"cells": possible, "named": named})
    check("missing-data", missing, signal={"missing": missing})
    after = [i["id"] for i in scheduled if target and rank[i["sprint"]] > rank[target]]
    check("after-target", after, needs="the target sprint" if not target else None, signal={"items": after})
    mine_changes = [c for c in changes or [] if c["build"] == b["id"]]
    change_checks(check, mine_changes, changes)
    no_work = [f for f in scoped if f not in with_work]
    check("scoped-no-work", no_work, signal={"features": no_work})
    check("unscheduled", unscheduled, signal={"items": [i["id"] for i in unscheduled]})
    gaps = []
    for f in sorted(with_work):
        for g in long_gaps([i for i in scheduled if i["feature"] == f], rank, by_id):
            gaps.append(dict(g, feature=f))
    check("long-gap", gaps, signal={"gaps": gaps})
    signals.sort(key=lambda s: s["kind"] == "other-changes")  # other changes rank last
    return dict(b, facts=facts, signals=signals, checks=checks, scoped=scoped,
                marks={"possible_excluded": len(possible), "named_excluded": len(named), "to_review": len(no_work)})


def feature_view(f, items, scope, excluded, builds, rank, changes=None):
    by_id = sorted(rank, key=rank.get)
    mine = [i for i in items if i["feature"] == f["id"]]
    scheduled = [i for i in mine if i["sprint"] in rank]
    target = {b["id"]: b["target_sprint"] for b in builds}
    info = {b["id"]: b for b in builds}

    def position(bid):
        # Time order: by target sprint, or by the feature's first work there when
        # the target is unknown; builds with neither go last.
        if target.get(bid) in rank:
            return (0, rank[target[bid]], bid)
        first = [rank[i["sprint"]] for i in scheduled if i["build"] == bid]
        return (0, max(first), bid) if first else (1, 0, bid)

    in_builds = sorted({s["build"] for s in scope if s["feature"] == f["id"]} | {i["build"] for i in mine},
                       key=position)
    per_build = []
    for bid in in_builds:
        bi = [i for i in mine if i["build"] == bid]
        bs = [i for i in bi if i["sprint"] in rank]
        t = target.get(bid)
        last = max((i["sprint"] for i in bs), key=rank.get, default=None)
        per_build.append({"build": bid, "items": len(bi), "unscheduled": len(bi) - len(bs),
                          "scheduled_by_target": len([i for i in bs if t and rank[i["sprint"]] <= rank[t]]) if t else None,
                          "last_sprint": last, "last_steps": steps(rank, last, t) if t and last else None,
                          "scope": next((s["scope"] for s in scope if s["build"] == bid and s["feature"] == f["id"]), "")})
    cells = [e for e in excluded if e["feature"] == f["id"]]
    signals, checks = [], []

    def check(key, findings, signal=None, needs=None):
        if needs:
            checks.append({"check": key, "state": "not-checked", "needs": needs})
            return
        checks.append({"check": key, "state": "finding" if findings else "ok"})
        if findings:
            signals.append(dict(signal or {}, kind=key))

    check("excluded", cells, {"cells": cells})
    missing = []
    for bid in in_builds:
        b = info.get(bid, {})
        gaps_in = [k for k, v in (("target date", b.get("target_date")), ("target sprint", target.get(bid)),
                                  ("status", b.get("status"))) if not v]
        if gaps_in:
            missing.append({"build": bid, "missing": gaps_in})
    check("missing-data", missing, {"builds": missing})
    # Late work is checked build by build: known late work is still reported,
    # and builds with no target sprint are named as not checked.
    after = [i["id"] for i in scheduled if target.get(i["build"]) and rank[i["sprint"]] > rank[target[i["build"]]]]
    unknown = [bid for bid in in_builds if not target.get(bid)]
    if unknown:
        check("after-target", [], needs="the target sprint for " + ", ".join(unknown))
        if after:
            signals.append({"kind": "after-target", "items": after})
    else:
        check("after-target", after, {"items": after})
    mine_changes = [c for c in changes or [] if c["feature"] == f["id"]]
    change_checks(check, mine_changes, changes)
    no_work = [p["build"] for p in per_build if p["items"] == p["unscheduled"]]
    check("scoped-no-work", no_work, {"builds": no_work})
    unsched = [i["id"] for i in mine if not i["sprint"]]
    check("unscheduled", unsched, {"items": unsched})
    gaps = long_gaps(scheduled, rank, by_id)
    check("long-gap", gaps, {"gaps": gaps})
    # Other changes rank last, after long gaps.
    signals.sort(key=lambda s: s["kind"] == "other-changes")
    return dict(f, builds=per_build, changes=None if changes is None else len(mine_changes), signals=signals, checks=checks,
                first_sprint=min((i["sprint"] for i in scheduled), key=rank.get, default=None),
                last_sprint=max((i["sprint"] for i in scheduled), key=rank.get, default=None),
                marks={"excluded": len(cells), "to_review": len(no_work)})


def jsonable(value):
    if isinstance(value, dict):
        return {k: jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [jsonable(v) for v in value]
    if isinstance(value, dt.date):
        return value.isoformat()
    return value

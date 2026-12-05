"""Compare two imports of the sprint grid: what moved, was edited, added, or removed.

The rules are the plan's (agile-roadmap.md, "Matching items between imports"):

1. Items match on a stable ID when the data has one. The grid has none (work
   item IDs are assigned per import), so items match on feature, build, and
   description.
2. A match in a different sprint is **moved** (a now-unscheduled or
   newly-scheduled item counts as moved too).
3. Left over: same feature, build, and sprint but different text is
   **edited**, paired by closest text. The pairing can be wrong, so the page
   shows it and lets people judge.
4. Anything still unmatched is **added** or **removed**.

Each change carries what it means for the plan: sprint steps moved, and
sprints before its build's target, before and after. Standard library only.
"""
import difflib


def _key(i):
    return (i["feature"], i["build"], i["description"].strip().lower())


def compare(old_items, new_items, rank, targets):
    """Return a list of changes. rank maps sprint ID -> position (both imports'
    sprints); targets maps build ID -> target sprint ID (from the newer import)."""
    old_left, new_left = list(old_items), list(new_items)
    changes = []

    def take(pairs, kind):
        for o, n in pairs:
            old_left.remove(o)
            new_left.remove(n)
            if kind:
                changes.append(change(kind, o, n, rank, targets))

    # Same text, same sprint: unchanged. Then same text, another sprint: moved,
    # pairing the nearest sprints first when a feature repeats a description.
    for same_sprint in (True, False):
        pairs = []
        for n in list(new_left):
            cands = [o for o in old_left if _key(o) == _key(n) and o not in [p[0] for p in pairs]
                     and (o["sprint"] == n["sprint"]) == same_sprint]
            if cands:
                pairs.append((min(cands, key=lambda o: abs(rank.get(o["sprint"], 0) - rank.get(n["sprint"], 0))), n))
        take(pairs, None if same_sprint else "moved")

    # Same feature, build and sprint, different text: edited, best pairs first.
    scored = sorted(((difflib.SequenceMatcher(None, o["description"], n["description"]).ratio(), k, o, n)
                     for k, (o, n) in enumerate((o, n) for o in old_left for n in new_left
                                                if (o["feature"], o["build"], o["sprint"]) == (n["feature"], n["build"], n["sprint"]))),
                    key=lambda t: (-t[0], t[1]))
    pairs, used = [], set()
    for ratio, _, o, n in scored:
        if id(o) not in used and id(n) not in used:
            used |= {id(o), id(n)}
            pairs.append((o, n))
    take(pairs, "edited")

    changes += [change("added", None, n, rank, targets) for n in new_left]
    changes += [change("removed", o, None, rank, targets) for o in old_left]
    order = {"moved": 0, "edited": 1, "added": 2, "removed": 3}
    changes.sort(key=lambda c: (not c["affects_target"], order[c["kind"]], c["build"], c["feature"]))
    return changes


def _steps(item, rank, targets):
    t = targets.get(item["build"]) if item else None
    if not item or not item["sprint"] or item["sprint"] not in rank or t not in rank:
        return None
    return rank[t] - rank[item["sprint"]]


def change(kind, old, new, rank, targets):
    cur = new or old
    c = {"kind": kind, "feature": cur["feature"], "build": cur["build"],
         "id": new["id"] if new else None,  # old IDs are local to their import
         "description": cur["description"],
         "old_description": old["description"] if kind == "edited" else None,
         "from_sprint": old["sprint"] if old else None, "to_sprint": new["sprint"] if new else None,
         "from_source": f"row {old['row']}, {old['column']}" if old else None,
         "to_source": f"row {new['row']}, {new['column']}" if new else None,
         "steps_before": _steps(old, rank, targets), "steps_after": _steps(new, rank, targets),
         "delta": None}
    if kind == "moved" and old["sprint"] in rank and new["sprint"] in rank:
        c["delta"] = rank[new["sprint"]] - rank[old["sprint"]]
    # "Moved into or past the target sprint" (a plan signal): it wasn't, and now is.
    b, a = c["steps_before"], c["steps_after"]
    c["affects_target"] = kind == "moved" and a is not None and a <= 0 and (b is None or b > 0)
    return c

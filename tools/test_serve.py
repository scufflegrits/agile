"""Tests for the read-only views' data (tools/roadmap.py) and server (tools/serve.py).

Run: python3 -m unittest discover -s tools -p 'test_*.py'
"""
import datetime as dt
import importlib.util
import json
import os
import shutil
import tempfile
import threading
import unittest
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
BROKEN_GRID = os.path.join(HERE, "fixtures", "broken", "sample-sprint-grid.csv")


def _load(name, filename):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, filename))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


serve = _load("serve", "serve.py")
AS_OF = dt.date(2026, 12, 4)


def snapshot_data(grid=None):
    tmp = tempfile.mkdtemp()
    try:
        store = serve.Store(tmp, grid or os.path.join(ROOT, "sample-sprint-grid.csv"),
                            os.path.join(ROOT, "sample-build-plan.md"),
                            os.path.join(ROOT, "sample-sprint-plan.md"), AS_OF)
        store.import_grid()
        return store.data()
    finally:
        shutil.rmtree(tmp)


class RoadmapData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = snapshot_data()
        cls.builds = {b["id"]: b for b in cls.d["builds"]}
        cls.features = {f["id"]: f for f in cls.d["features"]}

    def test_snapshot_and_today(self):
        self.assertEqual(len(self.d["items"]), 78)
        self.assertEqual(self.d["today"], {"date": "2026-12-04", "sprint": "S-26.12"})
        self.assertEqual(self.d["issues"], [])
        self.assertEqual(self.d["excluded"], [])

    def test_build_facts(self):
        f = self.builds["Build 8.1"]["facts"]
        self.assertEqual((f["items"], f["unscheduled"], f["scheduled_by_target"]), (9, 1, 8))
        self.assertEqual((f["last_sprint"], f["last_steps"]), ("S-30.7", 0))

    def test_signals_ranked_and_checks_accounted_for(self):
        b = self.builds["Build 8.1"]
        self.assertEqual([s["kind"] for s in b["signals"]], ["unscheduled", "long-gap"])
        gap = b["signals"][1]["gaps"][0]
        self.assertEqual((gap["feature"], gap["from"], gap["to"], gap["length"]), ("F-109", "S-29.6", "S-30.1", 10))
        states = {c["check"]: c["state"] for c in b["checks"]}
        self.assertEqual(states["moved-into-target"], "not-checked")
        self.assertEqual(states["after-target"], "ok")

    def test_feature_long_gaps_cross_builds(self):
        f = self.features["F-103"]
        gaps = f["signals"][0]["gaps"]
        self.assertEqual([(g["from"], g["to"], g["length"]) for g in gaps],
                         [("S-27.7", "S-28.10", 17), ("S-29.4", "S-29.12", 9)])
        self.assertEqual([p["build"] for p in f["builds"]], ["Build 5.1", "Build 7.0", "Build 8.0"])
        self.assertEqual(f["builds"][2]["last_steps"], 6)

    def test_broken_grid_marks(self):
        d = snapshot_data(BROKEN_GRID)
        builds = {b["id"]: b for b in d["builds"]}
        self.assertEqual(builds["Build 5.2"]["marks"], {"possible_excluded": 1, "named_excluded": 0, "to_review": 0})
        # Cells whose build is readable but were excluded for another reason (row 10 has
        # no Feature ID; S-31.1 has no dates) are linked to that build, not to a feature.
        self.assertEqual(builds["Build 8.1"]["marks"], {"possible_excluded": 0, "named_excluded": 7, "to_review": 1})
        self.assertEqual(builds["Build 7.1"]["marks"]["named_excluded"], 1)  # "Build 7.1 |" with no description
        self.assertEqual(builds["Build 5.2"]["signals"][0]["kind"], "excluded")
        self.assertEqual(builds["Build 8.1"]["marks"]["to_review"], 1)  # F-109's row lost its ID
        # The possible build is a hint, never an assignment: not counted in the facts.
        self.assertEqual(builds["Build 5.2"]["facts"]["items"], 4)
        f104 = next(f for f in d["features"] if f["id"] == "F-104")
        self.assertEqual(f104["marks"]["excluded"], 2)
        self.assertEqual(sorted(p["rule"] for p in d["import_problems"]), ["column-header", "sprint-calendar"])


CHANGED_GRID = os.path.join(HERE, "fixtures", "changed", "sample-sprint-grid.csv")
compare = _load("compare", "compare.py")


class Comparison(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.store = serve.Store(cls.tmp, os.path.join(ROOT, "sample-sprint-grid.csv"),
                                os.path.join(ROOT, "sample-build-plan.md"),
                                os.path.join(ROOT, "sample-sprint-plan.md"), AS_OF)
        cls.first = cls.store.import_grid()["id"]
        cls.store.grid = CHANGED_GRID
        cls.second = cls.store.import_grid()["id"]
        cls.d = cls.store.data()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def test_each_kind_found(self):
        got = [(c["kind"], c["feature"], c["from_sprint"], c["to_sprint"]) for c in self.d["compared"]["changes"]]
        self.assertEqual(got, [("moved", "F-103", "S-27.5", "S-27.6"), ("moved", "F-104", "S-27.4", "S-27.5"),
                               ("edited", "F-104", "S-27.8", "S-27.8"), ("added", "F-108", None, "S-28.7"),
                               ("removed", "F-106", "S-27.8", None)])

    def test_moved_into_target_is_a_signal(self):
        moved = self.d["compared"]["changes"][0]
        self.assertEqual((moved["steps_before"], moved["steps_after"], moved["affects_target"]), (1, 0, True))
        b = {x["id"]: x for x in self.d["builds"]}
        self.assertEqual([s["kind"] for s in b["Build 5.1"]["signals"]], ["moved-into-target"])
        self.assertEqual(b["Build 5.1"]["facts"]["changes"], 1)
        self.assertEqual(b["Build 5.2"]["signals"][-1], {"kind": "other-changes", "count": 2,
                         "by_kind": {"moved": 1, "edited": 1, "added": 0, "removed": 0}})

    def test_defaults_to_previous_import_and_can_compare_nothing(self):
        self.assertEqual(self.d["compared"]["id"], self.first)
        self.assertIsNone(self.store.data(self.first)["compared"])  # nothing earlier
        none = self.store.data(self.second, "")
        self.assertIsNone(none["compared"])
        self.assertEqual({c["state"] for b in none["builds"] for c in b["checks"] if c["check"] == "moved-into-target"},
                         {"not-checked"})

    def test_static_export(self):
        page = self.store.export()
        self.assertNotIn('src="/app.js"', page)
        self.assertNotIn('href="/app.css"', page)
        line = next(l for l in page.splitlines() if l.startswith("<script>window.ROADMAP_STATIC = "))
        blob = json.loads(line[len("<script>window.ROADMAP_STATIC = "):-len(";</script>")])
        self.assertEqual(blob["data"]["snapshot"]["id"], self.second)
        self.assertEqual(len(blob["data"]["compared"]["changes"]), 5)
        self.assertEqual({x["id"] for x in blob["snapshots"]}, {self.first, self.second})

    def test_static_export_escapes_cell_text(self):
        tmp = tempfile.mkdtemp()
        try:
            grid = os.path.join(tmp, "grid.csv")
            with open(CHANGED_GRID, encoding="utf-8") as fh:
                text = fh.read().replace("Review remote session logging with support.",
                                         "Review </script><script>alert(1)</script> logging.")
            with open(grid, "w", encoding="utf-8") as fh:
                fh.write(text)
            store = serve.Store(os.path.join(tmp, "s"), grid, os.path.join(ROOT, "sample-build-plan.md"),
                                os.path.join(ROOT, "sample-sprint-plan.md"), AS_OF)
            store.import_grid()
            page = store.export()
            self.assertEqual(page.count("</script>"), 2)  # only the two the page itself closes
            self.assertIn("\\u003c/script>", page)
        finally:
            shutil.rmtree(tmp)

    def test_same_import_has_no_changes(self):
        self.assertEqual(self.store.data(self.first, self.first)["compared"]["changes"], [])

    def test_matching_rules(self):
        rank = {"S-1": 0, "S-2": 1, "S-3": 2}
        item = lambda d, s, f="F-1", b="B": {"id": "W", "feature": f, "build": b, "sprint": s, "description": d,
                                             "row": 2, "column": s}
        # Repeated text pairs with the nearest sprint; a different build is not a match.
        old = [item("Same", "S-1"), item("Same", "S-3"), item("Other build", "S-1")]
        new = [item("Same", "S-1"), item("Same", "S-2"), item("Other build", "S-1", b="C")]
        kinds = sorted((c["kind"], c["from_sprint"], c["to_sprint"]) for c in compare.compare(old, new, rank, {}))
        self.assertEqual(kinds, [("added", None, "S-1"), ("moved", "S-3", "S-2"), ("removed", "S-1", None)])
        # Edited pairs by closest text within the same feature, build, and sprint.
        old = [item("Draft the layout", "S-1"), item("Interview users", "S-1")]
        new = [item("Interview more users", "S-1"), item("Draft the summary layout", "S-1")]
        pairs = {c["old_description"]: c["description"] for c in compare.compare(old, new, rank, {})}
        self.assertEqual(pairs, {"Draft the layout": "Draft the summary layout",
                                 "Interview users": "Interview more users"})


class MissingTarget(unittest.TestCase):
    """Build 5.1 with no target date, final sprint or status in the build document."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        build = os.path.join(cls.tmp, "build.md")
        with open(os.path.join(ROOT, "sample-build-plan.md"), encoding="utf-8") as fh:
            text = fh.read()
        old = "| Build 5.1 | Planning insights | S-27.6 | 2027-06-18 | Planned |"
        assert old in text
        with open(build, "w", encoding="utf-8") as fh:
            fh.write(text.replace(old, "| Build 5.1 | Planning insights |  |  |  |"))
        store = serve.Store(os.path.join(cls.tmp, "s"), os.path.join(ROOT, "sample-sprint-grid.csv"), build,
                            os.path.join(ROOT, "sample-sprint-plan.md"), AS_OF)
        store.import_grid()
        cls.d = store.data()
        cls.f = next(f for f in cls.d["features"] if f["id"] == "F-103")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def test_feature_names_missing_data_and_leaves_check_open(self):
        self.assertEqual(self.f["signals"][0], {"kind": "missing-data", "builds": [
            {"build": "Build 5.1", "missing": ["target date", "target sprint", "status"]}]})
        after = [c for c in self.f["checks"] if c["check"] == "after-target"]
        self.assertEqual(after, [{"check": "after-target", "state": "not-checked", "needs": "the target sprint for Build 5.1"}])

    def test_feature_builds_stay_in_time_order(self):
        self.assertEqual([p["build"] for p in self.f["builds"]], ["Build 5.1", "Build 7.0", "Build 8.0"])


class Server(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.store = serve.Store(cls.tmp, os.path.join(ROOT, "sample-sprint-grid.csv"),
                                os.path.join(ROOT, "sample-build-plan.md"),
                                os.path.join(ROOT, "sample-sprint-plan.md"), AS_OF)
        cls.server = serve.http.server.ThreadingHTTPServer(("127.0.0.1", 0), serve.make_handler(cls.store, log=False))
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        shutil.rmtree(cls.tmp)

    def get(self, path):
        with urllib.request.urlopen(self.base + path) as r:
            return r.status, r.headers.get("Content-Type"), r.read()

    def post(self, path, origin=None):
        req = urllib.request.Request(self.base + path, method="POST", data=b"")
        if origin:
            req.add_header("Origin", origin)
        try:
            with urllib.request.urlopen(req) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def test_page_and_assets(self):
        self.store.import_grid() if not self.store.ids() else None
        for path, ctype in (("/", "text/html"), ("/app.js", "text/javascript"), ("/app.css", "text/css"),
                            ("/api/export", "text/html")):
            status, got, body = self.get(path)
            self.assertEqual(status, 200)
            self.assertTrue(got.startswith(ctype), got)
            self.assertTrue(body)

    def test_import_list_and_data(self):
        status, made = self.post("/api/import")
        self.assertEqual(status, 200)
        self.assertEqual((made["items"], made["excluded"]), (78, 0))
        folder = os.path.join(self.tmp, made["id"])
        self.assertEqual(sorted(os.listdir(folder)), ["build-plan.md", "snapshot.md", "source.csv"])
        _, _, body = self.get("/api/snapshots")
        self.assertIn(made["id"], [s["id"] for s in json.loads(body)])
        _, _, body = self.get("/api/data?snapshot=" + made["id"])
        self.assertEqual(json.loads(body)["snapshot"]["id"], made["id"])

    def test_refuses_unknown_paths_and_snapshots(self):
        for path in ("/api/data?snapshot=../../etc", "/api/data?snapshot=2026-01-01T00-00-00", "/../tools/serve.py",
                     "/snapshots"):
            with self.assertRaises(urllib.error.HTTPError) as cm:
                self.get(path)
            self.assertEqual(cm.exception.code, 404, path)

    def test_two_imports_in_one_second(self):
        a, b = self.store.import_grid(), self.store.import_grid()
        self.assertNotEqual(a["id"], b["id"])

    def test_refuses_cross_origin_import(self):
        before = len(self.store.ids())
        status, body = self.post("/api/import", origin="http://example.com")
        self.assertEqual(status, 403)
        self.assertEqual(len(self.store.ids()), before)


if __name__ == "__main__":
    unittest.main()

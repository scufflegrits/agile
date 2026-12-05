"""Tests for tools/import-grid.py.  Run: python3 -m unittest discover tools"""
import csv
import datetime as dt
import importlib.util
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
B, S, G = "sample-build-plan.md", "sample-sprint-plan.md", "sample-sprint-grid.csv"
AS_OF = dt.date(2026, 12, 4)


def load(name, filename):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, filename))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


grid = load("import_grid", "import-grid.py")
validate = load("validate", "validate.py")
broken = load("make_broken_fixture", "make-broken-fixture.py")


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


class GridCase(unittest.TestCase):
    """Writes grids to a temp dir and imports them against the project's plans."""

    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir)

    def grid_from(self, text):
        path = os.path.join(self.dir, G)
        with open(path, "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
        return path

    def run_import(self, path, build=os.path.join(ROOT, B)):
        return grid.import_grid(path, build, os.path.join(ROOT, S), AS_OF)

    def sample(self):
        with open(os.path.join(ROOT, G), encoding="utf-8", newline="") as fh:
            return fh.read()

    def rules(self, problems):
        return [(p.level, p.rule) for p in problems]


class RoundTrip(GridCase):
    def test_sample_grid_reproduces_the_sprint_plan(self):
        """The grid is generated from the sprint plan; importing it gives the same work back.
        IDs and dependencies aren't in the grid, so they aren't compared."""
        _, items, problems = self.run_import(os.path.join(ROOT, G))
        self.assertEqual(problems, [])
        plan = validate.parse_tables(S, read(os.path.join(ROOT, S)), lambda *a: None)["Sheet 2: Work items"]
        expected = Counter((r["Sprint"], r["Feature"], r["Build"], r["Description"], r["Status"]) for r in plan.rows)
        got = Counter((i["sprint"], i["feature"], i["build"], i["description"], i["status"]) for i in items)
        self.assertEqual(got, expected)

    def test_snapshot_validates_clean_and_cites_its_source(self):
        snap = os.path.join(self.dir, "snapshot.md")
        sprints, items, problems = self.run_import(os.path.join(ROOT, G))
        grid.write_snapshot(snap, G, sprints, items, problems, AS_OF, "2026-12-04 10:30")
        issues, as_of, _ = validate.validate(os.path.join(ROOT, B), snap)
        self.assertEqual([str(i) for i in issues], [])
        self.assertEqual(as_of, AS_OF)
        # Move one item past its build's target: the report names the grid cell.
        text = read(snap).replace("| S-27.10 | F-104 | Build 5.2 |", "| S-27.11 | F-104 | Build 5.2 |")
        with open(snap, "w", encoding="utf-8") as fh:
            fh.write(text)
        issues, _, _ = validate.validate(os.path.join(ROOT, B), snap)
        late = [i for i in issues if i.rule == "work-after-build"]
        self.assertEqual(len(late), 1)
        self.assertIn("(grid row 5, S-27.10)", late[0].message)

    def test_ids_follow_sprint_then_row_order(self):
        _, items, _ = self.run_import(os.path.join(ROOT, G))
        self.assertEqual([i["id"] for i in items[:3]], ["W-001", "W-002", "W-003"])
        self.assertEqual(items[0]["source"], "row 2, S-26.10")
        self.assertEqual(items[-1]["sprint"], "")  # unscheduled work comes last


class Cells(GridCase):
    def test_several_items_in_one_cell(self):
        text = self.sample().replace("Build 5.1 | Inventory existing delivery health reports.",
                                     '"Build 5.1 | Inventory existing delivery health reports.\nBuild 5.1 | Agree report owners."', 1)
        # The original cell was unquoted; quote it so the line break stays inside the cell.
        _, items, problems = self.run_import(self.grid_from(text))
        self.assertEqual(problems, [])
        cell = [i for i in items if i["source"] == "row 4, S-26.13"]
        self.assertEqual([i["description"] for i in cell],
                         ["Inventory existing delivery health reports.", "Agree report owners."])

    def test_broken_fixture_reports_every_mistake(self):
        out = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, out)
        broken.build(out)
        _, _, problems = self.run_import(os.path.join(out, G))
        for _, _, level, rule, expect, what in broken.GRID_MUTATIONS:
            with self.subTest(what=what):
                self.assertTrue(any(p.level == level and p.rule == rule and expect in p.message for p in problems),
                                f"expected {level} [{rule}] mentioning {expect!r}")

    def test_possible_build_is_never_assigned(self):
        text = self.sample().replace("Build 5.2 | Add feature filters", "Buld 5.2 | Add feature filters")
        _, items, problems = self.run_import(self.grid_from(text))
        self.assertFalse(any("Add feature filters" in i["description"] for i in items))
        [p] = problems
        self.assertEqual((p.row, p.column, p.feature, p.possible), (5, "S-27.9", "F-104", "Build 5.2"))

    def test_duplicate_sprint_columns(self):
        text = self.sample().replace(",S-27.4,", ",S-27.5,", 1)
        _, _, problems = self.run_import(self.grid_from(text))
        self.assertIn(("error", "column-header"), self.rules(problems))

    def test_duplicate_feature_row_is_a_warning(self):
        rows = list(csv.reader(io.StringIO(self.sample())))
        extra = ["F-101", "Team access controls", "Platform", "Identity"] + [""] * (len(rows[0]) - 4)
        buf = io.StringIO()
        csv.writer(buf, lineterminator="\n").writerows(rows + [extra])
        _, _, problems = self.run_import(self.grid_from(buf.getvalue()))
        self.assertEqual(self.rules(problems), [("warning", "feature-id")])


class Statuses(GridCase):
    def test_missing_build_status_gives_unknown_for_future_work_only(self):
        build = os.path.join(self.dir, B)
        text = read(os.path.join(ROOT, B)).replace("| Build 5.0 | Foundation release | S-27.3 | 2027-03-26 | In progress |",
                                                   "| Build 5.0 | Foundation release | S-27.3 | 2027-03-26 |  |")
        with open(build, "w", encoding="utf-8") as fh:
            fh.write(text)
        _, items, _ = self.run_import(os.path.join(ROOT, G), build=build)
        statuses = Counter(i["status"] for i in items if i["build"] == "Build 5.0")
        self.assertEqual(statuses, Counter({"Past": 3, "Current": 2, "Unknown": 7}))

    def test_statuses_follow_the_as_of_date(self):
        _, items, _ = grid.import_grid(os.path.join(ROOT, G), os.path.join(ROOT, B), os.path.join(ROOT, S),
                                       dt.date(2027, 5, 1))
        w = {i["description"]: i["status"] for i in items}
        self.assertEqual(w["Build milestone progress and blocker summaries."], "Current")  # S-27.5
        self.assertEqual(w["Inventory existing delivery health reports."], "Past")  # S-26.13


class CommandLine(unittest.TestCase):
    def cli(self, *args):
        return subprocess.run([sys.executable, os.path.join(HERE, "import-grid.py"), *args, "--as-of", "2026-12-04"],
                              capture_output=True, text=True)

    def test_exit_codes_and_output(self):
        clean = self.cli()
        self.assertEqual(clean.returncode, 0)
        self.assertRegex(clean.stdout, r"^78 item\(s\) from 9 feature row\(s\); 0 cell line\(s\) excluded")
        bad = self.cli(os.path.join(HERE, "fixtures", "broken", G))
        self.assertEqual(bad.returncode, 1)
        self.assertRegex(bad.stdout.splitlines()[0], r"^\S+\.csv, row \d+, column \S+: (error|warning): \[[a-z-]+\] ")
        self.assertEqual(self.cli("nowhere.csv").returncode, 2)


if __name__ == "__main__":
    unittest.main()

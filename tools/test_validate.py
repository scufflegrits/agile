"""Tests for tools/validate.py.  Run: python3 -m unittest discover tools"""
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def write(path, text):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
B, S = "sample-build-plan.md", "sample-sprint-plan.md"


def load(name, filename):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, filename))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


validate = load("validate", "validate.py")
broken = load("make_broken_fixture", "make-broken-fixture.py")


class FixtureCase(unittest.TestCase):
    """Copies the valid fixtures to a temp dir; tests mutate and validate them."""

    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir)
        for f in (B, S):
            shutil.copy(os.path.join(ROOT, f), self.dir)

    def path(self, f):
        return os.path.join(self.dir, f)

    def mutate(self, f, old, new):
        text = read(self.path(f))
        self.assertEqual(text.count(old), 1, f"mutation target not unique: {old!r}")
        write(self.path(f), text.replace(old, new))

    def run_validate(self, today=None):
        issues, _, _ = validate.validate(self.path(B), self.path(S), today)
        return issues

    def assertIssue(self, issues, level, rule, contains):
        found = [i for i in issues if i.level == level and i.rule == rule and contains in i.message]
        self.assertTrue(found, f"no {level} [{rule}] mentioning {contains!r}; got:\n" +
                        "\n".join(map(str, issues)))
        return found[0]


class ValidFixtures(FixtureCase):
    def test_project_fixtures_are_clean(self):
        issues, today, source = validate.validate(os.path.join(ROOT, B), os.path.join(ROOT, S))
        self.assertEqual([str(i) for i in issues], [])
        self.assertEqual(str(today), "2026-12-04")
        self.assertIn("As of", source)

    def test_later_date_reports_stale_statuses_as_warnings_only(self):
        import datetime as dt
        issues = self.run_validate(dt.date(2027, 2, 10))
        self.assertTrue(issues)
        self.assertEqual({i.level for i in issues}, {"warning"})
        self.assertEqual({i.rule for i in issues}, {"status-date"})


class BrokenFixture(unittest.TestCase):
    def test_every_mutation_is_reported(self):
        out = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, out)
        broken.build(out)
        issues, _, _ = validate.validate(os.path.join(out, B), os.path.join(out, S))
        for f, _, _, level, rule, what in broken.MUTATIONS:
            if rule is None:
                continue
            subject = re.search(r"Build \d+\.\d+|[FSW]-[\d.]+", what).group(0)
            with self.subTest(what=what):
                self.assertTrue(
                    any(i.level == level and i.rule == rule and i.path.endswith(f) and
                        (subject in i.message or rule == "structure") for i in issues),
                    f"expected {level} [{rule}] about {subject}")

    def test_checked_in_copy_is_current(self):
        out = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, out)
        broken.build(out)
        for f in (B, S, "sample-sprint-grid.csv", "README.md"):
            with self.subTest(file=f):
                fresh = read(os.path.join(out, f))
                stored = read(os.path.join(HERE, "fixtures", "broken", f))
                self.assertEqual(fresh, stored, "rerun tools/make-broken-fixture.py")


class TargetedRules(FixtureCase):
    def test_missing_table(self):
        self.mutate(B, "## Build scope", "## Scope")
        self.assertIssue(self.run_validate(), "error", "structure", "missing table under '## Build scope'")

    def test_missing_column(self):
        self.mutate(S, "| Work item | Sprint | Feature | Build | Description | Status | Depends on |\n|---|---|---|---|---|---|---|",
                    "| Work item | Sprint | Feature | Build | Description | State | Depends on |\n|---|---|---|---|---|---|---|")
        self.assertIssue(self.run_validate(), "error", "structure", "missing column(s): Status")

    def test_escaped_pipe_in_cell(self):
        self.mutate(S, "Add keyboard shortcuts for diagnostic triage.", r"Add keyboard shortcuts \| menus for triage.")
        self.assertEqual([str(i) for i in self.run_validate()], [])

    def test_sprint_label_year_must_match_start_year(self):
        self.mutate(S, "| S-26.13 | 26.13 | 2026-12-07 | 2027-01-01 |", "| S-26.13 | 26.13 | 2027-12-07 | 2028-01-01 |")
        self.assertIssue(self.run_validate(), "error", "sprint-label", "S-26.13 starts in 2027")

    def test_label_must_match_id(self):
        self.mutate(S, "| S-27.4 | 27.4 |", "| S-27.4 | 27.14 |")
        self.assertIssue(self.run_validate(), "error", "sprint-label", "expected ID S-27.14")

    def test_out_of_order_sprint_is_a_warning(self):
        text = read(self.path(S))
        row = next(l for l in text.splitlines() if l.startswith("| S-26.11 |"))
        text = text.replace(row + "\n", "").replace("| S-27.1 | 27.1 |", row + "\n| S-27.1 | 27.1 |")
        write(self.path(S), text)
        issues = self.run_validate()
        self.assertIssue(issues, "warning", "sprint-order", "S-26.11 starts before")
        self.assertFalse([i for i in issues if i.level == "error"], "file order alone is not an error")

    def test_released_build_in_the_future(self):
        self.mutate(B, "| S-27.10 | 2027-10-08 | Planned |", "| S-27.10 | 2027-10-08 | Released |")
        issues = self.run_validate()
        self.assertIssue(issues, "error", "status-date", "Build 5.2 is Released")
        self.assertIssue(issues, "error", "status-build", "but Build 5.2 is Released")

    def test_feature_builds_column_must_match_scope(self):
        self.mutate(B, "| Build 5.0, Build 5.1 |", "| Build 5.0 |")
        self.assertIssue(self.run_validate(), "error", "feature-builds", "F-101 lists builds Build 5.0")

    def test_work_before_previous_build_is_a_warning(self):
        self.mutate(S, "| W-013 | S-27.4 |", "| W-013 | S-27.3 |")
        self.assertIssue(self.run_validate(), "warning", "work-before-prev-build", "W-013")

    def test_schedule_status_must_match_sprint_dates(self):
        self.mutate(S, "| W-001 | S-26.10 | F-101 | Build 5.0 | Map team roles and access rules; agree on the initial policy model. | Past |",
                    "| W-001 | S-26.10 | F-101 | Build 5.0 | Map team roles and access rules; agree on the initial policy model. | Current |")
        self.assertIssue(self.run_validate(), "warning", "status-date", "W-001 is Current but S-26.10 ended")

    def test_progress_status_allowed_when_reported(self):
        self.mutate(S, "| W-001 | S-26.10 | F-101 | Build 5.0 | Map team roles and access rules; agree on the initial policy model. | Past |",
                    "| W-001 | S-26.10 | F-101 | Build 5.0 | Map team roles and access rules; agree on the initial policy model. | Done |")
        self.assertEqual([str(i) for i in self.run_validate()], [])

    def test_self_dependency(self):
        self.mutate(S, "| Proposed | W-062 |\n\n", "| Proposed | W-073 |\n\n")
        self.assertIssue(self.run_validate(), "error", "dependency", "W-073 depends on itself")

    def test_planned_work_in_proposed_build_is_a_warning(self):
        self.mutate(S, "| W-039 | S-28.10 | F-108 | Build 7.0 | Prototype reconnect recovery and remote session status. | Proposed |",
                    "| W-039 | S-28.10 | F-108 | Build 7.0 | Prototype reconnect recovery and remote session status. | Planned |")
        self.assertIssue(self.run_validate(), "warning", "status-build", "W-039 is Planned")

    def test_empty_sprint_and_unscheduled_dependency(self):
        self.mutate(S, "| W-018 | S-27.7 |", "| W-018 |  |")
        issues = self.run_validate()
        self.assertIssue(issues, "warning", "empty-sprint", "S-27.7")
        self.assertIssue(issues, "error", "dependency", "depends on unscheduled W-018")


class CommandLine(FixtureCase):
    def cli(self, *args):
        return subprocess.run([sys.executable, os.path.join(HERE, "validate.py"), *args],
                              capture_output=True, text=True)

    def test_exit_codes(self):
        self.assertEqual(self.cli(self.dir).returncode, 0)
        self.assertEqual(self.cli(os.path.join(HERE, "fixtures", "broken")).returncode, 1)
        self.assertEqual(self.cli(self.dir, "--today", "2027-02-10").returncode, 0)
        self.assertEqual(self.cli(self.dir, "--today", "2027-02-10", "--strict").returncode, 1)
        missing = self.cli(os.path.join(self.dir, "nowhere"))
        self.assertEqual(missing.returncode, 2)
        self.assertIn("cannot read", missing.stderr)

    def test_output_format(self):
        out = self.cli(os.path.join(HERE, "fixtures", "broken")).stdout.splitlines()
        self.assertRegex(out[0], r"^\S+\.md:\d+: (error|warning): \[[a-z-]+\] ")
        self.assertRegex(out[-1], r"^\d+ error\(s\), \d+ warning\(s\); statuses checked as of ")


if __name__ == "__main__":
    unittest.main()

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "margaret-hamilton" / "scripts" / "tracker"
URL = "https://github.com/example/repo/pull/1"

PERMITTED = {
    "planned": {"in progress", "dropped"},
    "in progress": {"in review", "blocked", "dropped"},
    "in review": {"in revision", "merged", "dropped"},
    "in revision": {"in review", "blocked", "dropped"},
    "blocked": {"in progress", "in revision", "dropped"},
    "merged": set(),
    "dropped": set(),
}
# A shortest route from `planned` to each status.
ROUTES = {
    "planned": [],
    "in progress": ["in progress"],
    "in review": ["in progress", "in review"],
    "in revision": ["in progress", "in review", "in revision"],
    "blocked": ["in progress", "blocked"],
    "merged": ["in progress", "in review", "merged"],
    "dropped": ["dropped"],
}


class TrackerTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.file = Path(tmp.name) / "tracker.json"
        self.ok("init", "--plan", "demo")

    def run_tracker(self, *args):
        return subprocess.run(
            [str(SCRIPT), "--file", str(self.file), *args], capture_output=True, text=True
        )

    def ok(self, *args):
        result = self.run_tracker(*args)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def rejected(self, *args):
        before = self.file.read_bytes()
        result = self.run_tracker(*args)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(self.file.read_bytes(), before)
        for line in result.stderr.splitlines():
            self.assertTrue(line.startswith(f"{self.file}: "), line)
        return result.stderr

    def move(self, pr_id, *statuses):
        for status in statuses:
            extra = ["--pr", URL] if status == "in review" else []
            self.ok("set", pr_id, status, *extra)

    def pr(self, pr_id):
        data = json.loads(self.file.read_text())
        return next(p for p in data["prs"] if p["id"] == pr_id)


class TransitionTests(TrackerTest):
    def test_every_permitted_change(self):
        n = 0
        for src, targets in PERMITTED.items():
            for dst in sorted(targets):
                with self.subTest(src=src, dst=dst):
                    n += 1
                    pr_id = f"pr-{n}"
                    self.ok("add", pr_id, "--owner", "x")
                    self.move(pr_id, *ROUTES[src], dst)
                    self.assertEqual(self.pr(pr_id)["status"], dst)
                    last = self.pr(pr_id)["history"][-1]
                    self.assertEqual((last["from"], last["to"]), (src, dst))
        self.ok("validate")

    def test_changes_that_are_not_permitted(self):
        sample = [
            ("planned", "merged"), ("planned", "in review"), ("planned", "planned"),
            ("in progress", "merged"), ("in progress", "planned"),
            ("in review", "blocked"), ("in review", "in progress"),
            ("in revision", "merged"), ("blocked", "in review"),
            ("merged", "dropped"), ("merged", "in revision"),
            ("dropped", "planned"), ("dropped", "in progress"),
        ]
        for n, (src, dst) in enumerate(sample):
            with self.subTest(src=src, dst=dst):
                pr_id = f"pr-{n}"
                self.ok("add", pr_id, "--owner", "x")
                self.move(pr_id, *ROUTES[src])
                self.assertIn("can't go from", self.rejected("set", pr_id, dst, "--pr", URL))

    def test_in_review_needs_pr(self):
        self.ok("add", "a", "--owner", "x")
        self.move("a", "in progress")
        self.assertIn("needs a PR URL", self.rejected("set", "a", "in review"))

    def test_pr_set_earlier(self):
        self.ok("add", "a", "--owner", "x")
        self.ok("set", "a", "in progress", "--pr", URL)
        self.ok("set", "a", "in review")

    def test_bad_pr_url(self):
        self.ok("add", "a", "--owner", "x")
        self.move("a", "in progress")
        self.rejected("set", "a", "in review", "--pr", "not a url")

    def test_task_and_note(self):
        self.ok("add", "a", "--owner", "x", "--task", "t1")
        self.assertEqual(self.pr("a")["task"], "t1")
        self.ok("set", "a", "in progress", "--task", "t2", "--note", "go")
        self.assertEqual(self.pr("a")["task"], "t2")
        self.assertEqual(self.pr("a")["history"][-1]["note"], "go")


class DependencyTests(TrackerTest):
    def setUp(self):
        super().setUp()
        self.ok("add", "base", "--owner", "x")
        self.ok("add", "top", "--owner", "x", "--depends-on", "base")

    def test_blocked_until_dependency_ready(self):
        for step in [None, "in progress", "blocked"]:
            if step:
                self.move("base", step)
            self.assertIn("until every dependency", self.rejected("set", "top", "in progress"))

    def test_dependency_in_review(self):
        self.move("base", "in progress", "in review")
        self.move("top", "in progress")

    def test_dependency_merged(self):
        self.move("base", "in progress", "in review", "merged")
        self.move("top", "in progress")

    def test_dependency_in_revision(self):
        self.move("base", "in progress", "in review", "in revision")
        self.rejected("set", "top", "in progress")

    def test_dependency_dropped(self):
        self.move("base", "dropped")
        self.rejected("set", "top", "in progress")

    def test_every_dependency_must_be_ready(self):
        self.ok("add", "other", "--owner", "x")
        self.ok("add", "both", "--owner", "x", "--depends-on", "base,other")
        self.move("base", "in progress", "in review")
        self.assertIn("'other' is 'planned'", self.rejected("set", "both", "in progress"))

    def test_rule_applies_when_unblocking(self):
        self.move("base", "in progress", "in review")
        self.move("top", "in progress", "blocked")
        self.move("base", "in revision")
        self.rejected("set", "top", "in progress")


class FailTests(TrackerTest):
    def test_stop_at_two(self):
        self.ok("add", "a", "--owner", "x")
        self.move("a", "in progress")
        self.assertEqual(self.ok("fail", "a", "--note", "tests red"), "")
        self.assertEqual(
            self.ok("fail", "a"), "STOP: two failed tries on a; ask the human before retrying.\n"
        )
        self.assertEqual(self.pr("a")["failures"], 2)
        self.ok("validate")

    def test_fail_on_final_status(self):
        self.ok("add", "a", "--owner", "x")
        self.move("a", "dropped")
        self.rejected("fail", "a")

    def test_fail_unknown_id(self):
        self.rejected("fail", "nope")


class FileTests(TrackerTest):
    def test_init_refuses_existing(self):
        self.assertIn("already exists", self.rejected("init", "--plan", "again"))

    def test_duplicate_id(self):
        self.ok("add", "a", "--owner", "x")
        self.assertIn("duplicate id", self.rejected("add", "a", "--owner", "y"))

    def test_unknown_dependency(self):
        self.assertIn("unknown id", self.rejected("add", "a", "--owner", "x", "--depends-on", "nope"))

    def test_self_dependency(self):
        self.assertIn("cycle", self.rejected("add", "a", "--owner", "x", "--depends-on", "a"))

    def test_id_must_be_kebab_case(self):
        for bad in ["Not_Kebab", "a--b", "a b", "a\n", ""]:
            with self.subTest(id=bad):
                self.rejected("add", bad, "--owner", "x")

    def test_validate_catches_cycle(self):
        self.ok("add", "a", "--owner", "x")
        self.ok("add", "b", "--owner", "x", "--depends-on", "a")
        data = json.loads(self.file.read_text())
        data["prs"][0]["depends_on"] = ["b"]
        self.file.write_text(json.dumps(data))
        self.assertIn("cycle", self.rejected("validate"))

    def test_validate_catches_forged_status(self):
        self.ok("add", "a", "--owner", "x")
        data = json.loads(self.file.read_text())
        data["prs"][0]["status"] = "merged"
        self.file.write_text(json.dumps(data))
        self.assertIn("history ends at", self.rejected("validate"))

    def test_validate_catches_extra_property(self):
        data = json.loads(self.file.read_text())
        data["extra"] = 1
        self.file.write_text(json.dumps(data))
        self.rejected("validate")

    def test_write_validates_existing_file_first(self):
        self.file.write_text('{"plan": "demo"}')
        self.rejected("add", "a", "--owner", "x")

    def test_malformed_json(self):
        self.file.write_text("{")
        self.assertIn("cannot read", self.rejected("validate"))

    def test_no_temp_files_left(self):
        self.ok("add", "a", "--owner", "x")
        self.rejected("add", "a", "--owner", "x")
        self.assertEqual([p.name for p in self.file.parent.iterdir()], ["tracker.json"])

    def test_usage_error(self):
        self.assertEqual(self.run_tracker("set", "a", "finished").returncode, 2)
        self.assertEqual(self.run_tracker("add", "a").returncode, 2)

    def test_default_path(self):
        result = subprocess.run(
            [str(SCRIPT), "validate"], cwd=self.file.parent, capture_output=True, text=True
        )
        self.assertEqual(result.returncode, 0, result.stderr)


class ShowTests(TrackerTest):
    def test_empty(self):
        self.assertEqual(
            self.ok("show"),
            "| PR id | owner | status | PR link | failures |\n| --- | --- | --- | --- | --- |\n",
        )

    def test_stable_output(self):
        self.ok("add", "schema", "--owner", "Claude Sonnet 5.5 · medium")
        self.ok("add", "cli", "--owner", "a | b", "--depends-on", "schema")
        self.move("schema", "in progress", "in review")
        self.ok("fail", "schema")
        expected = (
            "| PR id | owner | status | PR link | failures |\n"
            "| --- | --- | --- | --- | --- |\n"
            f"| schema | Claude Sonnet 5.5 · medium | in review | {URL} | 1 |\n"
            "| cli | a \\| b | planned |  | 0 |\n"
        )
        self.assertEqual(self.ok("show"), expected)
        self.assertEqual(self.ok("show"), expected)


if __name__ == "__main__":
    unittest.main()

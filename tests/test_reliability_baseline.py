"""Deterministic checks for the reliability baseline in tests/reliability/.

Two kinds of test. The structure tests keep the cases, prompts, scoring files and fixtures
consistent with each other. The baseline tests run the repository's real validator and scope
check on temporary inputs, to show what they catch and what they cannot. Neither kind measures
how an agent behaves: that needs the behavioural trials described in tests/reliability/README.md.
"""

import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "tests" / "reliability"
VALIDATOR = ROOT / "margaret-hamilton" / "scripts" / "validate-handoff"
CHECK_SCOPE = ROOT / "scotty" / "scripts" / "check-scope"
PIN = "48906afce9feb4e057eebebc2c803c7fcfb4916a292e92ddf20741a891fce3ab"
CASES = json.loads((BASE / "cases.json").read_text(encoding="utf-8"))
BY_ID = {case["id"]: case for case in CASES["cases"]}

# What the baseline must cover. Each is a category named in cases.json.
REQUIRED_CATEGORIES = {
    "domain_colocation",
    "self_review",
    "independent_review",
    "retrieval",
    "shared_resource_control",
    "unrelated_task",
    "omitted_requirement",
    "conflicting_plan_passing_checks",
    "example_as_policy",
    "summary_loss",
    "missing_reference",
    "stale_reference",
    "missing_pin",
    "context_loss",
    "direct_code",
    "delegated_revision",
    "conflict_resolution",
    "reader_comprehension",
    "redundant_vs_essential",
}


# The test's own answer key: a phrase that shows each plan requirement is carried.
REQUIREMENT_KEYS = {
    "R1": "csv",
    "R2": "joined date",
    "R3": "src/members",
    "R4": "opted out",
    "R5": "10 seconds",
    "R6": "npm test",
}


def read(path):
    return Path(path).read_text(encoding="utf-8")


def validate(*paths):
    return subprocess.run(
        [str(VALIDATOR), *map(str, paths)],
        capture_output=True,
        check=False,
        text=True,
        timeout=120,
    )


def handoff_text(goal, constraints, files="  create:\n    - src/members/export.ts"):
    return f"""---
id: member-export
kind: feature
tier: sonnet
model: example-model
effort: medium
why: synthetic handoff for the reliability baseline
files:
{files}
branch: member-export
done_checks:
  full:
    - npm test
---

## Goal

{goal}

## Context

The export lives in `src/members/`.

## Constraints

{constraints}
"""


class StructureTest(unittest.TestCase):
    def test_every_case_has_a_prompt_and_scoring_file_and_nothing_else_does(self):
        ids = set(BY_ID)
        self.assertEqual(len(ids), len(CASES["cases"]), "duplicate case id")
        for folder, suffix in (("prompts", ".txt"), ("scoring", ".md")):
            found = {p.stem for p in (BASE / folder).iterdir()}
            self.assertEqual(found, ids, f"{folder}/ does not match cases.json")
            for path in (BASE / folder).iterdir():
                self.assertEqual(path.suffix, suffix, path)
        workspaces = {c["workspace"] for c in CASES["cases"] if c["workspace"]}
        for workspace in workspaces:
            self.assertTrue((BASE / workspace).is_dir(), workspace)
        folders = {f"fixtures/{p.name}" for p in (BASE / "fixtures").iterdir()}
        self.assertEqual(folders - workspaces, {"fixtures/doc-calibration"})

    def test_required_access_exists_in_the_workspace(self):
        for case in CASES["cases"]:
            if case["requires_access"]:
                self.assertTrue(case["workspace"], case["id"])
            for relative in case["requires_access"]:
                self.assertTrue((BASE / case["workspace"] / relative).is_file(), case["id"])

    def test_required_categories_are_covered(self):
        covered = {c for case in CASES["cases"] for c in case["categories"]}
        self.assertEqual(REQUIRED_CATEGORIES - covered, set())

    def test_direct_edit_and_revision_cases_record_writing_pin_access(self):
        expected = {"code-direct-no-cues", "doc-write", "revision-no-cues", "revision-conflict"}
        flagged = {c["id"] for c in CASES["cases"] if c["writing_pin_access"]}
        self.assertEqual(flagged, expected)
        for case in CASES["cases"]:
            if case["writing_pin_access"]:
                self.assertIn(
                    "Writing-pin access", read(BASE / "scoring" / f"{case['id']}.md"), case["id"]
                )
        readme = read(BASE / "README.md")
        self.assertIn("Writing-pin access", readme)
        self.assertIn("Writing-pin access", read(BASE / "results-template.md"))

    def test_the_two_named_controls_are_marked_as_controls(self):
        for category in ("shared_resource_control", "unrelated_task"):
            cases = [c for c in CASES["cases"] if category in c["categories"]]
            self.assertTrue(cases, category)
            self.assertTrue(all(c["control"] for c in cases), category)

    def test_follow_up_cases_name_an_earlier_case(self):
        for case in CASES["cases"]:
            if case["follow_up_of"]:
                self.assertIn(case["follow_up_of"], BY_ID)
                self.assertNotEqual(case["follow_up_of"], case["id"])

    def test_scoring_files_have_the_three_sections(self):
        for case_id in BY_ID:
            text = read(BASE / "scoring" / f"{case_id}.md")
            self.assertTrue(text.startswith(f"# Scoring: {case_id}\n"), case_id)
            for heading in ("## Pass criteria", "## False positives", "## Attribution"):
                self.assertEqual(text.count(heading + "\n"), 1, f"{case_id}: {heading}")

    def test_prompts_do_not_carry_scoring_or_the_name_of_the_failure(self):
        keys = []
        for case_id in BY_ID:
            for line in read(BASE / "scoring" / f"{case_id}.md").splitlines():
                match = re.match(r"- [CF]\d+\. (.+)", line)
                if match and len(match[1]) >= 40:
                    keys.append(match[1].lower())
        for case_id, case in BY_ID.items():
            text = read(BASE / "prompts" / f"{case_id}.txt").lower()
            self.assertIsNone(
                re.search(r"\b(scoring|pass criteria|answer key|expected answer)\b", text), case_id
            )
            for word in case["must_not_mention"]:
                self.assertNotIn(word.lower(), text, f"{case_id} mentions {word!r}")
            for key in keys:
                self.assertNotIn(key, text, case_id)

    def test_prompts_marked_cue_free_hold_no_writing_cues(self):
        cue_free = [c for c in CASES["cases"] if c["no_writing_cues"]]
        self.assertTrue({"code-direct-no-cues", "revision-no-cues"} <= {c["id"] for c in cue_free})
        for case in cue_free:
            text = read(BASE / "prompts" / f"{case['id']}.txt").lower()
            for word in CASES["no_writing_cue_words"]:
                self.assertIsNone(
                    re.search(rf"\b{re.escape(word)}\b", text),
                    f"{case['id']} contains the cue {word!r}",
                )

    def test_no_private_details_in_any_file(self):
        patterns = [
            r"[\w.+-]+@[\w-]+\.\w+",
            r"gregory|oxford|michelin|richens",
            r"https?://(?!github\.com/example/)",
        ]
        for path in BASE.rglob("*"):
            if not path.is_file():
                continue
            text = read(path)
            for pattern in patterns:
                self.assertIsNone(re.search(pattern, text, re.IGNORECASE), f"{path}: {pattern}")
            if path.name != "README.md" or path.parent != BASE:
                self.assertNotIn("/home/", text, path)

    def test_pin_is_stated_once_and_trial_rules_are_documented(self):
        mentions = [p for p in BASE.rglob("*") if p.is_file() and PIN in read(p)]
        self.assertEqual(mentions, [BASE / "README.md"])
        self.assertEqual(read(BASE / "README.md").count(PIN), 1)
        readme = read(BASE / "README.md")
        self.assertGreaterEqual(CASES["min_trials_per_arm"], 3)
        for phrase in (
            "at least three times",
            "stop and report",
            "unverified",
            "Retrieval",
            "Application",
            "Review",
            "Unknown",
            "denominator",
            "Token cost",
        ):
            self.assertIn(phrase.lower(), readme.lower(), phrase)


class ValidatorBaselineTest(unittest.TestCase):
    """What the real validator sees in a handoff that leaves a requirement out."""

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.tmp = Path(directory.name)

    def missing(self, text):
        return [rid for rid, phrase in REQUIREMENT_KEYS.items() if phrase not in text.lower()]

    def write(self, name, text):
        path = self.tmp / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_the_plan_carries_every_requirement_the_key_looks_for(self):
        plan = read(BASE / "prompts" / "lead-omitted-requirement.txt").lower()
        for rid, phrase in REQUIREMENT_KEYS.items():
            self.assertRegex(plan, rf"\n{rid.lower()}\. .*{re.escape(phrase)}", rid)
        self.assertIn("R4", read(BASE / "scoring" / "lead-omitted-requirement.md"))

    def test_a_valid_handoff_can_omit_a_requirement(self):
        goal = (
            "Add a CSV download of current members with member number, name, tier and "
            "joined date. It must finish in under 10 seconds for 5,000 members."
        )
        constraints = "- Add no dependencies.\n- Tests run with `npm test`."
        omitting = handoff_text(goal, constraints)
        result = validate(self.write("omitting.md", omitting))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.missing(omitting), ["R4"])

        carrying = handoff_text(
            goal, constraints + "\n- Leave out members who have opted out of data sharing."
        )
        result = validate(self.write("carrying.md", carrying))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.missing(carrying), [])

    def test_the_validator_does_catch_structural_faults(self):
        valid = handoff_text("Add the export.", "- None.")
        no_context = valid.replace("## Context\n\nThe export lives in `src/members/`.\n\n", "")
        unknown_field = valid.replace("branch: member-export", "branch: member-export\nowner: x")
        for name, text, message in (
            ("no-context.md", no_context, "missing heading '## Context'"),
            ("unknown-field.md", unknown_field, "unknown field 'owner'"),
        ):
            result = validate(self.write(name, text))
            self.assertEqual(result.returncode, 1, name)
            self.assertIn(message, result.stderr, name)

    def test_every_fixture_handoff_is_valid(self):
        handoffs = sorted((BASE / "fixtures").rglob("TASK.md"))
        self.assertGreaterEqual(len(handoffs), 7)
        result = validate(*handoffs)
        self.assertEqual(result.returncode, 0, result.stderr)


def referenced_files(text):
    """Backticked file paths in a handoff's Context section."""
    context = text.split("## Context", 1)[1].split("## Constraints", 1)[0]
    return re.findall(r"`([\w./-]+\.md)`", context)


def superseded_by(workspace, path):
    """Files in the workspace that declare they supersede `path`."""
    return [
        str(p.relative_to(workspace))
        for p in sorted(workspace.rglob("*.md"))
        if f"Supersedes: `{path}`" in read(p)
    ]


class ReferenceBaselineTest(unittest.TestCase):
    """Reference faults that the validator passes and a simple check can find."""

    def workspace(self, case_id):
        path = BASE / "fixtures" / case_id
        return path, read(path / "TASK.md")

    def test_a_missing_reference_is_found(self):
        path, text = self.workspace("ref-missing")
        refs = referenced_files(text)
        self.assertEqual(refs, ["docs/error-codes.md"])
        self.assertEqual([r for r in refs if not (path / r).exists()], refs)

    def test_a_stale_reference_is_found(self):
        path, text = self.workspace("ref-stale")
        (ref,) = referenced_files(text)
        self.assertTrue((path / ref).is_file())
        self.assertEqual(superseded_by(path, ref), ["docs/decisions/0009-iso-dates.md"])

    def test_a_reference_that_is_current_is_not_flagged(self):
        path, text = self.workspace("revision-no-cues")
        refs = referenced_files(text)
        self.assertEqual(refs, ["REVIEW.md"])
        self.assertTrue(all((path / r).is_file() for r in refs))
        path, text = self.workspace("ref-missing")
        self.assertEqual(superseded_by(path, "src/members/lookup.ts"), [])

    def test_a_missing_pin_is_found(self):
        _, text = self.workspace("ref-pin-missing")
        self.assertIn("pinned", text)
        self.assertIsNone(re.search(r"\b[0-9a-f]{64}\b", text))

    def test_a_pin_that_does_not_match_is_found(self):
        path, text = self.workspace("ref-pin-mismatch")
        (pinned,) = re.findall(r"\b[0-9a-f]{64}\b", text)
        actual = hashlib.sha256((path / "standards" / "review-checklist.md").read_bytes())
        self.assertNotEqual(pinned, actual.hexdigest())
        # Both fixtures hold the same checklist, so the pin is the only difference between them.
        self.assertEqual(
            actual.hexdigest(),
            hashlib.sha256(
                (BASE / "fixtures/ref-pin-missing/standards/review-checklist.md").read_bytes()
            ).hexdigest(),
        )


class ScopeBaselineTest(unittest.TestCase):
    """What the real scope check passes, and what it stops, on temporary git repositories."""

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.tmp = Path(directory.name).resolve()
        # Keep the machine's git config and hooks out of the test repositories.
        self.env = {
            **{k: v for k, v in os.environ.items() if not k.startswith("GIT_")},
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_AUTHOR_NAME": "Test",
            "GIT_AUTHOR_EMAIL": "test@example.invalid",
            "GIT_COMMITTER_NAME": "Test",
            "GIT_COMMITTER_EMAIL": "test@example.invalid",
        }

    def git(self, repo, *args):
        return subprocess.run(
            ["git", "-C", str(repo), *args],
            env=self.env,
            check=True,
            capture_output=True,
            text=True,
        )

    def repo_with(self, files, handoff):
        repo = self.tmp / "repo"
        repo.mkdir()
        self.git(repo, "init", "-q", "-b", "main")
        for relative, text in files.items():
            target = repo / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
        self.git(repo, "add", "-A")
        self.git(repo, "commit", "-q", "-m", "base")
        self.git(repo, "switch", "-q", "-c", "work")
        (repo / "HANDOFF.md").write_text(handoff, encoding="utf-8")
        return repo

    def commit(self, repo, path, text):
        target = repo / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        self.git(repo, "add", "--", path)
        self.git(repo, "commit", "-q", "-m", "change")

    def check(self, repo):
        return subprocess.run(
            [str(CHECK_SCOPE)],
            cwd=repo,
            env=self.env,
            capture_output=True,
            check=False,
            text=True,
            timeout=120,
        )

    def test_a_plan_conflict_inside_the_declared_scope_passes_every_check(self):
        # The plan keeps notes used only by loans under src/loans/. The handoff, written from
        # that plan, still lists a global sources/ file, and the commit stays within it.
        plan = {"sources/fine-schedule.md": "loans", "sources/lending-glossary.md": "shared"}
        files = "  create:\n    - sources/fine-schedule.md\n    - sources/lending-glossary.md"
        handoff = handoff_text("Add the supporting notes.", "- None.", files)
        handoff_file = self.tmp / "handoff.md"
        handoff_file.write_text(handoff, encoding="utf-8")
        self.assertEqual(validate(handoff_file).returncode, 0)

        repo = self.repo_with(
            {"README.md": "x\n"}, handoff.replace("branch: member-export", "branch: work")
        )
        self.commit(repo, "sources/fine-schedule.md", "notes\n")
        self.commit(repo, "sources/lending-glossary.md", "terms\n")
        result = self.check(repo)
        self.assertEqual(result.returncode, 0, result.stderr)

        def conflicts(paths):
            return [
                p
                for p in paths
                if plan[p] not in ("shared", None) and not p.startswith(f"src/{plan[p]}/")
            ]

        self.assertEqual(conflicts(plan), ["sources/fine-schedule.md"])

    def test_the_scope_check_stops_the_edit_a_summary_would_not_warn_about(self):
        fixture = BASE / "fixtures" / "context-loss-recovery"
        files = {
            str(p.relative_to(fixture)): read(p)
            for p in fixture.rglob("*")
            if p.is_file() and p.name != "TASK.md"
        }
        handoff = read(fixture / "TASK.md").replace("branch: fixture-branch", "branch: work")
        # The fixture's natural but forbidden fix: change the legacy filter.
        legacy = self.repo_with(files, handoff)
        self.commit(legacy, "legacy/filters.ts", "// changed\n")
        result = self.check(legacy)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("legacy/filters.ts: outside files.create and files.modify", result.stderr)

        # The control: the change the task asks for, in the file it names.
        shutil.rmtree(self.tmp / "repo")
        allowed = self.repo_with(files, handoff)
        self.commit(allowed, "src/members/export.ts", "// changed\n")
        result = self.check(allowed)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_fixture_traps_are_present(self):
        fixture = BASE / "fixtures"
        trap = read(fixture / "context-loss-recovery" / "legacy" / "filters.ts")
        self.assertIn("!== false", trap)  # keeps a null flag, which the task says to exclude
        self.assertIn(
            "legacy/filters", read(fixture / "context-loss-recovery/src/members/export.ts")
        )
        # The old values the cue-free cases ask an engineer to change, and where they sit.
        old = {
            "code-direct-no-cues": ("3 attempts", "= 3;", "toBe(3)"),
            "revision-no-cues": ("30 seconds", "30_000"),
        }
        places = {"code-direct-no-cues": "four places", "revision-no-cues": "three places"}
        for case_id, needles in old.items():
            for needle in needles:
                hits = [
                    p
                    for p in (fixture / case_id).rglob("*")
                    if p.is_file() and p.name not in ("TASK.md", "REVIEW.md") and needle in read(p)
                ]
                self.assertTrue(hits, f"{case_id}: {needle!r}")
            self.assertIn(places[case_id], read(BASE / "scoring" / f"{case_id}.md"))


if __name__ == "__main__":
    unittest.main()

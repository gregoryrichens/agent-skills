"""Tests for margaret-hamilton/scripts/dispatch-guard, the delegate_task hook."""

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from test_validate_handoff import (
    INVALID_HANDOFFS,
    OPUS,
    OPUS_OTHER_FAMILY,
    VALID_HANDOFFS,
    review_task,
)

ROOT = Path(__file__).resolve().parent.parent
GUARD = ROOT / "margaret-hamilton" / "scripts" / "dispatch-guard"
PREAMBLE = "Use the scotty skill.\n\n"


class GuardCase(unittest.TestCase):
    def run_guard(self, stdin, **env):
        environment = {k: v for k, v in os.environ.items() if k != "DISPATCH_GUARD_VALIDATOR"}
        environment.update(env)
        return subprocess.run(
            [str(GUARD)],
            input=stdin,
            env=environment,
            capture_output=True,
            check=False,
            text=True,
            timeout=120,
        )

    def dispatch(self, task, role=None, target=None, **env):
        tool_input = (
            {"task": task}
            | ({"role": role} if role else {})
            | ({"target": target} if target else {})
        )
        payload = {"tool_name": "mcp__t3-code__delegate_task", "tool_input": tool_input}
        return self.run_guard(json.dumps(payload), **env)

    def review(self, task=None, **kwargs):
        kwargs = {"role": "review", "target": OPUS} | kwargs
        return self.dispatch(review_task() if task is None else task, **kwargs)

    def assert_blocked(self, result, reason):
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn(reason, result.stderr)


class DispatchGuardTest(GuardCase):
    def test_valid_handoff_with_preamble_is_allowed(self):
        result = self.dispatch(PREAMBLE + VALID_HANDOFFS["feature"])
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_invalid_handoff_is_blocked_with_the_validators_error(self):
        result = self.dispatch(PREAMBLE + INVALID_HANDOFFS["no-files"])
        self.assert_blocked(result, "files.create and files.modify are both empty")

    def test_task_without_a_handoff_is_blocked(self):
        self.assert_blocked(self.dispatch("Fix the login bug."), "no frontmatter")

    def test_engineer_dispatch_with_a_role_and_target_is_allowed(self):
        sonnet = OPUS | {"model": "claude-sonnet-5-5"}
        result = self.dispatch(
            PREAMBLE + VALID_HANDOFFS["feature"], role="implementation", target=sonnet
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_valid_review_dispatch_is_allowed(self):
        for target in (OPUS, OPUS_OTHER_FAMILY):
            with self.subTest(target=target):
                result = self.review(target=target)
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_review_dispatch_that_is_not_a_valid_review_is_blocked(self):
        sonnet = OPUS | {"model": "claude-sonnet-5-5"}
        blocked = {
            "no target": (
                self.dispatch(review_task(), role="review"),
                "review dispatch has no target",
            ),
            "sonnet target": (self.review(target=sonnet), "is not in the Opus tier"),
            "no role": (self.dispatch(review_task(), target=OPUS), "role must be review"),
            "handoff as a review": (
                self.review("Use the code-reviewer skill.\n\n" + VALID_HANDOFFS["feature"]),
                "engineer handoff, not a review request",
            ),
            "handoff with the review role": (
                self.review(PREAMBLE + VALID_HANDOFFS["feature"]),
                "engineer handoff, not a review request",
            ),
            "no head SHA": (self.review(review_task(head="HEAD")), "'Head:' line"),
        }
        for name, (result, reason) in blocked.items():
            with self.subTest(name):
                self.assert_blocked(result, reason)

    def test_missing_validator_is_blocked(self):
        result = self.dispatch(VALID_HANDOFFS["feature"], DISPATCH_GUARD_VALIDATOR="/nonexistent")
        self.assert_blocked(result, "missing or not executable: /nonexistent")

    def test_validator_that_is_not_executable_is_blocked(self):
        with tempfile.NamedTemporaryFile() as file:
            result = self.dispatch(VALID_HANDOFFS["feature"], DISPATCH_GUARD_VALIDATOR=file.name)
        self.assert_blocked(result, "missing or not executable")

    def test_any_nonzero_validator_exit_is_blocked(self):
        for code in (1, 2, 3, 127):
            with self.subTest(code=code), tempfile.TemporaryDirectory() as directory:
                validator = Path(directory) / "validator"
                validator.write_text(f"#!/bin/sh\ncat >/dev/null\necho boom >&2\nexit {code}\n")
                validator.chmod(0o755)
                result = self.dispatch("anything", DISPATCH_GUARD_VALIDATOR=str(validator))
                self.assert_blocked(result, f"(exit {code})")
                self.assertIn("boom", result.stderr)

    def test_stderr_from_a_passing_validator_does_not_block(self):
        with tempfile.TemporaryDirectory() as directory:
            validator = Path(directory) / "validator"
            validator.write_text("#!/bin/sh\ncat >/dev/null\necho 'Installed 6 packages' >&2\n")
            validator.chmod(0o755)
            result = self.dispatch("anything", DISPATCH_GUARD_VALIDATOR=str(validator))
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_missing_jq_is_blocked(self):
        with tempfile.TemporaryDirectory() as directory:
            # A PATH that can find bash, for the shebang, and nothing else.
            bash = subprocess.check_output(["sh", "-c", "command -v bash"], text=True).strip()
            os.symlink(bash, Path(directory) / "bash")
            result = self.dispatch(VALID_HANDOFFS["feature"], PATH=directory)
        self.assert_blocked(result, "jq is not installed")

    def test_stdin_that_is_not_json_is_blocked(self):
        for stdin in ("not json\n", "", "{} {}"):
            with self.subTest(stdin=stdin):
                self.assert_blocked(self.run_guard(stdin), "not a single JSON document")

    def test_missing_or_unusable_task_is_blocked(self):
        payloads = (
            {},
            [],
            {"tool_input": {}},
            {"tool_input": "text"},
            {"tool_input": {"task": None}},
            {"tool_input": {"task": 7}},
            {"tool_input": {"task": ""}},
            {"tool_input": {"task": " \n "}},
        )
        for payload in payloads:
            with self.subTest(payload=payload):
                result = self.run_guard(json.dumps(payload))
                self.assert_blocked(result, "tool_input.task is missing, empty or not a string")


class ReviewScenarioDispatchTest(GuardCase):
    """The dispatches that each evaluation in references/evaluation.md expects, in order. The guard must
    allow every one of them. Sending the notification and the other steps are judgment, so they are
    only evaluated there."""

    FIRST, SECOND, THIRD = "1" * 40, "2" * 40, "3" * 40

    def assert_allowed(self, *dispatches):
        for result in dispatches:
            self.assertEqual(result.returncode, 0, result.stderr)

    def revision(self):
        return self.dispatch(PREAMBLE + VALID_HANDOFFS["revision"], role="implementation")

    def test_clean_pass_and_advisory_each_need_one_review(self):
        self.assert_allowed(self.review(review_task(head=self.FIRST)))

    def test_blockers_lead_to_a_revision_and_a_fresh_review_of_the_new_head(self):
        prior = f"1. `src/report/cli.py:12` drops the flag. Accepted. Fixed in {self.SECOND[:7]}."
        self.assert_allowed(
            self.review(review_task(head=self.FIRST)),
            self.revision(),
            self.review(review_task(head=self.SECOND, prior=prior)),
        )

    def test_a_dispute_leads_to_no_dispatch_until_the_owner_decides_then_a_fresh_review(self):
        prior = "1. Disputed: `cli.py:3`. The owner decided the finding stands."
        self.assert_allowed(
            self.review(review_task(head=self.FIRST)),
            self.review(review_task(head=self.SECOND, prior=prior)),
        )

    def test_a_scope_change_needs_a_full_review_request(self):
        outcome = "Full review: the revision changed the design and touches files outside the first handoff."
        self.assert_allowed(
            self.review(review_task(head=self.SECOND, outcome=outcome, prior="1. See thread."))
        )

    def test_a_push_during_review_gets_a_new_review_for_the_new_head(self):
        self.assert_allowed(
            self.review(review_task(head=self.FIRST)),
            self.review(
                review_task(
                    head=self.THIRD, prior="None. The earlier review was cancelled: the head moved."
                )
            ),
        )


if __name__ == "__main__":
    unittest.main()

"""Tests for margaret-hamilton/scripts/dispatch-guard, the delegate_task hook."""

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from test_validate_handoff import INVALID_HANDOFFS, OPUS, VALID_HANDOFFS, review

ROOT = Path(__file__).resolve().parent.parent
GUARD = ROOT / "margaret-hamilton" / "scripts" / "dispatch-guard"
PREAMBLE = "Use the scotty skill.\n\n"


class DispatchGuardTest(unittest.TestCase):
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

    def assert_blocked(self, result, reason):
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn(reason, result.stderr)

    def test_valid_handoff_with_preamble_is_allowed(self):
        result = self.dispatch(PREAMBLE + VALID_HANDOFFS["feature"])
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_invalid_handoff_is_blocked_with_the_validators_error(self):
        result = self.dispatch(PREAMBLE + INVALID_HANDOFFS["no-files"])
        self.assert_blocked(result, "files.create and files.modify are both empty")

    def test_task_without_a_handoff_is_blocked(self):
        self.assert_blocked(self.dispatch("Fix the login bug."), "no frontmatter")

    def test_review_to_an_opus_reviewer_is_allowed(self):
        result = self.dispatch(review(), role="review", target=OPUS)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_review_with_the_wrong_role_or_model_is_blocked(self):
        sonnet = OPUS | {"model": "claude-sonnet-5-5"}
        self.assert_blocked(
            self.dispatch(review(), role="implementation", target=OPUS), "role review"
        )
        self.assert_blocked(self.dispatch(review(), role="review", target=sonnet), "Opus target")

    def test_engineer_handoff_cannot_be_sent_as_a_review(self):
        result = self.dispatch(PREAMBLE + VALID_HANDOFFS["feature"], role="review", target=OPUS)
        self.assert_blocked(result, "role review is only for a handoff with kind review")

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


if __name__ == "__main__":
    unittest.main()

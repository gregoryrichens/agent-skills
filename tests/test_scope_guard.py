"""Tests for scotty/scripts/scope-guard, the file-edit hook."""

import ast
import functools
import itertools
import json
import os
import re
import shutil
import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GUARD = ROOT / "scotty" / "scripts" / "scope-guard"
SKILL = ROOT / "scotty" / "SKILL.md"
VALIDATOR = ROOT / "margaret-hamilton" / "scripts" / "validate-handoff"
NO_HANDOFF = "Save your handoff as HANDOFF.md before editing anything."
FIXTURE = """\
---
id: scope-guard-fixture
kind: feature
tier: sonnet
model: Claude Sonnet 5.5
effort: medium
why: fixture for the scope-guard tests
files:
  modify:
    - src/
  do_not_touch:
    - LICENSE
    - vendor/
    - migrations
    - config/*.yaml
    - "**/*.lock"
branch: scope-guard-fixture
done_checks:
  full:
    - "true"
---

## Goal

A handoff with one do_not_touch entry of each shape: a file, a directory with and without a trailing slash, and two globs.

## Context

Used by tests/test_scope_guard.py.

## Constraints

- None.
"""


class WorktreeTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.tmp = Path(directory.name).resolve()
        self.root = self.tmp / "repo"
        self.root.mkdir()
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        (self.root / "src").mkdir()
        self.handoff = self.root / "HANDOFF.md"
        self.handoff.write_text(FIXTURE, encoding="utf-8")

    def run_guard(self, stdin):
        return subprocess.run(
            [str(GUARD)], input=stdin, capture_output=True, text=True, timeout=120,
        )

    def edit(self, path, tool="Edit", key="file_path", cwd=None):
        payload = {"cwd": str(cwd or self.root), "tool_name": tool, "tool_input": {key: str(path)}}
        return self.run_guard(json.dumps(payload))

    def assert_allowed(self, result):
        self.assertEqual(result.returncode, 0, result.stderr)

    def assert_blocked(self, result, reason):
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn(reason, result.stderr)


class NoHandoffTest(WorktreeTest):
    def setUp(self):
        super().setUp()
        self.handoff.unlink()

    def test_handoff_itself_is_allowed(self):
        self.assert_allowed(self.edit(self.handoff, tool="Write"))

    def test_other_edit_is_blocked(self):
        self.assert_blocked(self.edit(self.root / "src" / "app.py"), NO_HANDOFF)

    def test_edit_outside_the_worktree_is_blocked(self):
        self.assert_blocked(self.edit(self.tmp / "elsewhere.txt"), NO_HANDOFF)

    def test_handoff_in_a_subdirectory_is_not_the_handoff(self):
        self.assert_blocked(self.edit(self.root / "src" / "HANDOFF.md"), NO_HANDOFF)

    def test_root_is_found_from_a_subdirectory(self):
        self.assert_blocked(self.edit("app.py", cwd=self.root / "src"), NO_HANDOFF)
        self.assert_allowed(self.edit("../HANDOFF.md", cwd=self.root / "src"))


class DoNotTouchTest(WorktreeTest):
    def assert_matches(self, path, entry):
        self.assert_blocked(self.edit(self.root / path), f"matches the do_not_touch entry '{entry}'")

    def test_file(self):
        self.assert_matches("LICENSE", "LICENSE")

    def test_directory(self):
        self.assert_matches("vendor/lib/a.py", "vendor/")

    def test_directory_without_a_trailing_slash(self):
        self.assert_matches("migrations/0001.sql", "migrations")

    def test_glob(self):
        self.assert_matches("config/prod.yaml", "config/*.yaml")

    def test_recursive_glob(self):
        self.assert_matches("yarn.lock", "**/*.lock")
        self.assert_matches("a/b/uv.lock", "**/*.lock")

    def test_message_names_the_file(self):
        self.assert_blocked(self.edit(self.root / "vendor" / "a.py"), "vendor/a.py")

    def test_every_tool_in_the_matcher(self):
        for tool in ("Write", "Edit", "MultiEdit"):
            with self.subTest(tool=tool):
                self.assert_blocked(self.edit(self.root / "LICENSE", tool=tool), "'LICENSE'")

    def test_notebook_path(self):
        result = self.edit(self.root / "vendor" / "a.ipynb", tool="NotebookEdit", key="notebook_path")
        self.assert_blocked(result, "'vendor/'")

    def test_relative_target(self):
        self.assert_blocked(self.edit("LICENSE"), "'LICENSE'")
        self.assert_blocked(self.edit("../LICENSE", cwd=self.root / "src"), "'LICENSE'")

    def test_dot_dot_in_target(self):
        self.assert_blocked(self.edit(f"{self.root}/src/../LICENSE"), "'LICENSE'")
        self.assert_blocked(self.edit(f"{self.root}/missing/../LICENSE"), "'LICENSE'")

    def test_symlink_to_a_protected_file(self):
        (self.root / "LICENSE").write_text("MIT\n")
        os.symlink(self.root / "LICENSE", self.root / "src" / "link")
        self.assert_blocked(self.edit(self.root / "src" / "link"), "'LICENSE'")

    def test_symlink_to_a_protected_directory(self):
        (self.root / "vendor").mkdir()
        os.symlink(self.root / "vendor", self.root / "src" / "deps")
        self.assert_blocked(self.edit(self.root / "src" / "deps" / "new.py"), "'vendor/'")

    def test_protected_name_that_is_a_symlink_out_of_the_worktree(self):
        os.symlink(self.tmp / "outside", self.root / "LICENSE")
        self.assert_blocked(self.edit(self.root / "LICENSE"), "'LICENSE'")

    def test_path_through_a_symlink_to_the_worktree(self):
        os.symlink(self.root, self.tmp / "alias")
        self.assert_blocked(self.edit(self.tmp / "alias" / "LICENSE"), "'LICENSE'")

    def test_handoff_that_is_a_symlink_is_not_exempt(self):
        (self.root / "LICENSE").write_text("MIT\n")
        text = self.handoff.read_text()
        (self.root / "vendor").mkdir()
        (self.root / "vendor" / "handoff.md").write_text(text)
        self.handoff.unlink()
        os.symlink(self.root / "vendor" / "handoff.md", self.handoff)
        self.assert_blocked(self.edit(self.handoff), "'vendor/'")


class AllowedTest(WorktreeTest):
    def test_allowed_file(self):
        self.assert_allowed(self.edit(self.root / "src" / "app.py"))

    def test_file_outside_create_and_modify_is_left_to_check_scope(self):
        self.assert_allowed(self.edit(self.root / "unlisted.txt"))

    def test_path_outside_the_worktree(self):
        self.assert_allowed(self.edit(self.tmp / "LICENSE"))
        self.assert_allowed(self.edit(self.tmp / "repo-other" / "vendor" / "a.py"))

    def test_name_that_only_starts_like_an_entry(self):
        self.assert_allowed(self.edit(self.root / "LICENSE.old"))
        self.assert_allowed(self.edit(self.root / "vendored" / "a.py"))

    def test_glob_does_not_cross_a_slash(self):
        self.assert_allowed(self.edit(self.root / "config" / "nested" / "prod.yaml"))

    def test_entries_are_relative_to_the_root(self):
        self.assert_allowed(self.edit(self.root / "src" / "LICENSE"))

    def test_handoff_itself(self):
        self.assert_allowed(self.edit(self.handoff))

    def test_no_do_not_touch(self):
        self.handoff.write_text("---\nfiles:\n  modify: [src/]\n---\n")
        self.assert_allowed(self.edit(self.root / "LICENSE"))

    def test_preamble_before_the_frontmatter(self):
        self.handoff.write_text("Use the scotty skill.\n\n" + FIXTURE)
        self.assert_blocked(self.edit(self.root / "LICENSE"), "'LICENSE'")
        self.assert_allowed(self.edit(self.root / "src" / "app.py"))


class FailClosedTest(WorktreeTest):
    def test_bad_json(self):
        for stdin in ("not json\n", "", "{} {}"):
            with self.subTest(stdin=stdin):
                self.assert_blocked(self.run_guard(stdin), "not a single JSON document")

    def test_unusable_hook_input(self):
        cwd = str(self.root)
        payloads = (
            [], {}, {"cwd": cwd}, {"cwd": cwd, "tool_input": "text"}, {"cwd": cwd, "tool_input": {}},
            {"cwd": cwd, "tool_input": {"file_path": 7}}, {"cwd": cwd, "tool_input": {"file_path": ""}},
            {"tool_input": {"file_path": "a"}}, {"cwd": None, "tool_input": {"file_path": "a"}},
            {"cwd": "relative", "tool_input": {"file_path": "a"}},
            {"cwd": cwd, "tool_input": {"file_path": "a\0b"}},
        )
        for payload in payloads:
            with self.subTest(payload=payload):
                self.assert_blocked(self.run_guard(json.dumps(payload)), "Edit blocked")

    def test_no_git_root(self):
        outside = self.tmp / "not-a-repo"
        outside.mkdir()
        self.assert_blocked(self.edit(outside / "a.py", cwd=outside), "is not inside a git worktree")

    def test_cwd_that_does_not_exist(self):
        self.assert_blocked(self.edit("a.py", cwd=self.tmp / "gone"), "is not inside a git worktree")

    def test_corrupt_handoff(self):
        contents = (
            "", "no frontmatter\n", "---\nnever closed\n", "---\nfiles: [unclosed\n---\n",
            "---\n- a list\n---\n", "---\nfiles: nope\n---\n",
            "---\nfiles:\n  do_not_touch: LICENSE\n---\n",
            "---\nfiles:\n  do_not_touch: [7]\n---\n",
            "---\nfiles:\n  do_not_touch: [/LICENSE]\n---\n",
            "---\nfiles:\n  do_not_touch: [../LICENSE]\n---\n",
            "---\nfiles:\n  do_not_touch: ['.']\n---\n",
            # A repeated key would otherwise replace the real list with the last one.
            "---\nfiles:\n  do_not_touch: [LICENSE]\n  do_not_touch: []\n---\n",
        )
        for content in contents:
            with self.subTest(content=content):
                self.handoff.write_text(content)
                self.assert_blocked(self.edit(self.root / "src" / "app.py"), "HANDOFF.md")

    def test_handoff_that_is_not_utf8(self):
        self.handoff.write_bytes(b"---\n\xff\xfe\n---\n")
        self.assert_blocked(self.edit(self.root / "src" / "app.py"), "can't read")

    def test_handoff_that_is_a_directory(self):
        self.handoff.unlink()
        self.handoff.mkdir()
        self.assert_blocked(self.edit(self.root / "src" / "app.py"), "can't read")

    def test_dangling_handoff_symlink(self):
        self.handoff.unlink()
        os.symlink(self.tmp / "gone", self.handoff)
        self.assert_blocked(self.edit(self.root / "src" / "app.py"), "can't read")

    def test_corrupt_handoff_can_still_be_rewritten(self):
        self.handoff.write_text("garbage")
        self.assert_allowed(self.edit(self.handoff, tool="Write"))


class HookCommandTest(WorktreeTest):
    """The command declared in scotty/SKILL.md, which covers what the script can't."""

    def setUp(self):
        super().setUp()
        frontmatter = SKILL.read_text(encoding="utf-8").split("---")[1]
        block = re.search(r"command: \|\n((?:(?: {12}.*)?\n)+)", frontmatter)
        self.command = textwrap.dedent(block[1])
        self.bin = self.tmp / "bin"
        self.bin.mkdir()

    def run_hook(self, skill_dir, path, uv=True):
        environment = {**os.environ, "CLAUDE_PLUGIN_ROOT": str(skill_dir)}
        if not uv:
            os.symlink(shutil.which("git"), self.bin / "git")
            environment["PATH"] = str(self.bin)
        payload = {"cwd": str(self.root), "tool_input": {"file_path": str(self.root / path)}}
        return subprocess.run(
            ["/bin/sh", "-c", self.command], input=json.dumps(payload), env=environment,
            capture_output=True, text=True, timeout=120,
        )

    def test_allows(self):
        self.assert_allowed(self.run_hook(ROOT / "scotty", "src/app.py"))

    def test_blocks(self):
        self.assert_blocked(self.run_hook(ROOT / "scotty", "LICENSE"), "'LICENSE'")

    def test_missing_guard(self):
        self.assert_blocked(self.run_hook(self.tmp, "src/app.py"), "scope-guard is missing or not executable")

    def test_guard_that_is_not_executable(self):
        (self.tmp / "scripts").mkdir()
        (self.tmp / "scripts" / "scope-guard").write_text("")
        self.assert_blocked(self.run_hook(self.tmp, "src/app.py"), "scope-guard is missing or not executable")

    def test_missing_uv(self):
        self.assert_blocked(self.run_hook(ROOT / "scotty", "src/app.py", uv=False), "uv is not installed")

    def test_any_nonzero_guard_exit_blocks(self):
        (self.tmp / "scripts").mkdir()
        guard = self.tmp / "scripts" / "scope-guard"
        for code in (1, 3, 127):
            with self.subTest(code=code):
                guard.write_text(f"#!/bin/sh\nexit {code}\n")
                guard.chmod(0o755)
                self.assertEqual(self.run_hook(self.tmp, "src/app.py").returncode, 2)


def functions_from(path, names):
    """Compile the named top-level functions of a script, without its imports of yaml."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    tree.body = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names]
    namespace = {"re": re, "functools": functools}
    exec(compile(tree, str(path), "exec"), namespace)
    return namespace


class ParityTest(unittest.TestCase):
    """scope-guard's path matching against validate-handoff's, which it must not drift from."""

    def test_matching_agrees_with_validate_handoff(self):
        theirs = functions_from(VALIDATOR, {"segments", "pattern_for", "names_intersect", "patterns_intersect"})
        ours = functions_from(GUARD, {"segments", "pattern_for", "name_matches", "parts_match", "matches"})
        parts = ["a", "ab", "b.py", "*", "?", "a*", "*.py", "?b", "**"]
        entries = ["/".join(p) for n in (1, 2, 3) for p in itertools.product(parts, repeat=n)]
        entries += [entry + "/" for entry in entries[:90]] + ["./a", "a//b.py"]
        names = ["a", "ab", "b.py", "bb", "x", ".env"]
        paths = ["/".join(p) for n in (1, 2, 3) for p in itertools.product(names, repeat=n)]
        for entry in entries:
            pattern = theirs["pattern_for"](entry)
            for path in paths:
                expected = theirs["patterns_intersect"](pattern, tuple(theirs["segments"](path)))
                if ours["matches"](entry, path) != expected:
                    self.fail(f"matches({entry!r}, {path!r}) is {not expected}; validate-handoff says {expected}")

    def test_path_problem_agrees_with_validate_handoff(self):
        theirs = functions_from(VALIDATOR, {"segments", "path_problem"})
        ours = functions_from(GUARD, {"segments", "path_problem"})
        for path in ["a", "a/b/", "/a", "~/a", "\\a", "C:/a", "c:\\a", "../a", "a/../b", "a\\..\\b", ".", "./", "a..b"]:
            self.assertEqual(ours["path_problem"](path), theirs["path_problem"](path), path)


if __name__ == "__main__":
    unittest.main()

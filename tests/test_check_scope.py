"""Tests for scotty/scripts/check-scope, run against temporary git repos."""

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHECK = ROOT / "scotty" / "scripts" / "check-scope"
FIXTURE = """\
---
id: check-scope-fixture
kind: feature
tier: sonnet
model: Claude Sonnet 5.5
effort: medium
why: fixture for the check-scope tests
files:
  create:
    - src/new/
    - docs/*.md
  modify:
    - src/app.py
  do_not_touch:
    - LICENSE
    - vendor/
    - "**/*.lock"
branch: feature
base: trunk
done_checks:
  full:
    - "true"
---

## Goal

A handoff with a file, a directory and a glob in scope, and the same three shapes out of bounds.

## Context

Used by tests/test_check_scope.py, which builds a git repo around it.

## Constraints

- None.
"""


class CheckScopeTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.tmp = Path(directory.name).resolve()
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        # Keep the machine's git config and hooks out of the test repos.
        self.env = {
            **{k: v for k, v in os.environ.items() if not k.startswith("GIT_")},
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_AUTHOR_NAME": "Test",
            "GIT_AUTHOR_EMAIL": "test@example.invalid",
            "GIT_COMMITTER_NAME": "Test",
            "GIT_COMMITTER_EMAIL": "test@example.invalid",
        }
        self.git("init", "-q", "-b", "trunk")
        for path in ("LICENSE", "README.md", "src/app.py", "vendor/lib.py"):
            self.write(path, f"{path}\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "base")
        self.git("switch", "-q", "-c", "feature")
        self.write("HANDOFF.md", FIXTURE)

    def git(self, *args):
        return subprocess.run(
            ["git", "-C", str(self.repo), *args],
            env=self.env,
            check=True,
            capture_output=True,
            text=True,
        ).stdout

    def write(self, path, text="changed\n"):
        file = self.repo / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8")

    def commit(self, *paths):
        for path in paths:
            self.write(path)
        self.git("add", "--", *paths)
        self.git("commit", "-q", "-m", "change")

    def check(self, *args, cwd=None):
        return subprocess.run(
            [str(CHECK), *args],
            cwd=cwd or self.repo,
            env=self.env,
            capture_output=True,
            check=False,
            text=True,
            timeout=120,
        )

    def assert_passes(self, result):
        self.assertEqual(result.returncode, 0, result.stderr)

    def assert_fails(self, result, *reasons):
        self.assertEqual(result.returncode, 1, result.stderr)
        for reason in reasons:
            self.assertIn(reason, result.stderr)


class ScopeTest(CheckScopeTest):
    def test_in_scope(self):
        self.commit("src/app.py", "src/new/deep/module.py", "docs/guide.md")
        self.assert_passes(self.check())

    def test_no_commits_on_the_branch(self):
        self.assert_passes(self.check())

    def test_do_not_touch_file(self):
        self.commit("LICENSE")
        self.assert_fails(self.check(), "LICENSE: matches the do_not_touch entry 'LICENSE'")

    def test_do_not_touch_directory(self):
        self.commit("vendor/lib.py")
        self.assert_fails(self.check(), "vendor/lib.py: matches the do_not_touch entry 'vendor/'")

    def test_do_not_touch_wins_over_create(self):
        self.commit("src/new/uv.lock")
        self.assert_fails(
            self.check(), "src/new/uv.lock: matches the do_not_touch entry '**/*.lock'"
        )

    def test_out_of_scope_file(self):
        self.commit("README.md")
        self.assert_fails(self.check(), "README.md: outside files.create and files.modify")

    def test_glob_does_not_cross_a_slash(self):
        self.commit("docs/nested/guide.md")
        self.assert_fails(self.check(), "docs/nested/guide.md: outside")

    def test_every_offending_file_is_listed(self):
        self.commit("src/app.py", "LICENSE", "README.md", "other.txt")
        result = self.check()
        self.assert_fails(result, "LICENSE:", "README.md:", "other.txt:")
        self.assertNotIn("src/app.py", result.stderr)

    def test_an_earlier_commit_still_counts(self):
        self.commit("LICENSE")
        self.commit("src/app.py")
        self.assert_fails(self.check(), "LICENSE:")

    def test_deleted_file(self):
        self.git("rm", "-q", "README.md")
        self.git("commit", "-q", "-m", "delete")
        self.assert_fails(self.check(), "README.md: outside")

    def test_file_moved_out_of_a_protected_directory(self):
        (self.repo / "src" / "new").mkdir()
        self.git("mv", "vendor/lib.py", "src/new/lib.py")
        self.git("commit", "-q", "-m", "move")
        self.assert_fails(self.check(), "vendor/lib.py: matches the do_not_touch entry 'vendor/'")

    def test_unusual_file_name(self):
        self.commit("naïve file.txt")
        self.assert_fails(self.check(), "naïve file.txt: outside")

    def test_run_from_a_subdirectory(self):
        self.commit("README.md")
        self.assert_fails(self.check(cwd=self.repo / "src"), "README.md: outside")


class HandoffTrackedTest(CheckScopeTest):
    COMMITTED = "touches HANDOFF.md, which must never be pushed"

    def commit_handoff(self):
        self.git("add", "HANDOFF.md")
        self.git("commit", "-q", "-m", "oops")

    def test_committed(self):
        self.commit_handoff()
        self.assert_fails(self.check(), self.COMMITTED, "oops")

    def test_committed_and_removed_in_a_later_commit(self):
        # The push would still publish the first commit, though the net diff has no HANDOFF.md.
        self.commit_handoff()
        self.git("rm", "-q", "HANDOFF.md")
        self.git("commit", "-q", "-m", "remove it again")
        self.write("HANDOFF.md", FIXTURE)
        self.assert_fails(self.check(), self.COMMITTED, "oops")

    def test_committed_on_a_branch_that_was_merged(self):
        self.git("switch", "-q", "-c", "side")
        self.commit_handoff()
        self.git("rm", "-q", "HANDOFF.md")
        self.git("commit", "-q", "-m", "remove it again")
        self.git("switch", "-q", "feature")
        self.commit("src/app.py")
        self.git("merge", "-q", "--no-ff", "-m", "merge side", "side")
        self.write("HANDOFF.md", FIXTURE)
        self.assert_fails(self.check(), self.COMMITTED, "oops")

    def test_staged(self):
        self.git("add", "HANDOFF.md")
        self.assert_fails(self.check(), "HANDOFF.md is staged")

    def test_unstaged_but_still_in_head(self):
        self.commit_handoff()
        self.git("rm", "-q", "--cached", "HANDOFF.md")
        self.assert_fails(self.check(), self.COMMITTED)


class BaseTest(CheckScopeTest):
    def test_commits_on_the_base_since_branching_are_ignored(self):
        self.commit("src/app.py")
        self.git("switch", "-q", "trunk")
        self.commit("README.md")
        self.git("switch", "-q", "feature")
        self.assert_passes(self.check())

    def test_origin_is_preferred_to_the_local_branch(self):
        # origin/trunk is ahead of a stale local trunk, and the branch starts from it.
        stale = self.git("rev-parse", "trunk").strip()
        self.commit("README.md")
        self.git("update-ref", "refs/remotes/origin/trunk", "HEAD")
        self.assertEqual(self.git("rev-parse", "trunk").strip(), stale)
        self.commit("src/app.py")
        self.assert_passes(self.check())

    def test_base_defaults_to_main(self):
        self.git("branch", "main", "trunk")
        self.write("HANDOFF.md", FIXTURE.replace("base: trunk\n", ""))
        self.commit("README.md")
        self.assert_fails(self.check(), "README.md: outside")

    def test_base_not_found(self):
        self.write("HANDOFF.md", FIXTURE.replace("base: trunk", "base: nowhere"))
        self.assert_fails(self.check(), "base 'nowhere' not found")


class RevisionTest(CheckScopeTest):
    """With `pr` in the handoff, only the commits made since origin/<branch> are checked."""

    def setUp(self):
        super().setUp()
        # The original PR's work, already pushed. It is all out of bounds for the revision.
        self.commit("vendor/pr.py", "pr-only.txt")
        self.git("update-ref", "refs/remotes/origin/feature", "HEAD")
        self.git("update-ref", "refs/remotes/origin/trunk", "trunk")
        self.revision = FIXTURE.replace(
            "base: trunk\n", "base: trunk\npr: https://github.com/example/example/pull/1\n"
        )
        self.write("HANDOFF.md", self.revision)

    def advance_base(self, *paths):
        """Commit the paths on origin/trunk, leaving the local trunk stale."""
        self.git("switch", "-q", "--detach", "origin/trunk")
        self.commit(*paths)
        self.git("update-ref", "refs/remotes/origin/trunk", "HEAD")
        self.git("switch", "-q", "feature")

    def merge_base_in(self):
        self.git("merge", "-q", "--no-ff", "-m", "merge base", "origin/trunk")

    def test_the_same_branch_fails_without_pr(self):
        self.write("HANDOFF.md", FIXTURE)
        self.commit("src/app.py")
        self.assert_fails(
            self.check(),
            "vendor/pr.py: matches the do_not_touch entry 'vendor/'",
            "pr-only.txt: outside",
        )

    def test_no_commits_since_the_remote_head(self):
        self.assert_passes(self.check())

    def test_only_allowed_files(self):
        self.commit("src/app.py", "src/new/module.py")
        self.assert_passes(self.check())

    def test_protected_file(self):
        self.write("vendor/pr.py", "edited by the revision\n")
        self.git("commit", "-q", "-m", "change", "--", "vendor/pr.py")
        self.assert_fails(self.check(), "vendor/pr.py: matches the do_not_touch entry 'vendor/'")

    def test_out_of_scope_file(self):
        self.commit("README.md")
        self.assert_fails(self.check(), "README.md: outside files.create and files.modify")

    def test_an_earlier_commit_of_the_revision_counts(self):
        self.commit("LICENSE")
        self.commit("src/app.py")
        self.assert_fails(self.check(), "LICENSE:")

    def test_a_reverted_edit_still_counts(self):
        self.commit("LICENSE")
        self.git("revert", "--no-edit", "HEAD")
        self.assert_fails(self.check(), "LICENSE:")

    def test_file_moved_out_of_a_protected_directory(self):
        (self.repo / "src" / "new").mkdir(parents=True)
        self.git("mv", "vendor/pr.py", "src/new/pr.py")
        self.git("commit", "-q", "-m", "move")
        self.assert_fails(self.check(), "vendor/pr.py: matches the do_not_touch entry 'vendor/'")

    def test_unusual_file_name(self):
        self.commit("naïve file.txt")
        self.assert_fails(self.check(), "naïve file.txt: outside")

    def test_changes_from_merging_the_base_do_not_count(self):
        self.advance_base("LICENSE", "base-only.txt")
        self.merge_base_in()
        self.assert_passes(self.check())

    def test_own_commits_around_a_base_merge_count(self):
        self.commit("before.txt")
        self.advance_base("base-only.txt")
        self.merge_base_in()
        self.commit("after.txt")
        result = self.check()
        self.assert_fails(result, "before.txt: outside", "after.txt: outside")
        self.assertNotIn("base-only.txt", result.stderr)
        self.assertNotIn("pr-only.txt", result.stderr)

    def test_commits_from_merging_another_branch_count(self):
        self.git("switch", "-q", "-c", "side")
        self.commit("LICENSE")
        self.git("switch", "-q", "feature")
        self.git("merge", "-q", "--no-ff", "-m", "merge side", "side")
        self.assert_fails(self.check(), "LICENSE:")

    def test_local_base_is_used_without_origin(self):
        self.git("update-ref", "-d", "refs/remotes/origin/trunk")
        self.git("switch", "-q", "trunk")
        self.commit("base-only.txt")
        self.git("switch", "-q", "feature")
        self.git("merge", "-q", "--no-ff", "-m", "merge base", "trunk")
        self.assert_passes(self.check())

    def test_remote_branch_missing(self):
        self.git("update-ref", "-d", "refs/remotes/origin/feature")
        self.assert_fails(self.check(), "origin/feature not found", "git fetch origin")

    def test_local_branch_is_not_a_substitute_for_the_remote_one(self):
        self.git("update-ref", "-d", "refs/remotes/origin/feature")
        self.git("branch", "origin/feature", "HEAD")
        self.assert_fails(self.check(), "origin/feature not found")

    def test_branch_missing_from_the_handoff(self):
        self.write("HANDOFF.md", self.revision.replace("branch: feature\n", ""))
        self.assert_fails(self.check(), "branch must be a non-blank string")

    def test_blank_pr(self):
        self.write("HANDOFF.md", FIXTURE.replace("base: trunk\n", "base: trunk\npr:\n"))
        self.assert_fails(self.check(), "pr must be a non-blank string")

    def test_handoff_tracked(self):
        self.git("add", "HANDOFF.md")
        self.git("commit", "-q", "-m", "oops")
        self.assert_fails(self.check(), "touches HANDOFF.md, which must never be pushed")


class WarningTest(CheckScopeTest):
    def test_clean_tree_apart_from_the_handoff(self):
        self.commit("src/app.py")
        result = self.check()
        self.assert_passes(result)
        self.assertNotIn("warning", result.stderr)

    def test_modified_file(self):
        self.write("src/app.py")
        result = self.check()
        self.assert_passes(result)
        self.assertIn("warning: uncommitted changes", result.stderr)
        self.assertIn("src/app.py", result.stderr)

    def test_untracked_file(self):
        self.write("stray.txt")
        result = self.check()
        self.assert_passes(result)
        self.assertIn("stray.txt", result.stderr)


class CannotRunTest(CheckScopeTest):
    def test_arguments_are_a_usage_error(self):
        result = self.check("--help")
        self.assertEqual(result.returncode, 2)
        self.assertIn("usage:", result.stderr)

    def test_missing_handoff(self):
        (self.repo / "HANDOFF.md").unlink()
        result = self.check()
        self.assertEqual(result.returncode, 2)
        self.assertIn("no HANDOFF.md", result.stderr)

    def test_not_a_git_worktree(self):
        result = self.check(cwd=self.tmp)
        self.assertEqual(result.returncode, 2)
        self.assertIn("not inside a git worktree", result.stderr)

    def test_corrupt_handoff(self):
        self.write("HANDOFF.md", "---\nfiles: [unclosed\n---\n")
        self.assert_fails(self.check(), "can't parse")

    def test_square_brackets_in_a_scope_entry_are_a_character_class(self):
        self.write("HANDOFF.md", FIXTURE.replace("- LICENSE", "- LICEN[SC]E"))
        self.commit("LICENSE")
        self.assert_fails(self.check(), "LICENSE: matches the do_not_touch entry 'LICEN[SC]E'")

    def test_malformed_scope_entry(self):
        self.write("HANDOFF.md", FIXTURE.replace("- LICENSE", "- /LICENSE"))
        self.assert_fails(self.check(), "path must be relative to the repo root")


if __name__ == "__main__":
    unittest.main()

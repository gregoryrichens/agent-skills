"""Tests for sandbox/apply-guide.sh, run with a temporary HOME and throwaway repos."""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SANDBOX = Path(__file__).resolve().parent.parent / "sandbox"
START = "<!-- agent-skills:global-rules start -->"
END = "<!-- agent-skills:global-rules end -->"
HAND_WRITTEN = "# Global rules\n\nHand-written text.\n"


class ApplyGuideTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.env = {
            "PATH": os.environ["PATH"],
            "HOME": str(self.root / "home"),
            "GIT_AUTHOR_NAME": "Test",
            "GIT_AUTHOR_EMAIL": "test@example.com",
            "GIT_COMMITTER_NAME": "Test",
            "GIT_COMMITTER_EMAIL": "test@example.com",
        }
        (self.root / "home" / ".claude").mkdir(parents=True)
        self.claude_md = self.root / "home" / ".claude" / "CLAUDE.md"
        # A bare origin, and the clone whose main worktree the script serves.
        self.git(self.root, "init", "--bare", "-b", "main", "origin.git")
        self.git(self.root, "clone", "origin.git", "clone")
        self.clone = self.root / "clone"
        self.git(self.clone, "config", "pull.rebase", "false")
        self.git(self.clone, "checkout", "-b", "main")
        (self.clone / "sandbox").mkdir()
        for name in ("apply-guide.sh", "guide.md", "global-rules.md"):
            shutil.copy(SANDBOX / name, self.clone / "sandbox" / name)
        self.commit(self.clone, "Add sandbox files")
        self.git(self.clone, "push", "-u", "origin", "main")

    def git(self, cwd, *args):
        return subprocess.run(
            ["git", *args], cwd=cwd, env=self.env, check=True, capture_output=True, text=True
        ).stdout

    def commit(self, cwd, message="Change the rules"):
        self.git(cwd, "add", "-A")
        self.git(cwd, "commit", "-m", message)

    def run_script(self, env=None, check=True):
        return subprocess.run(
            ["sh", str(self.clone / "sandbox" / "apply-guide.sh")],
            env=env or self.env,
            capture_output=True,
            text=True,
            check=check,
        )

    def rules_file(self, repo):
        return repo / "sandbox" / "global-rules.md"

    def add_rule(self, repo):
        self.rules_file(repo).write_text(self.rules_file(repo).read_text() + "\nNew rule.\n")
        self.commit(repo)

    def push_new_rule_from_another_clone(self):
        other = self.root / "other"
        self.git(self.root, "clone", "origin.git", "other")
        self.add_rule(other)
        self.git(other, "push", "origin", "main")

    def block(self):
        return f"{START}\n{self.rules_file(self.clone).read_text()}{END}\n"

    def test_first_run_replaces_the_hand_written_section_and_a_rerun_changes_nothing(self):
        self.claude_md.write_text("Intro.\n\n" + HAND_WRITTEN + "\n# Other\n\nKept.\n")
        self.run_script()
        installed = "Intro.\n\n" + self.block() + "\n# Other\n\nKept.\n"
        self.assertEqual(self.claude_md.read_text(), installed)
        backup = self.claude_md.with_name("CLAUDE.md.pre-global-rules")
        self.assertEqual(backup.read_text(), "Intro.\n\n" + HAND_WRITTEN + "\n# Other\n\nKept.\n")
        self.run_script()
        self.assertEqual(self.claude_md.read_text(), installed)

    def test_pull_on_main_updates_the_files(self):
        self.run_script()
        self.push_new_rule_from_another_clone()
        self.git(self.clone, "pull")
        self.assertIn("New rule.", self.claude_md.read_text())

    def test_merge_in_a_worktree_does_not_apply_rules(self):
        # Even with main checked out and the commit already upstream, only the main worktree counts.
        self.run_script()
        before = self.claude_md.read_text()
        self.push_new_rule_from_another_clone()
        worktree = self.root / "worktree"
        self.git(self.clone, "worktree", "add", "--force", str(worktree), "main")
        self.git(worktree, "pull")
        self.assertIn("New rule.", self.rules_file(worktree).read_text())
        self.assertEqual(self.claude_md.read_text(), before)

    def test_local_branch_merge_into_main_does_not_apply_unmerged_rules(self):
        self.run_script()
        before = self.claude_md.read_text()
        self.git(self.clone, "checkout", "-b", "topic")
        self.add_rule(self.clone)
        self.git(self.clone, "checkout", "main")
        self.git(self.clone, "merge", "topic")
        self.assertIn("New rule.", self.rules_file(self.clone).read_text())
        self.assertEqual(self.claude_md.read_text(), before)

    def test_missing_or_empty_rules_file_leaves_files_unchanged(self):
        self.claude_md.write_text(HAND_WRITTEN)
        for rules in (None, ""):
            with self.subTest(rules=rules):
                if rules is None:
                    self.rules_file(self.clone).unlink()
                else:
                    self.rules_file(self.clone).write_text(rules)
                self.assertNotEqual(self.run_script(check=False).returncode, 0)
                self.assertEqual(self.claude_md.read_text(), HAND_WRITTEN)

    def test_failed_backup_leaves_files_unchanged(self):
        self.claude_md.write_text(HAND_WRITTEN)
        bin_dir = self.root / "bin"
        bin_dir.mkdir()
        shim = bin_dir / "cp"
        shim.write_text(
            f'#!/bin/sh\ncase "$*" in *pre-global-rules*) exit 1;; esac\nexec {shutil.which("cp")} "$@"\n'
        )
        shim.chmod(0o755)
        env = {**self.env, "PATH": f"{bin_dir}:{self.env['PATH']}"}
        self.assertNotEqual(self.run_script(env=env, check=False).returncode, 0)
        self.assertEqual(self.claude_md.read_text(), HAND_WRITTEN)

    def test_a_foreign_post_merge_hook_is_kept(self):
        hook = self.clone / ".git" / "hooks" / "post-merge"
        hook.write_text("#!/bin/sh\necho mine\n")
        self.assertNotEqual(self.run_script(check=False).returncode, 0)
        self.assertEqual(hook.read_text(), "#!/bin/sh\necho mine\n")


if __name__ == "__main__":
    unittest.main()

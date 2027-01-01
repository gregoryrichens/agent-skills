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
DOCKER_GUIDE = "Intro.\n<!-- sbx:guidance start -->\nDocker's text.\n<!-- sbx:guidance end -->\n"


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
        home = self.root / "home"
        for folder in (".claude", ".codex", ".gemini"):
            (home / folder).mkdir(parents=True)
        self.home = home
        self.claude_md = home / ".claude" / "CLAUDE.md"
        self.codex_md = home / ".codex" / "AGENTS.md"
        self.home_md = home / "AGENTS.md"
        self.gemini_md = home / ".gemini" / "AGENTS.md"
        self.destinations = [self.claude_md, self.codex_md, self.home_md, self.gemini_md]
        # A bare origin, and the clone whose main worktree the script serves.
        self.git(self.root, "init", "--bare", "-b", "main", "origin.git")
        self.git(self.root, "clone", "origin.git", "clone")
        self.clone = self.root / "clone"
        self.hook = self.clone / ".git" / "hooks" / "post-merge"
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

    def files(self):
        return {p: p.read_text() for p in sorted(self.home.rglob("*")) if p.is_file()}

    def block(self):
        return f"{START}\n{self.rules_file(self.clone).read_text()}{END}\n"

    def test_first_run_replaces_the_hand_written_section_and_a_rerun_changes_nothing(self):
        original = "Intro.\n\n" + HAND_WRITTEN + "\n# Other\n\nKept.\n"
        self.claude_md.write_text(original)
        self.codex_md.write_text(DOCKER_GUIDE)
        self.run_script()
        installed = "Intro.\n\n" + self.block() + "\n# Other\n\nKept.\n"
        self.assertEqual(self.claude_md.read_text(), installed)
        backup = self.claude_md.with_name("CLAUDE.md.pre-global-rules")
        self.assertEqual(backup.read_text(), original)
        self.assertIn(f"{(SANDBOX / 'guide.md').read_text().rstrip()}\n", self.codex_md.read_text())
        self.assertNotIn("Docker's text", self.codex_md.read_text())
        for path in self.destinations:
            self.assertIn(self.block(), path.read_text())
        self.assertTrue(self.hook.exists())
        first = self.files()
        self.run_script()
        self.assertEqual(self.files(), first)

    def test_pull_on_main_updates_the_files(self):
        self.run_script()
        self.push_new_rule_from_another_clone()
        # The hook runs the committed script, not the working copy.
        script = self.clone / "sandbox" / "apply-guide.sh"
        script.write_text(script.read_text().replace("set -eu", f"set -eu\ntouch {self.home}/ran"))
        self.git(self.clone, "pull")
        for path in self.destinations:
            self.assertIn("New rule.", path.read_text())
        self.assertFalse((self.home / "ran").exists())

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

    def test_a_failing_run_leaves_every_destination_unchanged_and_installs_no_hook(self):
        guide, rules = self.clone / "sandbox" / "guide.md", self.rules_file(self.clone)
        out_of_order = f"Before.\n{END}\nMiddle.\n{START}\nAfter.\n"
        two_blocks = f"{START}\nA\n{END}\n{START}\nB\n{END}\n"
        cases = {
            "rules missing": (rules, lambda p: p.unlink()),
            "rules empty": (rules, lambda p: p.write_text("")),
            "rules unreadable": (rules, lambda p: (p.unlink(), p.mkdir())),
            "guide unreadable": (guide, lambda p: (p.unlink(), p.mkdir())),
            "end before start": (self.gemini_md, lambda p: p.write_text(out_of_order)),
            "two blocks": (self.gemini_md, lambda p: p.write_text(two_blocks)),
        }
        for name, (path, break_it) in cases.items():
            with self.subTest(name):
                original = path.read_text() if path.is_file() else ""
                self.claude_md.write_text(HAND_WRITTEN)
                self.codex_md.write_text(DOCKER_GUIDE)
                self.home_md.write_text(HAND_WRITTEN)
                break_it(path)
                before = self.files()
                self.assertNotEqual(self.run_script(check=False).returncode, 0)
                self.assertEqual(self.files(), before)
                self.assertFalse(self.hook.exists())
                if path.is_dir():
                    path.rmdir()
                path.write_text(original)

    def test_failed_backup_leaves_files_unchanged(self):
        for path in self.destinations:
            path.write_text(HAND_WRITTEN)
        before = self.files()
        bin_dir = self.root / "bin"
        bin_dir.mkdir()
        shim = bin_dir / "cp"
        shim.write_text(
            f'#!/bin/sh\ncase "$*" in *pre-global-rules*) exit 1;; esac\nexec {shutil.which("cp")} "$@"\n'
        )
        shim.chmod(0o755)
        env = {**self.env, "PATH": f"{bin_dir}:{self.env['PATH']}"}
        self.assertNotEqual(self.run_script(env=env, check=False).returncode, 0)
        self.assertEqual(self.files(), before)
        self.assertFalse(self.hook.exists())

    def test_a_foreign_post_merge_hook_is_kept(self):
        # A dangling symlink is foreign too. With core.hooksPath set, no hook is installed.
        self.hook.symlink_to(self.root / "gone")
        self.assertNotEqual(self.run_script(check=False).returncode, 0)
        self.assertTrue(self.hook.is_symlink())
        self.hook.unlink()
        self.hook.write_text("#!/bin/sh\necho mine\n")
        self.assertNotEqual(self.run_script(check=False).returncode, 0)
        self.assertEqual(self.hook.read_text(), "#!/bin/sh\necho mine\n")
        self.hook.unlink()
        self.git(self.clone, "config", "core.hooksPath", str(self.root / "shared-hooks"))
        self.run_script()
        self.assertFalse(self.hook.exists())
        self.assertFalse((self.root / "shared-hooks").exists())


if __name__ == "__main__":
    unittest.main()

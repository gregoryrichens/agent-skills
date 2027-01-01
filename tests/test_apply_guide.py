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
HAND_WRITTEN = "# Global rules\n\n## Old rule\n\nHand-written text.\n"
DOCKER_GUIDE = "<!-- sbx:guidance start -->\nDocker's stock guide\n<!-- sbx:guidance end -->\n"


class ApplyGuideTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.home = self.root / "home"
        self.home.mkdir()
        self.env = {
            "PATH": os.environ["PATH"],
            "HOME": str(self.home),
            "GIT_AUTHOR_NAME": "Test",
            "GIT_AUTHOR_EMAIL": "test@example.com",
            "GIT_COMMITTER_NAME": "Test",
            "GIT_COMMITTER_EMAIL": "test@example.com",
            "GIT_CONFIG_NOSYSTEM": "1",
        }
        # A bare origin and the clone whose main worktree the script serves.
        self.origin = self.root / "origin.git"
        self.git(self.root, "init", "--bare", "-b", "main", str(self.origin))
        self.clone = self.root / "clone"
        self.git(self.root, "clone", str(self.origin), str(self.clone))
        self.git(self.clone, "config", "pull.rebase", "false")
        self.git(self.clone, "checkout", "-b", "main")
        (self.clone / "sandbox").mkdir()
        for name in ("apply-guide.sh", "guide.md", "global-rules.md"):
            shutil.copy(SANDBOX / name, self.clone / "sandbox" / name)
        self.commit(self.clone, "Add sandbox files")
        self.git(self.clone, "push", "-u", "origin", "main")
        for folder in (".claude", ".gemini"):
            (self.home / folder).mkdir()

    def git(self, cwd, *args):
        return self.git_run(cwd, *args).stdout

    def git_run(self, cwd, *args):
        return subprocess.run(
            ["git", *args], cwd=cwd, env=self.env, check=True, capture_output=True, text=True
        )

    def commit(self, cwd, message):
        self.git(cwd, "add", "-A")
        self.git(cwd, "commit", "-m", message)

    def run_script(self, check=True, env=None):
        return subprocess.run(
            ["sh", str(self.clone / "sandbox" / "apply-guide.sh")],
            env=env or self.env,
            capture_output=True,
            text=True,
            check=check,
        )

    def rules(self, clone=None):
        return ((clone or self.clone) / "sandbox" / "global-rules.md").read_text()

    def block(self, rules):
        return f"{START}\n{rules}{END}\n"

    def change_rules(self, cwd, text):
        path = cwd / "sandbox" / "global-rules.md"
        path.write_text(path.read_text() + text)
        self.commit(cwd, "Change the rules")

    def target(self, *parts):
        return self.home.joinpath(*parts)

    def test_first_run_adds_the_block_to_each_global_file(self):
        self.run_script()
        for parts in ((".claude", "CLAUDE.md"), ("AGENTS.md",), (".gemini", "AGENTS.md")):
            self.assertEqual(self.target(*parts).read_text(), self.block(self.rules()))
        self.assertFalse(self.target(".codex").exists())

    def test_rerun_changes_nothing_and_keeps_the_backup(self):
        self.target(".claude", "CLAUDE.md").write_text(HAND_WRITTEN)
        self.run_script()
        before = self.target(".claude", "CLAUDE.md").read_text()
        second = self.run_script()
        self.assertEqual(self.target(".claude", "CLAUDE.md").read_text(), before)
        self.assertIn("already current", second.stdout)
        self.assertEqual(
            self.target(".claude", "CLAUDE.md.pre-global-rules").read_text(), HAND_WRITTEN
        )

    def test_hand_written_section_is_replaced_and_reported(self):
        original = "Intro line.\n\n" + HAND_WRITTEN + "\n# Other heading\n\nKept text.\n"
        self.target(".claude", "CLAUDE.md").write_text(original)
        result = self.run_script()
        text = self.target(".claude", "CLAUDE.md").read_text()
        self.assertEqual(
            text,
            "Intro line.\n\n" + self.block(self.rules()) + "\n# Other heading\n\nKept text.\n",
        )
        self.assertNotIn("Old rule", text)
        self.assertEqual(text.count("# Global rules"), 1)
        self.assertIn("replaced the hand-written '# Global rules' section", result.stdout)
        self.assertEqual(self.target(".claude", "CLAUDE.md.pre-global-rules").read_text(), original)

    def test_content_outside_the_block_is_kept_on_update(self):
        self.run_script()
        path = self.target(".claude", "CLAUDE.md")
        path.write_text("Before.\n\n" + path.read_text() + "\nAfter.\n")
        self.change_rules(self.clone, "\nMore rules.\n")
        self.run_script()
        self.assertEqual(path.read_text(), "Before.\n\n" + self.block(self.rules()) + "\nAfter.\n")

    def test_docker_guide_is_still_replaced(self):
        path = self.target(".claude", "CLAUDE.md")
        path.write_text(DOCKER_GUIDE)
        self.run_script()
        text = path.read_text()
        self.assertIn("## Sandbox", text)
        self.assertNotIn("Docker's stock guide", text)
        self.assertIn(START, text)
        self.assertTrue(self.target(".claude", "CLAUDE.md.docker-original").exists())

    def test_unbalanced_markers_leave_the_file_alone(self):
        path = self.target(".claude", "CLAUDE.md")
        path.write_text(f"{START}\nhalf a block\n")
        result = self.run_script(check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(path.read_text(), f"{START}\nhalf a block\n")
        self.assertIn("unbalanced", result.stderr)

    def test_missing_or_empty_rules_file_changes_nothing(self):
        path = self.target(".claude", "CLAUDE.md")
        path.write_text(HAND_WRITTEN)
        for rules in (None, ""):
            with self.subTest(rules=rules):
                file = self.clone / "sandbox" / "global-rules.md"
                if rules is None:
                    file.unlink()
                else:
                    file.write_text(rules)
                result = self.run_script(check=False)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("missing or empty", result.stderr)
                self.assertEqual(path.read_text(), HAND_WRITTEN)
                self.assertFalse(self.target(".claude", "CLAUDE.md.pre-global-rules").exists())
                self.assertFalse((self.clone / ".git" / "hooks" / "post-merge").exists())

    def test_empty_guide_file_changes_nothing(self):
        path = self.target(".claude", "CLAUDE.md")
        path.write_text(DOCKER_GUIDE)
        (self.clone / "sandbox" / "guide.md").write_text("")
        result = self.run_script(check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(path.read_text(), DOCKER_GUIDE)

    def failing_env(self, command, match):
        """An environment where `command` fails when its arguments match the glob."""
        bin_dir = self.root / "bin"
        bin_dir.mkdir(exist_ok=True)
        real = shutil.which(command)
        shim = bin_dir / command
        shim.write_text(f'#!/bin/sh\ncase "$*" in {match}) exit 1;; esac\nexec {real} "$@"\n')
        shim.chmod(0o755)
        return {**self.env, "PATH": f"{bin_dir}:{self.env['PATH']}"}

    def failing_cp_env(self, match):
        return self.failing_env("cp", match)

    def test_failed_backup_leaves_the_file_as_it_was(self):
        path = self.target(".claude", "CLAUDE.md")
        path.write_text(HAND_WRITTEN)
        result = self.run_script(check=False, env=self.failing_cp_env("*pre-global-rules*"))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("left as it was", result.stderr)
        self.assertEqual(path.read_text(), HAND_WRITTEN)
        self.assertFalse(self.target(".claude", "CLAUDE.md.pre-global-rules").exists())
        # The other files are still done, and a later run with a working cp finishes the job.
        self.assertEqual(self.target("AGENTS.md").read_text(), self.block(self.rules()))
        self.run_script()
        self.assertEqual(path.read_text(), self.block(self.rules()))

    def test_failed_write_leaves_the_file_as_it_was_and_no_stray_files(self):
        path = self.target(".claude", "CLAUDE.md")
        path.write_text(HAND_WRITTEN)
        result = self.run_script(check=False, env=self.failing_cp_env("*CLAUDE.md.??????"))
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(path.read_text(), HAND_WRITTEN)
        names = sorted(p.name for p in path.parent.iterdir())
        self.assertEqual(names, ["CLAUDE.md", "CLAUDE.md.pre-global-rules"])

    def test_failed_final_step_leaves_the_file_as_it_was_and_no_stray_files(self):
        path = self.target(".claude", "CLAUDE.md")
        path.write_text(HAND_WRITTEN)
        env = self.failing_env("mv", "*CLAUDE.md.??????\\ *CLAUDE.md")
        result = self.run_script(check=False, env=env)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(path.read_text(), HAND_WRITTEN)
        names = sorted(p.name for p in path.parent.iterdir())
        self.assertEqual(names, ["CLAUDE.md", "CLAUDE.md.pre-global-rules"])

    def rules_in_home(self):
        return self.target(".claude", "CLAUDE.md").read_text()

    def other_clone_pushes(self, text):
        other = self.root / "other"
        self.git(self.root, "clone", str(self.origin), str(other))
        self.change_rules(other, text)
        self.git(other, "push", "origin", "main")

    def test_pull_on_main_updates_the_files(self):
        self.run_script()
        self.other_clone_pushes("\nNew rule.\n")
        self.git(self.clone, "pull")
        self.assertIn("New rule.", self.rules_in_home())
        self.assertEqual(self.rules_in_home(), self.block(self.rules()))

    def test_merge_on_another_branch_does_not_update_the_files(self):
        self.run_script()
        before = self.rules_in_home()
        self.other_clone_pushes("\nNew rule.\n")
        self.git(self.clone, "checkout", "-b", "side")
        self.git(self.clone, "fetch", "origin")
        self.git(self.clone, "merge", "origin/main")
        self.assertIn("New rule.", self.rules())
        self.assertEqual(self.rules_in_home(), before)

    def test_merge_in_a_linked_worktree_does_not_update_the_files(self):
        self.run_script()
        before = self.rules_in_home()
        self.other_clone_pushes("\nNew rule.\n")
        worktree = self.root / "worktree"
        self.git(self.clone, "worktree", "add", "-b", "engineer", str(worktree), "main")
        self.git(worktree, "fetch", "origin")
        self.git(worktree, "merge", "origin/main")
        self.assertIn("New rule.", self.rules(worktree))
        self.assertEqual(self.rules_in_home(), before)

    def test_merge_in_a_linked_worktree_on_main_does_not_update_the_files(self):
        # Only the main worktree counts, even if a linked one also has main out.
        self.run_script()
        before = self.rules_in_home()
        self.other_clone_pushes("\nNew rule.\n")
        worktree = self.root / "worktree"
        self.git(self.clone, "worktree", "add", "--force", str(worktree), "main")
        self.git(worktree, "pull")
        self.assertIn("New rule.", self.rules(worktree))
        self.assertEqual(self.rules_in_home(), before)

    def test_uncommitted_changes_in_sandbox_stop_the_hook(self):
        self.run_script()
        before = self.rules_in_home()
        self.other_clone_pushes("\nNew rule.\n")
        (self.clone / "sandbox" / "guide.md").write_text("local edit\n")
        pulled = self.git_run(self.clone, "pull")
        self.assertIn("New rule.", self.rules())
        self.assertIn("uncommitted changes", pulled.stderr)
        self.assertEqual(self.rules_in_home(), before)

    def test_local_merge_of_a_branch_into_main_stops_the_hook(self):
        self.run_script()
        before = self.rules_in_home()
        self.git(self.clone, "checkout", "-b", "topic")
        self.change_rules(self.clone, "\nUnmerged rule.\n")
        self.git(self.clone, "checkout", "main")
        merged = self.git_run(self.clone, "merge", "topic")
        self.assertIn("Unmerged rule.", self.rules())
        self.assertIn("isn't in the upstream of main", merged.stderr)
        self.assertEqual(self.rules_in_home(), before)

    def test_main_without_an_upstream_stops_the_hook(self):
        self.run_script()
        before = self.rules_in_home()
        self.git(self.clone, "branch", "--unset-upstream", "main")
        self.git(self.clone, "checkout", "-b", "topic")
        self.change_rules(self.clone, "\nUnmerged rule.\n")
        self.git(self.clone, "checkout", "main")
        merged = self.git_run(self.clone, "merge", "topic")
        self.assertIn("no upstream", merged.stderr)
        self.assertEqual(self.rules_in_home(), before)

    def test_foreign_post_merge_hook_is_kept_and_nothing_changes(self):
        hook = self.clone / ".git" / "hooks" / "post-merge"
        hook.write_text("#!/bin/sh\necho mine\n")
        hook.chmod(0o755)
        result = self.run_script(check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(hook.read_text(), "#!/bin/sh\necho mine\n")
        self.assertIn("already exists", result.stderr)
        self.assertIn("Move it aside", result.stderr)
        self.assertNotIn("add a call", result.stderr)
        self.assertFalse(self.target(".claude", "CLAUDE.md").exists())

    def test_our_hook_is_reinstalled_on_rerun(self):
        self.run_script()
        hook = self.clone / ".git" / "hooks" / "post-merge"
        self.assertIn("agent-skills:apply-guide", hook.read_text())
        self.assertTrue(os.access(hook, os.X_OK))
        self.run_script()
        self.assertIn("agent-skills:apply-guide", hook.read_text())


if __name__ == "__main__":
    unittest.main()

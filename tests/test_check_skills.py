import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

TESTS = Path(__file__).resolve().parent
SCRIPT = TESTS.parent / "scripts" / "check-skills"
FIXTURES = TESTS / "fixtures" / "check-skills"


def run(root, *args):
    return subprocess.run(
        [str(SCRIPT), "--root", str(root), *args], capture_output=True, text=True
    )


class CheckSkillsTest(unittest.TestCase):
    def assert_fails(self, root, path, message, *args):
        """The run fails with exactly one error, on `path`, containing `message`."""
        result = run(root, *args)
        self.assertEqual(result.returncode, 1, result.stderr)
        lines = result.stderr.splitlines()
        self.assertEqual(len(lines), 1, result.stderr)
        self.assertTrue(lines[0].startswith(f"{path}: "), result.stderr)
        self.assertIn(message, lines[0])

    def copy_clean(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        return Path(shutil.copytree(FIXTURES / "clean", Path(tmp.name) / "repo"))

    def test_clean(self):
        result = run(FIXTURES / "clean")
        self.assertEqual((result.returncode, result.stderr), (0, ""))

    def test_rule_1_name(self):
        self.assert_fails(FIXTURES / "rule-1-name", "beta/SKILL.md", "does not match folder name")

    def test_rule_1_description(self):
        for replacement in ["", "description:\n", 'description: ""\n']:
            with self.subTest(replacement=replacement):
                root = self.copy_clean()
                path = root / "beta" / "SKILL.md"
                path.write_text(path.read_text().replace("description: Fixture skill beta.\n", replacement))
                self.assert_fails(root, "beta/SKILL.md", "`description:` is missing or empty")

    def test_rule_2_html_comment(self):
        self.assert_fails(FIXTURES / "rule-2-html-comment", "alpha/references/notes.md", "HTML comment")

    def test_rule_3_example_file(self):
        self.assert_fails(FIXTURES / "rule-3-example-file", "beta/SKILL.md", "example file only")

    def test_rule_4_readme_link(self):
        self.assert_fails(FIXTURES / "rule-4-readme-link", "README.md", "(beta/SKILL.md)")

    def test_rule_5_unnamed_script(self):
        self.assert_fails(FIXTURES / "rule-5-unnamed-script", "alpha/scripts/orphan.sh", "not named")

    def test_rule_5_named_without_extension(self):
        root = self.copy_clean()
        path = root / "alpha" / "SKILL.md"
        path.write_text(path.read_text().replace("helper.sh", "helper"))
        self.assertEqual(run(root).returncode, 0)

    def test_rule_6_duplicate_paragraph(self):
        root = FIXTURES / "rule-6-duplicate-paragraph"
        self.assert_fails(root, "beta/SKILL.md", "alpha/references/notes.md")

    def test_rule_6_ignores_duplicates_within_a_skill(self):
        root = self.copy_clean()
        paragraph = " ".join(["same"] * 15) + "\n"
        for name in ["SKILL.md", "references/notes.md"]:
            with (root / "alpha" / name).open("a") as f:
                f.write("\n" + paragraph)
        self.assertEqual(run(root).returncode, 0)

    def test_rule_6_ignores_short_paragraphs(self):
        root = self.copy_clean()
        for skill in ["alpha", "beta"]:
            with (root / skill / "SKILL.md").open("a") as f:
                f.write("\n" + " ".join(["same"] * 14) + "\n")
        self.assertEqual(run(root).returncode, 0)

    def test_rule_7_max_words(self):
        self.assert_fails(FIXTURES / "rule-7-max-words", "beta/SKILL.md", "the limit is 1000")

    def test_max_words_flag(self):
        self.assertEqual(run(FIXTURES / "rule-7-max-words", "--max-words", "1002").returncode, 0)
        result = run(FIXTURES / "clean", "--max-words", "1")
        self.assertEqual(result.returncode, 1)
        self.assertIn("the limit is 1", result.stderr)

    def test_rule_8_agent_name(self):
        self.assert_fails(FIXTURES / "rule-8-agent-name", "agents/claude/alpha.md", "does not match file name")

    def test_rule_8_agent_without_skill(self):
        root = self.copy_clean()
        (root / "agents" / "claude" / "ghost.md").write_text("---\nname: ghost\n---\n")
        self.assert_fails(root, "agents/claude/ghost.md", "no skill folder named `ghost`")

    def test_reports_every_violation(self):
        root = self.copy_clean()
        (root / "README.md").write_text("")
        result = run(root)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(len(result.stderr.splitlines()), 2)

    def test_bad_root(self):
        self.assertEqual(run(FIXTURES / "does-not-exist").returncode, 2)


if __name__ == "__main__":
    unittest.main()

import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "check-skills"


def skill_md(name, body):
    return f"---\nname: {name}\ndescription: Test skill {name}.\n---\n\n# {name}\n\n{body}\n"


# A repo that passes every check. Each test changes only what its rule needs.
CLEAN = {
    "README.md": "- [alpha](alpha/SKILL.md)\n- [beta](beta/SKILL.md)\n",
    "agents/claude/alpha.md": "---\nname: alpha\ndescription: Wrapper.\n---\n\nFollow the alpha skill.\n",
    "alpha/SKILL.md": skill_md("alpha", "Alpha does one thing. Run `scripts/helper.sh`, and read references/notes.md."),
    "alpha/references/notes.md": "Notes for alpha.\n",
    "alpha/scripts/helper.sh": "#!/bin/sh\ntrue\n",
    "beta/SKILL.md": skill_md("beta", "Beta does another thing."),
}


def run(root, *args):
    return subprocess.run(
        [str(SCRIPT), "--root", str(root), *args], capture_output=True, text=True
    )


class CheckSkillsTest(unittest.TestCase):
    def repo(self, changes=None):
        """Write CLEAN, with `changes` (path -> content) applied, to a temporary directory."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        for name, content in {**CLEAN, **(changes or {})}.items():
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
        return root

    def assert_passes(self, changes=None, *args):
        result = run(self.repo(changes), *args)
        self.assertEqual((result.returncode, result.stderr), (0, ""))

    def assert_fails(self, changes, path, message, *args):
        """The run fails with exactly one error, on `path`, containing `message`."""
        result = run(self.repo(changes), *args)
        self.assertEqual(result.returncode, 1, result.stderr)
        lines = result.stderr.splitlines()
        self.assertEqual(len(lines), 1, result.stderr)
        self.assertTrue(lines[0].startswith(f"{path}: "), result.stderr)
        self.assertIn(message, lines[0])

    def test_clean(self):
        self.assert_passes()

    def test_rule_1_name(self):
        self.assert_fails(
            {"beta/SKILL.md": skill_md("gamma", "Beta does another thing.")},
            "beta/SKILL.md", "does not match folder name",
        )

    def test_rule_1_description(self):
        for replacement in ["", "description:\n", 'description: ""\n']:
            with self.subTest(replacement=replacement):
                text = CLEAN["beta/SKILL.md"].replace("description: Test skill beta.\n", replacement)
                self.assert_fails(
                    {"beta/SKILL.md": text}, "beta/SKILL.md", "`description:` is missing or empty"
                )

    def test_invalid_yaml_frontmatter(self):
        for path in ["beta/SKILL.md", "agents/claude/alpha.md"]:
            with self.subTest(path=path):
                self.assert_fails(
                    {path: "---\nname: [unclosed\n---\n"}, path, "frontmatter is not valid YAML"
                )

    def test_non_mapping_frontmatter(self):
        self.assert_fails(
            {"beta/SKILL.md": "---\n- a list\n---\n"}, "beta/SKILL.md", "not a YAML mapping"
        )

    def test_rule_2_html_comment(self):
        self.assert_fails(
            {"alpha/references/notes.md": "Notes for alpha.\n\n<!-- todo -->\n"},
            "alpha/references/notes.md", "HTML comment",
        )

    def test_rule_3_example_file(self):
        self.assert_fails(
            {"beta/SKILL.md": skill_md("beta", "Example file only.")},
            "beta/SKILL.md", "example file only",
        )

    def test_rule_4_readme_link(self):
        self.assert_fails(
            {"README.md": "- [alpha](alpha/SKILL.md)\n"}, "README.md", "(beta/SKILL.md)"
        )

    def test_rule_5_unnamed_script(self):
        self.assert_fails(
            {"alpha/scripts/orphan.sh": "#!/bin/sh\ntrue\n"}, "alpha/scripts/orphan.sh", "not named"
        )

    def test_rule_5_named_without_extension(self):
        text = CLEAN["alpha/SKILL.md"].replace("helper.sh", "helper")
        self.assert_passes({"alpha/SKILL.md": text})

    def test_rule_6_duplicate_paragraph(self):
        paragraph = " ".join(["same"] * 15) + "\n"
        self.assert_fails(
            {"alpha/references/notes.md": paragraph, "beta/SKILL.md": skill_md("beta", paragraph)},
            "beta/SKILL.md", "alpha/references/notes.md",
        )

    def test_rule_6_ignores_duplicates_within_a_skill(self):
        paragraph = "\n" + " ".join(["same"] * 15) + "\n"
        self.assert_passes({
            path: CLEAN[path] + paragraph for path in ["alpha/SKILL.md", "alpha/references/notes.md"]
        })

    def test_rule_6_ignores_short_paragraphs(self):
        paragraph = "\n" + " ".join(["same"] * 14) + "\n"
        self.assert_passes({
            path: CLEAN[path] + paragraph for path in ["alpha/SKILL.md", "beta/SKILL.md"]
        })

    def test_rule_7_max_words(self):
        # The body also contains the two words of its `# beta` heading.
        self.assert_passes({"beta/SKILL.md": skill_md("beta", "word " * 998)})
        self.assert_fails(
            {"beta/SKILL.md": skill_md("beta", "word " * 999)},
            "beta/SKILL.md", "body is 1001 words; the limit is 1000",
        )

    def test_max_words_flag(self):
        self.assert_passes({"beta/SKILL.md": skill_md("beta", "word " * 1001)}, "--max-words", "1100")
        result = run(self.repo(), "--max-words", "1")
        self.assertEqual(result.returncode, 1)
        self.assertIn("the limit is 1", result.stderr)

    def test_rule_8_agent_name(self):
        self.assert_fails(
            {"agents/claude/alpha.md": "---\nname: beta\n---\n"},
            "agents/claude/alpha.md", "does not match file name",
        )

    def test_rule_8_agent_without_skill(self):
        self.assert_fails(
            {"agents/claude/ghost.md": "---\nname: ghost\n---\n"},
            "agents/claude/ghost.md", "no skill folder named `ghost`",
        )

    def test_reports_every_violation(self):
        result = run(self.repo({"README.md": ""}))
        self.assertEqual(result.returncode, 1)
        self.assertEqual(len(result.stderr.splitlines()), 2)

    def test_bad_root(self):
        self.assertEqual(run(self.repo() / "does-not-exist").returncode, 2)


if __name__ == "__main__":
    unittest.main()

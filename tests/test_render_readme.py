import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

TESTS = Path(__file__).resolve().parent
SCRIPT = TESTS.parent / "scripts" / "render-readme"
FIXTURES = TESTS / "fixtures" / "render-readme"

EXPECTED_README = """\
# Test

## Skills

| Skill | What it does |
|---|---|
| [alpha](alpha/SKILL.md) | Alpha does things |
| [beta](beta/SKILL.md) | Beta has no full stop |

## Setup

Keep this.
"""


def run(root, *args):
    return subprocess.run(
        [str(SCRIPT), "--root", str(root), *args], capture_output=True, text=True
    )


class RenderReadmeTest(unittest.TestCase):
    def copy_fixture(self, name):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        return Path(shutil.copytree(FIXTURES / name, Path(tmp.name) / "repo"))

    def test_renders_table(self):
        root = self.copy_fixture("clean")
        result = run(root)
        self.assertEqual((result.returncode, result.stderr), (0, ""))
        self.assertEqual((root / "README.md").read_text(), EXPECTED_README)

    def test_first_sentence_only(self):
        root = self.copy_fixture("clean")
        run(root)
        self.assertNotIn("Second sentence", (root / "README.md").read_text())

    def test_check_passes_when_current(self):
        root = self.copy_fixture("clean")
        run(root)
        result = run(root, "--check")
        self.assertEqual((result.returncode, result.stderr), (0, ""))

    def test_check_fails_and_writes_nothing_when_stale(self):
        root = self.copy_fixture("clean")
        before = (root / "README.md").read_text()
        result = run(root, "--check")
        self.assertEqual(result.returncode, 1)
        lines = result.stderr.splitlines()
        self.assertEqual(len(lines), 1, result.stderr)
        self.assertTrue(lines[0].startswith("README.md: "), result.stderr)
        self.assertEqual((root / "README.md").read_text(), before)

    def test_missing_description_fails_and_writes_nothing(self):
        root = self.copy_fixture("no-description")
        before = (root / "README.md").read_text()
        result = run(root)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(
            result.stderr.splitlines(),
            ["beta/SKILL.md: frontmatter `description:` is missing or empty"],
        )
        self.assertEqual((root / "README.md").read_text(), before)

    def test_missing_skills_heading_fails(self):
        root = self.copy_fixture("no-skills-heading")
        before = (root / "README.md").read_text()
        result = run(root)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stderr.splitlines(), ["README.md: no `## Skills` heading"])
        self.assertEqual((root / "README.md").read_text(), before)

    def test_bad_root(self):
        self.assertEqual(run(FIXTURES / "does-not-exist").returncode, 2)

    def test_repo_readme_is_current(self):
        result = subprocess.run([str(SCRIPT), "--check"], capture_output=True, text=True)
        self.assertEqual((result.returncode, result.stderr), (0, ""))


if __name__ == "__main__":
    unittest.main()

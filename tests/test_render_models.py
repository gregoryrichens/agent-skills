import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent / "margaret-hamilton"
DOC = Path("references/model-selection.md")


class RenderModelsTest(unittest.TestCase):
    def setUp(self):
        # The script resolves paths from its own location, so run a copy.
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "references").mkdir()
        (self.root / "scripts").mkdir()
        for rel in ["models.yaml", "scripts/render-models", DOC]:
            shutil.copy2(SKILL / rel, self.root / rel)
        self.doc = self.root / DOC
        self.committed = (SKILL / DOC).read_bytes()

    def run_script(self, *args):
        return subprocess.run(
            [str(self.root / "scripts/render-models"), *args],
            capture_output=True,
            text=True,
        )

    def tamper(self, old, new):
        data = self.committed.replace(old, new)
        self.assertNotEqual(data, self.committed)
        self.doc.write_bytes(data)
        return data

    def test_render_matches_committed_file(self):
        # Empty the section first, so a no-op render can't pass.
        text = self.committed.decode()
        start = text.index("## Models by provider\n")
        end = text.index("## Step 1: pick the tier\n")
        self.doc.write_text(text[:start] + "## Models by provider\n" + text[end:])
        result = self.run_script()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.doc.read_bytes(), self.committed)

    def test_check_passes_on_committed_file(self):
        result = self.run_script("--check")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_check_fails_on_tampered_copy_and_writes_nothing(self):
        tampered = self.tamper(b"Muse Spark", b"Muse Spork")
        result = self.run_script("--check")
        self.assertEqual(result.returncode, 1)
        self.assertIn("out of date", result.stderr)
        self.assertEqual(self.doc.read_bytes(), tampered)

    def test_missing_headings(self):
        for heading in ["## Models by provider", "## Step 1: pick the tier"]:
            with self.subTest(heading=heading):
                tampered = self.tamper(heading.encode() + b"\n", b"")
                result = self.run_script()
                self.assertEqual(result.returncode, 1)
                self.assertIn(f"missing heading `{heading}`", result.stderr)
                self.assertEqual(self.doc.read_bytes(), tampered)

    def test_usage_error(self):
        self.assertEqual(self.run_script("--bogus").returncode, 2)


if __name__ == "__main__":
    unittest.main()

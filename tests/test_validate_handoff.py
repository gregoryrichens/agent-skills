import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "margaret-hamilton" / "scripts" / "validate-handoff"
FIXTURES = ROOT / "tests" / "fixtures" / "validate-handoff"
VALID = FIXTURES / "valid"
INVALID = FIXTURES / "invalid"
MODULE_FIXTURES = INVALID / "modules"
MODULES_YAML = MODULE_FIXTURES / "modules.yaml"

# Fixture name -> the one error it triggers, without the `<path>: ` prefix.
EXPECTED = {
    "absolute-path": 'files.modify[0]: path must be relative to the repo root; got "/etc/hosts"',
    "blank-string": 'model: must not be blank; got "   "',
    "codemod-outside-codemods": "kind codemod must create or modify a file under codemods/",
    "create-do-not-touch-overlap": 'files.create "scotty/notes.md" overlaps files.do_not_touch "scotty/"',
    "create-modify-overlap": 'files.create "src/report/cli.py" overlaps files.modify "./src/report/cli.py"',
    "duplicate-heading": "duplicate heading '## Context'",
    "duplicate-key": "invalid YAML in frontmatter: duplicate key 'effort' (line 15)",
    "effort-max": 'effort: must be one of low, medium, high, xhigh; got "max" (max is used only when the human asks)',
    "empty-done-checks-full": "done_checks.full: must not be empty",
    "empty-goal": "'## Goal' is empty",
    "frontmatter-not-a-mapping": "frontmatter must be a YAML mapping",
    "headings-out-of-order": "headings out of order: expected ## Goal, ## Context, ## Constraints; "
    "got ## Goal, ## Constraints, ## Context",
    "invalid-effort": 'effort: must be one of low, medium, high, xhigh; got "extreme"',
    "invalid-id": 'id: must be a kebab-case PR id, such as auth-api; got "Report_JSON"',
    "invalid-kind": "kind: must be one of feature, fix, codemod, migration, tests, rewrite, cleanup; "
    'got "chore"',
    "invalid-pr-url": 'pr: must be a pull request URL, such as https://github.com/owner/repo/pull/12; got "#42"',
    "invalid-risk": 'risk: must be one of normal, high; got "low"',
    "invalid-tier": 'tier: must be one of haiku, sonnet, opus; got "fable"',
    "invalid-yaml": "invalid YAML in frontmatter: found unexpected end of stream (line 14)",
    "missing-heading": "missing heading '## Context'",
    "missing-required-field": "missing required field 'branch'",
    "modify-do-not-touch-overlap": 'files.modify "src/report/cli.py" overlaps files.do_not_touch "src/**/*.py"',
    "multiline-why": 'why: must be one non-blank line; got "multi-file feature\\nand also a second line"',
    "no-files": "files.create and files.modify are both empty: list at least one file",
    "no-frontmatter": "no frontmatter: expected a line containing only ---",
    "not-utf8": "not valid UTF-8",
    "parent-dir-in-path": "files.modify[0]: path must not contain '..'; got \"src/../../secrets.txt\"",
    "path-is-repo-root": "files.modify[0]: path must name a file or directory inside the repo, "
    'not the repo root; got "./"',
    "unknown-done-checks-field": "unknown field 'done_checks.slow'",
    "unknown-field": "unknown field 'priority'",
    "unknown-files-field": "unknown field 'files.delete'",
    "unterminated-frontmatter": "unterminated frontmatter: expected a closing --- line",
    "wrong-type": 'may_update_snapshots: must be true or false; got "sometimes"',
}

# These need a modules.yaml, so they live in invalid/modules/ and run with --modules.
EXPECTED_WITH_MODULES = {
    "module-without-path": f'module "orphan" has no path in {MODULES_YAML}',
    "outside-module": 'files.modify[1]: "src/billing/invoice.py" is outside module "report" (src/report); '
    "set cross_module_reason",
    "unknown-module": f'module "search" is not defined in {MODULES_YAML}',
}


def run(*args, stdin=None, cwd=ROOT):
    return subprocess.run(
        [str(SCRIPT), *map(str, args)], input=stdin, cwd=cwd, capture_output=True, text=True
    )


def handoff(files="  modify: [src/report/cli.py]", kind="feature", extra=""):
    return f"""---
id: example
kind: {kind}
tier: sonnet
model: Claude Sonnet 5.5
effort: medium
why: an example
branch: example
files:
{files}
done_checks:
  full: [make test]
{extra}
---

## Goal

Do the thing.

## Context

## Constraints
"""


def setUpModule():
    # The first `uv run --script` prints an install message to stderr. Get it out of the way,
    # so the tests can compare stderr exactly.
    result = run("--help")
    if result.returncode != 0:
        raise RuntimeError(result.stderr)


class Fixtures(unittest.TestCase):
    def test_valid(self):
        paths = sorted(VALID.glob("*.md"))
        self.assertTrue(paths)
        for path in paths:
            with self.subTest(path.name):
                result = run(path)
                self.assertEqual((result.returncode, result.stdout, result.stderr), (0, "", ""))

    def test_valid_fixtures_cover_every_kind(self):
        names = {path.stem for path in VALID.glob("*.md")}
        kinds = {"feature", "fix", "codemod", "migration", "tests", "rewrite", "cleanup"}
        self.assertLessEqual(kinds | {"revision", "preamble"}, names)

    def test_every_invalid_fixture_has_an_expectation(self):
        self.assertEqual({path.stem for path in INVALID.glob("*.md")}, set(EXPECTED))
        self.assertEqual({path.stem for path in MODULE_FIXTURES.glob("*.md")}, set(EXPECTED_WITH_MODULES))

    def test_invalid(self):
        for name, message in EXPECTED.items():
            with self.subTest(name):
                path = INVALID / f"{name}.md"
                result = run(path)
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stderr, f"{path}: {message}\n")

    def test_invalid_with_modules(self):
        for name, message in EXPECTED_WITH_MODULES.items():
            with self.subTest(name):
                path = MODULE_FIXTURES / f"{name}.md"
                result = run("--modules", MODULES_YAML, path)
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stderr, f"{path}: {message}\n")


class Inputs(unittest.TestCase):
    def test_multiple_valid_paths(self):
        result = run(VALID / "fix.md", VALID / "feature.md")
        self.assertEqual((result.returncode, result.stderr), (0, ""))

    def test_multiple_paths_report_each_failure(self):
        bad = [INVALID / "invalid-tier.md", INVALID / "empty-goal.md"]
        result = run(bad[0], VALID / "fix.md", bad[1])
        self.assertEqual(result.returncode, 1)
        self.assertEqual(
            result.stderr.splitlines(),
            [f"{bad[0]}: {EXPECTED['invalid-tier']}", f"{bad[1]}: {EXPECTED['empty-goal']}"],
        )

    def test_stdin_valid(self):
        result = run("-", stdin=handoff())
        self.assertEqual((result.returncode, result.stderr), (0, ""))

    def test_stdin_invalid(self):
        result = run("-", stdin=handoff(extra="priority: urgent"))
        self.assertEqual((result.returncode, result.stderr), (1, "-: unknown field 'priority'\n"))

    def test_stdin_with_preamble(self):
        result = run("-", stdin="Use the scotty skill.\n\nTake your time.\n\n" + handoff())
        self.assertEqual((result.returncode, result.stderr), (0, ""))

    def test_crlf(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "crlf.md"
            path.write_bytes(handoff().replace("\n", "\r\n").encode())
            result = run(path)
        self.assertEqual((result.returncode, result.stderr), (0, ""))

    def test_reports_every_error(self):
        text = handoff(files="  modify: [/etc/hosts, ../up]", kind="chore", extra="risk: low\npriority: urgent")
        text = text.replace("Do the thing.", "").replace("## Constraints", "")
        result = run("-", stdin=text)
        self.assertEqual(result.returncode, 1)
        self.assertCountEqual(
            result.stderr.splitlines(),
            [
                "-: unknown field 'priority'",
                '-: kind: must be one of feature, fix, codemod, migration, tests, rewrite, cleanup; got "chore"',
                '-: risk: must be one of normal, high; got "low"',
                '-: files.modify[0]: path must be relative to the repo root; got "/etc/hosts"',
                "-: files.modify[1]: path must not contain '..'; got \"../up\"",
                "-: missing heading '## Constraints'",
                "-: '## Goal' is empty",
            ],
        )

    def test_body_is_checked_when_frontmatter_is_unparseable(self):
        result = run("-", stdin="---\nid: [\n---\n\n## Goal\n\nDo it.\n\n## Context\n")
        self.assertEqual(result.returncode, 1)
        lines = result.stderr.splitlines()
        self.assertEqual(len(lines), 2)
        self.assertTrue(lines[0].startswith("-: invalid YAML in frontmatter: "), lines[0])
        self.assertEqual(lines[1], "-: missing heading '## Constraints'")


class Paths(unittest.TestCase):
    def overlap(self, create, do_not_touch):
        files = f"  create: ['{create}']\n  do_not_touch: ['{do_not_touch}']"
        result = run("-", stdin=handoff(files=files))
        expected = f'-: files.create "{create}" overlaps files.do_not_touch "{do_not_touch}"\n'
        self.assertIn((result.returncode, result.stderr), [(0, ""), (1, expected)])
        return result.returncode == 1

    def test_overlapping(self):
        for create, do_not_touch in [
            ("a/b.py", "a/b.py"),
            ("a//./b.py", "a/b.py"),
            ("a/b.py", "a"),
            ("a", "a/b.py"),
            ("a/b/c.py", "a/**"),
            ("a/b.py", "a/*.py"),
            ("a/**", "a/b/c.py"),
            ("a/**/*.py", "a/b/**"),
            ("a/b?.py", "a/*1.py"),
        ]:
            with self.subTest(create=create, do_not_touch=do_not_touch):
                self.assertTrue(self.overlap(create, do_not_touch))

    def test_not_overlapping(self):
        for create, do_not_touch in [
            ("a/b.py", "a/c.py"),
            ("ab/c.py", "a/"),
            ("a/b.md", "a/*.py"),
            ("a/b/c.py", "a/*.py"),
            ("a/**/*.py", "b/**"),
            ("a/[id]/page.tsx", "a/i/page.tsx"),
        ]:
            with self.subTest(create=create, do_not_touch=do_not_touch):
                self.assertFalse(self.overlap(create, do_not_touch))

    def test_files_omitted(self):
        text = handoff().replace("files:\n  modify: [src/report/cli.py]\n", "")
        result = run("-", stdin=text)
        self.assertEqual((result.returncode, result.stderr), (1, f"-: {EXPECTED['no-files']}\n"))


class Kinds(unittest.TestCase):
    def test_codemod_may_modify_a_file_under_codemods(self):
        result = run("-", stdin=handoff(kind="codemod", files="  modify: [codemods/rule.yml]"))
        self.assertEqual((result.returncode, result.stderr), (0, ""))

    def test_codemods_must_be_the_top_level_directory(self):
        result = run("-", stdin=handoff(kind="codemod", files="  create: [src/codemods/rule.yml]"))
        self.assertEqual(
            (result.returncode, result.stderr), (1, f"-: {EXPECTED['codemod-outside-codemods']}\n")
        )


class Modules(unittest.TestCase):
    outside = (MODULE_FIXTURES / "outside-module.md").read_text()

    def test_skipped_without_modules_yaml(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = run("-", stdin=self.outside, cwd=tmp)
        self.assertEqual((result.returncode, result.stderr), (0, ""))

    def test_skipped_when_modules_path_does_not_exist(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = run("--modules", Path(tmp) / "modules.yaml", "-", stdin=self.outside)
        self.assertEqual((result.returncode, result.stderr), (0, ""))

    def test_default_is_modules_yaml_in_working_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "modules.yaml").write_text(MODULES_YAML.read_text())
            result = run("-", stdin=self.outside, cwd=tmp)
        self.assertEqual(
            (result.returncode, result.stderr), (1, f"-: {EXPECTED_WITH_MODULES['outside-module']}\n")
        )

    def test_cross_module_reason_allows_outside_files(self):
        text = self.outside.replace("module: report", "module: report\ncross_module_reason: shared type")
        result = run("--modules", MODULES_YAML, "-", stdin=text)
        self.assertEqual((result.returncode, result.stderr), (0, ""))

    def test_no_module_named(self):
        text = self.outside.replace("module: report\n", "")
        result = run("--modules", MODULES_YAML, "-", stdin=text)
        self.assertEqual((result.returncode, result.stderr), (0, ""))

    def test_every_outside_file_is_reported(self):
        files = "  create: [docs/a.md]\n  modify: [src/report/cli.py, src/reporting/b.py]"
        text = handoff(files=files, extra="module: report")
        result = run("--modules", MODULES_YAML, "-", stdin=text)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(
            result.stderr.splitlines(),
            [
                '-: files.create[0]: "docs/a.md" is outside module "report" (src/report); set cross_module_reason',
                '-: files.modify[1]: "src/reporting/b.py" is outside module "report" (src/report); '
                "set cross_module_reason",
            ],
        )

    def test_unparseable_modules_yaml(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "modules.yaml"
            path.write_text("report: [\n")
            result = run("--modules", path, "-", stdin=self.outside)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(len(result.stderr.splitlines()), 1)
        self.assertTrue(result.stderr.startswith(f"-: {path}: invalid YAML: "), result.stderr)


class Usage(unittest.TestCase):
    def test_no_arguments(self):
        self.assertEqual(run().returncode, 2)

    def test_unknown_option(self):
        self.assertEqual(run("--nope", VALID / "fix.md").returncode, 2)

    def test_modules_without_a_value(self):
        self.assertEqual(run(VALID / "fix.md", "--modules").returncode, 2)

    def test_stdin_twice(self):
        self.assertEqual(run("-", "-", stdin=handoff()).returncode, 2)

    def test_missing_file(self):
        result = run("does-not-exist.md")
        self.assertEqual(
            (result.returncode, result.stderr),
            (2, "does-not-exist.md: cannot read: No such file or directory\n"),
        )

    def test_missing_file_does_not_stop_other_checks(self):
        bad = INVALID / "invalid-tier.md"
        result = run("does-not-exist.md", bad)
        self.assertEqual(result.returncode, 2)
        self.assertIn(f"{bad}: {EXPECTED['invalid-tier']}", result.stderr.splitlines())


if __name__ == "__main__":
    unittest.main()

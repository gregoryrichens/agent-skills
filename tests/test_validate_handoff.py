import json
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "margaret-hamilton" / "scripts" / "validate-handoff"
# Every handoff under test is written here by setUpModule and removed after the run.
TMP = tempfile.TemporaryDirectory()
FIXTURES = Path(TMP.name)
VALID = FIXTURES / "valid"
INVALID = FIXTURES / "invalid"
MODULE_FIXTURES = INVALID / "modules"
MODULES_YAML = MODULE_FIXTURES / "modules.yaml"

BODY = """
## Goal

Add a `--json` flag to the report command.

## Context

The report command lives in `src/report/cli.py`.

## Constraints

- Keep the plain-text output unchanged.
"""

BASE = (
    """---
id: report-json
kind: feature
tier: sonnet
model: Claude Sonnet 5.5
effort: medium
why: multi-file feature, no sensitive or complex core logic
files:
  modify:
    - src/report/cli.py
branch: report-json
done_checks:
  full:
    - python3 -m unittest discover -s tests
---
"""
    + BODY
)


def vary(*changes):
    """BASE with each (old, new) replacement applied. Each old must occur exactly once."""
    text = BASE
    for old, new in changes:
        if text.count(old) != 1:
            raise ValueError(f"expected one occurrence of {old!r}, found {text.count(old)}")
        text = text.replace(old, new)
    return text


def add(lines):
    """A change that appends lines to the end of the frontmatter."""
    return ("\n---\n\n", f"\n{lines}\n---\n\n")


def body(text):
    """A change that replaces the whole body."""
    return (BODY, "\n" + text)


def kind(name):
    return ("kind: feature", f"kind: {name}")


HAIKU = [
    ("tier: sonnet", "tier: haiku"),
    ("Claude Sonnet 5.5", "Claude Haiku 5.5"),
    ("effort: medium", "effort: low"),
]
MODIFY = "  modify:\n    - src/report/cli.py"

VALID_HANDOFFS = {
    "cleanup": vary(
        kind("cleanup"),
        *HAIKU,
        ("    - python3", '    - "! git grep -n legacy_export -- src"\n    - python3'),
    ),
    "codemod": vary(
        kind("codemod"),
        ("effort: medium", "effort: high"),
        (
            MODIFY,
            "  create:\n    - codemods/print-to-logger/rule.yml\n    - codemods/print-to-logger/rule-test.yml",
        ),
    ),
    "feature": vary(
        (
            "files:\n",
            "module: report\ncross_module_reason: the flag is documented in the shared docs\nfiles:\n",
        ),
        (
            MODIFY,
            """  create:
    - src/report/json_output.py
    - tests/report/test_json_output.py
  modify:
    - src/report/cli.py
    - docs/reports.md
  do_not_touch:
    - src/report/html/""",
        ),
        (
            "  full:\n",
            "  fast:\n    - python3 -m unittest tests.report.test_json_output\n  full:\n",
        ),
        add("base: main\nnew_dependencies: []\nmay_update_snapshots: false\nrisk: normal"),
    ),
    "fix": vary(kind("fix"), *HAIKU),
    "migration": vary(
        kind("migration"),
        ("files:\n", "module: billing\nfiles:\n"),
        ("src/report/cli.py\nbranch", "src/billing/**\nbranch"),
        add("base: logger-codemod"),
    ),
    "preamble": "Use the scotty skill.\n\n" + BASE,
    "revision": vary(kind("fix"), add("pr: https://github.com/example/widgets/pull/42")),
    "rewrite": vary(
        kind("rewrite"),
        ("effort: medium", "effort: high"),
        add("may_update_snapshots: true\nnew_dependencies:\n  - hypothesis==6.100.0"),
        (
            "- Keep the plain-text output unchanged.\n",
            """- Run a differential test of the old tokenizer against the new one before removing the old one.

```markdown
## Goal

A heading inside a code block is not a section of the handoff.
```
""",
        ),
    ),
    "tests": vary(
        kind("tests"),
        ("tier: sonnet", "tier: opus"),
        ("Claude Sonnet 5.5", "Claude Opus 5.5"),
        ("effort: medium", "effort: xhigh"),
        (MODIFY, "  create:\n    - tests/test_parser.py\n  do_not_touch:\n    - src/"),
        add("risk: high"),
    ),
}


def modify_path(path):
    return ("src/report/cli.py\nbranch", f"{path}\nbranch")


INVALID_HANDOFFS = {
    "absolute-path": vary(modify_path("/etc/hosts")),
    "blank-string": vary(("Claude Sonnet 5.5", '"   "')),
    "codemod-outside-codemods": vary(kind("codemod")),
    "create-do-not-touch-overlap": vary(
        (MODIFY, "  create:\n    - scotty/notes.md\n  do_not_touch:\n    - scotty/")
    ),
    "create-modify-overlap": vary(
        (MODIFY, "  create:\n    - src/report/cli.py\n  modify:\n    - ./src/report/cli.py")
    ),
    "duplicate-heading": vary(
        body(
            "## Goal\n\nDo it.\n\n## Context\n\nOne.\n\n## Context\n\nTwo.\n\n## Constraints\n\nNone.\n"
        )
    ),
    "duplicate-key": vary(add("effort: high")),
    "effort-max": vary(("effort: medium", "effort: max")),
    "empty-done-checks-full": vary(
        ("full:\n    - python3 -m unittest discover -s tests", "full: []")
    ),
    "empty-goal": vary(body("## Goal\n\n## Context\n\nSome.\n\n## Constraints\n\nNone.\n")),
    "frontmatter-not-a-mapping": "---\n- id: report-json\n- kind: feature\n---\n" + BODY,
    "headings-out-of-order": vary(
        body("## Goal\n\nDo it.\n\n## Constraints\n\nNone.\n\n## Context\n\nSome.\n")
    ),
    "invalid-effort": vary(("effort: medium", "effort: extreme")),
    "invalid-id": vary(("id: report-json", "id: Report_JSON")),
    "invalid-kind": vary(kind("chore")),
    "invalid-pr-url": vary(add('pr: "#42"')),
    "invalid-risk": vary(add("risk: low")),
    "invalid-tier": vary(("tier: sonnet", "tier: fable")),
    "invalid-yaml": vary(
        ("why: multi-file feature, no sensitive or complex core logic", "why: 'unclosed")
    ),
    "missing-heading": vary(body("## Goal\n\nDo it.\n\n## Constraints\n\nNone.\n")),
    "missing-required-field": vary(("branch: report-json\n", "")),
    "modify-do-not-touch-overlap": vary(
        (MODIFY, MODIFY + '\n  do_not_touch:\n    - "src/**/*.py"')
    ),
    "multiline-why": vary(
        (
            "why: multi-file feature, no sensitive or complex core logic",
            "why: |-\n  multi-file feature\n  and also a second line",
        )
    ),
    "no-files": vary((MODIFY, "  do_not_touch:\n    - README.md")),
    "no-frontmatter": "## Goal\n\nDo it.\n\n## Context\n\n## Constraints\n",
    "not-utf8": BASE.encode().replace(
        b"multi-file feature, no sensitive or complex core logic", b"caf\xe9"
    ),
    "parent-dir-in-path": vary(modify_path("src/../../secrets.txt")),
    "path-is-repo-root": vary(modify_path("./")),
    "unknown-done-checks-field": vary(
        ("python3 -m unittest discover -s tests", "make test\n  slow:\n    - make e2e")
    ),
    "unknown-field": vary(add("priority: urgent")),
    "unknown-files-field": vary((MODIFY, MODIFY + "\n  delete:\n    - src/report/old.py")),
    "unterminated-frontmatter": vary(
        ("---\n" + BODY, "\n## Goal\n\nDo it.\n\n## Context\n\n## Constraints\n")
    ),
    "wrong-type": vary(add("may_update_snapshots: sometimes")),
}


def module_handoff(module, *paths):
    listed = "\n    - ".join(paths)
    return vary(
        ("files:\n", f"module: {module}\nfiles:\n"),
        ("src/report/cli.py\nbranch", f"{listed}\nbranch"),
    )


MODULE_HANDOFFS = {
    "module-without-path": module_handoff("orphan", "src/orphan/a.py"),
    "outside-module": module_handoff("report", "src/report/cli.py", "src/billing/invoice.py"),
    "unknown-module": module_handoff("search", "src/search/index.py"),
}

MODULES = """report:
  path: src/report
  owner: reporting
billing:
  path: src/billing/
  owner: payments
orphan:
  owner: nobody
"""

# Fixture name -> the one error it triggers, without the `<path>: ` prefix.
EXPECTED = {
    "absolute-path": 'files.modify[0]: path must be relative to the repo root; got "/etc/hosts"',
    "blank-string": 'model: must not be blank; got "   "',
    "codemod-outside-codemods": "kind codemod must create or modify a file under codemods/",
    "create-do-not-touch-overlap": 'files.create "scotty/notes.md" overlaps files.do_not_touch "scotty/"',
    "create-modify-overlap": 'files.create "src/report/cli.py" overlaps files.modify "./src/report/cli.py"',
    "duplicate-heading": "duplicate heading '## Context'",
    "duplicate-key": 'invalid YAML in frontmatter: found duplicate key "effort" with value "high" (original value: "medium") (line 15)',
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


BASE_SHA = "a" * 40
HEAD_SHA = "b" * 40
OPUS = {"providerInstanceId": "claudeAgent", "model": "claude-opus-5-5"}
OPUS_OTHER_FAMILY = {"providerInstanceId": "codex", "model": "gpt-6.2-astra"}


REVIEW_HEADINGS = (
    "## Pull request",
    "## Intended outcome",
    "## Requirements",
    "## Prior findings",
    "## Standards",
)


def review_task(
    base=BASE_SHA, head=HEAD_SHA, prior="None.", outcome="Add the --json flag.", extra=""
):
    """A review request in the format of references/independent-review.md."""
    return f"""Use the code-reviewer skill.

## Pull request

- Link: https://github.com/example/widgets/pull/42
- Base: {base}
- Head: {head}

## Intended outcome

{outcome}

## Requirements

- The plain-text output is unchanged.

## Prior findings

{prior}

## Standards

af7fb4593e39c10fceba423d5270a1c05c3b9831 code-design/principles.md code-02
{extra}"""


def review_args(role="review", target=OPUS):
    return ("--role", role, "--target", json.dumps(target))


def run(*args, stdin=None, cwd=ROOT):
    return subprocess.run(
        [str(SCRIPT), *map(str, args)],
        input=stdin,
        cwd=cwd,
        capture_output=True,
        check=False,
        text=True,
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
    unittest.addModuleCleanup(TMP.cleanup)
    for directory, handoffs in [
        (VALID, VALID_HANDOFFS),
        (INVALID, INVALID_HANDOFFS),
        (MODULE_FIXTURES, MODULE_HANDOFFS),
    ]:
        directory.mkdir()
        for name, content in handoffs.items():
            data = content if isinstance(content, bytes) else content.encode()
            (directory / f"{name}.md").write_bytes(data)
    MODULES_YAML.write_text(MODULES)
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
        self.assertEqual(
            {path.stem for path in MODULE_FIXTURES.glob("*.md")}, set(EXPECTED_WITH_MODULES)
        )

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
        text = handoff(
            files="  modify: [/etc/hosts, ../up]", kind="chore", extra="risk: low\npriority: urgent"
        )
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
        # One side is a plain path, whichever list it is in.
        for create, do_not_touch in [
            ("a/b.py", "a/b.py"),
            ("a//./b.py", "a/b.py"),
            ("a/b.py", "a"),
            ("a", "a/b.py"),
            ("a/b/c.py", "a/**"),
            ("a/**", "a/b/c.py"),
            ("a/b.py", "a/*.py"),
            ("a/*.py", "a/b.py"),
            ("a/b?.py", "a/bc.py"),
            ("a/bc.py", "a/b?.py"),
            ("a/b.py", "**/*.py"),
            ("**/*.py", "a/b.py"),
            ("a/", "a/b.py"),
            ("a/b.py", "a/"),
        ]:
            with self.subTest(create=create, do_not_touch=do_not_touch):
                self.assertTrue(self.overlap(create, do_not_touch))

    def test_not_overlapping(self):
        for create, do_not_touch in [
            ("a/b.py", "a/c.py"),
            ("ab/c.py", "a/"),
            ("a/b.md", "a/*.py"),
            ("a/*.py", "a/b.md"),
            ("a/b/c.py", "a/*.py"),
            ("a/**/*.py", "b/**"),
        ]:
            with self.subTest(create=create, do_not_touch=do_not_touch):
                self.assertFalse(self.overlap(create, do_not_touch))

    def test_two_wildcard_entries_are_not_compared(self):
        # Only plain-path entries are tested for overlap. Scotty's guard and check-scope
        # still stop an edit to a protected file that two such entries would have shared.
        for create, do_not_touch in [
            ("src/*.py", "**/*.py"),
            ("a/**/*.py", "a/b/**"),
            ("a/b?.py", "a/*1.py"),
        ]:
            with self.subTest(create=create, do_not_touch=do_not_touch):
                self.assertFalse(self.overlap(create, do_not_touch))

    def test_square_brackets_are_a_character_class(self):
        # Entries follow PurePath.full_match, so [id] matches i or d, not the name "[id]".
        for create, do_not_touch, expected in [
            ("a/i/page.tsx", "a/[id]/page.tsx", True),
            ("a/[id]/page.tsx", "a/d/page.tsx", True),
            ("a/[id]/page.tsx", "a/x/page.tsx", False),
            ("a/x/page.tsx", "a/[!x]/page.tsx", False),
            ("a/[id]/page.tsx", "a/[id]/page.tsx", False),  # two wildcard entries: not compared
        ]:
            with self.subTest(create=create, do_not_touch=do_not_touch):
                self.assertEqual(self.overlap(create, do_not_touch), expected)

    def test_square_brackets_are_accepted_in_an_entry(self):
        result = run("-", stdin=handoff(files="  modify: ['a/[id]/page.tsx']"))
        self.assertEqual((result.returncode, result.stderr), (0, ""))

    def test_files_omitted(self):
        text = handoff().replace("files:\n  modify: [src/report/cli.py]\n", "")
        result = run("-", stdin=text)
        self.assertEqual((result.returncode, result.stderr), (1, f"-: {EXPECTED['no-files']}\n"))


class Kinds(unittest.TestCase):
    def test_codemod_may_modify_a_file_under_codemods(self):
        result = run("-", stdin=handoff(kind="codemod", files="  modify: [codemods/rule.yml]"))
        self.assertEqual((result.returncode, result.stderr), (0, ""))

    def test_codemod_may_list_the_codemods_directory(self):
        for path in ["codemods/", "codemods"]:
            with self.subTest(path):
                result = run("-", stdin=handoff(kind="codemod", files=f"  modify: ['{path}']"))
                self.assertEqual((result.returncode, result.stderr), (0, ""))

    def test_codemods_py_is_not_the_codemods_directory(self):
        result = run("-", stdin=handoff(kind="codemod", files="  modify: [codemods.py]"))
        self.assertEqual(
            (result.returncode, result.stderr), (1, f"-: {EXPECTED['codemod-outside-codemods']}\n")
        )

    def test_codemods_must_be_the_top_level_directory(self):
        result = run("-", stdin=handoff(kind="codemod", files="  create: [src/codemods/rule.yml]"))
        self.assertEqual(
            (result.returncode, result.stderr), (1, f"-: {EXPECTED['codemod-outside-codemods']}\n")
        )


class Modules(unittest.TestCase):
    outside = MODULE_HANDOFFS["outside-module"]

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
            (result.returncode, result.stderr),
            (1, f"-: {EXPECTED_WITH_MODULES['outside-module']}\n"),
        )

    def test_cross_module_reason_allows_outside_files(self):
        text = self.outside.replace(
            "module: report", "module: report\ncross_module_reason: shared type"
        )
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
                (
                    '-: files.modify[1]: "src/reporting/b.py" is outside module "report" (src/report); '
                    "set cross_module_reason"
                ),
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


class ReviewDispatch(unittest.TestCase):
    """validate-handoff on a review request, with the role and target of its dispatch."""

    def check(self, task=None, args=None):
        result = run(
            *(review_args() if args is None else args),
            "-",
            stdin=review_task() if task is None else task,
        )
        return result.returncode, result.stderr

    def assert_rejected(self, expected, task=None, args=None):
        status, errors = self.check(task, args)
        self.assertEqual(status, 1, errors)
        self.assertIn(expected, errors)

    def test_valid_review_is_accepted_on_either_opus_tier_provider(self):
        for target in (OPUS, OPUS_OTHER_FAMILY):
            with self.subTest(target=target):
                self.assertEqual(self.check(args=review_args(target=target)), (0, ""))

    def test_prior_findings_and_a_full_review_request_are_accepted(self):
        task = review_task(
            prior="1. `cli.py:10` returns early. Fixed in abc1234.",
            outcome="Full review: the design changed.",
        )
        self.assertEqual(self.check(task), (0, ""))

    def test_review_effort_is_not_checked(self):
        """agents/HOOKS.md says so: only the provider and the model of the target are read."""
        target = OPUS | {"options": {"effort": "low"}}
        self.assertEqual(self.check(args=review_args(target=target)), (0, ""))

    def test_review_without_a_target_is_rejected(self):
        self.assert_rejected("review dispatch has no target", args=("--role", "review"))

    def test_targets_outside_the_opus_tier_are_rejected(self):
        wrong = {
            "sonnet": OPUS | {"model": "claude-sonnet-5-5"},
            "haiku": OPUS | {"model": "claude-haiku-5-5"},
            "other tier": OPUS_OTHER_FAMILY | {"model": "gpt-6.2-sol"},
            "model under another provider": OPUS | {"model": "gpt-6.2-astra"},
            "unknown model": OPUS | {"model": "claude-opus-9"},
            "no model": {"providerInstanceId": "claudeAgent"},
        }
        for name, target in wrong.items():
            with self.subTest(name):
                self.assert_rejected(
                    "is not in the Opus tier of models.yaml", args=review_args(target=target)
                )

    def test_review_role_is_required(self):
        for role in ("implementation", ""):
            with self.subTest(role=role):
                self.assert_rejected("role must be review", args=review_args(role=role))

    def test_review_without_dispatch_options_is_rejected(self):
        result = run("-", stdin=review_task())
        self.assertEqual(result.returncode, 1)
        self.assertIn("role must be review", result.stderr)
        self.assertIn("review dispatch has no target", result.stderr)

    def test_engineer_handoff_sent_as_a_review_is_rejected(self):
        for name, task in {
            "under the review preamble": "Use the code-reviewer skill.\n\n"
            + VALID_HANDOFFS["feature"],
            "with the review role": "Use the scotty skill.\n\n" + VALID_HANDOFFS["feature"],
            "inside a review request": review_task(extra="\nUse the scotty skill.\n"),
        }.items():
            with self.subTest(name):
                self.assert_rejected("the task is an engineer handoff, not a review request", task)

    def test_quoted_examples_and_horizontal_rules_are_part_of_a_valid_review(self):
        quoted = (
            "\n```markdown\nUse the scotty skill.\n\n---\nkind: feature\n---\n## Goal\n```\n"
            "\n> Use the scotty skill.\n"
        )
        rules = "\n---\n\nkind: feature\n\n---\n"
        for name, task in {
            "an engineer handoff quoted in a code block": review_task(extra=quoted),
            "horizontal rules around a kind line": review_task(extra=rules),
            "horizontal rules before the first heading": review_task().replace(
                "\n## Pull request", "\n---\n\n## Pull request", 1
            ),
        }.items():
            with self.subTest(name):
                self.assertEqual(self.check(task), (0, ""))

    def test_engineer_assignment_in_the_opening_is_rejected_even_next_to_a_fence(self):
        fenced = "```\nexample\n```\n"
        opening = "Use the code-reviewer skill.\n\n" + fenced
        for name, task in {
            "frontmatter with done_checks": review_task().replace(
                "Use the code-reviewer skill.\n", opening + "---\ndone_checks: {}\n---\n", 1
            ),
            "frontmatter with kind": review_task().replace(
                "Use the code-reviewer skill.\n", opening + "---\nkind: fix\n---\n", 1
            ),
            "the scotty line outside any code block": review_task(
                extra=fenced + "\nUse the scotty skill.\n"
            ),
        }.items():
            with self.subTest(name):
                self.assert_rejected("the task is an engineer handoff, not a review request", task)

    def test_review_request_sections_are_required(self):
        for heading in REVIEW_HEADINGS:
            with self.subTest(heading=heading):
                task = review_task().replace(heading + "\n", "## Other\n")
                self.assert_rejected(f"missing heading '{heading}'", task)

    def test_review_without_any_heading_reports_every_section_missing(self):
        fenced = "```markdown\n" + review_task().split("\n", 2)[2] + "```\n"
        cases = {
            "plain prose": "Use the code-reviewer skill.\n\nPlease review PR 42 for me.\n",
            "preamble only": "Use the code-reviewer skill.\n",
            "headings only inside a code fence": "Use the code-reviewer skill.\n\n" + fenced,
        }
        for name, task in cases.items():
            with self.subTest(name):
                result = run(*review_args(), "-", stdin=task)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertNotIn("Traceback", result.stderr)
                self.assertEqual(
                    result.stderr.splitlines(),
                    [f"-: missing heading '{h}'" for h in REVIEW_HEADINGS],
                )

    def test_empty_and_duplicate_sections_are_rejected(self):
        self.assert_rejected(
            "'## Standards' is empty",
            review_task().replace(
                "af7fb4593e39c10fceba423d5270a1c05c3b9831 code-design/principles.md code-02", ""
            ),
        )
        self.assert_rejected(
            "duplicate heading '## Requirements'",
            review_task(extra="\n## Requirements\n\nAgain.\n"),
        )

    def test_pull_request_details_must_be_real(self):
        cases = {
            "'Base:' line": review_task(base="main"),
            "'Head:' line": review_task(head=HEAD_SHA[:7]),
            "'Link:' line": review_task().replace(
                "https://github.com/example/widgets/pull/42", "#42"
            ),
            "are the same commit": review_task(head=BASE_SHA),
        }
        for expected, task in cases.items():
            with self.subTest(expected):
                self.assert_rejected(expected, task)

    def test_models_file_that_cannot_be_read_is_reported(self):
        self.assert_rejected(
            "cannot read", args=(*review_args(), "--models", "/nonexistent/models.yaml")
        )

    def test_malformed_target_is_a_usage_error(self):
        result = run("--role", "review", "--target", "{nope", "-", stdin=review_task())
        self.assertEqual(result.returncode, 2)


class EngineerDispatch(unittest.TestCase):
    """The role and target of an engineer dispatch don't change what a handoff is checked for."""

    def test_valid_handoffs_still_pass_with_dispatch_options(self):
        for role in ("implementation", "general", ""):
            with self.subTest(role=role):
                result = run(
                    "--role",
                    role,
                    "--target",
                    json.dumps(OPUS | {"model": "claude-sonnet-5-5"}),
                    "-",
                    stdin=handoff(),
                )
                self.assertEqual((result.returncode, result.stderr), (0, ""))

    def test_malformed_handoffs_report_the_same_errors_with_and_without_options(self):
        for name in ("missing-heading", "invalid-tier", "no-files"):
            with self.subTest(name):
                plain = run("-", stdin=INVALID_HANDOFFS[name])
                with_options = run(
                    *review_args(role="implementation"), "-", stdin=INVALID_HANDOFFS[name]
                )
                self.assertEqual(plain.returncode, 1)
                self.assertEqual(
                    (with_options.returncode, with_options.stderr), (plain.returncode, plain.stderr)
                )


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

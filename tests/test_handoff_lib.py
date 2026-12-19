"""Tests for lib/handoff.py, the code margaret-hamilton and scotty share.

The library needs ruamel.yaml, which these tests don't install: each test sends its cases
as JSON to a short Python program that `uv run` starts with the pin the scripts declare.
"""

import json
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIB = ROOT / "lib"
SCRIPTS = [
    ROOT / "margaret-hamilton" / "scripts" / "validate-handoff",
    ROOT / "scotty" / "scripts" / "scope-guard",
    ROOT / "scotty" / "scripts" / "check-scope",
]
PIN = re.search(r'"(ruamel\.yaml==[^"]+)"', SCRIPTS[1].read_text(encoding="utf-8"))[1]

PROGRAM = """
import json, sys
sys.path.insert(0, sys.argv[1])
import handoff
cases = json.load(sys.stdin)
{body}
"""


def library(body, cases):
    """Run `body` with the library imported as `handoff` and the cases as `cases`; return its JSON output."""
    result = subprocess.run(
        [
            "uv",
            "run",
            "--no-project",
            "--python",
            ">=3.13",
            "--with",
            PIN,
            "python",
            "-I",
            "-c",
            PROGRAM.format(body=body),
            str(LIB),
        ],
        input=json.dumps(cases),
        capture_output=True,
        check=False,
        text=True,
        timeout=120,
    )
    if result.returncode != 0:
        raise AssertionError(result.stderr)
    return json.loads(result.stdout)


def match_all(cases):
    """cases is a list of [entry, path]; return the list of results."""
    return library("print(json.dumps([handoff.matches(e, p) for e, p in cases]))", cases)


class MatchesTest(unittest.TestCase):
    def check(self, covered, not_covered):
        cases = [[e, p] for e, p in covered + not_covered]
        results = match_all(cases)
        for (entry, path), result in zip(cases, results, strict=False):
            with self.subTest(entry=entry, path=path):
                self.assertEqual(result, [entry, path] in [list(c) for c in covered])

    def test_file(self):
        self.check(
            [("LICENSE", "LICENSE"), ("src/app.py", "src/app.py")],
            [("LICENSE", "LICENSE.old"), ("LICENSE", "src/LICENSE"), ("src/app.py", "app.py")],
        )

    def test_plain_name_is_a_directory_too(self):
        self.check(
            [("vendor", "vendor/a.py"), ("vendor", "vendor/deep/a.py"), ("vendor", "vendor")],
            [("vendor", "vendored/a.py"), ("vendor", "src/vendor/a.py"), ("vendor/lib", "vendor")],
        )

    def test_trailing_slash(self):
        self.check(
            [("vendor/", "vendor/a.py"), ("vendor/", "vendor/x/y.py"), ("vendor/", "vendor")],
            [("vendor/", "vendor.py"), ("vendor/", "other/vendor/a.py")],
        )

    def test_trailing_slash_on_a_name_with_a_wildcard(self):
        self.check([("v*/", "vendor/a.py"), ("v*/", "v/a.py")], [("v*/", "x/a.py")])

    def test_star(self):
        self.check(
            [
                ("config/*.yaml", "config/prod.yaml"),
                ("*.lock", "uv.lock"),
                ("a*", "a"),
                ("a*", "abc"),
            ],
            [
                ("config/*.yaml", "config/nested/prod.yaml"),
                ("config/*.yaml", "config/prod.yml"),
                ("*.lock", "a/uv.lock"),
                ("a*", "ba"),
            ],
        )

    def test_star_matches_a_dotfile(self):
        self.check([("*", ".env"), ("src/*", "src/.hidden")], [])

    def test_question_mark(self):
        self.check(
            [("a?.py", "ab.py"), ("?", "x")], [("a?.py", "a.py"), ("a?.py", "abc.py"), ("?", "xy")]
        )

    def test_double_star(self):
        self.check(
            [
                ("**/*.lock", "uv.lock"),
                ("**/*.lock", "a/b/uv.lock"),
                ("a/**/c.py", "a/c.py"),
                ("a/**/c.py", "a/b/b/c.py"),
                ("**", "anything/at/all"),
                ("a/**", "a"),
                ("a/**", "a/b/c"),
                ("a/**/**", "a"),
            ],
            [("**/*.lock", "uv.locks"), ("a/**/c.py", "x/a/c.py"), ("a/**", "b/a")],
        )

    def test_wildcard_characters_in_the_real_path_are_literal(self):
        self.check(
            [
                ("a*b", "a*b"),
                ("a?b", "a?b"),
                ("star*", "star*"),
                ("*", "*"),
                ("dir/", "dir/*"),
                ("dir", "dir/?"),
            ],
            [("a", "a*b"), ("lit*", "li"), ("dir/x", "dir/*"), ("x*", "*x")],
        )

    def test_a_name_with_a_literal_star_is_covered_by_its_own_entry_only_as_a_pattern(self):
        # The entry `a*` is a wildcard, so it covers a real file called `a*`; the plain
        # entry `a` does not.
        self.check([("a*", "a*")], [("a", "a*")])

    def test_square_brackets_are_a_character_class(self):
        self.check(
            [("LICEN[SC]E", "LICENSE"), ("a/[id]/page.tsx", "a/i/page.tsx"), ("[!a]x", "bx")],
            [("LICEN[SC]E", "LICENXE"), ("a/[id]/page.tsx", "a/[id]/page.tsx"), ("[!a]x", "ax")],
        )

    def test_path_is_normalised(self):
        self.check(
            [("src/a.py", "./src//a.py"), ("src/", "src/./a.py")], [("src/a.py", "src/b.py")]
        )

    def test_case_matters(self):
        self.check([("LICENSE", "LICENSE")], [("LICENSE", "license")])


class PathProblemTest(unittest.TestCase):
    def problems(self, paths):
        return library("print(json.dumps([handoff.path_problem(p) for p in cases]))", paths)

    def test_good_entries(self):
        paths = [
            "a",
            "a/b/",
            "a/*.py",
            "**/*.lock",
            "a?",
            "a/[id]/page.tsx",
            "naïve.txt",
            ".env",
            "a..b",
        ]
        self.assertEqual(self.problems(paths), [None] * len(paths))

    def test_not_relative(self):
        paths = ["/a", "~/a", "\\a", "C:/a", "c:\\a"]
        self.assertEqual(
            self.problems(paths), ["path must be relative to the repo root"] * len(paths)
        )

    def test_dot_dot(self):
        paths = ["../a", "a/../b", "a\\..\\b"]
        self.assertEqual(self.problems(paths), ["path must not contain '..'"] * len(paths))

    def test_repo_root(self):
        paths = [".", "./", "./."]
        problem = "path must name a file or directory inside the repo, not the repo root"
        self.assertEqual(self.problems(paths), [problem] * len(paths))


class HasWildcardTest(unittest.TestCase):
    def test_wildcards(self):
        paths = ["a", "a/b.py", "a]", "a*", "a?", "[a]", "a[", "**"]
        result = library("print(json.dumps([handoff.has_wildcard(p) for p in cases]))", paths)
        self.assertEqual(result, [False, False, False, True, True, True, True, True])


class FrontmatterTest(unittest.TestCase):
    def split(self, texts):
        return library("print(json.dumps([handoff.split_document(t) for t in cases]))", texts)

    def test_between_the_first_two_fences(self):
        [result] = self.split(["---\na: 1\n---\n\nbody\n---\nmore\n"])
        self.assertEqual(result, ["a: 1", "\nbody\n---\nmore\n", 2, None])

    def test_text_before_the_first_fence_is_ignored(self):
        [result] = self.split(["Use the scotty skill.\n\n---\na: 1\n---\nbody"])
        self.assertEqual(result, ["a: 1", "body", 4, None])

    def test_no_frontmatter(self):
        [result] = self.split(["just text\n"])
        self.assertEqual(result[0], None)
        self.assertIn("no frontmatter", result[3])

    def test_unterminated(self):
        [result] = self.split(["---\na: 1\n"])
        self.assertEqual(result[0], None)
        self.assertIn("unterminated frontmatter", result[3])

    def test_a_fence_may_have_trailing_spaces(self):
        [result] = self.split(["---  \na: 1\n---\t\nb"])
        self.assertEqual(result[:2], ["a: 1", "b"])


class LoadYamlTest(unittest.TestCase):
    def load(self, texts):
        return library(
            "print(json.dumps([handoff.load_yaml(t, 10) for t in cases], default=str))", texts
        )

    def test_loads_a_mapping(self):
        [(data, problem)] = self.load(["a: 1\nb: [x, y]\nc:\n  d: true\n"])
        self.assertEqual((data, problem), ({"a": 1, "b": ["x", "y"], "c": {"d": True}}, None))

    def test_duplicate_key_is_rejected_with_its_line(self):
        [(data, problem)] = self.load(["a: 1\nb: 2\na: 3\n"])
        self.assertIsNone(data)
        self.assertIn('found duplicate key "a"', problem)
        self.assertTrue(problem.endswith("(line 12)"), problem)

    def test_duplicate_key_in_a_nested_mapping(self):
        [(data, problem)] = self.load(["files:\n  create: [a]\n  create: [b]\n"])
        self.assertIsNone(data)
        self.assertIn('found duplicate key "create"', problem)

    def test_syntax_errors(self):
        for text in ("files: [unclosed\n", "why: 'unclosed", "a: 1\n---\nb: 2\n"):
            with self.subTest(text=text):
                [(data, problem)] = self.load([text])
                self.assertIsNone(data)
                self.assertRegex(problem, r"\(line \d+\)$")

    def test_python_tags_are_refused(self):
        [(data, problem)] = self.load(["x: !!python/object/apply:os.system [echo hi]\n"])
        self.assertIsNone(data)
        self.assertIn("could not determine a constructor", problem)

    def test_self_referencing_anchor_does_not_crash(self):
        result = library(
            "print(json.dumps([handoff.load_yaml(t)[1] for t in cases]))", ["a: &x [*x]\n"]
        )
        self.assertEqual(result, [None])

    def test_empty_text_is_none(self):
        self.assertEqual(self.load([""]), [[None, None]])


class ReadHandoffTest(unittest.TestCase):
    """read_handoff on a directory the test builds."""

    def read(self, files):
        body = """
import os, tempfile
out = []
for content in cases:
    with tempfile.TemporaryDirectory() as root:
        if content is not None:
            with open(os.path.join(root, "HANDOFF.md"), "wb") as f:
                f.write(content.encode("utf-8", "surrogateescape"))
        try:
            out.append(["ok", handoff.read_handoff(root)])
        except handoff.HandoffError as e:
            out.append(["error", str(e).replace(root, "<root>")])
print(json.dumps(out))
"""
        return library(body, files)

    def test_reads_the_frontmatter(self):
        [(kind, data)] = self.read(
            ["Use the scotty skill.\n---\nbranch: x\nfiles:\n  modify: [a]\n---\n## Goal\n"]
        )
        self.assertEqual((kind, data), ("ok", {"branch": "x", "files": {"modify": ["a"]}}))

    def test_crlf_line_endings(self):
        [(kind, data)] = self.read(["---\r\nbranch: x\r\n---\r\n"])
        self.assertEqual((kind, data), ("ok", {"branch": "x"}))

    def test_what_it_refuses(self):
        cases = {
            None: "can't read <root>/HANDOFF.md",
            "": "no frontmatter",
            "---\nnever closed\n": "unterminated frontmatter",
            "---\nfiles: [unclosed\n---\n": "can't parse <root>/HANDOFF.md",
            "---\n- a list\n---\n": "frontmatter is not a YAML mapping",
            "---\n---\n": "frontmatter is not a YAML mapping",
            "---\nfiles:\n  do_not_touch: [LICENSE]\n  do_not_touch: []\n---\n": 'found duplicate key "do_not_touch"',
        }
        results = self.read(list(cases))
        for (content, expected), (kind, message) in zip(cases.items(), results, strict=False):
            with self.subTest(content=content):
                self.assertEqual(kind, "error")
                self.assertIn(expected, message)

    def test_not_utf8(self):
        [(kind, message)] = self.read(["---\n\udcff\n---\n"])
        self.assertEqual(kind, "error")
        self.assertIn("can't read", message)


class EntriesTest(unittest.TestCase):
    def entries(self, cases):
        body = """
out = []
for data, key in cases:
    try:
        out.append(["ok", handoff.entries(data, key)])
    except handoff.HandoffError as e:
        out.append(["error", str(e)])
print(json.dumps(out))
"""
        return library(body, cases)

    def test_lists_the_entries(self):
        result = self.entries(
            [
                [{"files": {"modify": ["a", "b/"]}}, "modify"],
                [{}, "modify"],
                [{"files": {}}, "create"],
            ]
        )
        self.assertEqual(result, [["ok", ["a", "b/"]], ["ok", []], ["ok", []]])

    def test_refuses_what_it_cannot_use(self):
        cases = [
            [{"files": "x"}, "modify"],
            [{"files": {"modify": "a"}}, "modify"],
            [{"files": {"modify": [7]}}, "modify"],
            [{"files": {"modify": ["  "]}}, "modify"],
            [{"files": {"modify": ["/etc"]}}, "modify"],
            [{"files": {"modify": ["../up"]}}, "modify"],
        ]
        for case, (kind, _) in zip(cases, self.entries(cases), strict=False):
            with self.subTest(case=case):
                self.assertEqual(kind, "error")


class ScriptHeaderTest(unittest.TestCase):
    """PEP 723 has no include, so each script repeats the pin. They must agree."""

    def header(self, script):
        text = script.read_text(encoding="utf-8")
        return re.search(r"# /// script\n((?:#.*\n)+?)# ///", text)[1]

    def test_same_ruamel_pin_everywhere(self):
        for script in SCRIPTS:
            with self.subTest(script=script.name):
                self.assertEqual(re.findall(r'"(ruamel\.yaml[^"]*)"', self.header(script)), [PIN])

    def test_exact_pin(self):
        self.assertRegex(PIN, r"^ruamel\.yaml==\d+(\.\d+)+$")

    def test_python_313(self):
        for script in SCRIPTS:
            with self.subTest(script=script.name):
                self.assertIn('requires-python = ">=3.13"', self.header(script))

    def test_no_pyyaml(self):
        for path in [LIB / "handoff.py", *SCRIPTS]:
            with self.subTest(path=path.name):
                text = path.read_text(encoding="utf-8")
                self.assertNotRegex(text, r"pyyaml|import yaml")

    def test_scripts_find_the_library_from_their_resolved_path(self):
        for script in SCRIPTS:
            with self.subTest(script=script.name):
                self.assertIn(
                    'Path(__file__).resolve().parents[2] / "lib"',
                    script.read_text(encoding="utf-8"),
                )


if __name__ == "__main__":
    unittest.main()

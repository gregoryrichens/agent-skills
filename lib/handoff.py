"""What the skills' scripts share about a handoff: reading it and matching paths against it.

A handoff is YAML frontmatter between two `---` lines, then a Markdown body. Any text
before the opening `---` line is ignored.

Imported by margaret-hamilton/scripts/validate-handoff and by scotty/scripts/scope-guard
and scotty/scripts/check-scope. Each finds this folder from its own resolved path, so a
symlinked install still reaches it. Needs Python 3.13 (PurePosixPath.full_match) and
ruamel.yaml; the importing script's PEP 723 header installs the latter.

Entry syntax. A `files.*` entry is a path relative to the repo root, written with `/`.
Wildcards follow Python's pathlib pattern language, as PurePath.full_match reads it, with
`*`, `?`, `[...]` and a whole segment `**`: see "Pattern language" in
https://docs.python.org/3/library/pathlib.html. This module adds only that an entry
whose last segment has no wildcard, or that ends in `/`, may be a directory, so it also
covers everything under it. The real path an entry is tested against is taken literally.
"""

import os
import re
import subprocess
from pathlib import PurePosixPath

from ruamel.yaml import YAML
from ruamel.yaml.error import MarkedYAMLError, YAMLError

HANDOFF = "HANDOFF.md"


class HandoffError(Exception):
    """Something that stops a check from running. The message says what."""


def split_document(text):
    """Return (frontmatter, body, first frontmatter line number, structural error)."""
    lines = text.split("\n")
    fences = [i for i, line in enumerate(lines) if line.rstrip() == "---"]
    if not fences:
        return None, text, 0, "no frontmatter: expected a line containing only ---"
    start = fences[0] + 1
    if len(fences) < 2:
        return (
            None,
            "\n".join(lines[start:]),
            0,
            "unterminated frontmatter: expected a closing --- line",
        )
    end = fences[1]
    return "\n".join(lines[start:end]), "\n".join(lines[end + 1 :]), start + 1, None


def load_yaml(text, first_line=1):
    """Return (data, None), or (None, a one-line description of the problem).

    ruamel.yaml rejects a repeated key, which would otherwise silently keep the last one.
    """
    try:
        return YAML(typ="safe", pure=True).load(text), None
    except MarkedYAMLError as e:
        problem = " ".join((e.problem or e.context or "could not parse").split())
        mark = e.problem_mark or e.context_mark
        return None, f"{problem} (line {mark.line + first_line})" if mark else problem
    except (YAMLError, ValueError, RecursionError) as e:
        return None, " ".join(str(e).split()) or type(e).__name__


def read_handoff(root):
    """Return the frontmatter of <root>/HANDOFF.md as a dict. Raise HandoffError if it can't."""
    path = os.path.join(root, HANDOFF)
    try:
        with open(path, "rb") as file:
            text = file.read().decode("utf-8").replace("\r\n", "\n")
    except (OSError, UnicodeDecodeError) as e:
        raise HandoffError(f"can't read {path}: {e}") from e
    frontmatter, _, first_line, structural = split_document(text)
    if structural:
        raise HandoffError(f"can't parse {path}: {structural}")
    data, problem = load_yaml(frontmatter, first_line)
    if problem:
        raise HandoffError(f"can't parse {path}: {problem}")
    if not isinstance(data, dict):
        raise HandoffError(f"can't parse {path}: frontmatter is not a YAML mapping")
    return data


def worktree_root(cwd):
    """The top of the git worktree that contains cwd, with symlinks resolved."""
    try:
        result = subprocess.run(
            ["git", "-C", cwd, "rev-parse", "--show-toplevel"],
            capture_output=True,
            check=False,
            timeout=10,
        )
    except (OSError, subprocess.SubprocessError) as e:
        raise HandoffError(f"can't run git to find the worktree root: {e}") from e
    root = os.fsdecode(result.stdout).rstrip("\n")
    if result.returncode != 0 or not root:
        raise HandoffError(
            f"{cwd} is not inside a git worktree, so there is no HANDOFF.md to check against"
        )
    return os.path.realpath(root)


def entries(data, key):
    """The paths listed in files.<key>. Raise HandoffError rather than skip one it can't use."""
    files = data.get("files", {})
    if not isinstance(files, dict):
        raise HandoffError(f"{HANDOFF}: files must be a mapping")
    value = files.get(key, [])
    if not isinstance(value, list):
        raise HandoffError(f"{HANDOFF}: files.{key} must be a list")
    for index, path in enumerate(value):
        if not isinstance(path, str) or not path.strip():
            raise HandoffError(f"{HANDOFF}: files.{key}[{index}] must be a non-blank string")
        problem = path_problem(path)
        if problem:
            raise HandoffError(f"{HANDOFF}: files.{key}[{index}]: {problem}; got {path!r}")
    return value


def segments(path):
    return [part for part in path.split("/") if part not in ("", ".")]


def has_wildcard(path):
    """Does the entry contain a character that full_match reads as a wildcard?"""
    return re.search(r"[*?\[]", path) is not None


def path_problem(path):
    """Why a files.* entry can't be used, or None."""
    if path.startswith(("/", "~", "\\")) or re.match(r"[A-Za-z]:[/\\]", path):
        return "path must be relative to the repo root"
    parts = re.split(r"[/\\]", path)
    if ".." in parts:
        return "path must not contain '..'"
    if not segments(path):
        return "path must name a file or directory inside the repo, not the repo root"
    return None


def pattern_for(path):
    """A path as glob segments. A plain name may be a directory, so it also covers its contents."""
    parts = segments(path)
    if path.endswith("/") or not has_wildcard(parts[-1]):
        parts.append("**")
    return tuple(parts)


def matches(entry, path):
    """Does a files.* entry cover this path, given relative to the repo root?

    A plain name or an entry ending in `/` covers itself and everything under it.
    The entry's wildcards are full_match's (see the module docstring); the path is literal.
    """
    pattern = list(pattern_for(entry))
    real = PurePosixPath(*segments(path))
    if real.full_match("/".join(pattern)):
        return True
    # full_match wants at least one segment where `**` stands last, so `codemods/**`
    # would miss `codemods` itself. Test the entry without its trailing `**` too.
    while pattern and pattern[-1] == "**":
        pattern.pop()
    return bool(pattern) and real.full_match("/".join(pattern))

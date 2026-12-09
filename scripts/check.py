#!/usr/bin/env python3
"""Repository checks for sigro-data. Standard library only; uses ruff if it is installed.

Run:  python3 scripts/check.py        (exit 0 = all checks pass, 1 = something to fix)

Used by the Claude Code Stop hook, the pre-push git hook and GitHub Actions, so the same rules
apply on every agent turn, before every push and on the server.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RELEASE_REPO = "firmanhadi21/sigro-data"
MAX_FILE_BYTES = 2 * 1024 * 1024
TOOLING_DIRS = {"scripts"}
LICENCE_HEADING = re.compile(r"^##\s+.*(lisensi|licen[cs]e)", re.I | re.M)
RELEASE_LINK = re.compile(r"https://github\.com/([\w.-]+/[\w.-]+)/releases/download/([^/\s)]+)/")
MD_LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)\)|!\[[^\]]*\]\(([^)\s]+)\)")
SECRET_NAMES = re.compile(r"(^|/)(\.env(\..+)?|.*service[-_]?account.*\.json|.*-sa\.json|.*\.pem|.*\.key)$", re.I)

problems: list[str] = []


def fail(where: Path | str, msg: str) -> None:
    rel = where.relative_to(ROOT) if isinstance(where, Path) else where
    problems.append(f"{rel}: {msg}")


def repo_files() -> list[Path]:
    """Tracked files plus new untracked ones, honouring .gitignore."""
    out = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
        cwd=ROOT, capture_output=True, text=True, check=True,
    ).stdout
    return [ROOT / p for p in out.split("\0") if p and (ROOT / p).is_file()]


def course_dirs() -> list[Path]:
    return sorted(
        p for p in ROOT.iterdir()
        if p.is_dir() and not p.name.startswith(".") and p.name not in TOOLING_DIRS
    )


def check_courses() -> None:
    root_readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for course in course_dirs():
        readmes = sorted(course.glob("README*.md"))
        if not (course / "README.md").exists():
            fail(course, "course folder has no README.md")
        if f"]({course.name}/)" not in root_readme:
            fail(ROOT / "README.md", f"course folder '{course.name}/' is missing from the table")
        for readme in readmes:
            text = readme.read_text(encoding="utf-8")
            if not text.startswith("# "):
                fail(readme, "first line must be the '# <Course name> — ...' title")
            if not LICENCE_HEADING.search(text):
                fail(readme, "no '## Sumber dan lisensi' / '## Lisensi' / '## Sources and licences' section")
            for repo, tag in RELEASE_LINK.findall(text):
                check_release(readme, repo, tag, course.name)

    # Root table: each row's release tags must belong to that row's folder.
    for n, line in enumerate(root_readme.splitlines(), 1):
        folder = re.search(r"\]\(([\w-]+)/\)", line)
        for repo, tag in RELEASE_LINK.findall(line):
            if folder:
                check_release(f"README.md:{n}", repo, tag, folder.group(1))


def check_release(where, repo: str, tag: str, folder: str) -> None:
    if repo != RELEASE_REPO:
        fail(where, f"release link points to '{repo}', expected '{RELEASE_REPO}'")
    if not re.fullmatch(rf"{re.escape(folder)}-v\d+", tag):
        fail(where, f"release tag '{tag}' should be '{folder}-v<N>'")


def check_links(md_files: list[Path]) -> None:
    for md in md_files:
        in_fence = False
        for n, line in enumerate(md.read_text(encoding="utf-8").splitlines(), 1):
            if line.lstrip().startswith("```"):
                in_fence = not in_fence
            if in_fence:
                continue
            line = re.sub(r"``.*?``|`[^`]*`(?!\]\()", "", line)  # skip code spans, keep [`file`](link) labels
            for groups in MD_LINK.findall(line):
                target = next(g for g in groups if g)
                if re.match(r"^(https?:|mailto:|#)", target):
                    continue
                path = target.split("#", 1)[0]
                if path and not (md.parent / path).exists():
                    fail(md, f"line {n}: broken relative link '{target}'")


def check_notebooks(notebooks: list[Path]) -> None:
    for nb_path in notebooks:
        try:
            nb = json.loads(nb_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            fail(nb_path, f"not valid JSON ({e.msg}, line {e.lineno})")
            continue
        for i, cell in enumerate(nb.get("cells", [])):
            if cell.get("cell_type") == "code" and (cell.get("outputs") or cell.get("execution_count")):
                fail(nb_path, f"cell {i} has outputs; clear them before committing "
                              "(jupyter nbconvert --clear-output --inplace <file>)")
                break


def check_python(py_files: list[Path]) -> None:
    for py in py_files:
        try:
            compile(py.read_text(encoding="utf-8"), str(py), "exec")  # parse only; writes no .pyc
        except SyntaxError as e:
            fail(py, f"line {e.lineno}: syntax error: {e.msg}")
    ruff = shutil.which("ruff")
    if ruff and py_files:
        # Real errors only (undefined names, unused imports, syntax): style is not enforced.
        res = subprocess.run([ruff, "check", "--select", "E9,F", "--output-format", "concise",
                              *map(str, py_files)], cwd=ROOT, capture_output=True, text=True)
        if res.returncode:
            for line in res.stdout.splitlines():
                if line and not line.startswith(("Found", "[*]", "No fixes")):
                    problems.append(f"ruff: {line.replace(str(ROOT) + '/', '')}")


def check_shell(sh_files: list[Path]) -> None:
    for sh in sh_files:
        res = subprocess.run(["bash", "-n", str(sh)], capture_output=True, text=True)
        if res.returncode:
            fail(sh, f"bash syntax error: {res.stderr.strip()}")


def check_files(files: list[Path]) -> None:
    for f in files:
        rel = f.relative_to(ROOT).as_posix()
        if f.suffix.lower() == ".zip":
            fail(f, "zip packages belong in GitHub Releases, not in git")
        elif f.stat().st_size > MAX_FILE_BYTES:
            fail(f, f"{f.stat().st_size / 1e6:.1f} MB is over the 2 MB limit; put it in the course release")
        if SECRET_NAMES.search(rel) and not rel.endswith(".example"):
            fail(f, "looks like a credentials file; remove it and load secrets from the environment")
        elif f.suffix == ".json" and '"private_key"' in f.read_text(encoding="utf-8", errors="ignore"):
            fail(f, "contains a private_key; this must never be committed")


def main() -> int:
    files = repo_files()
    by_suffix = lambda s: [f for f in files if f.suffix == s]  # noqa: E731
    check_courses()
    check_links(by_suffix(".md"))
    check_notebooks(by_suffix(".ipynb"))
    check_python(by_suffix(".py"))
    check_shell(by_suffix(".sh") + [f for f in files if f.parent.name == ".githooks"])
    check_files(files)
    if problems:
        print(f"check.py: {len(problems)} problem(s)\n")
        print("\n".join(f"  - {p}" for p in problems))
        return 1
    print(f"check.py: OK ({len(course_dirs())} courses, {len(files)} files)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

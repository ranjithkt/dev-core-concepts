"""Builds every page of the course.

    .venv\\Scripts\\python.exe build\\build.py            (from the course folder; Windows)
    .venv/bin/python build/build.py                     (Linux, macOS)

Steps: read raw/numbers.json (written by the Rust crate), import each page module from
build/pages, write its kit spec to build/specs, render it with the work-summary kit, then
check the output: no kit warnings, no em dashes, no navy colours, no broken local links.
Run with page slugs as arguments to build only those pages.
"""

import ast
import colorsys
import importlib
import json
import re
import subprocess
import sys
import warnings
from pathlib import Path

COURSE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(COURSE / "build"))

from lib import course, core  # noqa: E402

KIT_RENDER = core.KIT / "render.py"
SPECS = COURSE / "build" / "specs"
_SPECIAL = {"NaN": float("nan"), "Infinity": float("inf"), "-Infinity": float("-inf")}


def _floats(x):
    """The Rust JSON writer stores non-finite floats as strings; turn them back into floats."""
    if isinstance(x, str):
        return _SPECIAL.get(x, x)
    if isinstance(x, list):
        return [_floats(v) for v in x]
    if isinstance(x, dict):
        return {k: _floats(v) for k, v in x.items()}
    return x


NUMBERS = _floats(json.loads((COURSE / "raw" / "numbers.json").read_text(encoding="utf-8")))

HEX = re.compile(r"#([0-9a-fA-F]{6})\b|#([0-9a-fA-F]{3})\b")
RGB = re.compile(r"rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)")


def pages() -> list[tuple[str, Path, str]]:
    """(module name, output path, slug)"""
    out = [("index", COURSE / "index.html", "index")]
    for slug, *_ in course.CHAPTERS:
        out.append((f"ch{slug[:2]}", COURSE / "chapters" / f"{slug}.html", slug))
    for slug, *_ in course.REFERENCE:
        out.append((slug.replace("-", "_"), COURSE / f"{slug}.html", slug))
    return out


def is_navy(r: int, g: int, b: int) -> bool:
    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    return 200 <= h * 360 <= 260 and s >= 0.20 and l <= 0.40


def scan(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    problems = []
    if "—" in text:
        problems.append("em dash found")
    # A LaTeX command like \approx inside a plain (non-raw) f-string becomes a control character (\a = bell).
    for ch in sorted(set(re.findall(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", text))):
        problems.append(f"control character U+{ord(ch):04X} (a backslash escape in a non-raw string?)")
    # A tab outside code blocks is almost always \t from "\times" or "\theta" in a non-raw string.
    if "\t" in re.sub(r"<pre[\s\S]*?</pre>", "", text):
        problems.append("tab character outside a code block (a \\t escape in a non-raw string, like \\times?)")
    for m in HEX.finditer(text):
        hx = m.group(1) or "".join(ch * 2 for ch in m.group(2))
        r, g, b = (int(hx[i : i + 2], 16) for i in (0, 2, 4))
        if is_navy(r, g, b):
            problems.append(f"navy colour #{hx}")
    for m in RGB.finditer(text):
        if is_navy(*(int(x) for x in m.groups())):
            problems.append(f"navy colour rgb{m.groups()}")
    visible = re.sub(r"<pre[\s\S]*?</pre>|<code>[\s\S]*?</code>|<math[\s\S]*?</math>|<style>[\s\S]*?</style>", "", text)
    for m in re.finditer(r"(?<![*\w])\*(?![*\s])[^*<>\n]{1,60}(?<!\s)\*(?![*\w])", visible):
        problems.append(f"literal asterisks {m.group(0)!r} (the kit has no *italics*; use **bold**)")
    for flag in re.findall(r"[\U0001F1E6-\U0001F1FF]{2}", visible):
        problems.append(f"flag emoji {flag} (Windows shows letters instead)")
    for href in re.findall(r'href="([^"#:]+\.html)(?:#[^"]*)?"', text):
        if not (path.parent / href).resolve().exists():
            problems.append(f"broken link {href}")
    # Links into a section (page.html#id) must land on an element with that id.
    for href, anchor in re.findall(r'href="([^"#:]+\.html)#([^"]+)"', text):
        target = (path.parent / href).resolve()
        if target.exists() and f'id="{anchor}"' not in target.read_text(encoding="utf-8"):
            problems.append(f"broken anchor {href}#{anchor}")
    return sorted(set(problems))


def source_problems() -> list[str]:
    """Compile every page module with SyntaxWarning as an error. Cached .pyc files hide these warnings,
    and an invalid escape such as "\\," or "\\c" inside a non-raw string is a LaTeX bug waiting to happen."""
    found = []
    for src in sorted((COURSE / "build").rglob("*.py")):
        code = src.read_text(encoding="utf-8")
        with warnings.catch_warnings():
            warnings.simplefilter("error", SyntaxWarning)
            try:
                compile(code, str(src), "exec")
            except (SyntaxWarning, SyntaxError) as e:
                found.append(f"{src.relative_to(COURSE)}: {e}")
                continue
        # Valid escapes can still break LaTeX: "\text" holds a tab, "\frac" a form feed, "\beta" a
        # backspace. No page string ever wants those characters, so any string constant holding one is a bug.
        if src.parent.name not in ("pages", "lib"):
            continue  # build.py itself searches for tabs on purpose
        for node in ast.walk(ast.parse(code)):
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and re.search(r"[\x07-\x0d]", node.value.replace("\n", "")):
                found.append(f"{src.relative_to(COURSE)}:{node.lineno}: a string holds a control character "
                             f"(a LaTeX command like \\text or \\frac in a non-raw string?)")
    return found


def main(only: list[str]) -> int:
    for problem in source_problems():
        print(f"PROBLEM {problem}")
        return 1
    SPECS.mkdir(parents=True, exist_ok=True)
    (COURSE / "chapters").mkdir(exist_ok=True)
    todo = [p for p in pages() if not only or p[2] in only or p[0] in only]
    built, failures = [], 0
    for module, out, slug in todo:
        try:
            mod = importlib.import_module(f"pages.{module}")
        except ModuleNotFoundError as e:
            if e.name == f"pages.{module}":
                print(f"skip  {slug}: page module pages/{module}.py not written yet")
                continue
            raise
        spec = mod.build(NUMBERS)
        spec_path = SPECS / f"{slug}.json"
        spec_path.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
        res = subprocess.run([sys.executable, str(KIT_RENDER), str(spec_path), str(out)], capture_output=True, text=True, encoding="utf-8")
        # The kit warns about relative links whose target does not exist yet; pages are built one by one, so this
        # script re-checks every link after the whole course is built (scan below) and ignores that one warning here.
        stderr = [ln for ln in res.stderr.splitlines() if ln.strip() and not ln.startswith("warning: broken local link")]
        if res.returncode != 0 or stderr:
            failures += 1
            print(f"FAIL  {slug}: {res.stdout.strip()} {res.stderr.strip()}")
            continue
        built.append(out)
        print(f"ok    {slug}: {res.stdout.strip().split(' (')[1].rstrip(')') if ' (' in res.stdout else res.stdout.strip()}")
    for out in built:
        problems = scan(out)
        if problems:
            failures += 1
            print(f"CHECK {out.relative_to(COURSE)}: {', '.join(problems)}")
    print(f"\n{len(built)} page(s) built, {failures} problem(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

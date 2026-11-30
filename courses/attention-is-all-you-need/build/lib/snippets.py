"""Pulls `ANCHOR: name` ... `ANCHOR_END: name` regions out of the companion code, so the
code on the pages is exactly the code that compiles and passes the tests."""

import re
import textwrap
from functools import lru_cache
from pathlib import Path

COURSE = Path(__file__).resolve().parents[2]
RUST_SRC = COURSE / "code" / "rust" / "src"
PY_SRC = COURSE / "code" / "python" / "attention_course"


@lru_cache(maxsize=None)
def _lines(path: Path) -> tuple[str, ...]:
    return tuple(path.read_text(encoding="utf-8").splitlines())


def anchor(path: Path, name: str) -> str:
    lines = _lines(path)
    start = next((i for i, l in enumerate(lines) if re.search(rf"ANCHOR:\s*{re.escape(name)}\s*$", l)), None)
    end = next((i for i, l in enumerate(lines) if re.search(rf"ANCHOR_END:\s*{re.escape(name)}\s*$", l)), None)
    if start is None or end is None or end <= start:
        raise KeyError(f"anchor '{name}' not found in {path}")
    body = [l for l in lines[start + 1 : end] if "ANCHOR:" not in l and "ANCHOR_END:" not in l]
    return textwrap.dedent("\n".join(body)).strip("\n")


def rust(file: str, name: str) -> str:
    return anchor(RUST_SRC / file, name)


def py(file: str, name: str) -> str:
    return anchor(PY_SRC / file, name)

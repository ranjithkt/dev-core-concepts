"""A tiny syntax highlighter for Rust and Python (no dependencies, no JavaScript)."""

import html
import re

RUST_KW = set("""as async await break const continue crate dyn else enum extern false fn for if impl in let loop
match mod move mut pub ref return self Self static struct super trait true type unsafe use where while""".split())
PY_KW = set("""and as assert async await break class continue def del elif else except False finally for from global
if import in is lambda None nonlocal not or pass raise return True try while with yield""".split())

RUST = re.compile(
    r"(?P<com>//[^\n]*)"
    r"|(?P<str>\"(?:\\.|[^\"\\])*\")"
    r"|(?P<mac>\b[a-z_][a-z0-9_]*!)"
    r"|(?P<num>\b\d[\d_]*(?:\.\d[\d_]*)?(?:[eE][+-]?\d+)?(?:f64|f32|usize|u64|u32|i64|i32)?\b)"
    r"|(?P<word>\b[A-Za-z_][A-Za-z0-9_]*\b)"
)
PY = re.compile(
    r"(?P<com>#[^\n]*)"
    r"|(?P<str>[rbfRBF]{0,2}(?:\"\"\"[\s\S]*?\"\"\"|'''[\s\S]*?'''|\"(?:\\.|[^\"\\\n])*\"|'(?:\\.|[^'\\\n])*'))"
    r"|(?P<dec>@[A-Za-z_][A-Za-z0-9_.]*)"
    r"|(?P<num>\b\d[\d_]*(?:\.\d[\d_]*)?(?:[eE][+-]?\d+)?\b)"
    r"|(?P<word>\b[A-Za-z_][A-Za-z0-9_]*\b)"
)


def highlight(code: str, lang: str) -> str:
    rx, kws = (RUST, RUST_KW) if lang == "rust" else (PY, PY_KW)
    out, pos, prev_word = [], 0, ""
    for m in rx.finditer(code):
        out.append(html.escape(code[pos : m.start()], quote=False))
        text, kind = m.group(0), m.lastgroup
        esc = html.escape(text, quote=False)
        if kind == "word":
            if text in kws:
                cls = "kw"
            elif prev_word in ("fn", "def", "class", "struct", "enum", "trait", "impl"):
                cls = "ty" if prev_word in ("class", "struct", "enum", "trait", "impl") else "fn"
            elif text[0].isupper():
                cls = "ty"
            else:
                cls = ""
            prev_word = text
            out.append(f'<span class="tk-{cls}">{esc}</span>' if cls else esc)
        else:
            out.append(f'<span class="tk-{kind}">{esc}</span>')
        pos = m.end()
    out.append(html.escape(code[pos:], quote=False))
    return "".join(out)

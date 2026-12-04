"""Content blocks for chapter pages: rich text with inline math, equations, code pairs,
paper quotes, figures, quizzes and the "bigger menu" comparison tables."""

import importlib.util
import re
import sys
from pathlib import Path

from latex2mathml.converter import convert as _latex

from . import highlight, snippets

KIT = Path.home() / ".agents" / "work-summary-kit"
_spec = importlib.util.spec_from_file_location("wsk_render", KIT / "render.py")
kit = importlib.util.module_from_spec(_spec)
sys.modules["wsk_render"] = kit
_spec.loader.exec_module(kit)

MATH = re.compile(r"\$([^$]+)\$")


def math(latex: str, display: bool = False) -> str:
    return _latex(latex, display="block" if display else "inline")


def rich(text: str) -> str:
    """Kit inline syntax (**bold**, `code`, [link](url), {{chip:x}}) plus $inline math$."""
    out, pos = [], 0
    for m in MATH.finditer(text):
        out.append(kit.inl(text[pos : m.start()]))
        out.append(math(m.group(1)))
        pos = m.end()
    out.append(kit.inl(text[pos:]))
    return "".join(out)


def t(text):
    """A kit text value: plain strings pass through, strings with $math$ become raw HTML."""
    if isinstance(text, str) and "$" in text:
        return {"html": rich(text)}
    return text


# blocks -----------------------------------------------------------------------------
def p(*texts) -> dict:
    return {"type": "p", "text": [t(x) for x in texts]}


def bullets(*items) -> dict:
    return {"type": "html", "html": '<ul class="bullets">' + "".join(f"<li>{rich(i)}</li>" for i in items) + "</ul>"}


def callout(title: str, *texts, tone: str | None = None) -> dict:
    body = {"html": "".join(f"<p>{rich(x)}</p>" for x in texts)} if len(texts) > 1 or "$" in texts[0] else texts[0]
    b = {"type": "callout", "title": title, "text": body}
    if tone:
        b["tone"] = tone
    return b


def html(s: str) -> dict:
    return {"type": "html", "html": s}


def eq(latex: str, tag: str | None = None, note: str | None = None) -> dict:
    tag_html = f'<span class="eq-tag">{tag}</span>' if tag else ""
    note_html = f'<p class="eq-note">{rich(note)}</p>' if note else ""
    return html(f'<div class="eq">{math(latex, True)}{tag_html}</div>{note_html}')


def quote(section: str, text: str) -> dict:
    return html(f'<blockquote class="paper-quote"><p>“{rich(text)}”</p><span class="src">📄 The paper, {section}</span></blockquote>')


def figure(svg: str, caption: str) -> dict:
    return html(f'<figure class="figure">{svg}<figcaption>{rich(caption)}</figcaption></figure>')


def figures(*pairs) -> dict:
    inner = "".join(f'<figure class="figure">{svg}<figcaption>{rich(cap)}</figcaption></figure>' for svg, cap in pairs)
    return html(f'<div class="figure-row">{inner}</div>')


def _code_card(lang: str, code: str, label: str) -> str:
    return (f'<figure class="code-card lang-{lang}"><figcaption>{label}</figcaption>'
            f'<pre class="code"><code>{highlight.highlight(code, lang)}</code></pre></figure>')


def code_pair(rust_file: str, rust_anchor: str, py_file: str, py_anchor: str, note: str | None = None) -> dict:
    """The same idea twice: from-scratch Rust on the left, PyTorch on the right."""
    r = snippets.rust(rust_file, rust_anchor)
    y = snippets.py(py_file, py_anchor)
    rl = f"🦀 Rust, from scratch · <code>code/rust/src/{rust_file}</code>"
    pl = f"🐍 Python + PyTorch · <code>code/python/attention_course/{py_file}</code>"
    n = f'<p class="section-intro">{rich(note)}</p>' if note else ""
    return html(f'<div class="code-pair">{_code_card("rust", r, rl)}{_code_card("python", y, pl)}</div>{n}')


def code_rust(file: str, anchor: str) -> dict:
    return html(f'<div class="code-solo">{_code_card("rust", snippets.rust(file, anchor), f"🦀 Rust · <code>code/rust/src/{file}</code>")}</div>')


def code_py(file: str, anchor: str) -> dict:
    return html(f'<div class="code-solo">{_code_card("python", snippets.py(file, anchor), f"🐍 Python + PyTorch · <code>code/python/attention_course/{file}</code>")}</div>')


def code_text(code: str, lang: str = "rust", label: str = "") -> dict:
    return html(f'<div class="code-solo">{_code_card(lang, code, label)}</div>')


def quiz(*qa) -> dict:
    """[(question, answer), ...] as collapsed details: try first, then peek."""
    return {"type": "details", "items": [{"summary": t(f"❓ {q}"), "body": [t(a)]} for q, a in qa]}


def menu(rows, note: str | None = None, heading: str | None = None) -> dict:
    """The bigger menu (owner #08): every option in a concept family, and which one the paper picked.
    rows: [(option, one-line idea, who uses it, picked: bool | str)]."""
    def mark(v):
        if v is True:
            return {"html": kit.inl("{{green:✅ the paper's pick}}")}
        if v in (False, None, ""):
            return {"html": kit.inl("{{gray:not used}}")}
        return {"html": rich(v)}
    b = {
        "type": "table",
        "columns": ["Option", "The idea in one line", "Where you meet it", "In this paper?"],
        "rows": [[t(f"**{o}**"), t(i), t(w), mark(pk)] for o, i, w, pk in rows],
    }
    if note:
        b["note"] = _note(note)
    if heading:
        b["heading"] = heading
    return b


def _note(note) -> list:
    """Table note as a list: the kit then keeps its <p class="section-intro"> wrapper even when an
    item is raw HTML (math or chips); a bare {"html": ...} note would be pasted in unstyled."""
    return [t(x) for x in note] if isinstance(note, list) else [t(note)]


def table(columns, rows, note: str | None = None, heading: str | None = None) -> dict:
    b = {"type": "table", "columns": columns, "rows": [[t(cell) if isinstance(cell, str) else cell for cell in r] for r in rows]}
    if note:
        b["note"] = _note(note)
    if heading:
        b["heading"] = heading
    return b


def cards(*items) -> dict:
    """[(tag, title, text)] as kit cards."""
    return {"type": "cards", "items": [{"tag": tg, "title": t(ti), "text": t(tx)} for tg, ti, tx in items]}


def steps(*items) -> dict:
    return {"type": "steps", "items": [{"title": t(a), "text": t(b)} for a, b in items]}


def stats(*items) -> dict:
    return {"type": "stats", "items": [{"value": v, "label": lab, "note": n} for v, lab, n in items]}


def section(sid: str, kicker: str, title: str, *blocks, intro=None, nav=None) -> dict:
    s = {"id": sid, "kicker": kicker, "title": title, "blocks": list(blocks)}
    if intro:
        s["intro"] = t(intro)
    if nav:
        s["nav"] = nav
    return s


def matrix_inline(rows, digits=2) -> str:
    """A small matrix as an inline HTML table with bracket borders."""
    from .svg import fmt
    body = "".join("<tr>" + "".join(f"<td>{fmt(v, digits)}</td>" for v in r) + "</tr>" for r in rows)
    return f'<span class="mat-inline"><table>{body}</table></span>'

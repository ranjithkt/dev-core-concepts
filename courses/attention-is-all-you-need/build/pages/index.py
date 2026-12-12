"""Course home page: the promise, the syllabus, how to use the course, the code."""

from lib import course
from lib.core import cards, html, p, rich, section, stats, steps, table


def toc() -> str:
    out = []
    current = None
    for slug, num, title, part, emoji, teaser, paper in course.CHAPTERS:
        if part != current:
            if current is not None:
                out.append("</div>")
            out.append(f'<p class="toc-part">{course.PARTS[part]}</p><div class="toc-grid">')
            current = part
        out.append(
            f'<a class="toc-card" href="chapters/{slug}.html"><span class="num">{emoji} Chapter {num}</span>'
            f"<strong>{title}</strong><span>{rich(teaser)}</span><br><span>📄 {paper}</span></a>"
        )
    out.append("</div>")
    out.append('<p class="toc-part">Reference shelf</p><div class="toc-grid">')
    for slug, title, teaser in course.REFERENCE:
        out.append(f'<a class="toc-card" href="{slug}.html"><strong>{title}</strong><span>{teaser}</span></a>')
    out.append("</div>")
    return "".join(out)


def check_summary() -> str:
    """'105 of 105' from the latest cross-check log, so the page never claims a stale result."""
    import re
    log = (course.COURSE / "raw" / "check_against_rust.txt").read_text(encoding="utf-8")
    m = re.search(r"(\d+) of (\d+) checks passed", log)
    return f"{m.group(1)} of {m.group(2)}" if m else "see raw/check_against_rust.txt"


def rust_test_count() -> str:
    import re
    src = course.COURSE / "code" / "rust" / "src"
    n = sum(len(re.findall(r"#\[test\]", f.read_text(encoding="utf-8"))) for f in src.rglob("*.rs"))
    return str(n)


def build(N) -> dict:
    checks = check_summary()
    sections = [
        section(
            "promise", "🎯 The promise", "By the last page, the paper reads like a design doc you could have written",
            p("Ask an assistant to translate “The cat sat on the mat because it was tired.” How does it connect “it” to the cat when “mat” is closer? By the end you'll be able to trace how information can travel between those words, calculate the numbers that control the route and explain why one attention score alone can't prove what the model understood. 🐈"),
            p(
                "“Attention Is All You Need” (Vaswani et al., 2017) is 15 pages long and assumes you already know about eight topics: tokenizers, linear algebra, neural networks, softmax, embeddings, recurrent networks, optimizers and translation metrics. We'll build those prerequisites as they become useful.",
                "The course follows a tiny translation from input to output. You'll see the important operations in pictures, work the numbers by hand, and step through the same calculation in **Rust written from scratch** 🦀 and **Python with PyTorch** 🐍. Then the capstone reads the actual paper with you, section by section.",
                "Written for a senior engineer who uses LLMs every day and wants to know what is actually inside one. No ML background assumed. Comfort with types, loops and Big-O assumed. 😎",
            ),
            stats(
                ("2017", "presented at NIPS 2017", "today's NeurIPS · arXiv 1706.03762"),
                ("0", "recurrent layers", "the whole point 🎉"),
                ("65M", "parameters (base)", "213M for the big model"),
                ("28.4", "BLEU, English to German", "state of the art in 2017"),
                ("3.5 days", "training on 8 GPUs", "for the big model"),
                (str(len(course.CHAPTERS)), "chapters here", "from zero to the paper"),
            ),
        ),
        section("syllabus", "📚 The syllabus", f"{len(course.CHAPTERS)} chapters in five parts", html(toc()),
                intro="Read in order the first time: each chapter leans on the ones before it. Later, jump around; every page links back to where an idea was first taught."),
        section(
            "how", "🧑‍🏫 How every chapter works", "Same shape every time, so your brain can focus on the content",
            steps(
                ("🪝 A hook", "Why you should care, usually with a joke of questionable quality."),
                ("🧠 The idea in engineering terms", "Analogies from code you already write: hash maps, caches, type systems, pipelines."),
                ("🖼️ Pictures", "SVG diagrams for every moving part. If a picture is worth a thousand words, this course is very long."),
                ("➗ The math, slowly", "Each formula built one symbol at a time, with every symbol named and every shape stated."),
                ("🔢🦀🐍 Tiny numbers, code twice", "Small examples you can do on paper. Example inputs are hand-picked and labelled; computed results come from the Rust crate (every loop visible) and key results are re-derived with PyTorch (what the real world writes)."),
                ("🧭 The bigger menu", "Every concept the paper picked, next to its alternatives: what else exists, and why the paper chose this one."),
                ("📄 The paper, quoted", "The exact sentence of the paper this chapter explains, with its section number."),
                ("❓ A quiz", "Questions with hidden answers. Try first, then peek. Nobody is watching. Probably."),
            ),
        ),
        section(
            "code", "💻 The companion code", "Two implementations that check each other",
            p("Suppose your hand calculation disagrees with the textbook. Which one is wrong? Pick a row of the attention table in Chapter 07. Follow the loop in Rust, then compare it with the same operation in PyTorch. If the scores agree but the weights differ, you've already narrowed the search to the step in between. 🔍"),
            cards(
                ("🦀 Rust", "code/rust: attention_course", "Every building block from scratch, zero dependencies: matrices, softmax, attention, multi-head, positional encoding, LayerNorm, the full encoder-decoder, beam search, BLEU, Adam. " + rust_test_count() + " unit tests; clippy clean. Step through it in a debugger."),
                ("🐍 Python", "code/python: attention_course", "The same functions the way PyTorch people write them, plus the built-ins: `F.scaled_dot_product_attention`, `nn.MultiheadAttention`, `nn.TransformerEncoderLayer`, `torch.optim.Adam`."),
                ("✅ Cross-check", f"{checks} checks pass", "`check_against_rust.py` re-derives the key results with PyTorch (its built-ins where they exist). The tiny from-scratch Rust Transformer and PyTorch's own Transformer layers agree to about 1e-15. Run it yourself: trust, but verify."),
            ),
            table(
                ["What", "Command (run from the course folder)"],
                [
                    ["Rust tests", "`cd code/rust` then `cargo test`"],
                    ["Regenerate every number on the pages", "`cd code/rust` then `cargo run --release --bin numbers -- ../../raw`"],
                    ["Python setup (once)", "`python -m venv .venv`, then `.venv/Scripts/pip install torch --index-url https://download.pytorch.org/whl/cpu`, then `.venv/Scripts/pip install latex2mathml numpy pillow`"],
                    ["Cross-check Rust against PyTorch", "`cd code/python` then `../../.venv/Scripts/python check_against_rust.py`"],
                    ["Rebuild these pages", "`.venv/Scripts/python build/build.py`"],
                ],
                note="On Linux or macOS use `.venv/bin/...` instead of `.venv/Scripts/...`.",
            ),
        ),
        section(
            "honesty", "🧾 Ground rules", "What you can trust, and how to check it",
            p(
                "📄 **The paper is the source of truth.** Every claim about it names its section, equation, table or figure. Quotes are verbatim from arXiv version 7 (2 August 2023).",
                "🔢 **Computed, not typed.** Worked results come from `raw/numbers.json`, written by the Rust crate; key results are re-derived independently with PyTorch. Example inputs are hand-picked (and say so), and values from the paper's tables are transcribed once, in `build/lib/paper.py`.",
                "🔭 **Beyond the paper is labelled.** Part IV covers what came after 2017 (GPT, LLaMA-style blocks, KV caches). It is clearly marked, and where commercial models keep their recipes private, the course says so instead of guessing.",
                "🔍 **Independently reviewed.** A model from a different vendor (OpenAI's GPT-6.2 Astra) reviewed every page against the paper; its 74 findings were checked and fixed.",
                "🐞 **The paper has slips too.** Chapter 18 has a spot-the-bug section with three slips and one puzzle found by reading it closely. Even NeurIPS papers ship with a few bugs. 🙃",
            ),
        ),
    ]
    return {
        "title": "Attention Is All You Need, explained",
        "description": "A textbook-style course that climbs from zero to the 2017 Transformer paper, with SVG diagrams, math, and Rust plus PyTorch code.",
        "extraCss": course.CSS,
        "hero": {
            "eyebrow": "🎓 dev-core-concepts · course 2",
            "title": "Attention Is All You Need",
            "paint": "explained, from zero to the paper",
            "lede": "How does a model turn the words you typed into a useful next word? Start with a tiny translator and follow its decisions all the way to the 2017 Transformer paper. Bring coffee. ☕",
            "note": {
                "stamp": "📄 Vaswani et al., NeurIPS 2017 · arXiv:1706.03762",
                "headline": "🚀 Start here",
                "text": [
                    {"html": rich("[Chapter 00: Welcome, and the paper in one picture ➡️](chapters/00-welcome.html)")},
                    "About 30 to 60 minutes per chapter. Quizzes included, gold stars sold separately. ⭐",
                    {"html": rich("Lost? The [paper map](paper-map.html), [notation](notation.html) and [glossary](glossary.html) have your back.")},
                ],
            },
        },
        "sections": sections,
        "footer": {"strong": "Attention Is All You Need, explained", "text": "Made with 🦀, 🐍, far too many SVG arrows, and exactly one positional encoding joke per chapter (maximum)."},
    }

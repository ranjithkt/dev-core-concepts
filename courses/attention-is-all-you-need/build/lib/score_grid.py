"""Chapter 02's selectable row-by-column trace. Native radios work from a local file."""

from html import escape

from .core import html


CSS = """
.score-lab { margin: 20px auto; padding: clamp(10px, 2vw, 24px); border: 1px solid #ded8ce;
  background: #fff; border-radius: 18px; box-shadow: 0 10px 28px rgba(98,57,88,.07); }
.score-lab .matrices { display: grid; max-width: 1200px; margin: auto; align-items: center;
  grid-template-columns: minmax(0,1fr) auto minmax(0,1fr) auto minmax(0,1fr); gap: 14px; }
.score-lab .sign { text-align: center; font-size: 1.4rem; font-weight: 800; color: #59647c; }
.score-lab table { width: 100%; border-collapse: separate; border-spacing: 5px; table-layout: fixed; }
.score-lab caption { font-weight: 800; padding-bottom: 5px; }
.score-lab td, .score-lab th { text-align: center; padding: 0; font-size: .94rem; }
.score-lab th { color: #57515d; font-weight: 650; }
.score-lab thead th { padding-block: 5px; }
.score-lab td { background: #faf9f7; height: 43px; border: 1px solid #ded8ce;
  border-radius: 8px; font-variant-numeric: tabular-nums; color: #2e2a33; }
.score-lab .left caption { color: #b83d50; }
.score-lab .right caption { color: #006f69; }
.score-lab .answers caption { color: #6340a7; }
.score-lab .answers td { border: 0; background: transparent; }
.score-lab label { display: block; position: relative; }
.score-lab input { position: absolute; inset: 0; width: 100%; height: 100%; margin: 0; opacity: 0; cursor: pointer; }
.score-lab label span { display: grid; place-items: center; min-height: 43px; font-weight: 750;
  border: 1px solid #bba5e7; border-radius: 8px; color: #6340a7; background: #faf8ff; }
.score-lab label:hover span { border-color: #6340a7; background: #eee6ff; }
.score-lab input:checked + span { color: white; background: #6340a7; border-color: #6340a7; }
.score-lab input:focus-visible + span { outline: 3px solid #2e2a33; outline-offset: 2px; }
.score-lab .trace { margin-top: 15px; padding: 13px 8px; border-radius: 10px; background: #f6f2ff;
  text-align: center; font-size: 1rem; line-height: 1.65; color: #42344d; font-variant-numeric: tabular-nums; }
.score-lab .trace strong { display: block; color: #6340a7; font-size: 1.06rem; }
.score-lab .trace span { display: inline-block; }
.score-lab:has(.r0:checked) .left .r0 > *, .score-lab:has(.r1:checked) .left .r1 > * {
  background: #ffe5e7; border-color: #b83d50; color: #982438; font-weight: 800; border-radius: 8px; }
.score-lab:has(.c0:checked) .right .c0, .score-lab:has(.c1:checked) .right .c1 {
  background: #dff8f4; border-color: #006f69; color: #00615c; font-weight: 800; border-radius: 8px; }
@supports selector(:has(input:checked)) {
  .score-lab .trace { display: none; }
  .score-lab:has(#pick00:checked) .cell00, .score-lab:has(#pick01:checked) .cell01,
  .score-lab:has(#pick10:checked) .cell10, .score-lab:has(#pick11:checked) .cell11 { display: block; }
}
@media (max-width: 840px) {
  .score-lab .matrices { grid-template-columns: minmax(0, 1fr); max-width: 400px; gap: 3px; }
  .score-lab .sign { line-height: 1; }
  .score-lab caption { padding-bottom: 0; }
  .score-lab td { height: 32px; }
}
@media print { .score-lab .trace { display: block; } }
"""


def score_grid(questions, candidates, vectors, scores, fmt):
    """The two questions and two candidates are the same ones used in the surrounding text."""
    def matrix(kind, title, columns, rows):
        headings = ''.join(f'<th scope="col" class="c{j}">{name}</th>' for j, name in enumerate(columns))
        body = []
        for i, (name, cells) in enumerate(rows):
            values = ''.join(f'<td class="c{j}">{cell}</td>' for j, cell in enumerate(cells))
            body.append(f'<tr class="r{i}"><th scope="row">{name}</th>{values}</tr>')
        return (f'<table class="{kind}"><caption>{title}</caption><thead><tr><th></th>{headings}</tr></thead>'
                f'<tbody>{"".join(body)}</tbody></table>')

    assert len(questions) == len(candidates) == 2
    features = [f"f{i + 1}" for i in range(len(vectors[questions[0]]))]
    left = matrix("left", "A · Question rows", features,
                  [(q, [fmt(x) for x in vectors[q]]) for q in questions])
    right = matrix("right", "B · Candidate columns", candidates,
                   [(f, [fmt(vectors[c][k]) for c in candidates]) for k, f in enumerate(features)])
    rows, traces = [], []
    for i, q in enumerate(questions):
        cells = []
        for j, c in enumerate(candidates):
            call = f"score({q}, {c})"
            value = fmt(scores[i][j])
            checked = " checked" if (i, j) == (0, 1) else ""
            cells.append(f'<label><input type="radio" id="pick{i}{j}" class="r{i} c{j}" name="score-cell"'
                         f' aria-label="{escape(call)} = {value}"{checked}><span>{value}</span></label>')
            pairs = list(zip(vectors[q], vectors[c], strict=True))
            products = ' + '.join(f'<span>{fmt(x)} × {fmt(y)}</span>' for x, y in pairs)
            terms = ' + '.join(fmt(x*y) for x, y in pairs)
            traces.append(f'<div class="trace cell{i}{j}"><strong>S[{i}, {j}] = {call}</strong>'
                          f'{products} = <span>{terms}</span> = <b>{value}</b></div>')
        rows.append((q, cells))
    result = matrix("answers", "S · Select a score", candidates, rows)
    return html(f'<div class="score-lab" role="group" aria-label="Trace a dot product">'
                f'<div class="matrices">{left}<div class="sign">@</div>{right}<div class="sign">=</div>{result}</div>'
                f'<div aria-live="polite">{"".join(traces)}</div></div>')

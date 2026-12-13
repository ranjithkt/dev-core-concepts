"""Chapter 02: vary token count and output width independently, using the same weights."""

from math import fsum

from .core import html


CSS = """
.weight-demo { color:#2e2a33; margin:20px 0; padding:clamp(10px,2vw,24px); background:#fff;
  border:1px solid #ded8ce; border-radius:18px; box-shadow:0 10px 28px rgba(98,57,88,.07); }
.weight-demo .choices { display:flex; flex-wrap:wrap; justify-content:center; gap:12px 32px; }
.weight-demo fieldset { display:flex; flex-wrap:wrap; gap:6px; margin:0; min-width:0; border:0; padding:0; }
.weight-demo legend { padding:0 0 6px; font-size:.9rem; font-weight:750; }
.weight-demo label { display:flex; cursor:pointer; align-items:center; padding:8px 12px;
  gap:7px; border-radius:10px; border:1px solid #cfc6dc; background:#faf8ff; }
.weight-demo input { accent-color:#6340a7; margin:0; }
.weight-demo label:has(:checked) { background:#eee6ff; border-color:#6340a7; font-weight:700; }
.weight-demo label:focus-within { outline:2px solid #6340a7; outline-offset:2px; }
.weight-demo .product { margin:18px auto 10px; display:grid; grid-template-columns:1fr auto 1.12fr auto 1.12fr;
  gap:12px; align-items:center; max-width:1100px; }
.weight-demo .product b { font-size:1.35rem; text-align:center; }
.weight-demo table { width:100%; border-collapse:separate; border-spacing:4px; table-layout:fixed; }
.weight-demo th, .weight-demo td { text-align:center; padding:7px 0; border-radius:6px;
  font-variant-numeric:tabular-nums; font-size:.94rem; }
.weight-demo caption { font-size:1rem; font-weight:800; }
.weight-demo .inputs td { background:#ffe5e7; color:#982438; }
.weight-demo .weights td { background:#dff8f4; color:#00615c; }
.weight-demo .outputs td { background:#eee6ff; color:#6340a7; font-weight:800; }
.weight-demo .count { background:#faf8ff; padding:10px; border-radius:10px; text-align:center; line-height:1.6; }
.weight-demo .count span { display:inline-block; margin:0 10px; }
@supports selector(:has(input:checked)) {
  .weight-demo:has(#rows1:checked) .rows2, .weight-demo:has(#rows2:checked) .rows1,
  .weight-demo:has(#cols1:checked) .sample:not(.cols1), .weight-demo:has(#cols2:checked) .sample:not(.cols2),
  .weight-demo:has(#cols3:checked) .sample:not(.cols3) { display:none; }
}
@media (max-width:900px) {
  .weight-demo .product { grid-template-columns:minmax(0,1fr); max-width:390px; gap:4px; }
  .weight-demo .product b { line-height:1; }
  .weight-demo th, .weight-demo td { padding:4px 0; }
}
"""

# Each tuple describes one output column. The learner can enable a longer prefix.
RECIPES = (("sum", (1, 1)), ("gap", (1, -1)), ("copy", (0, 1)))


def outputs(row):
    return [fsum(x * w for x, w in zip(row, weights, strict=True)) for _, weights in RECIPES]


def matrices(vecs, fmt):
    def controls(key, title, items, default):
        labels = []
        for i, value in enumerate(items, 1):
            checked = " checked" if i == default else ""
            labels.append(f'<label><input type="radio" id="{key}{i}" name="demo-{key}"{checked}>{value}</label>')
        return f'<fieldset><legend>{title}</legend>{"".join(labels)}</fieldset>'

    def matrix(kind, title, rows, cols, data):
        heading = ''.join(f'<th scope="col">{col}</th>' for col in cols)
        body = []
        for label, numbers in zip(rows, data, strict=True):
            assert len(numbers) == len(cols)
            cells = ''.join(f'<td>{fmt(x)}</td>' for x in numbers)
            body.append(f'<tr><th scope="row">{label}</th>{cells}</tr>')
        return (f'<table class="{kind}"><caption>{title} · {len(rows)} × {len(cols)}</caption>'
                f'<thead><tr><th></th>{heading}</tr></thead><tbody>{"".join(body)}</tbody></table>')

    tokens = ("cat", "car")
    features = ("f1", "f2")
    examples = []
    for n in range(1, len(tokens) + 1):
        names = tokens[:n]
        values = [vecs[token] for token in names]
        for width in range(1, len(RECIPES) + 1):
            labels, columns = zip(*RECIPES[:width])
            weights = list(zip(*columns, strict=True))
            result = [outputs(row)[:width] for row in values]
            x = matrix("inputs", "X · Input", names, features, values)
            w = matrix("weights", "W · Weights", features, labels, weights)
            y = matrix("outputs", "Y · Output", names, labels, result)
            examples.append(
                f'<div class="sample rows{n} cols{width}"><div class="product">{x}<b>@</b>{w}<b>=</b>{y}</div>'
                f'<div class="count"><span>Weights in W <strong>{len(features)} × {width} = {len(features)*width}</strong></span>'
                f'<span>Numbers in Y <strong>{n} × {width} = {n*width}</strong></span></div></div>'
            )
    return html('<div class="weight-demo"><div class="choices">'
                + controls("rows", "Input tokens", ["cat", "cat and car"], 1)
                + controls("cols", "Output features per token", ["1", "2", "3"], 2)
                + '</div><div aria-live="polite">' + ''.join(examples) + '</div></div>')

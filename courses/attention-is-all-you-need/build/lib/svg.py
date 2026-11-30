"""SVG drawing helpers: boxes and arrows for architecture diagrams, heat maps for attention
and matrices, line charts for curves. Fixed palette from the kit, no navy anywhere."""

import html
import math

PAL = {
    "ink": "#2e2a33", "muted": "#59647c", "line": "#ded8ce", "white": "#ffffff", "cream": "#fffaf0",
    "coral": "#b83d50", "coral_soft": "#ffe5e7", "orange": "#a34f12", "orange_soft": "#fff0d8",
    "purple": "#6340a7", "purple_soft": "#eee6ff", "teal": "#006f69", "teal_soft": "#dff8f4",
    "green": "#166744", "green_soft": "#e3f7e8", "yellow": "#c99a12", "yellow_soft": "#fff6c9",
    "gray_soft": "#f1efea", "pink": "#c2417f", "pink_soft": "#ffe3f1",
}
SERIES = ["#b83d50", "#006f69", "#6340a7", "#a34f12", "#166744", "#c2417f", "#59647c"]
FONT = "ui-sans-serif, system-ui, -apple-system, Segoe UI, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Consolas, monospace"


def c(name: str) -> str:
    return PAL.get(name, name)


def esc(s) -> str:
    return html.escape(str(s), quote=True)


def fmt(v: float, digits: int = 2) -> str:
    if isinstance(v, str):
        return v
    if v == float("-inf"):
        return "-∞"
    if v == float("inf"):
        return "∞"
    if math.isnan(v):
        return "NaN"
    s = f"{v:.{digits}f}"
    return "0" if s in ("-0", "-0.0", "-0.00", "-0.000") else s.replace("-", "−")


class Svg:
    def __init__(self, w: int, h: int, title: str):
        self.w, self.h, self.title = w, h, title
        self.parts: list[str] = []
        self.markers: set[str] = set()

    # primitives -------------------------------------------------------------
    def rect(self, x, y, w, h, fill="white", stroke="line", r=10, sw=1.5, dash=None, opacity=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        o = f' fill-opacity="{opacity}"' if opacity is not None else ""
        self.parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{c(fill)}"{o} '
                          f'stroke="{c(stroke)}" stroke-width="{sw}"{d}/>')
        return self

    def text(self, x, y, s, size=14, fill="ink", anchor="middle", weight=500, mono=False, italic=False, rotate=None):
        fam = MONO if mono else FONT
        it = ' font-style="italic"' if italic else ""
        rot = f' transform="rotate({rotate} {x:.1f} {y:.1f})"' if rotate else ""
        lines = str(s).split("\n")
        for i, line in enumerate(lines):
            dy = (i - (len(lines) - 1) / 2) * size * 1.2
            self.parts.append(f'<text x="{x:.1f}" y="{y + dy + size * 0.35:.1f}" font-family="{fam}" font-size="{size}" '
                              f'font-weight="{weight}" fill="{c(fill)}" text-anchor="{anchor}"{it}{rot}>{esc(line)}</text>')
        return self

    def line(self, x1, y1, x2, y2, stroke="ink", sw=2, dash=None, arrow=False, arrow_start=False):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        m = self._marker(stroke, arrow, arrow_start)
        self.parts.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c(stroke)}" '
                          f'stroke-width="{sw}" stroke-linecap="round"{d}{m}/>')
        return self

    def path(self, d, stroke="ink", fill="none", sw=2, dash=None, arrow=False, opacity=None):
        da = f' stroke-dasharray="{dash}"' if dash else ""
        o = f' fill-opacity="{opacity}"' if opacity is not None else ""
        m = self._marker(stroke, arrow, False)
        self.parts.append(f'<path d="{d}" stroke="{c(stroke)}" fill="{c(fill)}"{o} stroke-width="{sw}" '
                          f'stroke-linecap="round" stroke-linejoin="round"{da}{m}/>')
        return self

    def circle(self, cx, cy, r, fill="white", stroke="ink", sw=1.5):
        self.parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{c(fill)}" stroke="{c(stroke)}" stroke-width="{sw}"/>')
        return self

    def raw(self, s: str):
        self.parts.append(s)
        return self

    def _marker(self, color, end, start):
        col = c(color)
        key = col.lstrip("#")
        out = ""
        if end or start:
            self.markers.add(col)
        if end:
            out += f' marker-end="url(#ah-{key})"'
        if start:
            out += f' marker-start="url(#as-{key})"'
        return out

    # composites -------------------------------------------------------------
    def box(self, x, y, w, h, label, fill="white", stroke="ink", size=14, weight=700, r=12, sub=None, sw=1.8, fg="ink"):
        self.rect(x, y, w, h, fill, stroke, r, sw)
        if sub:
            self.text(x + w / 2, y + h / 2 - size * 0.45, label, size, fg, weight=weight)
            self.text(x + w / 2, y + h / 2 + size * 0.75, sub, size * 0.78, "muted", weight=500)
        else:
            self.text(x + w / 2, y + h / 2, label, size, fg, weight=weight)
        return self

    def arrow(self, x1, y1, x2, y2, color="ink", sw=2, dash=None):
        return self.line(x1, y1, x2, y2, color, sw, dash, arrow=True)

    def render(self) -> str:
        defs = "".join(
            f'<marker id="ah-{m.lstrip("#")}" viewBox="0 0 10 10" refX="9" refY="5" markerUnits="userSpaceOnUse" markerWidth="11" markerHeight="11" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{m}"/></marker>'
            f'<marker id="as-{m.lstrip("#")}" viewBox="0 0 10 10" refX="1" refY="5" markerUnits="userSpaceOnUse" markerWidth="11" markerHeight="11" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{m}"/></marker>'
            for m in sorted(self.markers)
        )
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" role="img" '
                f'aria-label="{esc(self.title)}" style="max-width:{self.w}px"><title>{esc(self.title)}</title>'
                f'<defs>{defs}</defs>{"".join(self.parts)}</svg>')


# colour scales ------------------------------------------------------------------
def _hex(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def mix(a: str, b: str, t: float) -> str:
    t = max(0.0, min(1.0, t))
    ra, ga, ba = _hex(c(a))
    rb, gb, bb = _hex(c(b))
    return "#%02x%02x%02x" % (round(ra + (rb - ra) * t), round(ga + (gb - ga) * t), round(ba + (bb - ba) * t))


def seq_color(t: float, hi: str = "purple") -> str:
    """0 -> cream, 1 -> the chosen strong colour."""
    return mix("#fffaf0", hi, t)


def div_color(v: float, vmax: float) -> str:
    """Negative -> coral, 0 -> cream, positive -> teal."""
    if vmax == 0:
        return "#fffaf0"
    t = max(-1.0, min(1.0, v / vmax))
    return mix("#fffaf0", "teal", t) if t >= 0 else mix("#fffaf0", "coral", -t)


def text_on(fill: str) -> str:
    r, g, b = _hex(fill)
    return "#ffffff" if (0.299 * r + 0.587 * g + 0.114 * b) < 140 else PAL["ink"]


# heat maps and matrices ----------------------------------------------------------------
def heatmap(values, row_labels=None, col_labels=None, title="", cell=44, digits=2, show_values=True,
            scale="seq", hi="purple", vmin=None, vmax=None, row_title=None, col_title=None, label_w=None,
            masked_text="−∞", cell_h=None) -> str:
    rows, cols = len(values), len(values[0])
    ch = cell_h or cell
    lw = label_w if label_w is not None else (max((len(str(l)) for l in row_labels), default=0) * 8 + 24 if row_labels else 8)
    top = (34 if col_labels else 10) + (22 if col_title else 0)
    left = lw + (24 if row_title else 0)
    w = left + cols * cell + 12
    h = top + rows * ch + 12
    s = Svg(w, h, title)
    finite = [v for row in values for v in row if isinstance(v, (int, float)) and math.isfinite(v)]
    lo = vmin if vmin is not None else (min(finite) if finite else 0.0)
    hi_v = vmax if vmax is not None else (max(finite) if finite else 1.0)
    amax = max(abs(lo), abs(hi_v)) or 1.0
    if col_title:
        s.text(left + cols * cell / 2, 14, col_title, 13, "muted", weight=700)
    if row_title:
        s.text(14, top + rows * ch / 2, row_title, 13, "muted", weight=700, rotate=-90)
    if col_labels:
        for j, lab in enumerate(col_labels):
            s.text(left + j * cell + cell / 2, top - 14, lab, 12, "ink", weight=700)
    for i in range(rows):
        if row_labels:
            s.text(left - 10, top + i * ch + ch / 2, row_labels[i], 12, "ink", anchor="end", weight=700)
        for j in range(cols):
            v = values[i][j]
            if isinstance(v, (int, float)) and not math.isfinite(v):
                fill, label = "#f1efea", masked_text
            else:
                if scale == "div":
                    fill = div_color(v, amax)
                else:
                    fill = seq_color(0.0 if hi_v == lo else (v - lo) / (hi_v - lo), hi)
                label = fmt(v, digits)
            if ch < 16:
                s.rect(left + j * cell, top + i * ch, cell, ch, fill, fill, r=0, sw=0.4)
            else:
                s.rect(left + j * cell + 1, top + i * ch + 1, cell - 2, ch - 2, fill, "white", r=4, sw=1)
            if show_values:
                s.text(left + j * cell + cell / 2, top + i * ch + ch / 2, label, min(12, cell * 0.28), text_on(fill), weight=600, mono=True)
    return s.render()


def matrix_svg(values, title="", row_labels=None, col_labels=None, digits=2, cell=48, hi="purple", name=None) -> str:
    """A labelled matrix with values, tinted by magnitude; `name` is drawn to the left (e.g. 'Q =')."""
    body = heatmap(values, row_labels, col_labels, title, cell=cell, digits=digits, hi=hi)
    if not name:
        return body
    return body.replace('role="img"', 'role="img" data-name="' + esc(name) + '"')


# charts -----------------------------------------------------------------------------
def _ticks(lo, hi, n=5):
    if hi == lo:
        return [lo]
    raw = (hi - lo) / n
    mag = 10 ** math.floor(math.log10(raw))
    step = min((m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw), default=raw)
    start = math.ceil(lo / step) * step
    out, v = [], start
    while v <= hi + step * 1e-9:
        out.append(round(v, 12))
        v += step
    return out


def line_chart(series, title="", w=760, h=360, x_label="", y_label="", x_log=False, y_log=False,
               x_range=None, y_range=None, x_ticks=None, y_ticks=None, x_fmt=None, y_fmt=None,
               markers=False, legend="top-right", vlines=None, hlines=None, annotations=None) -> str:
    """series: [{"label", "points": [(x, y)], "color", "dash", "width", "markers"}]."""
    ml, mr, mt, mb = 74, 24, 24, 56
    s = Svg(w, h, title)
    pw, ph = w - ml - mr, h - mt - mb
    tx = (lambda v: math.log10(v)) if x_log else (lambda v: v)
    ty = (lambda v: math.log10(v)) if y_log else (lambda v: v)
    xs = [tx(p[0]) for ser in series for p in ser["points"] if not x_log or p[0] > 0]
    ys = [ty(p[1]) for ser in series for p in ser["points"] if (not y_log or p[1] > 0) and math.isfinite(p[1])]
    x0, x1 = (tx(x_range[0]), tx(x_range[1])) if x_range else (min(xs), max(xs))
    y0, y1 = (ty(y_range[0]), ty(y_range[1])) if y_range else (min(ys), max(ys))
    if y1 == y0:
        y1 = y0 + 1
    X = lambda v: ml + (tx(v) - x0) / (x1 - x0) * pw
    Y = lambda v: mt + ph - (ty(v) - y0) / (y1 - y0) * ph
    s.rect(ml, mt, pw, ph, "white", "line", r=6, sw=1)
    xt = x_ticks if x_ticks is not None else ([10 ** e for e in range(math.ceil(x0), math.floor(x1) + 1)] if x_log else _ticks(x0, x1))
    yt = y_ticks if y_ticks is not None else ([10 ** e for e in range(math.ceil(y0), math.floor(y1) + 1)] if y_log else _ticks(y0, y1))
    xf = x_fmt or (lambda v: f"{v:g}")
    yf = y_fmt or (lambda v: f"{v:g}")
    for v in yt:
        if y0 - 1e-12 <= ty(v) <= y1 + 1e-12:
            s.line(ml, Y(v), ml + pw, Y(v), "line", 1)
            s.text(ml - 8, Y(v), yf(v), 11, "muted", anchor="end")
    for v in xt:
        if x0 - 1e-12 <= tx(v) <= x1 + 1e-12:
            s.line(X(v), mt, X(v), mt + ph, "line", 1)
            s.text(X(v), mt + ph + 16, xf(v), 11, "muted")
    for v, lab, col in (vlines or []):
        s.line(X(v), mt, X(v), mt + ph, col, 1.5, dash="5 4")
        if lab:
            s.text(X(v) + 6, mt + 14, lab, 11, col, anchor="start", weight=700)
    for v, lab, col in (hlines or []):
        s.line(ml, Y(v), ml + pw, Y(v), col, 1.5, dash="5 4")
        if lab:
            s.text(ml + pw - 6, Y(v) - 8, lab, 11, col, anchor="end", weight=700)
    for k, ser in enumerate(series):
        col = c(ser.get("color", SERIES[k % len(SERIES)]))
        pts = [(X(p[0]), Y(p[1])) for p in ser["points"]
               if (not x_log or p[0] > 0) and (not y_log or p[1] > 0) and math.isfinite(p[1])]
        if not pts:
            continue
        d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        s.path(d, col, sw=ser.get("width", 2.6), dash=ser.get("dash"))
        if ser.get("markers", markers):
            for x, y in pts:
                s.circle(x, y, 3.2, col, "white", 1)
    if legend and any(ser.get("label") for ser in series):
        lx = ml + pw - 12 if "right" in legend else ml + 14
        ly = mt + 14 if "top" in legend else mt + ph - 14 - 18 * (len(series) - 1)
        bw = max(len(ser.get("label", "")) for ser in series) * 6.6 + 40
        bx = lx - bw + 4 if "right" in legend else lx - 6
        s.rect(bx, ly - 12, bw, 18 * len(series) + 6, "white", "line", 6, 1, opacity=0.92)
        for k, ser in enumerate(series):
            if not ser.get("label"):
                continue
            col = c(ser.get("color", SERIES[k % len(SERIES)]))
            yy = ly + k * 18
            if "right" in legend:
                s.line(lx - 22, yy, lx - 4, yy, col, 3, dash=ser.get("dash"))
                s.text(lx - 28, yy, ser["label"], 12, "ink", anchor="end", weight=700)
            else:
                s.line(lx, yy, lx + 18, yy, col, 3, dash=ser.get("dash"))
                s.text(lx + 24, yy, ser["label"], 12, "ink", anchor="start", weight=700)
    for ann in (annotations or []):
        x, y, lab, col = ann[:4]
        s.circle(X(x), Y(y), 4.5, col, "white", 1.5)
        if X(x) > ml + pw * 0.7:  # near the right edge: put the label on the left
            s.text(X(x) - 8, Y(y) - 10, lab, 12, col, anchor="end", weight=800)
        else:
            s.text(X(x) + 8, Y(y) - 10, lab, 12, col, anchor="start", weight=800)
    s.text(ml + pw / 2, h - 12, x_label, 13, "ink", weight=700)
    s.text(16, mt + ph / 2, y_label, 13, "ink", weight=700, rotate=-90)
    return s.render()


def bar_chart(items, title="", w=760, h=320, y_label="", y_fmt=None, digits=1, log=False) -> str:
    """items: [(label, value, colour)] drawn as vertical bars with value labels."""
    ml, mr, mt, mb = 70, 20, 26, 70
    s = Svg(w, h, title)
    pw, ph = w - ml - mr, h - mt - mb
    vals = [v for _, v, _ in items]
    vmax = max(vals) * 1.12
    tf = (lambda v: math.log10(max(v, 1e-300))) if log else (lambda v: v)
    lo = min(tf(v) for v in vals) - 1 if log else 0
    hi = tf(vmax)
    bw = pw / len(items)
    s.line(ml, mt + ph, ml + pw, mt + ph, "muted", 1.2)
    for k, (lab, v, col) in enumerate(items):
        bh = (tf(v) - lo) / (hi - lo) * ph
        x = ml + k * bw + bw * 0.18
        s.rect(x, mt + ph - bh, bw * 0.64, bh, col, col, r=6, sw=1)
        s.text(x + bw * 0.32, mt + ph - bh - 10, y_fmt(v) if y_fmt else fmt(v, digits), 12, "ink", weight=800)
        s.text(x + bw * 0.32, mt + ph + 18, lab, 12, "ink", weight=700)
    s.text(16, mt + ph / 2, y_label, 13, "ink", weight=700, rotate=-90)
    return s.render()

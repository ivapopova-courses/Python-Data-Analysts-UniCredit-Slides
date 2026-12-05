"""The pandas diagrams of lecture 13 (EN + BG), in the style of numpy-array-dimensions.svg.

Run: python tools/make-pandas-diagrams.py
"""
import sys
from pathlib import Path

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "site" / "public" / "diagrams"

HEAD = """<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif">
  <title>{title}</title>
  <desc>{desc}</desc>
  <defs>
    <marker id="pd-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
    </marker>
    <style>
      .title {{ font-size: 15px; font-weight: 600; fill: #888780; }}
      .lbl {{ font-size: 12px; fill: #888780; }}
      .code {{ font-size: 12px; fill: #888780; font-family: ui-monospace, 'SFMono-Regular', Menlo, Consolas, monospace; }}
      .panel {{ fill: none; stroke: #888780; stroke-opacity: 0.4; stroke-width: 1; }}
      .cell {{ fill: #9FE1CB; stroke: #0F6E56; stroke-width: 0.75; }}
      .idx {{ fill: #CECBF6; stroke: #534AB7; stroke-width: 0.75; }}
      .nan {{ fill: #F5C4B3; stroke: #D85A30; stroke-width: 0.75; }}
      .hdr {{ fill: none; stroke: #888780; stroke-opacity: 0.6; stroke-width: 0.75; }}
      .val {{ font-size: 12px; fill: #04342C; text-anchor: middle; dominant-baseline: central; font-family: ui-monospace, 'SFMono-Regular', Menlo, Consolas, monospace; }}
      .ival {{ font-size: 12px; fill: #26215C; text-anchor: middle; dominant-baseline: central; font-family: ui-monospace, 'SFMono-Regular', Menlo, Consolas, monospace; }}
      .hval {{ font-size: 12px; font-weight: 600; fill: #888780; text-anchor: middle; dominant-baseline: central; font-family: ui-monospace, 'SFMono-Regular', Menlo, Consolas, monospace; }}
      .sign {{ font-size: 22px; fill: #888780; text-anchor: middle; dominant-baseline: central; }}
    </style>
  </defs>
"""

ORANGE, PURPLE = "#D85A30", "#7F77DD"


def box(cls, x, y, w, h, text, tcls):
    return (f'  <rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="2"/>'
            f'<text class="{tcls}" x="{x + w / 2:g}" y="{y + h / 2:g}">{text}</text>\n')


def text(cls, x, y, s, anchor="middle"):
    return f'  <text class="{cls}" x="{x}" y="{y}" text-anchor="{anchor}">{s}</text>\n'


def arrow(x1, y1, x2, y2, color):
    return (f'  <line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" '
            f'stroke-width="1.5" marker-end="url(#pd-arrow)"/>\n')


T = {
    "en": {
        "s_title": "A pandas Series", "s_desc": "A NumPy array has only positions 0, 1, 2. A Series has the same values, plus a label for each value (the index), a name and a dtype.",
        "np": "NumPy array", "ser": "pandas Series", "pos": "positions", "noname": "no labels, no name",
        "index": "index (labels)", "values": "values (a NumPy array)", "name": "name",
        "a_title": "Alignment: two Series are paired by their labels",
        "a_desc": "september minus august: the labels sme and corporate are in both and give a number; retail and project are only in one Series and give NaN. The result has all labels, sorted.",
        "only": "only in one Series: NaN",
        "d_title": "A pandas DataFrame", "d_desc": "A table: one index for all rows, the column names on top, and each column is a Series with its own dtype.",
        "cols": "columns (the names)", "onecol": "one column = a Series", "ind": "index",
        "shape": "shape (4, 4): 4 rows, 4 columns",
    },
    "bg": {
        "s_title": "Series в pandas", "s_desc": "NumPy array има само позиции 0, 1, 2. Series има същите стойности, плюс етикет за всяка стойност (index), име и dtype.",
        "np": "NumPy array", "ser": "pandas Series", "pos": "позиции", "noname": "без етикети, без име",
        "index": "index (етикети)", "values": "стойности (NumPy array)", "name": "име",
        "a_title": "Подравняване: две Series се съпоставят по етикетите",
        "a_desc": "september минус august: етикетите sme и corporate ги има и в двете и дават число; retail и project са само в едната Series и дават NaN. Резултатът има всички етикети, сортирани.",
        "only": "само в едната Series: NaN",
        "d_title": "DataFrame в pandas", "d_desc": "Таблица: един index за всички редове, имената на колоните отгоре, а всяка колона е Series със свой dtype.",
        "cols": "columns (имената)", "onecol": "една колона = една Series", "ind": "index",
        "shape": "shape (4, 4): 4 реда, 4 колони",
    },
}


def series(t):
    s = HEAD.format(w=680, h=300, title=t["s_title"], desc=t["s_desc"])
    s += '  <rect class="panel" x="20" y="20" width="230" height="260" rx="8"/>\n'
    s += '  <rect class="panel" x="270" y="20" width="390" height="260" rx="8"/>\n'
    vals = ["1044231.30", "651927.30", "644.25"]
    ids = ["L000001", "L000002", "L000003"]
    y0 = 110
    # NumPy array
    s += text("title", 135, 50, t["np"])
    s += text("lbl", 70, y0 - 12, t["pos"], "middle")
    for i, v in enumerate(vals):
        s += text("code", 70, y0 + 21 + 34 * i, str(i), "middle")
        s += box("cell", 100, y0 + 34 * i, 110, 34, v, "val")
    s += text("lbl", 135, 250, t["noname"])
    # Series
    s += text("title", 465, 50, t["ser"])
    s += text("lbl", 365, y0 - 12, t["index"])
    s += text("lbl", 495, y0 - 12, t["values"])
    for i, (k, v) in enumerate(zip(ids, vals)):
        s += box("idx", 320, y0 + 34 * i, 90, 34, k, "ival")
        s += box("cell", 410, y0 + 34 * i, 170, 34, v, "val")
    s += text("code", 320, y0 + 130, "Name: outstanding, dtype: float64", "start")
    s += arrow(340, y0 + 160, 340, y0 + 140, ORANGE)
    s += text("lbl", 350, y0 + 160, t["name"] + ", dtype", "start")
    return s + "</svg>\n"


def alignment(t):
    s = HEAD.format(w=680, h=300, title=t["a_title"], desc=t["a_desc"])
    s += '  <rect class="panel" x="20" y="20" width="640" height="260" rx="8"/>\n'
    s += text("title", 340, 50, t["a_title"])
    sep = [("sme", "31.4"), ("corporate", "93.1"), ("project", "5.0")]
    aug = [("retail", "6.9"), ("sme", "31.2"), ("corporate", "92.5")]
    res = [("corporate", "0.6", False), ("project", "NaN", True), ("retail", "NaN", True), ("sme", "0.2", False)]
    y0 = 100

    def table(x, name, rows):
        out = text("code", x + 75, y0 - 12, name)
        for i, (k, v) in enumerate(rows):
            out += box("idx", x, y0 + 32 * i, 85, 32, k, "ival")
            out += box("cell", x + 85, y0 + 32 * i, 60, 32, v, "val")
        return out

    s += table(40, "september", sep)
    s += f'  <text class="sign" x="210" y="{y0 + 48}">-</text>\n'
    s += table(240, "august", aug)
    s += f'  <text class="sign" x="410" y="{y0 + 48}">=</text>\n'
    s += text("code", 515, y0 - 12, "september - august")
    for i, (k, v, nan) in enumerate(res):
        s += box("idx", 440, y0 + 32 * i, 85, 32, k, "ival")
        s += box("nan" if nan else "cell", 525, y0 + 32 * i, 60, 32, v, "val")
    s += text("lbl", 512, y0 + 158, t["only"])
    return s + "</svg>\n"


def dataframe(t):
    s = HEAD.format(w=680, h=330, title=t["d_title"], desc=t["d_desc"])
    s += '  <rect class="panel" x="20" y="20" width="640" height="290" rx="8"/>\n'
    s += text("title", 340, 50, t["d_title"])
    cols = [("loan_id", 90), ("product", 110), ("outstanding", 110), ("stage", 60)]
    rows = [["L000001", "investment", "1044231.30", "1"],
            ["L000002", "investment", "651927.30", "2"],
            ["L000003", "credit_card", "644.25", "2"],
            ["L000004", "overdraft", "5875.11", "1"]]
    x0, y0, h = 240, 100, 30
    x = x0
    xs = []
    for name, w in cols:
        s += box("hdr", x, y0, w, h, name, "hval")
        xs.append((x, w))
        x += w
    for r, row in enumerate(rows):
        y = y0 + h * (r + 1)
        s += box("idx", x0 - 40, y, 40, h, str(r), "ival")
        for (cx, w), v in zip(xs, row):
            s += box("cell", cx, y, w, h, v, "val")
    # the Series column: a frame around "outstanding"
    cx, w = xs[2]
    s += (f'  <rect x="{cx - 3}" y="{y0 - 3}" width="{w + 6}" height="{h * 5 + 6}" rx="4" '
          f'fill="none" stroke="{ORANGE}" stroke-width="1.5" stroke-dasharray="5 3"/>\n')
    s += text("lbl", cx + w / 2, y0 - 14, t["onecol"])
    # columns label
    s += arrow(x0 - 70, y0 + 15, x0 - 6, y0 + 15, "#888780")
    s += text("lbl", x0 - 78, y0 + 19, t["cols"], "end")
    # index label
    s += arrow(x0 - 110, y0 + h * 3, x0 - 46, y0 + h * 3, PURPLE)
    s += text("lbl", x0 - 118, y0 + h * 3 + 4, t["ind"], "end")
    s += text("code", 340, y0 + h * 5 + 40, t["shape"])
    return s + "</svg>\n"


for lang, sub in (("en", ""), ("bg", "bg/")):
    t = T[lang]
    for name, fn in (("pandas-series", series), ("pandas-alignment", alignment), ("pandas-dataframe", dataframe)):
        p = OUT / sub / f"{name}.svg"
        p.write_text(fn(t))
        print(p)

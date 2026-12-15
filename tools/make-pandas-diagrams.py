"""The pandas diagrams of lectures 9, 11 and 13 (EN + BG), in the style of numpy-array-dimensions.svg.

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
      .off {{ fill: #F1EFE8; stroke: #B4B2A9; stroke-width: 0.75; }}
      .oval {{ font-size: 12px; fill: #B4B2A9; text-anchor: middle; dominant-baseline: central; font-family: ui-monospace, 'SFMono-Regular', Menlo, Consolas, monospace; }}
      .true {{ fill: #FAECE7; stroke: #D85A30; stroke-width: 0.75; }}
      .tval {{ font-size: 12px; font-weight: 600; fill: #993C1D; text-anchor: middle; dominant-baseline: central; font-family: ui-monospace, 'SFMono-Regular', Menlo, Consolas, monospace; }}
      .big {{ font-size: 13px; font-family: ui-monospace, 'SFMono-Regular', Menlo, Consolas, monospace; }}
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
        "l_title": "loc[rows, columns]: the mask picks the rows, the list picks the columns",
        "l_desc": "loans.loc[loans['stage'].isin([2, 3]), ['loan_id', 'stage', 'outstanding']]: isin gives True where the stage is 2 or 3; loc keeps the rows with True and the three listed columns. The rows keep their labels 1, 2, 7, 11. In SQL: SELECT loan_id, stage, outstanding FROM loans WHERE stage IN (2, 3).",
        "rows": "rows: a mask (True / False)", "colsl": "columns: a list of names",
        "res": "the result", "keep": "True = keep the row",
        "stay": "the labels stay: 1, 2, 7, ..., 11", "lshape": "shape (77, 3)",
        "g_title": "groupby in three steps: split, apply, combine",
        "g_desc": "small.groupby('product')['outstanding'].sum(): the five loans are split into one group for each product (consumer: L2, L4; mortgage: L1, L3; overdraft: L5); sum runs in each group (500, 12000, 100); the results are combined into one Series with the product as the label, sorted by the product. In SQL: SELECT product, SUM(outstanding) FROM small GROUP BY product.",
        "split": "1. split", "apply": "2. apply: sum", "combine": "3. combine",
        "gkey": "the key: product", "glabel": "the product is the label",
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
        "l_title": "loc[редове, колони]: маската избира редовете, list-ът избира колоните",
        "l_desc": "loans.loc[loans['stage'].isin([2, 3]), ['loan_id', 'stage', 'outstanding']]: isin дава True, където stage е 2 или 3; loc оставя редовете с True и трите изброени колони. Редовете запазват етикетите си 1, 2, 7, 11. В SQL: SELECT loan_id, stage, outstanding FROM loans WHERE stage IN (2, 3).",
        "rows": "редове: маска (True / False)", "colsl": "колони: list от имена",
        "res": "резултатът", "keep": "True = редът остава",
        "stay": "етикетите остават: 1, 2, 7, ..., 11", "lshape": "shape (77, 3)",
        "g_title": "groupby в три стъпки: разделяне, изчисляване, събиране",
        "g_desc": "small.groupby('product')['outstanding'].sum(): петте кредита се разделят на по една група за всеки продукт (consumer: L2, L4; mortgage: L1, L3; overdraft: L5); sum се изчислява във всяка група (500, 12000, 100); резултатите се събират в една Series с продукта като етикет, сортирана по продукта. В SQL: SELECT product, SUM(outstanding) FROM small GROUP BY product.",
        "split": "1. разделяне", "apply": "2. sum в групата", "combine": "3. събиране",
        "gkey": "ключът: product", "glabel": "продуктът е етикетът",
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


def loc_isin(t):
    W, H = 820, 490
    s = HEAD.format(w=W, h=H, title=t["l_title"], desc=t["l_desc"])
    s += f'  <rect class="panel" x="20" y="20" width="{W - 40}" height="{H - 40}" rx="8"/>\n'
    # the expression, in three coloured parts (rows orange, columns purple)
    cw = 7.8
    parts = [("loans.loc[", "#888780"), ('loans["stage"].isin([2, 3])', ORANGE), (", ", "#888780"),
             ('["loan_id", "stage", "outstanding"]', "#534AB7"), ("]", "#888780")]
    x = W / 2 - sum(len(p) for p, _ in parts) * cw / 2
    mids = []
    for p, color in parts:
        w = len(p) * cw
        esc = p.replace("&", "&amp;").replace('"', "&quot;")
        s += (f'  <text class="big" x="{x:g}" y="56" fill="{color}" textLength="{w:g}" '
              f'lengthAdjust="spacingAndGlyphs">{esc}</text>\n')
        mids.append(x + w / 2)
        x += w
    s += f'  <text class="lbl" x="{mids[1]:g}" y="80" text-anchor="middle" fill="{ORANGE}" style="fill:{ORANGE}">{t["rows"]}</text>\n'
    s += f'  <text class="lbl" x="{mids[3]:g}" y="80" text-anchor="middle" style="fill:#534AB7">{t["colsl"]}</text>\n'

    rows = [(0, "L000001", "investment", 1, "1044231.30"), (1, "L000002", "investment", 2, "651927.30"),
            (2, "L000003", "credit_card", 2, "644.25"), (3, "L000004", "overdraft", 1, "5875.11"),
            (4, "L000005", "credit_card", 1, "225.06"), (5, "L000006", "consumer", 1, "2876.78"),
            (6, "L000007", "project_finance", 1, "1896801.44"), (7, "L000008", "investment", 2, "655721.89"),
            None, (11, "L000012", "credit_card", 3, "1832.56")]
    cols = [("loan_id", 72, True), ("product", 112, False), ("stage", 52, True), ("outstanding", 96, True)]
    x0, y0, hh, h, iw = 40, 130, 26, 24, 36
    xs, x = [], x0 + iw
    for name, w, keep in cols:
        xs.append((x, w, keep))
        x += w
    mx, mw = x + 12, 56                                   # the mask column
    s += text("code", x0, y0 - 14, "loans", "start")
    for (cx, w, keep), (name, _, _) in zip(xs, cols):
        if keep:
            s += (f'  <rect x="{cx}" y="{y0}" width="{w}" height="{hh}" rx="2" fill="none" '
                  f'stroke="#534AB7" stroke-width="1.5"/><text class="hval" x="{cx + w / 2:g}" '
                  f'y="{y0 + hh / 2:g}" style="fill:#534AB7">{name}</text>\n')
        else:
            s += box("hdr", cx, y0, w, hh, name, "oval")
    s += box("true", mx, y0, mw, hh, "mask", "tval")
    for i, r in enumerate(rows):
        y = y0 + hh + h * i
        if r is None:
            for cx, w, _ in [(x0, iw, 0)] + xs + [(mx, mw, 0)]:
                s += text("lbl", cx + w / 2, y + 16, "...")
            continue
        lab, *vals = r
        on = vals[2] in (2, 3)
        s += box("idx" if on else "off", x0, y, iw, h, str(lab), "ival" if on else "oval")
        for (cx, w, keep), v in zip(xs, vals):
            s += box("cell" if on and keep else "off", cx, y, w, h, str(v), "val" if on and keep else "oval")
        s += box("true" if on else "off", mx, y, mw, h, str(on), "tval" if on else "oval")
    # loans["stage"] -> .isin([2, 3]): frame the stage column, label the mask
    sx, sw, _ = xs[2]
    s += (f'  <rect x="{sx - 3}" y="{y0 - 3}" width="{sw + 6}" height="{hh + h * len(rows) + 6}" rx="4" '
          f'fill="none" stroke="{ORANGE}" stroke-width="1.5" stroke-dasharray="5 3"/>\n')
    s += f'  <text class="code" x="{sx + sw / 2:g}" y="{y0 - 14}" text-anchor="middle" style="fill:{ORANGE}">loans["stage"]</text>\n'
    s += f'  <text class="code" x="{mx + mw / 2:g}" y="{y0 - 14}" text-anchor="middle" style="fill:{ORANGE}">.isin([2, 3])</text>\n'
    s += text("lbl", mx + mw / 2, y0 + hh + h * len(rows) + 22, t["keep"])

    # the result
    rx = mx + mw + 60
    s += arrow(mx + mw + 10, y0 + hh + h * 2.5, rx - 10, y0 + hh + h * 2.5, ORANGE)
    rcols = [(n, w) for n, w, keep in cols if keep]
    s += text("code", rx, y0 - 14, t["res"], "start")
    x = rx + iw
    rxs = []
    for name, w in rcols:
        s += (f'  <rect x="{x}" y="{y0}" width="{w}" height="{hh}" rx="2" fill="none" '
              f'stroke="#534AB7" stroke-width="1.5"/><text class="hval" x="{x + w / 2:g}" '
              f'y="{y0 + hh / 2:g}" style="fill:#534AB7">{name}</text>\n')
        rxs.append((x, w))
        x += w
    kept = [r for r in rows if r and r[3] in (2, 3)]
    kept = kept[:3] + [None] + kept[3:]
    for i, r in enumerate(kept):
        y = y0 + hh + h * i
        if r is None:
            for cx, w in [(rx, iw)] + rxs:
                s += text("lbl", cx + w / 2, y + 16, "...")
            continue
        lab, lid, _, st, out = r
        s += box("idx", rx, y, iw, h, str(lab), "ival")
        for (cx, w), v in zip(rxs, (lid, st, out)):
            s += box("cell", cx, y, w, h, str(v), "val")
    yb = y0 + hh + h * len(kept)
    s += arrow(rx + iw / 2, yb + 34, rx + iw / 2, yb + 6, PURPLE)
    s += text("lbl", rx + iw / 2 - 6, yb + 50, t["stay"], "start")
    s += text("code", rx + iw / 2 - 6, yb + 70, t["lshape"], "start")
    s += text("code", W / 2, H - 38, "SQL:  SELECT loan_id, stage, outstanding FROM loans WHERE stage IN (2, 3)")
    return s + "</svg>\n"


def groupby(t):
    W, H = 820, 420
    s = HEAD.format(w=W, h=H, title=t["g_title"], desc=t["g_desc"])
    s += f'  <rect class="panel" x="20" y="20" width="{W - 40}" height="{H - 40}" rx="8"/>\n'
    s += text("big", W / 2, 54, 'small.groupby("product")["outstanding"].sum()')
    rows = [("L1", "mortgage", 5000), ("L2", "consumer", 300), ("L3", "mortgage", 7000),
            ("L4", "consumer", 200), ("L5", "overdraft", 100)]
    colors = {"consumer": "#534AB7", "mortgage": "#0F6E56", "overdraft": ORANGE}
    # the table
    x0, y0, hh, h = 40, 110, 26, 26
    cols = [("loan_id", 60), ("product", 90), ("outstanding", 90)]
    s += text("code", x0, y0 - 14, "small", "start")
    x = x0
    for name, w in cols:
        s += box("hdr", x, y0, w, hh, name, "hval")
        x += w
    for i, (lid, prod, out) in enumerate(rows):
        y = y0 + hh + h * i
        s += box("cell", x0, y, 60, h, lid, "val")
        s += (f'  <rect class="cell" x="{x0 + 60}" y="{y}" width="90" height="{h}" rx="2"/>'
              f'<text class="val" x="{x0 + 105}" y="{y + h / 2:g}" style="fill:{colors[prod]};font-weight:600">{prod}</text>\n')
        s += box("cell", x0 + 150, y, 90, h, str(out), "val")
    s += text("lbl", x0 + 105, y0 + hh + h * 5 + 22, t["gkey"])
    # split: three groups
    gx, gw = 340, 150
    groups = [("consumer", [("L2", 300), ("L4", 200)], 500), ("mortgage", [("L1", 5000), ("L3", 7000)], 12000),
              ("overdraft", [("L5", 100)], 100)]
    s += text("title", gx + gw / 2, 96, t["split"])
    s += arrow(x0 + 250, y0 + hh + h * 2.5, gx - 10, y0 + hh + h * 2.5, "#888780")
    gy = 110
    mids = []
    for prod, items, total in groups:
        c = colors[prod]
        gh = 22 + 24 * len(items) + 6
        s += (f'  <rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" rx="6" fill="none" '
              f'stroke="{c}" stroke-width="1.5" stroke-dasharray="5 3"/>\n')
        s += f'  <text class="code" x="{gx + 8}" y="{gy + 15}" style="fill:{c}">{prod}</text>\n'
        for j, (lid, out) in enumerate(items):
            y = gy + 22 + 24 * j
            s += box("cell", gx + 8, y, 50, 22, lid, "val")
            s += box("cell", gx + 58, y, 84, 22, str(out), "val")
        mids.append((gy + gh / 2, prod, items, total, c))
        gy += gh + 14
    # apply: the sums
    ax = 560
    s += text("title", ax + 30, 96, t["apply"])
    for my, prod, items, total, c in mids:
        s += arrow(gx + gw + 6, my, ax - 6, my, c)
        expr = " + ".join(str(o) for _, o in items)
        s += text("code", ax, my - 4, expr if len(items) > 1 else str(items[0][1]), "start")
        s += f'  <text class="code" x="{ax}" y="{my + 14}" text-anchor="start" style="fill:{c};font-weight:600">= {total}</text>\n'
    # combine: the Series
    cx = 666
    s += text("title", cx + 61, 96, t["combine"])
    ry = 200
    for i, (my, prod, items, total, c) in enumerate(mids):
        y = ry + 26 * i
        s += arrow(ax + 76, my, cx - 6, y + 13, c)
        s += box("idx", cx, y, 72, 26, prod, "ival")
        s += box("cell", cx + 72, y, 50, 26, str(total), "val")
    s += text("lbl", cx + 61, ry + 26 * 3 + 20, t["glabel"])
    s += text("code", W / 2, H - 38, "SQL:  SELECT product, SUM(outstanding) FROM small GROUP BY product")
    return s + "</svg>\n"


for lang, sub in (("en", ""), ("bg", "bg/")):
    t = T[lang]
    for name, fn in (("pandas-series", series), ("pandas-alignment", alignment), ("pandas-dataframe", dataframe),
                     ("pandas-loc-isin", loc_isin), ("pandas-groupby", groupby)):
        p = OUT / sub / f"{name}.svg"
        p.write_text(fn(t))
        print(p)

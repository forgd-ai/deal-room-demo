#!/usr/bin/env python3
"""Build a one-page committee slide on the house template: headline figures,
a findings table and a conditions line. Fonts, colours and sizes come from
the spec, which you fill in from the house style guide; nothing here is
specific to one firm. Positions are taken from the template's layout
(title placeholder, source placeholder), so the slide follows the house grid.

Pure Python (needs python-pptx). Calls no command-line tools.

Usage:
  python3 -I build_slide.py slide.json out.pptx

slide.json:
{
  "template": "<path to house template .pptx>",
  "layout": "<content layout name>",       # layout name in the template
  "font": "<house font>",
  "colors": {"ink": "<hex>", "muted": "<hex>", "accent": "<hex>",
             "panel": "<hex>", "background": "<hex>"},     # every colour must be in the house palette
  "sizes": {"title": 0, "figure": 0, "label": 0, "table": 0, "conditions": 0, "source": 0},  # pt, from the style guide or exemplar
  "title": "Conclusion in at most N words",
  "source": "<source line, worded as the style guide requires>",
  "figures": [{"value": "$X", "label": "proven underbilling a year"}],   # 2-4 figures
  "table": {"header": ["<column>", "..."],          # follow the exemplar slide if there is one
            "rows": [["...", "..."]],
            "col_weights": [2, 7, 2, 1.5]},
  "conditions": {"lead": "<bold lead-in>", "text": "..."}   # optional closing line
}
"""
import json
import sys

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Pt

GAP = Emu(228600)        # 0.25 in between blocks
FIG_H = Emu(1051560)     # 1.15 in
ROW_H = Emu(365760)      # 0.40 in
MIN_ROW_H = Emu(320040)  # 0.35 in
COND_H = Emu(548640)     # 0.60 in


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    C = {k: RGBColor.from_string(v.upper()) for k, v in spec["colors"].items()}
    S, FONT = spec["sizes"], spec["font"]

    prs = Presentation(spec["template"])
    if len(prs.slides):
        sys.exit("template already holds slides; start from the empty template")
    layouts = [l for l in prs.slide_layouts if l.name == spec["layout"]]
    if not layouts:
        sys.exit(f"layout {spec['layout']!r} not found; have {[l.name for l in prs.slide_layouts]}")
    layout = layouts[0]
    slide = prs.slides.add_slide(layout)

    def run(p, text, size, color, bold=False):
        r = p.add_run()
        r.text = text
        r.font.name, r.font.size, r.font.bold = FONT, Pt(size), bold
        r.font.color.rgb = color

    def fill_ph(ph, text, size, color, bold):
        tf = ph.text_frame
        tf.clear()
        run(tf.paragraphs[0], text, size, color, bold)

    def drop_style(shape):  # theme style refs can pull in off-palette colours
        st = shape._element.find(qn("p:style"))
        if st is not None:
            shape._element.remove(st)

    title = slide.shapes.title
    fill_ph(title, spec["title"], S["title"], C["ink"], True)
    bodies = [ph for ph in slide.placeholders if ph.placeholder_format.idx != 0]
    src = next((ph for ph in bodies if "source" in ph.name.lower()), None)
    if src is None:
        lay_src = next((ph for ph in layout.placeholders if "source" in ph.name.lower()), None)
        src = next((ph for ph in bodies if lay_src is not None and ph.placeholder_format.idx == lay_src.placeholder_format.idx),
                   max(bodies, key=lambda ph: ph.top) if bodies else None)
    if src is None:
        sys.exit("no source placeholder in the layout")
    fill_ph(src, spec["source"], S["source"], C["muted"], False)

    # content area: below the lowest layout decoration under the title, above the source line
    left, width = title.left, title.width
    top = title.top + title.height
    for sh in layout.shapes:
        if not sh.is_placeholder and sh.top >= title.top and sh.top < src.top - Emu(914400) and sh.top + sh.height > top:
            top = sh.top + sh.height
    top += GAP
    bottom = src.top - Emu(91440)

    figs = spec.get("figures", [])
    rows = [spec["table"]["header"]] + spec["table"]["rows"]
    need = (FIG_H + GAP if figs else 0) + ROW_H * len(rows) + (GAP // 2 + COND_H if spec.get("conditions") else 0)
    row_h = ROW_H
    if top + need > bottom:
        row_h = max(MIN_ROW_H, Emu(int(ROW_H - (top + need - bottom) / len(rows))))
        need = need - (ROW_H - row_h) * len(rows)
        if top + need > bottom:
            print(f"WARNING: content needs {(top + need - bottom) / 914400:.2f} in more than the space available; "
                  "drop a table row or shorten text", file=sys.stderr)

    y = top
    if figs:
        fgap = Emu(228600)
        fw = Emu(int((width - fgap * (len(figs) - 1)) / len(figs)))
        for i, f in enumerate(figs):
            sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Emu(left + i * (fw + fgap)), Emu(y), fw, FIG_H)
            drop_style(sh)
            sh.name = f"Figure {i + 1}"
            sh.fill.solid()
            sh.fill.fore_color.rgb = C["panel"]
            sh.line.fill.background()
            tf = sh.text_frame
            tf.word_wrap, tf.vertical_anchor = True, MSO_ANCHOR.MIDDLE
            tf.margin_left = tf.margin_right = Emu(137160)
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT
            run(p, f["value"], S["figure"], C["accent"], True)
            p = tf.add_paragraph()
            p.alignment = PP_ALIGN.LEFT
            run(p, f["label"], S["label"], C["muted"])
        y += FIG_H + GAP

    ncol = len(rows[0])
    gf = slide.shapes.add_table(len(rows), ncol, Emu(left), Emu(y), width, Emu(row_h * len(rows)))
    gf.name = "Findings"
    t = gf.table
    weights = spec["table"].get("col_weights") or [1] * ncol
    acc = 0
    for j, wgt in enumerate(weights):
        w = int(width * wgt / sum(weights)) if j < ncol - 1 else width - acc
        t.columns[j].width = Emu(w)
        acc += w
    for i, row in enumerate(rows):
        t.rows[i].height = Emu(row_h)
        if len(row) != ncol:
            sys.exit(f"table row {i} has {len(row)} cells, expected {ncol}")
        for j, val in enumerate(row):
            c = t.cell(i, j)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.fill.solid()
            c.fill.fore_color.rgb = C["accent"] if i == 0 else (C["panel"] if i % 2 else C["background"])
            tf = c.text_frame
            tf.clear()
            tf.paragraphs[0].alignment = PP_ALIGN.LEFT
            run(tf.paragraphs[0], str(val), S["table"], C["background"] if i == 0 else C["ink"], i == 0)
    y += row_h * len(rows)

    if spec.get("conditions"):
        tb = slide.shapes.add_textbox(Emu(left), Emu(y + GAP // 2), width, COND_H)
        tb.name = "Conditions"
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = 0
        p = tf.paragraphs[0]
        run(p, spec["conditions"].get("lead", ""), S["conditions"], C["ink"], True)
        run(p, spec["conditions"]["text"], S["conditions"], C["ink"])

    if spec.get("doc_title"):
        prs.core_properties.title = spec["doc_title"]
    prs.save(sys.argv[2])
    print(f"wrote {sys.argv[2]}")


if __name__ == "__main__":
    main()

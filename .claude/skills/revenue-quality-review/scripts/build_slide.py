"""Build a one-page IC slide on a house template from a JSON spec, or dump a deck's structure.

Usage:
  python3 -I build_slide.py spec.json house-template.pptx ic_slide.pptx
  python3 -I build_slide.py --dump some.pptx        # layouts, shapes, runs (font/size/colour), tables

spec.json (take colours, fonts and sizes from the house style file, not from here):
{
  "layout": "House Content",            # template layout name
  "font": "Arial",
  "colors": {"ink":"1B2A41","muted":"5C6B7A","accent":"0F766E","panel":"F3F5F7","white":"FFFFFF"},
  "title": "...", "title_size": 26,
  "source": "Source: ...", "source_size": 10,
  "figures": [ {"value":"$1.2M","label":"..."} , ... ],      # usually 3
  "figure_sizes": [28, 12],
  "table": {"columns":["Customer","Finding","Effect a year","Status"], "widths_in":[2.2,6.4,1.75],
            "rows":[["..","..","..",".."]], "size": 12, "row_height_in": 0.4},
  "note": {"lead":"Settled by drop 2: ", "text":"...", "size": 11, "height_in": 0.32},   # optional
  "conditions": {"lead":"Conditions to close: ", "text":"...", "size": 14}
}
Geometry copies the reference past slide: margins 0.6 in, figures at 1.8 in, table at 3.2 in.
"""
import json, re, sys, os, zipfile
from pptx import Presentation
from pptx.util import Pt, Inches, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

def dump(path):
    p = Presentation(path)
    print(path, "slides:", len(p.slides), "size:", p.slide_width, p.slide_height)
    for i, l in enumerate(p.slide_layouts):
        print(" layout", i, l.name, [(ph.placeholder_format.idx, ph.name) for ph in l.placeholders])
    for s in p.slides:
        print(" slide layout:", s.slide_layout.name)
        for sh in s.shapes:
            print("  ", sh.shape_type, sh.name, sh.left, sh.top, sh.width, sh.height)
            if sh.has_text_frame:
                for para in sh.text_frame.paragraphs:
                    for r in para.runs:
                        col = r.font.color.rgb if r.font.color and r.font.color.type else None
                        print("     run", repr(r.text[:90]), r.font.name, r.font.size and r.font.size.pt, r.font.bold, col)
            if sh.has_table:
                for row in sh.table.rows:
                    print("     row", [c.text for c in row.cells])

if sys.argv[1] == "--dump":
    for f in sys.argv[2:]: dump(f)
    sys.exit()

spec = json.load(open(sys.argv[1])); tpl, out = sys.argv[2], sys.argv[3]
C = {k: RGBColor.from_string(v) for k, v in spec["colors"].items()}
FONT = spec.get("font", "Arial")
prs = Presentation(tpl)
for sid in list(prs.slides._sldIdLst):            # template should hold no slides; enforce one-slide output
    prs.part.drop_rel(sid.rId); prs.slides._sldIdLst.remove(sid)
s = prs.slides.add_slide(prs.slide_layouts.get_by_name(spec.get("layout", "House Content")))

def settext(tf, paras, align=PP_ALIGN.LEFT):
    tf.clear()
    for k, para in enumerate(paras):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph(); p.alignment = align
        for text, size, color, bold in para:
            r = p.add_run(); r.text = text; f = r.font
            f.name = FONT; f.size = Pt(size); f.bold = bold; f.color.rgb = C[color]

def nostyle(sh):
    st = sh._element.find("{http://schemas.openxmlformats.org/presentationml/2006/main}style")
    if st is not None: sh._element.remove(st)

settext(s.shapes.title.text_frame, [[(spec["title"], spec.get("title_size", 26), "ink", True)]])
src = [ph for ph in s.placeholders if ph.placeholder_format.idx != 0][0]
settext(src.text_frame, [[(spec["source"], spec.get("source_size", 10), "muted", False)]])

L = s.shapes.title.left; W = s.shapes.title.width
figs = spec.get("figures", []); gap = Inches(0.25)
if figs:
    bw = (W - gap * (len(figs) - 1)) // len(figs)
    big, small = spec.get("figure_sizes", [28, 12])
    for k, fg in enumerate(figs):
        b = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, L + k * (bw + gap), Inches(1.8), bw, Inches(1.15))
        b.name = f"Figure {k+1}"; nostyle(b)
        b.fill.solid(); b.fill.fore_color.rgb = C["panel"]; b.line.fill.background()
        b.text_frame.word_wrap = True; b.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        settext(b.text_frame, [[(fg["value"], big, "accent", True)], [(fg["label"], small, "muted", False)]])

y = Inches(3.2)
t = spec.get("table")
if t:
    rows = [t["columns"]] + t["rows"]; rh = Inches(t.get("row_height_in", 0.4)); size = t.get("size", 12)
    gf = s.shapes.add_table(len(rows), len(t["columns"]), L, y, W, rh * len(rows)); gf.name = "Findings"; tb = gf.table
    widths = [Inches(w) for w in t.get("widths_in", [])]
    if widths:
        if len(widths) == len(t["columns"]) - 1:
            widths.append(W - sum(widths))
        for j, w in enumerate(widths): tb.columns[j].width = Emu(int(w))
    for i, row in enumerate(rows):
        tb.rows[i].height = rh
        for j, v in enumerate(row):
            c = tb.cell(i, j); c.fill.solid()
            c.fill.fore_color.rgb = C["accent"] if i == 0 else (C["panel"] if i % 2 else C["white"])
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            settext(c.text_frame, [[(str(v), size, "white" if i == 0 else "ink", i == 0)]])
    y = y + rh * len(rows) + Inches(0.1)

nt = spec.get("note")                              # optional line under the table, e.g. what a new drop settled
if nt:
    tb = s.shapes.add_textbox(L, y, W, Inches(0.3)); tb.name = "Note"
    tb.text_frame.word_wrap = True; tb.text_frame.margin_left = tb.text_frame.margin_right = 0
    sz = nt.get("size", 11)
    settext(tb.text_frame, [[(nt.get("lead", ""), sz, "ink", True), (nt["text"], sz, "muted", False)]])
    y = y + Inches(nt.get("height_in", 0.32))

cd = spec.get("conditions")
if cd:
    tb = s.shapes.add_textbox(L, y, W, Inches(0.6)); tb.name = "Conditions"
    tb.text_frame.word_wrap = True; tb.text_frame.margin_left = tb.text_frame.margin_right = 0
    sz = cd.get("size", 14)
    settext(tb.text_frame, [[(cd["lead"], sz, "ink", True), (cd["text"], sz, "ink", False)]])
    if y + Inches(0.6) > src.top:
        print("WARNING: conditions box may run into the source line; shorten text or rows", file=sys.stderr)

prs.save(out)
tmp = out + ".tmp"                                 # python-pptx leaves <Slides>0</Slides> in app.xml
with zipfile.ZipFile(out) as zi, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zo:
    for it in zi.infolist():
        data = zi.read(it.filename)
        if it.filename == "docProps/app.xml":
            data = re.sub(rb"<Slides>\d+</Slides>", b"<Slides>1</Slides>", data)
        zo.writestr(it, data)
os.replace(tmp, out)
print(f"wrote {out}; title words: {len(spec['title'].split())}")

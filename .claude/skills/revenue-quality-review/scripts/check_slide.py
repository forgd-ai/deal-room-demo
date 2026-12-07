#!/usr/bin/env python3
"""Check a committee slide against house-style rules that can be tested
mechanically. Pass the rules in from the house style guide; nothing here is
specific to one firm. Prints PASS/FAIL per rule and exits 1 on any FAIL.

Also gives rough text-overflow warnings (an estimate from average Arial-like
character widths, not a render: open the file to confirm).

Pure Python (needs python-pptx). Calls no command-line tools.

Usage:
  python3 -I check_slide.py out.pptx --font <font> --min-pt <n>
      --palette <hex>,<hex>,...
      --max-title-words <n> --source-prefix "<required opening words>" --layout "<layout name>"
      [--footer-contains "<text the footer must hold>" ...] [--slides 1]
"""
import argparse
import math
import re
import sys

from pptx import Presentation
from pptx.oxml.ns import qn

A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
CLRMAP = {"bg1": "lt1", "tx1": "dk1", "bg2": "lt2", "tx2": "dk2"}


def theme_colors(prs):
    """scheme colour name -> hex, from the theme the master uses."""
    master = prs.slide_masters[0]
    theme_part = next(r.target_part for r in master.part.rels.values() if r.reltype.endswith("/theme"))
    from lxml import etree
    root = etree.fromstring(theme_part.blob)
    out = {}
    scheme = root.find(f".//{A}clrScheme")
    for el in scheme:
        name = el.tag.replace(A, "")
        c = el[0]
        out[name] = (c.get("val") if c.tag == f"{A}srgbClr" else c.get("lastClr", "")).upper()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pptx")
    ap.add_argument("--font", required=True)
    ap.add_argument("--min-pt", type=float, required=True)
    ap.add_argument("--palette", required=True)
    ap.add_argument("--max-title-words", type=int, required=True)
    ap.add_argument("--source-prefix", required=True)
    ap.add_argument("--layout", required=True)
    ap.add_argument("--footer-contains", action="append", default=[])
    ap.add_argument("--slides", type=int, default=1)
    a = ap.parse_args()

    palette = {c.strip().upper() for c in a.palette.split(",")}
    prs = Presentation(a.pptx)
    results = []

    def rule(name, ok, detail):
        results.append(ok)
        print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}")

    rule("one-slide", len(prs.slides) == a.slides, f"{len(prs.slides)} slide(s), expected {a.slides}")
    if not len(prs.slides):
        sys.exit(1)
    slide = prs.slides[0]
    theme = theme_colors(prs)

    # font and size: resolve each run's effective value through placeholder -> layout -> master -> theme
    from lxml import etree
    master = prs.slide_masters[0]
    theme_part = next(r.target_part for r in master.part.rels.values() if r.reltype.endswith("/theme"))
    troot = etree.fromstring(theme_part.blob)
    theme_font = {"+mj-lt": troot.find(f".//{A}majorFont/{A}latin").get("typeface"),
                  "+mn-lt": troot.find(f".//{A}minorFont/{A}latin").get("typeface")}
    txs = master._element.find(qn("p:txStyles"))

    def master_default(kind):
        tag = {"title": "p:titleStyle", "body": "p:bodyStyle"}.get(kind, "p:otherStyle")
        d = txs.find(qn(tag)).find(f"{A}lvl1pPr/{A}defRPr") if txs is not None else None
        if d is None:
            return None, None
        lat = d.find(f"{A}latin")
        return (lat.get("typeface") if lat is not None else None), d.get("sz")

    def inherited(shape):
        """(font, size) a run in this shape inherits when it sets neither."""
        font = size = None
        kind = "other"
        if shape.is_placeholder:
            idx = shape.placeholder_format.idx
            kind = "title" if idx == 0 else "body"
            lph = next((p for p in slide.slide_layout.placeholders if p.placeholder_format.idx == idx), None)
            if lph is not None:
                for el in lph._element.iter(f"{A}defRPr"):
                    size = size or el.get("sz")
                    lat = el.find(f"{A}latin")
                    font = font or (lat.get("typeface") if lat is not None else None)
                for el in lph._element.iter(f"{A}rPr"):
                    size = size or el.get("sz")
        mf, ms = master_default(kind)
        font, size = font or mf or "+mn-lt", size or ms or "1800"
        return theme_font.get(font, font), int(size) / 100

    bad_font, bad_size, inherited_notes = [], [], []
    for sh in slide.shapes:
        for el in sh._element.iter(f"{A}r"):
            rpr = el.find(f"{A}rPr")
            text = (el.findtext(f"{A}t") or "")[:40]
            latin = rpr.find(f"{A}latin") if rpr is not None else None
            sz = rpr.get("sz") if rpr is not None else None
            ifont, isize = inherited(sh)
            font = latin.get("typeface") if latin is not None else ifont
            font = theme_font.get(font, font)
            size = int(sz) / 100 if sz else isize
            if latin is None or sz is None:
                inherited_notes.append(f"{text!r} -> {font} {size}pt")
            if font != a.font:
                bad_font.append(f"{text} ({font})")
            if size < a.min_pt:
                bad_size.append(f"{text} ({size}pt)")
    rule("font", not bad_font, "all runs " + a.font if not bad_font else f"runs not in {a.font}: {bad_font}")
    rule("min-size", not bad_size, f"all runs >= {a.min_pt}pt" if not bad_size else f"too small: {bad_size}")
    if inherited_notes:
        print(f"      note: inherited font/size resolved for {len(inherited_notes)} run(s): {inherited_notes[:4]}")

    # palette: literal colours, scheme colours (resolved through the theme), and theme style refs
    used = {}
    xml = slide._element
    for el in xml.iter(f"{A}srgbClr"):
        used.setdefault(el.get("val").upper(), "srgbClr")
    for el in xml.iter(f"{A}schemeClr"):
        name = CLRMAP.get(el.get("val"), el.get("val"))
        used.setdefault(theme.get(name, "?" + name), f"schemeClr {el.get('val')}")
    for el in xml.iter(f"{A}sysClr"):
        used.setdefault(el.get("lastClr", "?").upper(), "sysClr")
    off = {k: v for k, v in used.items() if k not in palette}
    rule("palette", not off, f"colours used {sorted(used)}" if not off else f"off-palette: {off}")
    styled = [sh.name for sh in slide.shapes if sh._element.find(qn("p:style")) is not None]
    if styled:
        print(f"      note: shapes carry theme style refs (may add theme line/shadow colours): {styled}")

    title = slide.shapes.title.text_frame.text if slide.shapes.title is not None else ""
    words = len(title.split())
    rule("title", 0 < words <= a.max_title_words,
         f"{words} words (limit {a.max_title_words}): {title!r}  -- also judge by eye that it states a conclusion")

    src = next((ph for ph in slide.placeholders if "source" in ph.name.lower() or
                ph.placeholder_format.idx == next((l.placeholder_format.idx for l in slide.slide_layout.placeholders
                                                   if "source" in l.name.lower()), -1)), None)
    stext = src.text_frame.text.strip() if src is not None else ""
    rule("source", stext.startswith(a.source_prefix) and len(stext) > len(a.source_prefix) + 3,
         repr(stext) if stext else "no source placeholder filled")

    lay = slide.slide_layout
    footer_text = " ".join(sh.text_frame.text for sh in lay.shapes if sh.has_text_frame)
    missing = [f for f in a.footer_contains if f.lower() not in footer_text.lower()]
    hidden = slide._element.get("showMasterSp") == "0"  # would hide the layout's footer
    rule("footer/layout", lay.name == a.layout and not missing and not hidden,
         f"layout {lay.name!r}" + (f"; footer lacks {missing}" if missing else "")
         + ("; slide hides layout shapes (showMasterSp=0)" if hidden else ""))

    # rough overflow and overlap warnings
    lowest_allowed = src.top if src is not None else prs.slide_height
    for sh in slide.shapes:
        if sh is not src and sh.top + sh.height > lowest_allowed and sh.top < lowest_allowed:
            print(f"      warn: {sh.name} runs into the source line")
        if not sh.has_text_frame:
            continue
        tf = sh.text_frame
        width_pt = (sh.width - (tf.margin_left or 0) - (tf.margin_right or 0)) / 12700
        height = 0.0
        for p in tf.paragraphs:
            size = max([r.font.size.pt for r in p.runs if r.font.size] or [inherited(sh)[1]])
            bold = any(r.font.bold for r in p.runs)
            chars = len("".join(r.text for r in p.runs))
            lines = max(1, math.ceil(chars * size * (0.56 if bold else 0.5) / max(width_pt, 1)))
            height += lines * size * 1.2
        box = (sh.height - (tf.margin_top or 0) - (tf.margin_bottom or 0)) / 12700
        if height > box:
            print(f"      warn: {sh.name} text may overflow (~{height:.0f}pt of text in {box:.0f}pt box)")
    print("Overflow figures are estimates; open the file to confirm.")
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()

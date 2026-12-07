#!/usr/bin/env python3
"""Take stock of a data room: count PDFs (with pages) and CSV rows, and
optionally extract every PDF page to its own text file.

Pure Python (needs pypdf). Calls no command-line tools.

Usage:
  python3 -I inventory.py <room_dir> [--text-out <dir>] [--json <file>]

--text-out must be OUTSIDE the data room. Each PDF becomes
<dir>/<pdf stem>/p<N>.txt so page numbers are never lost.
"""
import argparse
import csv
import json
import sys
from pathlib import Path


def count_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    if not rows:
        return {"file": str(path), "data_rows": 0, "header": [], "blank_rows": 0, "bad_width_rows": 0}
    header, body = rows[0], rows[1:]
    blank = sum(1 for r in body if not any(c.strip() for c in r))
    bad = sum(1 for r in body if any(c.strip() for c in r) and len(r) != len(header))
    return {
        "file": str(path),
        "data_rows": len(body) - blank,
        "header": header,
        "blank_rows": blank,
        "bad_width_rows": bad,
    }


def read_pdf(path, text_out=None):
    from pypdf import PdfReader  # imported lazily so CSV-only rooms still work

    info = {"file": str(path), "pages": None, "annotations": 0, "error": None, "empty_pages": []}
    try:
        reader = PdfReader(str(path))
        info["pages"] = len(reader.pages)
        if text_out:
            d = Path(text_out) / path.stem
            d.mkdir(parents=True, exist_ok=True)
        for i, page in enumerate(reader.pages, start=1):
            annots = page.get("/Annots")
            if annots:
                try:
                    info["annotations"] += len(annots.get_object())
                except Exception:
                    info["annotations"] += 1
            text = page.extract_text(extraction_mode="layout") or ""
            if not text.strip():
                info["empty_pages"].append(i)  # likely a scan: needs OCR or a human read
            if text_out:
                (d / f"p{i}.txt").write_text(text, encoding="utf-8")
    except Exception as e:  # report, don't crash the inventory
        info["error"] = f"{type(e).__name__}: {e}"
    return info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("room")
    ap.add_argument("--text-out")
    ap.add_argument("--json")
    a = ap.parse_args()

    room = Path(a.room).resolve()
    if a.text_out:
        out = Path(a.text_out).resolve()
        if room == out or room in out.parents:
            sys.exit("--text-out must be outside the data room")

    pdfs = sorted(p for p in room.rglob("*") if p.is_file() and p.suffix.lower() == ".pdf")
    csvs = sorted(p for p in room.rglob("*") if p.is_file() and p.suffix.lower() == ".csv")
    other = sorted(p for p in room.rglob("*") if p.is_file() and p.suffix.lower() not in (".pdf", ".csv")
                   and p.name not in (".DS_Store", "Thumbs.db"))

    result = {
        "room": str(room),
        "pdfs": [read_pdf(p, a.text_out) for p in pdfs],
        "csvs": [count_csv(p) for p in csvs],
        "other_files": [str(p) for p in other],
    }

    print(f"PDFs: {len(pdfs)}")
    for p in result["pdfs"]:
        flags = []
        if p["error"]:
            flags.append("ERROR " + p["error"])
        if p["annotations"]:
            flags.append(f"{p['annotations']} annotations")
        if p["empty_pages"]:
            flags.append(f"no text on pages {p['empty_pages']}")
        print(f"  {Path(p['file']).relative_to(room)}  pages={p['pages']}  {'; '.join(flags)}")
    print(f"CSVs: {len(csvs)}")
    for c in result["csvs"]:
        print(f"  {Path(c['file']).relative_to(room)}  data_rows={c['data_rows']}  "
              f"blank={c['blank_rows']}  bad_width={c['bad_width_rows']}")
        print(f"    columns: {', '.join(c['header'])}")
    if other:
        print(f"Other files ({len(other)}): " + ", ".join(str(Path(o).relative_to(room)) for o in other))
    if a.json:
        Path(a.json).write_text(json.dumps(result, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()

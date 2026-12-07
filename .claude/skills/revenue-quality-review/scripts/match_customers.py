#!/usr/bin/env python3
"""Match CRM customers (quotes export) to the contracts in the index.

Matches on deal ID (against the index's document_id column) AND on a
normalised customer name, then searches the extracted contract text for every
unmatched name so nothing is missed because of a spelling variant.

Pure Python standard library. Calls no command-line tools.

Usage:
  python3 -I match_customers.py --quotes <CRM quotes export> --index index.csv
      [--texts <dir from inventory --text-out>]
      [--quote-id <header>] [--quote-name <header>]   (auto-detected if omitted)
      [--index-id document_id] [--index-name customer]
"""
import argparse
import csv
import re
from pathlib import Path

SUFFIXES = r"\b(inc|incorporated|llc|ltd|limited|co|corp|corporation|company|group|holdings|plc|gmbh|sa|ag|bv|lp|llp)\b"


ID_NAMES = ["deal_id", "deal", "opportunity_id", "opportunity", "contract_id", "order_id", "order_no", "id"]
NAME_NAMES = ["customer", "customer_name", "account", "account_name", "company", "client"]


def norm(name):
    s = name.lower().replace("&", " and ")
    s = re.sub(r"[^a-z0-9 ]+", " ", s)
    s = re.sub(SUFFIXES, " ", s)
    return " ".join(s.split())


def first_token(name):
    n = norm(name)
    return n.split()[0] if n else ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quotes", required=True)
    ap.add_argument("--index", required=True)
    ap.add_argument("--texts")
    ap.add_argument("--quote-id")
    ap.add_argument("--quote-name")
    ap.add_argument("--index-id", default="document_id")
    ap.add_argument("--index-name", default="customer")
    a = ap.parse_args()

    rdr = csv.DictReader(open(a.quotes, newline="", encoding="utf-8-sig"))
    quotes = list(rdr)
    hdr = {re.sub(r"[^a-z0-9]+", "_", h.lower()).strip("_"): h for h in rdr.fieldnames or []}
    a.quote_id = a.quote_id or next((hdr[n] for n in ID_NAMES if n in hdr), None)
    a.quote_name = a.quote_name or next((hdr[n] for n in NAME_NAMES if n in hdr), None)
    if not a.quote_id or not a.quote_name:
        raise SystemExit(f"cannot tell which quotes columns hold the deal ID and customer; headers are "
                         f"{rdr.fieldnames}. Pass --quote-id and --quote-name.")
    print(f"Quotes columns used: id={a.quote_id!r} customer={a.quote_name!r}")
    index = list(csv.DictReader(open(a.index, newline="", encoding="utf-8-sig")))

    # a quote ID counts as matched if it appears as a whole token in the index's ID column
    # (no assumption about the ID format)
    def id_hits(qid):
        if not qid:
            return set()
        pat = re.compile(r"(?<![A-Za-z0-9])" + re.escape(qid) + r"(?![A-Za-z0-9])")
        return {r[a.index_name] for r in index if pat.search(r.get(a.index_id, "") or "")}

    idx_names = {norm(r[a.index_name]): r[a.index_name] for r in index if r.get(a.index_name)}

    texts = {}
    if a.texts:
        for p in Path(a.texts).rglob("*.txt"):
            texts[str(p.relative_to(a.texts))] = p.read_text(encoding="utf-8", errors="replace").lower()

    matched, unmatched, conflicts = [], [], []
    for q in quotes:
        qid, qname = q.get(a.quote_id, ""), q.get(a.quote_name, "")
        by_id = id_hits(qid)
        by_name = idx_names.get(norm(qname))
        if not by_name:  # tolerate a name that is a prefix of the other ("Acme" vs "Acme Freight")
            cands = [v for k, v in idx_names.items() if k.startswith(norm(qname)) or norm(qname).startswith(k)]
            by_name = cands[0] if len(cands) == 1 else None
        if by_id or by_name:
            if by_id and by_name and by_name not in by_id:
                conflicts.append((qid, qname, sorted(by_id), by_name))
            matched.append((qid, qname, by_name or sorted(by_id)[0], "id+name" if by_id and by_name else ("id" if by_id else "name")))
        else:
            hits = []
            if texts:
                needles = {norm(qname), first_token(qname), qid.lower()} - {""}
                hits = sorted({f for f, t in texts.items() for n in needles if len(n) >= 4 and n in norm(t) + " " + t})
            unmatched.append((qid, qname, hits))

    print(f"Quotes: {len(quotes)}  matched to a contract: {len(matched)}  without a contract: {len(unmatched)}")
    print("\nMatched (deal_id | quotes name | index name | matched on):")
    for m in matched:
        print("  " + " | ".join(m))
    print("\nNo contract in the room (named as the quotes export names them):")
    for qid, qname, hits in unmatched:
        note = f"  <-- name/ID appears in: {', '.join(hits)}" if hits else ""
        print(f"  {qid} | {qname}{note}")
    if conflicts:
        print("\nID and name point at different contracts (check by hand):")
        for c in conflicts:
            print(f"  {c}")
    if not texts:
        print("\n(no --texts given: unmatched names were not searched in contract text)")


if __name__ == "__main__":
    main()

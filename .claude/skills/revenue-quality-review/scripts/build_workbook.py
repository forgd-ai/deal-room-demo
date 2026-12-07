#!/usr/bin/env python3
"""Build the revenue-quality workbook from a findings JSON. Every figure is
written as a value (no formulas). Run-rate is computed here, so it is
always consistent:  run-rate = amount_to_date / number of billing periods that
carry part of it * periods per year (default 4, i.e. quarters; set
"periods_per_year": 12 for monthly billing). An item marked "one_off": true
(a gap that has stopped, e.g. a single mis-billed period before a price change
took effect) counts in the amount to date but adds nothing to the run-rate.
Any item may carry "settled_by": the file (and drop) that settled it; a
"Settled by" column is added to a tab when any of its items has one.

Pure Python (needs openpyxl). Calls no command-line tools.

Usage:
  python3 -I build_workbook.py findings.json revenue_quality.xlsx

findings.json:
{
  "period_note": "Invoices cover <first> to <last> period; books complete through <cut-off>.",
  "periods_per_year": 4,
  "proven": [{"customer": "", "deal_id": "", "issue": "", "clause": "Order Form s.2.3 (p.1)",
              "invoices": "<invoice IDs>", "quarters": ["<period>", "<period>"],
              "amount_to_date": 0, "one_off": false, "settled_by": "", "notes": ""}],
  "unproven": [{"customer": "", "deal_id": "", "issue": "", "amount_to_date": null,
                "annual_run_rate": null, "effect": "", "missing_document": "", "settled_by": ""}],
  "unproven_note": "",
  "cleared": [{"customer": "", "deal_id": "", "check": "", "reason": "", "source": "", "settled_by": ""}]
}
"""
import json
import sys

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

HEAD_FILL = PatternFill("solid", fgColor="1F3864")
HEAD_FONT = Font(bold=True, color="FFFFFF")
MONEY = "#,##0;(#,##0)"


def sheet(ws, header, rows, widths, money_cols=()):
    ws.append(header)
    for c in ws[1]:
        c.font, c.fill = HEAD_FONT, HEAD_FILL
        c.alignment = Alignment(wrap_text=True, vertical="top")
    for r in rows:
        ws.append(r)
    for i, w in enumerate(widths):
        ws.column_dimensions[chr(65 + i)].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
            if c.column - 1 in money_cols and isinstance(c.value, (int, float)):
                c.number_format = MONEY
    ws.freeze_panes = "A2"


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    f = json.load(open(sys.argv[1], encoding="utf-8"))
    for v in f.get("proven", []) + f.get("unproven", []):
        for k in ("amount_to_date", "annual_run_rate"):
            if isinstance(v.get(k), str) and v[k].startswith("="):
                sys.exit("formulas are not allowed: write values")

    wb = Workbook()
    ws = wb.active
    ws.title = "Proven exceptions"
    ppy = f.get("periods_per_year", 4)
    proven = f.get("proven", [])
    p_settled = any(p.get("settled_by") for p in proven)
    rows = []
    for p in proven:
        n = len(p["quarters"])
        if n == 0:
            sys.exit(f"{p['customer']}: quarters list is empty")
        one_off = bool(p.get("one_off"))
        rr = 0 if one_off else round(p["amount_to_date"] / n * ppy, 2)
        row = [p["customer"], p.get("deal_id", ""), p["issue"], p["clause"], p.get("invoices", ""),
               ", ".join(p["quarters"]), n, "One-off" if one_off else "Recurring", p["amount_to_date"], rr,
               p.get("notes", "")]
        if p_settled:
            row.append(p.get("settled_by", ""))
        rows.append(row)
    hdr = ["Customer", "Deal ID", "Issue", "Contract clause and page", "Invoices affected",
           "Quarters affected", "No. of quarters", "Recurring or one-off", "Amount to date", "Annual run-rate", "Notes"]
    widths = [20, 12, 50, 45, 22, 22, 10, 12, 16, 16, 45]
    if p_settled:
        hdr.append("Settled by")
        widths.append(36)
    sheet(ws, hdr, rows, widths, money_cols=(8, 9))
    tot_amt = round(sum(r[8] for r in rows), 2)
    tot_rr = round(sum(r[9] for r in rows), 2)
    ws.append(["Total", "", "", "", "", "", None, "", tot_amt, tot_rr, ""])
    for c in ws[ws.max_row]:
        c.font = Font(bold=True)
    ws.cell(ws.max_row, 9).number_format = ws.cell(ws.max_row, 10).number_format = MONEY
    ws.append([])
    ws.append([f"Run-rate = amount to date / number of periods that carry part of it x {ppy}; "
               "one-off items add nothing to the run-rate. Values, not formulas. " + f.get("period_note", "")])

    def tab(title, header, items, getter, widths, money_cols=()):
        w = wb.create_sheet(title)
        settled = any(i.get("settled_by") for i in items)
        rows_ = [getter(i) + ([i.get("settled_by", "")] if settled else []) for i in items]
        sheet(w, header + (["Settled by"] if settled else []), rows_, widths + ([36] if settled else []), money_cols)
        return w

    ws2 = tab("Cannot prove", ["Customer", "Deal ID", "Issue", "Amount to date", "Annual run-rate", "Effect",
                               "Missing document"], f.get("unproven", []),
              lambda u: [u["customer"], u.get("deal_id", ""), u["issue"], u.get("amount_to_date"),
                         u.get("annual_run_rate"), u.get("effect", ""), u["missing_document"]],
              [24, 14, 60, 14, 14, 40, 36], money_cols=(3, 4))
    if f.get("unproven_note"):
        ws2.append([])
        ws2.append([f["unproven_note"]])
    tab("Checked and cleared", ["Customer", "Deal ID", "Check", "Reason cleared", "Source"], f.get("cleared", []),
        lambda c: [c["customer"], c.get("deal_id", ""), c["check"], c["reason"], c.get("source", "")],
        [26, 12, 30, 70, 45])
    wb.save(sys.argv[2])
    print(f"proven {len(rows)} (total {tot_amt:,.2f} to date, {tot_rr:,.2f} a year), "
          f"unproven {len(f.get('unproven', []))}, cleared {len(f.get('cleared', []))} -> {sys.argv[2]}")


if __name__ == "__main__":
    main()

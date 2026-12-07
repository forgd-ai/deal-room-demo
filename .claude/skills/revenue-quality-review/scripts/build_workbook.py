#!/usr/bin/env python3
"""Build the revenue-quality workbook from a findings JSON. Every figure is
written as a value (no formulas). Run-rate is computed here, so it is
always consistent:  run-rate = amount_to_date / number of billing periods that
carry part of it * periods per year (default 4, i.e. quarters; set
"periods_per_year": 12 for monthly billing).

Pure Python (needs openpyxl). Calls no command-line tools.

Usage:
  python3 -I build_workbook.py findings.json revenue_quality.xlsx

findings.json:
{
  "period_note": "Invoices cover <first> to <last> period; books complete through <cut-off>.",
  "periods_per_year": 4,
  "proven": [{"customer": "", "deal_id": "", "issue": "", "clause": "Order Form s.2.3 (p.1)",
              "invoices": "<invoice IDs>", "quarters": ["<period>", "<period>"],
              "amount_to_date": 0, "notes": ""}],
  "unproven": [{"customer": "", "deal_id": "", "issue": "", "amount_to_date": null,
                "annual_run_rate": null, "effect": "", "missing_document": ""}],
  "unproven_note": "",
  "cleared": [{"customer": "", "deal_id": "", "check": "", "reason": "", "source": ""}]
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
    rows = []
    for p in f.get("proven", []):
        n = len(p["quarters"])
        if n == 0:
            sys.exit(f"{p['customer']}: quarters list is empty")
        rr = round(p["amount_to_date"] / n * f.get("periods_per_year", 4), 2)
        rows.append([p["customer"], p.get("deal_id", ""), p["issue"], p["clause"], p.get("invoices", ""),
                     ", ".join(p["quarters"]), n, p["amount_to_date"], rr, p.get("notes", "")])
    sheet(ws, ["Customer", "Deal ID", "Issue", "Contract clause and page", "Invoices affected",
               "Quarters affected", "No. of quarters", "Amount to date", "Annual run-rate", "Notes"],
          rows, [20, 12, 50, 45, 22, 22, 10, 16, 16, 45], money_cols=(7, 8))
    tot_amt = round(sum(r[7] for r in rows), 2)
    tot_rr = round(sum(r[8] for r in rows), 2)
    ws.append(["Total", "", "", "", "", "", None, tot_amt, tot_rr, ""])
    for c in ws[ws.max_row]:
        c.font = Font(bold=True)
    ws.cell(ws.max_row, 8).number_format = ws.cell(ws.max_row, 9).number_format = MONEY
    ws.append([])
    ws.append([f"Run-rate = amount to date / number of periods that carry part of it x {f.get('periods_per_year', 4)}. "
               "Values, not formulas. "
               + f.get("period_note", "")])

    ws2 = wb.create_sheet("Cannot prove")
    sheet(ws2, ["Customer", "Deal ID", "Issue", "Amount to date", "Annual run-rate", "Effect", "Missing document"],
          [[u["customer"], u.get("deal_id", ""), u["issue"], u.get("amount_to_date"), u.get("annual_run_rate"),
            u.get("effect", ""), u["missing_document"]] for u in f.get("unproven", [])],
          [24, 14, 60, 14, 14, 40, 36], money_cols=(3, 4))
    if f.get("unproven_note"):
        ws2.append([])
        ws2.append([f["unproven_note"]])

    ws3 = wb.create_sheet("Checked and cleared")
    sheet(ws3, ["Customer", "Deal ID", "Check", "Reason cleared", "Source"],
          [[c["customer"], c.get("deal_id", ""), c["check"], c["reason"], c.get("source", "")]
           for c in f.get("cleared", [])],
          [26, 12, 30, 70, 45])
    wb.save(sys.argv[2])
    print(f"proven {len(rows)} (total {tot_amt:,.2f} to date, {tot_rr:,.2f} a year), "
          f"unproven {len(f.get('unproven', []))}, cleared {len(f.get('cleared', []))} -> {sys.argv[2]}")


if __name__ == "__main__":
    main()

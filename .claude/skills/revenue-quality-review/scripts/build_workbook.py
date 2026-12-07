"""Build the three-tab revenue quality workbook from a findings JSON. Values only, no formulas.

Usage: python3 -I build_workbook.py findings.json revenue_quality.xlsx

findings.json:
{
  "cutoff": "2026-06-30",                       # books closed through this date
  "proven": [ {"customer","deal_id","type","issue","clause","quarters","amount_to_date","annual_run_rate"} ],
  "cannot_prove": [ {"customer","deal_id","issue","missing_document","amount","annualized","amount_meaning"} ],
  "cleared": [ {"customer","deal_id","billed","invoices","document","reason"} ]
}
Any row may also carry "settled_by": the file (from a later drop) that settled or changed the item.
If any row in a tab has it, the tab gets a "Settled by" column. Use it on re-runs after a new drop.
Amounts are numbers (or null). annual_run_rate = amount_to_date / quarters covered x 4. Compute it upstream.
"""
import json, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

spec = json.load(open(sys.argv[1]))
out = sys.argv[2]

def check(v):
    if isinstance(v, str) and v.startswith("="):
        sys.exit(f"refusing formula-like value: {v[:40]}")
    return v

HDR = Font(name="Arial", bold=True, color="FFFFFF")
FILL = PatternFill("solid", fgColor="0F766E")
BODY = Font(name="Arial", size=10)
BOLD = Font(name="Arial", size=10, bold=True)
NOTE = Font(name="Arial", size=10, italic=True)
WRAP = Alignment(wrap_text=True, vertical="top")
MONEY = "#,##0;(#,##0)"

def sheet(ws, title, note, cols, rows, money, total_cols=None):
    if any(r.get("settled_by") for r in rows):
        cols = cols + [("settled_by", "Settled by (document)", 40)]
    ws.title = title
    ws.cell(1, 1, note).font = NOTE
    r0 = 3
    for j, (key, label, width) in enumerate(cols, 1):
        c = ws.cell(r0, j, label); c.font = HDR; c.fill = FILL; c.alignment = WRAP
        ws.column_dimensions[c.column_letter].width = width
    for i, row in enumerate(rows, r0 + 1):
        for j, (key, _, _) in enumerate(cols, 1):
            c = ws.cell(i, j, check(row.get(key))); c.font = BODY; c.alignment = WRAP
            if key in money: c.number_format = MONEY
    if total_cols:
        i = r0 + len(rows) + 1
        ws.cell(i, 1, "Total").font = BOLD
        for j, (key, _, _) in enumerate(cols, 1):
            ws.cell(i, j).border = Border(top=Side(style="thin"))
            if key in total_cols:
                c = ws.cell(i, j, round(sum(r.get(key) or 0 for r in rows), 2)); c.font = BOLD; c.number_format = MONEY
    ws.freeze_panes = ws.cell(r0 + 1, 1)

cut = spec.get("cutoff", "the books cut-off")
wb = Workbook()
sheet(wb.active, "Proven exceptions",
      f"Billing through {cut} tested against the signed contracts. Annual run-rate = amount to date / quarters covered x 4.",
      [("customer", "Customer", 30), ("deal_id", "Deal ID", 12), ("type", "Type", 18), ("issue", "Issue", 70),
       ("clause", "Contract clause and page", 40), ("quarters", "Quarters covered", 22),
       ("amount_to_date", "Amount to date", 16), ("annual_run_rate", "Annual run-rate", 16)],
      spec["proven"], {"amount_to_date", "annual_run_rate"}, {"amount_to_date", "annual_run_rate"})
sheet(wb.create_sheet(), "Cannot prove",
      "Items the files raise but cannot settle. Amounts are not totalled: they measure different things (see last column).",
      [("customer", "Customer", 30), ("deal_id", "Deal ID", 16), ("issue", "What we see and why it is unproven", 80),
       ("missing_document", "Missing document", 42), ("amount", "Amount", 14), ("annualized", "Annualized", 14),
       ("amount_meaning", "What the amount means", 32)],
      spec["cannot_prove"], {"amount", "annualized"})
sheet(wb.create_sheet(), "Checked and cleared",
      f"Billing through {cut} checked against contracts, CRM export and usage export.",
      [("customer", "Customer", 34), ("deal_id", "Deal ID", 12), ("billed", "Billed in cut", 16),
       ("invoices", "Invoices checked", 12), ("document", "Document checked", 34), ("reason", "Why it clears", 90)],
      spec["cleared"], {"billed"})
wb.save(out)
p = spec["proven"]
print(f"wrote {out}: {len(p)} proven (to date {sum(r['amount_to_date'] for r in p):,.2f}, "
      f"run-rate {sum(r['annual_run_rate'] for r in p):,.2f}), {len(spec['cannot_prove'])} cannot prove, {len(spec['cleared'])} cleared")

#!/usr/bin/env python3
"""Reconcile billing against contract terms, CRM quotes and usage.

Deterministic: every expected amount comes from the config you write after
reading the contracts (terms) or, where no contract exists, from the quotes
export. Pure Python standard library; calls no command-line tools.

Usage:
  python3 -I reconcile.py --config recon.json [--out results.json]

Config (JSON) - see SKILL.md for a full example:
{
  "quotes": "<CRM quotes/bookings export>", "invoices": "<billing export>",
  "usage": "<metering export, optional>",
  "cutoff": "YYYY-MM-DD",            # books complete through this date
  "tolerance_pct": 0,                # the seller's own rounding tolerance, if its policy has one
  "usage_line_pattern": "overage|usage",
  "invoice_aliases": {"Affiliate LLC": "DEAL-2"},   # blank-ID invoices to attribute (contract must allow it)
  "columns": {"invoices": {"amount": "<header>"}},  # only where auto-detection fails (see SYNONYMS)
  "terms": {                         # one entry per deal that has a contract
    "DEAL-1": {
      "source": "<document> s.<n> (p.<n>)",
      "billing": "quarterly",        # quarterly | monthly | annual
      "fee_schedule": [{"from": "YYYY-MM-DD", "annual": 0, "source": "<clause, page>"},
                       {"from": "YYYY-MM-DD", "annual": 0, "source": "<clause, page: next price in force>"}],
      "term_end": "YYYY-MM-DD",      # last day of the contracted term (optional)
      "usage": {"metric": "<metric name>", "monthly_allowance": 0, "rate": 0,
                "billing": "quarterly", "source": "<clause, page>"}
    }
  }
}
"""
import argparse
import csv
import json
import re
from collections import defaultdict
from datetime import date

# Column roles and the header names commonly used for them. The first header
# found in each list wins; anything else must be mapped in the config's "columns".
SYNONYMS = {
    "quotes": {
        "id": ["deal_id", "deal", "opportunity_id", "opportunity", "contract_id", "order_id", "order_no", "id"],
        "customer": ["customer", "customer_name", "account", "account_name", "company", "client"],
        "net_arr": ["net_arr", "arr", "net_acv", "acv", "annual_value", "net_annual_fee", "annual_fee"],
        "start": ["contract_start", "start_date", "service_start", "effective_date", "start"],
        "term_months": ["term_months", "term", "months", "duration_months"],
        "billing": ["billing_frequency", "billing", "frequency", "billing_period"],
    },
    "invoices": {
        "invoice_id": ["invoice_id", "invoice_number", "invoice_no", "invoice", "id"],
        "id": ["deal_id", "deal", "opportunity_id", "contract_id", "order_id", "subscription_id"],
        "customer": ["customer", "customer_name", "account", "account_name", "bill_to", "company", "client"],
        "date": ["invoice_date", "date", "issue_date", "issued"],
        "period": ["period", "service_period", "billing_period"],
        "amount": ["billed_amount", "amount", "invoice_amount", "net_amount", "total", "amount_billed"],
        "line": ["line_item", "description", "item", "product"],
        "notes": ["notes", "note", "memo", "comment", "comments"],
    },
    "usage": {
        "id": ["deal_id", "deal", "contract_id", "subscription_id", "order_id"],
        "account": ["account", "customer", "account_name", "customer_name"],
        "month": ["month", "period", "usage_month", "date"],
        "metric": ["metric", "meter", "unit", "unit_type"],
        "units": ["usage_units", "units", "quantity", "usage", "value", "count"],
    },
}
REQUIRED = {"quotes": ["id", "customer", "net_arr"], "invoices": ["id", "customer", "amount"],
            "usage": ["id", "month", "units"]}


def detect_columns(kind, header, overrides):
    norm = {re.sub(r"[^a-z0-9]+", "_", h.lower()).strip("_"): h for h in header}
    out = {}
    for role, names in SYNONYMS[kind].items():
        if role in overrides:
            out[role] = overrides[role]
            continue
        out[role] = next((norm[n] for n in names if n in norm), "")  # "" = column absent
    missing = [r for r in REQUIRED[kind] if not out[r]]
    if kind == "invoices" and not out["period"] and not out["date"]:
        missing.append("period or date")
    if missing:
        raise SystemExit(f"{kind}: cannot find column(s) for {missing}; headers are {header}. "
                         f'Map them in the config, e.g. "columns": {{"{kind}": {{"{missing[0]}": "<header>"}}}}')
    return out


PER_YEAR = {"quarterly": 4, "monthly": 12, "annual": 1, "annually": 1, "yearly": 1}


# ---------- period helpers ----------
def d(s):
    return date.fromisoformat(s.strip()[:10])


def period_of(day, freq):
    if freq == "monthly":
        return f"{day.year}-{day.month:02d}"
    if freq in ("annual", "annually", "yearly"):
        return f"{day.year}"
    return f"{day.year}-Q{(day.month - 1) // 3 + 1}"


def period_start(p):
    m = re.fullmatch(r"(\d{4})-Q([1-4])", p)
    if m:
        return date(int(m[1]), 3 * int(m[2]) - 2, 1)
    m = re.fullmatch(r"(\d{4})-(\d{2})", p)
    if m:
        return date(int(m[1]), int(m[2]), 1)
    if re.fullmatch(r"\d{4}", p):
        return date(int(p), 1, 1)
    raise ValueError(f"unrecognised period {p!r}")


def next_period(p):
    s = period_start(p)
    if "Q" in p:
        q = (s.month - 1) // 3 + 1
        return f"{s.year + (q == 4)}-Q{1 if q == 4 else q + 1}"
    if len(p) == 7:
        return f"{s.year + (s.month == 12)}-{1 if s.month == 12 else s.month + 1:02d}"
    return str(s.year + 1)


def add_months(day, n):
    y, m = divmod(day.month - 1 + n, 12)
    return date(day.year + y, m + 1, 1) if day.day == 1 else date(day.year + y, m + 1, min(day.day, 28))


def fnum(x):
    x = (x or "").replace(",", "").replace("$", "").strip()
    return float(x) if x else 0.0


# ---------- main ----------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--out")
    a = ap.parse_args()
    cfg = json.load(open(a.config, encoding="utf-8"))
    cutoff = d(cfg["cutoff"])
    tol = float(cfg.get("tolerance_pct", 0))
    usage_pat = re.compile(cfg.get("usage_line_pattern", "overage|usage"), re.I)
    terms = cfg.get("terms", {})

    def load(kind):
        if not cfg.get(kind):
            return [], {}
        rdr = csv.DictReader(open(cfg[kind], newline="", encoding="utf-8-sig"))
        rows_ = list(rdr)
        return rows_, detect_columns(kind, rdr.fieldnames or [], cfg.get("columns", {}).get(kind, {}))

    quote_rows, Q = load("quotes")
    invoices, I = load("invoices")
    usage, U = load("usage")
    if not quote_rows or not invoices:
        raise SystemExit("config needs both a quotes export and an invoices export")
    quotes = {r[Q["id"]]: r for r in quote_rows}
    print("Columns used: " + json.dumps({"quotes": Q, "invoices": I, "usage": U}))

    def inv_period(r, freq):
        p = (r.get(I["period"]) or "").strip()
        try:
            period_start(p)
            return p
        except ValueError:
            return period_of(d(r[I["date"]]), freq)

    flags = []
    # invoices with no deal ID, or a customer name that differs from the CRM for that ID
    aliases = cfg.get("invoice_aliases", {})  # customer name on invoice -> deal ID, for blank-ID invoices
    for r in invoices:
        did = (r.get(I["id"]) or "").strip()
        if not did and r[I["customer"]] in aliases:
            r[I["id"]] = aliases[r[I["customer"]]]
            flags.append({"type": "invoice_attributed_by_alias", "invoice": r.get(I["invoice_id"]),
                          "customer": r[I["customer"]], "deal": r[I["id"]], "amount": fnum(r[I["amount"]])})
            did = r[I["id"]]
        if not did:
            flags.append({"type": "invoice_without_deal_id", "invoice": r.get(I["invoice_id"]), "customer": r[I["customer"]],
                          "amount": fnum(r[I["amount"]]), "period": r.get(I["period"])})
        elif did not in quotes:
            flags.append({"type": "invoice_deal_not_in_quotes", "invoice": r.get(I["invoice_id"]), "deal": did})
        if (r.get(I["notes"]) or "").strip():
            flags.append({"type": "invoice_note", "invoice": r.get(I["invoice_id"]), "deal": did,
                          "period": r.get(I["period"]), "amount": fnum(r[I["amount"]]), "note": r[I["notes"]].strip()})

    # subscription billing by deal and period
    sub = defaultdict(lambda: defaultdict(float))
    usage_billed = defaultdict(lambda: defaultdict(float))
    inv_ids = defaultdict(lambda: defaultdict(list))
    for r in invoices:
        did = (r.get(I["id"]) or "").strip()
        if not did:
            continue
        freq = (terms.get(did, {}).get("billing") or (quotes.get(did, {}).get(Q["billing"]) or "quarterly")).lower()
        p = inv_period(r, freq)
        if period_start(p) > cutoff:
            continue
        target = usage_billed if usage_pat.search(r.get(I["line"]) or "") else sub
        target[did][p] += fnum(r[I["amount"]])
        inv_ids[did][p].append(r.get(I["invoice_id"]))

    all_periods = sorted({p for dd in sub.values() for p in dd}, key=period_start)
    first_p, last_p = (all_periods[0], all_periods[-1]) if all_periods else (None, None)

    rows = []
    for did, q in quotes.items():
        t = terms.get(did)
        freq = ((t or {}).get("billing") or q.get(Q["billing"]) or "quarterly").lower()
        n = PER_YEAR.get(freq, 4)
        start = d(q[Q["start"]]) if q.get(Q["start"]) else None
        if t and t.get("fee_schedule"):
            start = min(d(f["from"]) for f in t["fee_schedule"])
        if t and t.get("term_end"):
            end = d(t["term_end"])
        elif start and q.get(Q["term_months"]):
            end = add_months(start, int(float(q[Q["term_months"]]))).replace(day=1)
            end = date.fromordinal(end.toordinal() - 1)
        else:
            end = None
        if not first_p:
            break
        p = period_of(max(start or period_start(first_p), period_start(first_p)), freq)
        while period_start(p) <= min(cutoff, period_start(last_p)):
            ps = period_start(p)
            if end and ps > end:
                break
            if t and t.get("fee_schedule"):
                live = [f for f in t["fee_schedule"] if d(f["from"]) <= ps]
                if not live:
                    p = next_period(p)
                    continue
                f = max(live, key=lambda f: d(f["from"]))
                expected, basis, src = round(float(f["annual"]) / n, 2), "contract", f.get("source", t.get("source", ""))
            else:
                expected, basis, src = round(fnum(q[Q["net_arr"]]) / n, 2), "quote", "quotes export net ARR"
            billed = round(sub[did].get(p, 0.0), 2)
            diff = round(expected - billed, 2)  # positive = underbilled
            pct = round(-diff / expected * 100, 3) if expected else None
            rows.append({"deal": did, "customer": q[Q["customer"]], "period": p, "basis": basis, "source": src,
                         "expected": expected, "billed": billed, "under_billed": diff, "variance_pct": pct,
                         "within_tolerance": pct is not None and abs(pct) <= tol and diff != 0,
                         "invoices": inv_ids[did].get(p, []),
                         "partial_first_period": bool(start and period_start(period_of(start, freq)) < start and p == period_of(start, freq))})
            p = next_period(p)

    # usage overage
    over = []
    by_deal_q = defaultdict(lambda: defaultdict(lambda: {"excess": 0, "months": []}))
    for u in usage:
        did = (u.get(U["id"]) or "").strip()
        ut = (terms.get(did) or {}).get("usage")
        if not ut:
            continue
        if ut.get("metric") and u.get(U["metric"]) and u[U["metric"]] != ut["metric"]:
            continue
        mstart = d(u[U["month"]] + "-01") if len(u[U["month"]]) == 7 else d(u[U["month"]])
        if mstart > cutoff:
            continue
        ex = max(0.0, fnum(u[U["units"]]) - float(ut["monthly_allowance"]))  # allowance is per month, no rollover
        bp = period_of(mstart, ut.get("billing", "quarterly"))
        by_deal_q[did][bp]["excess"] += ex
        by_deal_q[did][bp]["months"].append((u[U["month"]], fnum(u[U["units"]]), ex))
    for did, qs in by_deal_q.items():
        ut = terms[did]["usage"]
        for bp, v in sorted(qs.items(), key=lambda kv: period_start(kv[0])):
            due = round(v["excess"] * float(ut["rate"]), 2)
            billed = round(usage_billed[did].get(bp, 0.0), 2)
            over.append({"deal": did, "customer": quotes.get(did, {}).get(Q["customer"], ""), "period": bp,
                         "excess_units": v["excess"], "overage_due": due, "overage_billed": billed,
                         "under_billed": round(due - billed, 2), "months": v["months"], "source": ut.get("source", "")})
    deals_with_usage_terms = {k for k, v in terms.items() if v.get("usage")}
    missing_usage = sorted(deals_with_usage_terms - {u.get(U["id"]) for u in usage})

    # persistence of small variances: same non-zero gap every period
    per_deal = defaultdict(list)
    for r in rows:
        per_deal[r["deal"]].append(r)
    summary = []
    for did, rs in per_deal.items():
        nz = [r for r in rs if r["under_billed"] != 0]
        ov = [o for o in over if o["deal"] == did and o["under_billed"] != 0]
        if not nz and not ov:
            continue
        summary.append({
            "deal": did, "customer": rs[0]["customer"], "basis": rs[0]["basis"],
            "subscription_under_billed": round(sum(r["under_billed"] for r in nz), 2),
            "subscription_periods": [r["period"] for r in nz],
            "overage_under_billed": round(sum(o["under_billed"] for o in ov), 2),
            "overage_periods": [o["period"] for o in ov],
            "persistent_same_gap": len(nz) == len(rs) and len({r["under_billed"] for r in nz}) == 1,
            "all_within_tolerance": all(r["within_tolerance"] for r in nz) if nz else False,
        })

    total_billed = round(sum(fnum(r[I["amount"]]) for r in invoices
                             if period_start(inv_period(r, "quarterly")) <= cutoff), 2)
    result = {"cutoff": cfg["cutoff"], "export_periods": all_periods, "total_billed": total_billed,
              "rows": rows, "overage": over, "summary": summary, "flags": flags,
              "usage_terms_without_usage_rows": missing_usage}

    # ---------- print ----------
    print(f"Invoices read: {len(invoices)}  quotes: {len(quotes)}  usage rows: {len(usage)}  contracts with terms: {len(terms)}")
    print(f"Invoice periods in export: {first_p} .. {last_p} (cut-off {cfg['cutoff']}); total billed {total_billed:,.2f}")
    print("\nDeals with a gap (positive = under-billed):")
    for s in sorted(summary, key=lambda s: -(abs(s["subscription_under_billed"]) + abs(s["overage_under_billed"]))):
        tag = []
        if s["persistent_same_gap"]:
            tag.append("same gap every period")
        if s["all_within_tolerance"]:
            tag.append(f"within {tol}% tolerance")
        print(f"  {s['deal']:<12} {s['customer']:<30} basis={s['basis']:<8} "
              f"subscription {s['subscription_under_billed']:>12,.2f} {s['subscription_periods']}  "
              f"overage {s['overage_under_billed']:>10,.2f} {s['overage_periods']}  {'; '.join(tag)}")
    print("\nPer-period detail for gaps:")
    for r in rows:
        if r["under_billed"]:
            print(f"  {r['deal']:<12} {r['period']}  expected {r['expected']:>12,.2f}  billed {r['billed']:>12,.2f}  "
                  f"gap {r['under_billed']:>10,.2f} ({r['variance_pct']}%)  [{r['basis']}: {r['source']}]  {r['invoices']}")
    for o in over:
        print(f"  {o['deal']:<12} {o['period']}  overage due {o['overage_due']:,.2f}  billed {o['overage_billed']:,.2f}  "
              f"excess units {o['excess_units']:,.0f}")
    partial = [r for r in rows if r["partial_first_period"]]
    if partial:
        print("\nFirst periods that start mid-period (check proration by hand): "
              + ", ".join(f"{r['deal']} {r['period']}" for r in partial))
    if missing_usage:
        print("\nDeals with usage terms but no usage rows (overage cannot be tested): " + ", ".join(missing_usage))
    print("\nFlags:")
    for f in flags:
        print("  " + json.dumps(f))
    if a.out:
        json.dump(result, open(a.out, "w", encoding="utf-8"), indent=2, default=str)


if __name__ == "__main__":
    main()

# Deal memory: Narrowpine Software

Last updated 2026-12-06. This covers data room drop 1 only. Books are closed through the 2026-06-30 quarter, so the billing window is the September 2025 quarter (2025-Q3) through the June 2026 quarter (2026-Q2). The whole data room is synthetic.

Outputs: `index.csv` (document index), `revenue_quality.xlsx` (exceptions, unproven items, cleared items), `ic_slide.pptx` (IC page).

## What was read
| Source | Count | Notes |
|---|---|---|
| `data-room/drop-1/quotes.csv` | 30 rows (30 customers) | CRM export. `net_arr` is used as CRM ARR. |
| `data-room/drop-1/invoices.csv` | 116 rows | 2025-Q3 to 2026-Q2. No duplicate invoice IDs. |
| `data-room/drop-1/usage.csv` | 27 rows | API events, Oct 2025 to Jun 2026. Only Hollinsedge, Lumen and Quandrel. |
| `data-room/drop-1/contracts/` | 17 PDFs | 16 customer contracts covering 15 customers (Bastwick has MSA + Amendment 1), plus the internal Pricing and Billing Policy v3.2 |

## What we know

### Proven under-billing: $59,901 to date, $108,868 a year
Run-rate = amount to date / quarters covered x 4.

| Customer | Finding | Calculation | Source |
|---|---|---|---|
| Cintavo Media | 30% launch promo not reverted from the 5th billing quarter | (42,900 - 30,030) x 2 quarters (2026-Q1, Q2) = **25,740**; /2 x 4 = **51,480** | Order Form CINT-0202 s.2.1, s.2.3, p.1; invoices INV-2926, INV-3026 |
| Quandrel Labs | API overage never invoiced | Monthly usage over 5,000,000, summed: 2026-Q1 4,070,000 events, 2026-Q2 7,770,000 events; x $0.0015 = 6,105 + 11,655 = **17,760**; /2 overage quarters x 4 = **35,520** | Order Form QUAN-0175 s.3.2-3.4, s.4, p.1; usage.csv Quandrel rows Jan-Jun 2026; invoices INV-2927, INV-3027 (base fee only) |
| Bastwick Security | 7% escalator from Contract Year 2 (2025-10-01) not billed | 312,400 x 1.07 / 4 = 83,567 a quarter, against 78,100 billed; 5,467 x 3 quarters (2025-Q4 to 2026-Q2) = **16,401**; /3 x 4 = **21,868** | Amendment No. 1 s.2, p.1; MSA BAST-0149 s.6 p.1, s.7.2 p.2; invoices INV-2825, INV-2925, INV-3025 |

### Other facts and slide figures
- **15 of 30 CRM customers have no contract in the room:** Driftwood Labs, Dunmarrow Field Services, Yarrowby Media, Trevanok Analytics, Tolvering Financial, Vashcombe Industrial, Pellavar Shipping, Fennimoor Education, Scarrowdale Outdoor, Larkspur Beauty, Marlowick Publishing, Brakkenfel Gaming, Averholt Hospitality, Tarrowgate Construction, Merindale Supply Co. Their CRM ARR is **$1,772,400**, the sum of quotes.csv `net_arr` for those deal IDs, out of $5,413,920 total (32.7%).
- **$5.36M annual billing reviewed:** the sum of 2026-Q2 `billed_amount` in invoices.csv is 1,341,234; x 4 = 5,364,936.
- **Billing matches the contract** for Welbrin, Lumen, Ostravane, Hollinsedge, Kestrowe, Ilmarek, Orrinvale, Emberlathe, Calderwyn, Wendlecott, Sablewood and Vantelow (amounts), plus Quandrel's base fee. Lumen's peak usage was 1.87M and Hollinsedge's 2.34M, against a 10M monthly allowance, so no overage was due.
- **Discounts:** CRM discounts on contracted deals are 15-20%, within the 25% authority in Policy s.2. Sablewood's 35% cites exception DDX-2025-077 in its order form, as s.2 requires. Cintavo's 30% falls under the promo carve-out in Policy s.3.
- **Pricing policy s.4:** invoice variances within 0.5% of contract are treated as rounding and never corrected.
- **Assignment:** the MSAs (Bastwick, Calderwyn, Kestrowe, Orrinvale, Ostravane, Wendlecott) let Narrowpine assign to an M&A successor on notice, with no customer consent needed. The order forms have no assignment clause.
- **No liability cap:** the Calderwyn, Kestrowe, Orrinvale, Ostravane and Wendlecott MSAs have none, even though s.8 says "liability limits" survive termination.

## What is open
| # | Item | Effect | Document to request |
|---|---|---|---|
| 1 | 15 customers with no contract in the room | $1.77M CRM ARR unverified | Signed order forms / MSAs |
| 2 | Merindale fee cut from 48,600 to 36,450 a quarter from 2026-Q1 ("plan change"; Q1 invoice says "amendment pending") | 24,300 to date, 48,600 a year: leakage if unsigned, CRM overstatement if signed | Merindale contract and Amendment No. 1 |
| 3 | Quandrel and Vantelow 12-month terms ended 2026-09-30, with no renewal clause | 244,000 a year (96,000 + 148,000) with no contract after that date | Renewal or extension order forms, and post-cut-off billing |
| 4 | Cintavo term ends 2026-12-31, with no renewal clause | 171,600 a year at the standard rate | Renewal order form |
| 5 | Vantelow 2026-Q2 invoice INV-3028 issued to Vantelow Cloud LLC with a blank deal_id | 37,000; ARR built on deal_id may drop or double-count it | Customer's written direction (Order Form s.2) |
| 6 | Dunmarrow +72, Tolvering -54, Scarrowdale -114 a quarter vs CRM, all just inside the 0.5% tolerance | +288 / -216 / -456 over 4 quarters | Contracts; explanation of the variances |
| 7 | Sablewood order form never states its Initial Term (CRM says 24 months) | Backlog and renewal date unknown | Term schedule; DDX-2025-077 |
| 8 | Bastwick Amendment 1 says the increase was "contemplated at signing", but the MSA doesn't record it | Possible side agreement | Milestone certification (2025-08-12); any side letter |
| 9 | Usage export starts Oct 2025 | 2025-Q3 overage for Hollinsedge and Lumen unchecked (low risk) | Usage export for Jul-Sep 2025 |
| 10 | Ostravane (healthcare) contract includes no BAA | Not revenue; compliance | BAA, if one exists |
| 11 | Billing after 2026-06-30 | Shows whether the Cintavo, Bastwick and Quandrel items were fixed | Invoices for 2026-Q3 onward |

## Judgment calls
- Quandrel's run-rate is annualized over the 2 quarters that had overage, not the 3 billed quarters. Over 3 quarters it would be 23,680.
- Items after the cut-off (expiries) are treated as forward risk ("Held"), not billing exceptions.
- CRM names are matched to contracts by deal or order number. Lumen Freight = Lumen Freight Systems; Vantelow Technologies, Inc. = Vantelow Cloud LLC (affiliate).

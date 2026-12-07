# Deal memory: Narrowpine Software

Buy-side revenue quality review. State as of 2026-12-06, based on data room drop 1 only. All data in this repository is synthetic.

## Sources

| Short name | What it is |
|---|---|
| Contracts | `data-room/drop-1/contracts/`: 17 PDFs. These are 16 customer contracts covering 15 customers (Bastwick has an MSA and Amendment No. 1) plus `Narrowpine_Pricing_and_Billing_Policy.pdf` (v3.2, effective 2025-03-03). |
| Quotes | `data-room/drop-1/quotes.csv`: CRM export, 30 deals, one row each. |
| Invoices | `data-room/drop-1/invoices.csv`: billing export, 116 invoices, periods 2025-Q3 to 2026-Q2. Nothing earlier is in the export. |
| Usage | `data-room/drop-1/usage.csv`: metering export, 27 rows covering Oct-2025 to Jun-2026 for Hollinsedge, Lumen Freight and Quandrel only. |
| Our outputs | `index.csv` (one row per document, with page references), `revenue_quality.xlsx` (proven / cannot prove / cleared), `ic_slide.pptx` (committee slide). |

The books are complete through the quarter close on 30 June 2026 (stated by the user). Row counts were computed by parsing the CSVs, excluding headers. Contract facts were read by four subagents, page by page. The money-driving clauses were then checked against the PDF text.

## What we know

### Scale

| Figure | Value | Where it came from |
|---|---|---|
| Quoted net ARR, all 30 deals | USD 5,413,920 | Sum of Quotes `net_arr` |
| Quoted net ARR, 15 contracted customers | USD 3,641,520 | Same sum, restricted to deals matched to a contract. This uses Cintavo's promotional 120,120 and Bastwick's pre-escalator 312,400 as the CRM records them. |
| Total billed, 2025-Q3 to 2026-Q2 | USD 5,243,736 | Sum of Invoices `billed_amount` |

### Revenue without a contract in the room

15 of the 30 quoted customers have no contract in the room. They were matched on deal ID and name, and their names were also searched across all the contract text. The 15 are:

Driftwood Labs, Dunmarrow Field Services, Yarrowby Media, Trevanok Analytics, Tolvering Financial, Vashcombe Industrial, Pellavar Shipping, Fennimoor Education, Scarrowdale Outdoor, Larkspur Beauty, Marlowick Publishing, Brakkenfel Gaming, Averholt Hospitality, Tarrowgate Construction, Merindale Supply Co.

| Figure | Value | Where it came from |
|---|---|---|
| Their quoted net ARR | USD 1,772,400 (32.7% of quoted) | Quotes |
| Billed to them, 2025-Q3 to 2026-Q2 | USD 1,747,716 (33.3% of billed) | Invoices |
| of which Merindale | USD 170,100 | Invoices: 48,600 × 2 + 36,450 × 2 |
| of which the other 14 | USD 1,577,616 | Invoices |

### Proven underbilling (documents in the room prove it)

Run-rate = amount to date ÷ quarters that carry part of it × 4.

| Customer | Issue | Proof | Amount to date | Run-rate a year |
|---|---|---|---|---|
| Bastwick Security | The 7% compounding escalator from 2025-10-01 was not billed. Invoiced 78,100/qtr; due 83,567/qtr (312,400 × 1.07 ÷ 4). | Amendment No. 1 s.2 (p.1), milestone in s.1 certified 2025-08-12; MSA s.7.2 (p.2). Invoices INV-2825, INV-2925, INV-3025. | 16,401 (3 qtrs × 5,467) | 21,868 |
| Cintavo Media | The 30% launch promotion was still billed after it expired. Invoiced 30,030/qtr; due 42,900/qtr from the 5th billing quarter (2026-Q1). | Order form s.2.1–2.3 (p.1). Invoices INV-2926, INV-3026. | 25,740 (2 qtrs × 12,870) | 51,480 |
| Quandrel Labs | Overage above 5M API events a month was never invoiced. Excess was 4,070,000 events in Q1-2026 and 7,770,000 in Q2-2026, at USD 0.0015 each. | Order form s.3.2–3.4 (p.1), plus monthly figures from Usage. No overage line appears in Invoices. | 17,760 (6,105 + 11,655) | 35,520 |
| **Total** | | | **59,901** | **108,868** |

The total is about 1.1% of billings for the period. Bastwick's gap is 6.5% and Cintavo's 30%. Both are far outside the policy's 0.5% rounding tolerance (Policy s.4, p.1).

### Checked and cleared

- **The other 12 contracted customers** were billed exactly their contract fee ÷ 4 in every quarter: Welbrin, Lumen Freight, Ostravane, Hollinsedge, Kestrowe, Ilmarek, Orrinvale, Emberlathe, Calderwyn, Wendlecott, Sablewood, and Vantelow including its affiliate invoice. Their fees and start dates in Quotes agree with their contracts.
- **Hollinsedge and Lumen Freight** peaked at about 2.3M and 1.9M events a month against a 10M allowance, so no overage is owed.
- **MSA discounts are within policy.** The Quotes `list_arr` and `discount_pct` columns show 15–20% discounts for the MSA customers, inside the 25% authority (Policy s.2). That evidence comes from the CRM; the contracts state only net fees.
- **No missing invoices.** Every deal has an invoice for every quarter of its term inside the export.

## Open items

| # | Item | Effect | What would close it |
|---|---|---|---|
| 1 | 15 customers have no contract in the room. | USD 1.75M of billing (33.3%) is supported only by the CRM. | Their signed contracts |
| 2 | Merindale's billing was cut 25% from 2026-Q1 (48,600 → 36,450/qtr). The invoice notes say "amendment pending", then "Amendment No. 1", and the plan changes from Enterprise to Platform. Quotes still shows 194,400. | Either 24,300 underbilled to date, or CRM ARR overstated by 48,600 a year. | Merindale's contract and Amendment No. 1 |
| 3 | Dunmarrow (+0.3%), Tolvering (−0.2%) and Scarrowdale (−0.4%) differ from their quotes by the same amount every quarter. Each is within the 0.5% tolerance, but the repetition points to a wrongly set price. | Net 384 underbilled across 4 quarters. Dunmarrow's 288 overbilled is a refund exposure. | Their contracts |
| 4 | Vantelow's 2026-Q2 invoice (INV-3028, 37,000) went to Vantelow Cloud LLC with a blank deal ID. | No revenue gap, but it splits the customer in two in any rollup by deal. | The customer's written instruction to bill the affiliate (required by Order Form s.2, p.1) |
| 5 | Sablewood's 35% discount exceeds the 25% limit. It cites exception DDX-2025-077, incorporated by reference. | No billing gap. The approval and any extra terms in it are unverified. | Exception DDX-2025-077 |
| 6 | Bastwick's amendment says the price increase was "agreed" and "contemplated at signing", but the MSA doesn't contain it and has an entire-agreement clause. | Possible side arrangements. | Any side letter or pre-signing correspondence |
| 7 | Terms ending after the cut with no auto-renew: Quandrel and Vantelow (about 2026-09-30) and Cintavo (about 2026-12-31). | Forward ARR at risk, outside the reviewed period. | Renewal order forms or extensions |
| 8 | Bastwick MSA s.4 refers to "renewal provisions of this Agreement" that don't exist. Sablewood's order form never states its initial term. | Renewal position and term are unclear. | Seller explanation or corrected paper |
| 9 | Liability is uncapped. Only Bastwick has a cap (12 months' fees, confidentiality breaches uncapped). The other MSAs mention "liability limits" that don't exist; the order forms have no cap. | Legal exposure, not revenue. | Legal review |
| 10 | Other contract points: Ostravane (healthcare) has no business associate agreement; Lumen Freight and Orrinvale name no legal entity; Cintavo has a promotion exemption from discount approval (Policy s.3). | Diligence follow-ups | Seller answers |
| 11 | The export holds no invoices before 2025-Q3. | The Cintavo conclusion assumes its promotion started 2025-Q1, its service start date. | Invoices for 2025-Q1 and Q2 |

## Corrections made during the review

- The first listing said there were 10 order forms. The correct count is 9 (plus 6 MSAs, 1 amendment and 1 policy, making 17).
- A billed total for the no-contract customers was misstated once and withdrawn. The computed figure is USD 1,747,716.
- An early run-rate of "about 73,000" covered only Bastwick and Cintavo. Including Quandrel, the correct figure is 108,868.
- The slide reviewer found three problems: the last table row double-counted Merindale, the title used the to-date figure where the rest of the slide is annual, and the effect column mixed in a billed total. All three were fixed in `ic_slide.pptx`.

## Method

Every figure above can be reproduced with the project skill `.claude/skills/revenue-quality-review/`. Running it on this room gives the same numbers.

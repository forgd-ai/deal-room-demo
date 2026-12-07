# Deal memory: Narrowpine Software

Buy-side revenue quality review. State as of 2026-12-06, after data room drops 1 and 2. All data in this repository is synthetic.

## What changed in drop 2, and why

Drop 2 arrived on the seller's `drop-2` branch. This folder now sits on a local `drop-2` branch that tracks it, so `main` is unchanged. None of our files were changed when it was brought in (checked by fingerprinting them before and after). The cover note (`data-room/drop-2/cover_note.txt`) says the quotes, invoices and usage exports are unchanged; drop 2 contains no new exports.

| # | Change | Why | File behind it |
|---|---|---|---|
| 1 | Merindale moved from "cannot prove" to **proven**: 2026-Q1 was underbilled by **12,150**, a **one-off**. | The amendment changes the plan from the quarter beginning 2026-04-01 and says earlier quarters "remain at" 48,600 (s.2.2, p.1). INV-2930 billed 2026-Q1 at 36,450, seven weeks before the amendment was signed on 2026-02-20. 2026-Q2 (INV-3030, 36,450) is correct under s.2.1, so the gap does not recur. | `data-room/drop-2/Merindale_Supply_Amendment_1.pdf` (answers RQ-003) |
| 2 | The CRM **overstates Merindale's ARR by 48,600 a year** (shows 194,400; contracted 145,800 from 2026-04-01). | The amendment sets the net annual fee at 145,800 from the change date (s.2.1, p.1); `quotes.csv` was never updated. | `data-room/drop-2/Merindale_Supply_Amendment_1.pdf`; `data-room/drop-1/quotes.csv` |
| 3 | Merindale now counts as a contracted customer: 16 contracted and 14 without a contract (was 15 and 15). | Merindale now has a signed amendment in the room, whose recitals state the original fee, discount and billing terms. Its original order form is still missing (RQ-004). | `data-room/drop-2/Merindale_Supply_Amendment_1.pdf` |
| 4 | Sablewood's 35% discount moved from "cannot prove" to **cleared**. | The VP of Sales approved it on 2025-10-07, as Policy s.2 requires. List price, discount, net fee and quarterly amount match the order form, the CRM and both invoices. Weaknesses: a typed approval with no audit trail, and the record calls the order form "executed" although it is dated 2 days before signing. | `data-room/drop-2/Narrowpine_Deal_Desk_Exception_DDX-2025-077.pdf` (answers RQ-002) |
| 5 | Vantelow's invoice to its affiliate moved from "cannot prove" to **cleared**. | The customer's signed direction of 2026-03-16 authorises billing Vantelow Cloud LLC from the April 2026 quarter at the same amounts; the customer stays liable. INV-3028 still has no deal ID, which is a data fix. | `data-room/drop-2/Vantelow_Technologies_Invoicing_Direction.pdf` (answers RQ-001) |
| 6 | Proven total to date rose from 59,901 to **72,051**. The annual run-rate is **unchanged at 108,868**. | Merindale's 12,150 is a one-off, so it counts to date but adds nothing to the run-rate, as the user directed. | `revenue_quality.xlsx`, tab "Proven exceptions" |
| 7 | Revenue with no contract fell to **1,577,616 billed (30.1%)** and **1,578,000 quoted ARR (29.1%)**. | Merindale left the group (change 3). | `data-room/drop-1/invoices.csv`, `quotes.csv` |
| 8 | The 16 outstanding requests are tracked one by one. | The seller's request list, checked against the room: the 3 provided documents say what the seller claims; nothing in the room answers the other 16. | `data-room/drop-2/request_list.csv` → `request_tracker.csv` |

### Our files updated for drop 2

| File | What changed |
|---|---|
| `index.csv` | 20 rows (was 17). New rows 19–21 are the three drop-2 PDFs. Added a `document_id` column for every row. Appended "DROP 2" notes to the Sablewood and Vantelow order-form rows; their drop-1 text is unchanged. |
| `revenue_quality.xlsx` | Rebuilt from both drops. Tabs: 4 proven exceptions, 19 cannot prove, 25 checked and cleared. New "Recurring or one-off" column, and a "Settled by" column naming the drop-2 file for each item it settled. |
| `ic_slide.pptx` | Rebuilt. Title: "Narrowpine: $108.9K a year proven underbilling; 30% of billings await contracts". Passed the house-rule checker and an independent review. Fixes from that review: consistent figures in the effect column, a less absolute title, caveats for Bastwick (RQ-005) and the Cintavo/Quandrel renewals, and the Merindale ARR overstatement. Not rendered visually. |
| `request_tracker.csv` | New. 19 rows: 3 Provided (each with its file), 16 Outstanding. |
| `.claude/skills/revenue-quality-review/scripts/build_workbook.py` | Now supports one-off items (zero run-rate) and a "Settled by" column. |

## Sources

| Short name | What it is |
|---|---|
| Contracts (drop 1) | `data-room/drop-1/contracts/`: 17 PDFs. These are 16 customer contracts covering 15 customers (Bastwick has an MSA and Amendment No. 1) plus `Narrowpine_Pricing_and_Billing_Policy.pdf` (v3.2, effective 2025-03-03). |
| Drop 2 documents | `data-room/drop-2/`: `Merindale_Supply_Amendment_1.pdf`, `Narrowpine_Deal_Desk_Exception_DDX-2025-077.pdf`, `Vantelow_Technologies_Invoicing_Direction.pdf` (one page each), `request_list.csv` (19 requests), `cover_note.txt`. |
| Quotes | `data-room/drop-1/quotes.csv`: CRM export, 30 deals. |
| Invoices | `data-room/drop-1/invoices.csv`: 116 invoices, periods 2025-Q3 to 2026-Q2. Nothing earlier is in the export. |
| Usage | `data-room/drop-1/usage.csv`: 27 rows covering Oct-2025 to Jun-2026 for Hollinsedge, Lumen Freight and Quandrel only. |

The books are complete through 30 June 2026 (stated by the user). The figures below were computed by the project skill's scripts (`inventory.py`, `match_customers.py`, `reconcile.py`, `build_workbook.py`), with each contract's terms encoded clause by clause. The money-driving clauses were checked against the PDF text.

## What we know

### Scale

| Figure | Value | Where it came from |
|---|---|---|
| Quoted net ARR, all 30 deals | USD 5,413,920 | Sum of Quotes `net_arr` |
| Total billed, 2025-Q3 to 2026-Q2 | USD 5,243,736 | Sum of Invoices `billed_amount` |

### Revenue without a contract in the room (14 customers)

Driftwood Labs, Dunmarrow Field Services, Yarrowby Media, Trevanok Analytics, Tolvering Financial, Vashcombe Industrial, Pellavar Shipping, Fennimoor Education, Scarrowdale Outdoor, Larkspur Beauty, Marlowick Publishing, Brakkenfel Gaming, Averholt Hospitality, Tarrowgate Construction. They are requested as RQ-006 to RQ-019; all are outstanding.

| Figure | Value | Where it came from |
|---|---|---|
| Billed to them, 2025-Q3 to 2026-Q2 | USD 1,577,616 (30.1%) | Invoices |
| Their quoted net ARR | USD 1,578,000 (29.1%) | Quotes |

Eleven were billed exactly their quote. Dunmarrow (+0.3%), Tolvering (−0.2%) and Scarrowdale (−0.4%) differ by the same amount every quarter: net 384 underbilled; Dunmarrow's 288 overbilled is a refund exposure. Source: Invoices against Quotes.

### Proven underbilling

Run-rate = amount to date ÷ quarters that carry part of it × 4; one-off items add nothing.

| Customer | Issue | Proof | Recurring? | Amount to date | Run-rate a year |
|---|---|---|---|---|---|
| Bastwick Security | 7% escalator from 2025-10-01 not billed: 78,100/qtr invoiced against 83,567 due (312,400 × 1.07 ÷ 4). | `Bastwick_Security_Amendment_1.pdf` s.2 (p.1); `Bastwick_Security_MSA.pdf` s.7.2 (p.2); INV-2825, INV-2925, INV-3025 | Recurring | 16,401 | 21,868 |
| Cintavo Media | 30% promotion still billed after it expired: 30,030/qtr against 42,900 from 2026-Q1. | `Cintavo_Media_OrderForm.pdf` s.2.1–2.3 (p.1); INV-2926, INV-3026 | Recurring | 25,740 | 51,480 |
| Quandrel Labs | Overage above 5M events a month never invoiced: 4,070,000 excess in 2026-Q1 and 7,770,000 in Q2, at 0.0015 each. | `Quandrel_Labs_OrderForm.pdf` s.3.2–3.4 (p.1); Usage; no overage invoice exists | Recurring | 17,760 | 35,520 |
| Merindale Supply Co. | 2026-Q1 billed at the new price before it applied. | `Merindale_Supply_Amendment_1.pdf` s.1, s.2.2 (p.1); INV-2930 | One-off | 12,150 | 0 |
| **Total** | | | | **72,051** | **108,868** |

Caveat on the run-rate: Quandrel's term ended around 2026-09-30 and Cintavo's ends around 2026-12-31, with no auto-renew clause in either. Their 87,000 a year recurs only if they renew.

### Checked and cleared

- **The other 10 contracted customers with fixed fees**, plus Sablewood and Vantelow, were billed exactly their contract fee ÷ 4 in every quarter. Sources: their order forms or MSAs, s.1 (p.1).
- **Merindale's other three quarters** (2025-Q3, 2025-Q4, 2026-Q2) match the amendment.
- **Hollinsedge and Lumen Freight** stayed under their 10M-event allowance.
- **MSA discounts of 15–20%, and Merindale's 10%**, are within the 25% authority (Policy s.2). For the MSAs the evidence is the CRM; for Merindale it is the amendment's recitals.
- **Sablewood's discount and Vantelow's affiliate billing**, both settled in drop 2 (changes 4 and 5).
- **No missing invoices.** Every deal has an invoice for every quarter of its term inside the export.

## Open items

| # | Item | Effect | What would close it | Request |
|---|---|---|---|---|
| 1 | 14 customers have no contract in the room. | USD 1.58M billed (30.1%) supported only by the CRM | Their contracts | RQ-006 to RQ-019, outstanding |
| 2 | Merindale's original order form is missing. | Term and renewal unknown; price terms rest on the amendment's recitals | Base order form MERI-0210 | RQ-004, outstanding |
| 3 | Bastwick's milestone certification is missing. The amendment records it as certified and accepted. | Supports the proven Bastwick finding | Customer's certification of 2025-08-12 | RQ-005, outstanding |
| 4 | The Bastwick amendment says the escalator was "contemplated at signing"; the MSA doesn't contain it and has an entire-agreement clause. MSA s.4 refers to renewal provisions that don't exist. | Possible side arrangement; renewal after Sep 2027 unclear | Side letter or pre-signing correspondence | Not on the seller's list |
| 5 | Quandrel, Vantelow and Cintavo have no auto-renew; terms end around 2026-09-30, 2026-09-30 and 2026-12-31. | Forward ARR at risk, including 87,000 of the run-rate | Renewal order forms | Not on the seller's list |
| 6 | Sablewood's order form never states its initial term. | Term undefined (CRM says 24 months) | Corrected order form | Not on the seller's list |
| 7 | The billing export starts at 2025-Q3. | Caveat on Cintavo's promotion timing | Invoices for 2025-Q1 and Q2 | Not on the seller's list |
| 8 | INV-3028 has no deal ID. | Splits Vantelow in any rollup by deal | Seller's billing data fix | — |
| 9 | The DDX-2025-077 record has no audit trail and its wording suggests it was written after signing. | Weakens, but doesn't undo, the Sablewood clearance | Deal-desk system entry or approval email | Not on the seller's list |
| 10 | Liability is uncapped everywhere except Bastwick; Ostravane has no business associate agreement; Lumen Freight and Orrinvale name no legal entity. | Legal follow-ups, not revenue | Legal review; seller answers | — |

Items 4–7 and 9 should go on the next request list.

## Corrections made during the review

- The first listing said there were 10 order forms. The correct count is 9.
- A billed total for the no-contract customers was misstated once and withdrawn. After drop 1 the computed figure was USD 1,747,716; after drop 2 it is 1,577,616 (change 7).
- An early run-rate of "about 73,000" left out Quandrel. The correct figure is 108,868.
- After drop 1, the slide reviewer found Merindale double-counted, a to-date figure in the title, and mixed units. After drop 2, the reviewer found mixed measures in the effect column, an over-absolute title and missing caveats. All were fixed in `ic_slide.pptx`.

## Method

Every figure above can be reproduced with `.claude/skills/revenue-quality-review/`. The reconciliation config and findings for this run were built in a temp folder; the deliverables are in this folder.

# Deal memory: Narrowpine Software

Last updated 2026-12-06, after drop 2. This covers drops 1 and 2. Books are closed through the 2026-06-30 quarter, so the billing window is the September 2025 quarter (2025-Q3) through the June 2026 quarter (2026-Q2). The whole data room is synthetic.

Outputs: `index.csv` (20 documents; the last 3 rows are drop 2), `revenue_quality.xlsx` (proven / cannot prove / cleared, with a "Settled by" column), `ic_slide.pptx` (IC page), `request_tracker.csv` (status of the seller's 19 requests).

## What changed in drop 2 and why
Drop 2 (`data-room/drop-2/`) added 3 PDFs, `request_list.csv` (19 requests) and `cover_note.txt`. The cover note says the exports are unchanged; drop 2 contains no exports, so the drop 1 files remain the data.

| Change | Why | File |
|---|---|---|
| **New proven item: Merindale 2026-Q1 under-billed by USD 12,150 (one-off).** Proven total to date rises from 59,901 to **72,051**; the annual run-rate stays **108,868** | Amendment s.1 makes the plan change effective with the billing quarter beginning 2026-04-01, and s.2.2 keeps earlier quarters at 48,600. INV-2930 (2026-Q1, dated 2026-01-04, "amendment pending") was billed at 36,450: 48,600 - 36,450 = 12,150. The 2026-Q2 invoice at 36,450 is correct, so nothing recurs | `data-room/drop-2/Merindale_Supply_Amendment_1.pdf` p.1 |
| Merindale's USD 48,600 a year fee cut moves from "cannot prove" to settled. Contracted ARR is now 145,800 from 2026-Q2, so CRM ARR (194,400) is **overstated by 48,600** (no billing effect) | The executed amendment (both parties, 2026-02-20) sets a USD 145,800 net fee from 2026-04-01 | same |
| Vantelow affiliate invoice INV-3028 moves from "cannot prove" to **cleared** | The customer's written direction (2026-03-16, COO N. Abara) instructs invoicing to Vantelow Cloud LLC from the April 2026 quarter at the same amounts, as Order Form s.2 requires. INV-3028 still has a blank deal_id | `data-room/drop-2/Vantelow_Technologies_Invoicing_Direction.pdf` p.1 |
| Sablewood 35% discount approval **cleared** | The exception record shows VP of Sales approval on 2025-10-07 for exactly the order-form figures (Policy s.2). The approval is a typed line, not a signature. The Initial Term is **still** missing | `data-room/drop-2/Narrowpine_Deal_Desk_Exception_DDX-2025-077.pdf` p.1 |
| Customers with no contract in the room: 15 to **14** (CRM ARR 1,772,400 to **1,578,000**) | Merindale now has an executed amendment in the room that recites the order-form terms. Its base order form is still missing (RQ-004) | same Merindale file |
| Requests: 3 Provided (RQ-001 to RQ-003), 16 Outstanding (RQ-004 to RQ-019) | Each provided document was checked against the seller's note and is in the room; no file answers the others | `request_tracker.csv`, from `data-room/drop-2/request_list.csv` |

## What was read
| Source | Count | Notes |
|---|---|---|
| `data-room/drop-1/quotes.csv` | 30 rows (30 customers) | CRM export. `net_arr` is used as CRM ARR. |
| `data-room/drop-1/invoices.csv` | 116 rows | 2025-Q3 to 2026-Q2. No duplicate invoice IDs. |
| `data-room/drop-1/usage.csv` | 27 rows | API events, Oct 2025 to Jun 2026. Only Hollinsedge, Lumen and Quandrel. |
| `data-room/drop-1/contracts/` | 17 PDFs | 16 customer contracts covering 15 customers (Bastwick has MSA + Amendment 1), plus the internal Pricing and Billing Policy v3.2 |
| `data-room/drop-2/` | 3 PDFs + request_list.csv (19 rows) + cover_note.txt | Merindale Amendment No. 1, Vantelow invoicing direction, deal-desk exception DDX-2025-077 |

## What we know

### Proven under-billing: $72,051 to date, $108,868 a year
Run-rate = amount to date / quarters covered x 4. One-off items add nothing to the run-rate.

| Customer | Finding | Calculation | Source |
|---|---|---|---|
| Cintavo Media | 30% launch promo not reverted from the 5th billing quarter | (42,900 - 30,030) x 2 quarters (2026-Q1, Q2) = **25,740**; /2 x 4 = **51,480** | Order Form CINT-0202 s.2.1, s.2.3, p.1; invoices INV-2926, INV-3026 |
| Quandrel Labs | API overage never invoiced | Monthly usage over 5,000,000, summed: 2026-Q1 4,070,000 events, 2026-Q2 7,770,000 events; x $0.0015 = 6,105 + 11,655 = **17,760**; /2 overage quarters x 4 = **35,520** | Order Form QUAN-0175 s.3.2-3.4, s.4, p.1; usage.csv Quandrel rows Jan-Jun 2026; invoices INV-2927, INV-3027 (base fee only) |
| Bastwick Security | 7% escalator from Contract Year 2 (2025-10-01) not billed | 312,400 x 1.07 / 4 = 83,567 a quarter, against 78,100 billed; 5,467 x 3 quarters (2025-Q4 to 2026-Q2) = **16,401**; /3 x 4 = **21,868** | Amendment No. 1 s.2, p.1; MSA BAST-0149 s.6 p.1, s.7.2 p.2; invoices INV-2825, INV-2925, INV-3025 |
| Merindale Supply Co. (drop 2) | 2026-Q1 billed at the post-change rate a quarter early | 48,600 - 36,450 = **12,150**, one-off; run-rate **0** | Merindale Amendment No. 1 s.1, s.2.2, p.1 (drop 2); invoice INV-2930 |

### Other facts and slide figures
- **14 of 30 CRM customers have no contract in the room** (was 15 before drop 2): Driftwood Labs, Dunmarrow Field Services, Yarrowby Media, Trevanok Analytics, Tolvering Financial, Vashcombe Industrial, Pellavar Shipping, Fennimoor Education, Scarrowdale Outdoor, Larkspur Beauty, Marlowick Publishing, Brakkenfel Gaming, Averholt Hospitality, Tarrowgate Construction. Their CRM ARR is **$1,578,000**, the sum of quotes.csv `net_arr` for those deal IDs, out of $5,413,920 (29.1%). Merindale Supply Co. has only its amendment in the room; its base order form is missing.
- **$5.36M annual billing reviewed:** the sum of 2026-Q2 `billed_amount` in invoices.csv is 1,341,234; x 4 = 5,364,936.
- **Billing matches the contract** for Welbrin, Lumen, Ostravane, Hollinsedge, Kestrowe, Ilmarek, Orrinvale, Emberlathe, Calderwyn, Wendlecott, Sablewood and Vantelow (now including the affiliate invoice), Merindale except 2026-Q1, plus Quandrel's base fee. Lumen's peak usage was 1.87M and Hollinsedge's 2.34M, against a 10M monthly allowance, so no overage was due.
- **Discounts:** CRM discounts on contracted deals are 15-20%, within the 25% authority in Policy s.2. Sablewood's 35% cites exception DDX-2025-077 in its order form, as s.2 requires, and the exception record is now in the room (drop 2). Cintavo's 30% falls under the promo carve-out in Policy s.3.
- **Pricing policy s.4:** invoice variances within 0.5% of contract are treated as rounding and never corrected.
- **Assignment:** the MSAs (Bastwick, Calderwyn, Kestrowe, Orrinvale, Ostravane, Wendlecott) let Narrowpine assign to an M&A successor on notice, with no customer consent needed. The order forms have no assignment clause.
- **No liability cap:** the Calderwyn, Kestrowe, Orrinvale, Ostravane and Wendlecott MSAs have none, even though s.8 says "liability limits" survive termination.

## What is open
| # | Item | Effect | Document to request | Request |
|---|---|---|---|---|
| 1 | 14 customers with no contract in the room | $1.578M CRM ARR unverified | Signed contracts | RQ-006 to RQ-019, outstanding |
| 2 | Merindale base order form missing (the amendment recites its terms, which match the CRM) | Term and other conditions unverified; contracted ARR 145,800 | Executed Order Form MERI-0210 | RQ-004, outstanding |
| 3 | Quandrel and Vantelow 12-month terms ended 2026-09-30, with no renewal clause | 244,000 a year with no contract after that date | Renewal or extension order forms; post-cut-off billing | **Not on the request list; add it** |
| 4 | Cintavo term ends 2026-12-31, with no renewal clause | 171,600 a year | Renewal order form | **Not on the list** |
| 5 | Dunmarrow +72, Tolvering -54, Scarrowdale -114 a quarter vs CRM, inside the 0.5% tolerance | +288 / -216 / -456 over 4 quarters | Contracts; explanation | RQ-007, RQ-010, RQ-014, outstanding |
| 6 | Sablewood Initial Term not stated (CRM says 24 months); DDX did not settle it | Backlog and renewal date unknown | Term schedule or amendment | **Not on the list** |
| 7 | Bastwick milestone certification and any side letter behind Amendment 1 | Supports the proven item; possible side terms | Certification dated 2025-08-12; side letter | RQ-005, outstanding (side letter not on the list) |
| 8 | Usage export starts Oct 2025 | 2025-Q3 overage for Hollinsedge and Lumen unchecked (low risk) | Usage export for Jul-Sep 2025 | **Not on the list** |
| 9 | Ostravane (healthcare) contract includes no BAA | Compliance, not revenue | BAA, if one exists | **Not on the list** |
| 10 | Billing after 2026-06-30 | Shows whether the Cintavo, Bastwick, Quandrel and Merindale items were fixed or recovered | Invoices for 2026-Q3 onward | **Not on the list** |
| 11 | INV-3028 has a blank deal_id | ARR built on deal_id drops or double-counts 37,000 a quarter | Corrected billing export | **Not on the list** |

Settled by drop 2: the Merindale fee change (now proven and cleared), the Vantelow invoicing direction (cleared) and the Sablewood discount approval (cleared).

## Judgment calls
- Quandrel's run-rate is annualized over the 2 quarters that had overage, not the 3 billed quarters. Over 3 quarters it would be 23,680.
- Items after the cut-off (expiries) are treated as forward risk ("Held"), not billing exceptions.
- Merindale 2026-Q1 is treated as a one-off (run-rate 0), because the amendment sets the correct fee from 2026-Q2 and that quarter was billed correctly.
- Merindale is no longer counted as "no contract in the room": an executed amendment that restates the order-form terms is in the room. Its base order form stays open (RQ-004).
- Requests are marked Provided only when the file is in the room and its content matches the seller's note. RQ-002's record has a typed approval rather than a signature; we accepted it as Provided because the seller described it as an "exception record", and noted the gap.
- CRM names are matched to contracts by deal or order number. Lumen Freight = Lumen Freight Systems; Vantelow Technologies, Inc. = Vantelow Cloud LLC (affiliate).

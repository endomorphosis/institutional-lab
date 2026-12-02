# Post-sale warranties: a reported status is not a collected remedy

The [funded claim-sale model](CLAIM_SALE_WARRANTY.md) treats the buyer's
indemnity as an actual transfer out of escrow after a shortfall. As an
external measurement check, this benchmark replays Fannie Mae's published
Rule 15Ga-1 mortgage repurchase disclosure totals for Q2 and Q3 2026.
These are real contractual remedies after a sale, not escrow claims,
jurisdictional sanctions or observations of sovereign behavior.

## What the filings show

| Published heading | Q2 count | Q3 count | Difference | Q2 principal | Q3 principal |
| --- | ---: | ---: | ---: | ---: | ---: |
| Assets subject to demand | 2,469 | 2,971 | +502 | $806,642,540.51 | $966,008,338.96 |
| Repurchased or replaced | 845 | 981 | +136 | $275,599,134.88 | $306,663,403.07 |
| Pending | 833 | 903 | +70 | $273,664,360.28 | $302,685,806.62 |
| In dispute | 257 | 153 | −104 | $84,468,222.46 | $52,295,796.80 |
| Withdrawn | 534 | 934 | +400 | $172,910,822.89 | $304,363,332.47 |
| Rejected | 0 | 0 | 0 | $0.00 | $0.00 |

The two identical uppercase grand-total rows in each final part are
counted once, not added together. The five status headings sum to the
published demand heading by count and to the cent in both reports. The
repurchased/replaced heading rose in count and dollars of listed principal,
but fell as a share of the demand heading from **34.22% to 33.02%** by count
and **34.17% to 31.75%** by principal. Both comparisons describe published
column composition, not cash collection or a change in enforcement efficacy.
The overall issue-date principal and loan count of the included securities
are not denominators for a general demand-incidence rate.

The [Q2 filing (part 12 of 12)](https://www.sec.gov/Archives/edgar/data/310522/000031052226000077/15GaFile_12_of_12_2606_2606.htm)
and [Q3 filing (part 14 of 14)](https://www.sec.gov/Archives/edgar/data/310522/000031052226000109/15GaFile_14_of_14_2609_2609.htm)
contain their reporting methodology. Older demands can be represented in
status columns. Covered securities need not be the same each quarter, and
certain pending loans that pay off can disappear. Withdrawal can reflect
a cure or error, not necessarily noncollection. Rejection is a finding of
unenforceability or unlawfulness by a tribunal, not any seller objection.
The repurchased/replaced heading includes agreed indemnities and settlements.
Fannie Mae uses the first receipt of funds to date fulfillment of a
repurchase demand; this does not turn the printed principal balances or
bundled status heading into a cash ledger. A printed originator is not
necessarily the seller that owes a duty.

## What would identify a calibration target?

The replay verifies the published grand totals, not all parts' deal-level
subtotals or linked claims. Arithmetic reconciliation, even to the cent,
does not link the assets by demand date or identify the outcome of a new
demand. A useful collection target would link each demand to its vintage,
obligated party, contested/cured/withdrawn disposition, actual cash flows
and receipt dates, with explicit payoff or loss to follow-up. Escrow
funding and release rules must be observed separately.

**Formal result.** Lean reuses the [two-by-two feasibility model](../lean/FoiaClosure.lean).
In a hypothetical common, deduplicated universe within each quarter, a
separately known vintage of size K can be entirely inside or outside
the resolved heading precisely when both buckets can hold K. Take the
observed heading sizes only as margins in that model: with an illustrative
equal K of 845 in both quarters, either strict ordering of the vintage
shares fits those same margins. No vintage size or cross-quarter asset
linkage is asserted, and the theorem is not a financial recovery bound.

**Model status.** There is no new world simulation, recalibration or
regime ranking. This adds an observable comparison and a proof of what
unlinked status margins can leave ambiguous, not an empirical value for
the simulated funded payout, a deterrence estimate or evidence for or
against neomonarchy.

## Reproduce

Download the two linked final HTML parts unmodified. The replay verifies
the manifest's byte count and SHA-256 of each capture before reading the
table. It does not execute HTML or contact EDGAR at test time.

```sh
python3 -m empirical.fannie_warranty.assay q2.html q3.html
python3 -m unittest discover -s empirical/tests -p test_fannie_warranty.py
```

[Pinned sources](../empirical/fannie_warranty/source.json) ·
[Retained report](../empirical/fannie_warranty/report.json)

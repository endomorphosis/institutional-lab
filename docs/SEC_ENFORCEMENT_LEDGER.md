# SEC sanctions receivable, collection and disbursement ledgers

An order, the receivable it creates, cash collected, and a subsequent
payout are different events. A model in which a declared sanction is
immediately collectible or directly paid to residents hides both
enforcement and custody. This benchmark uses the SEC's audited
annual accounts as a bounded observational check on those assumptions,
not as a cross-regime comparison.

## Official observations

Units below are millions of U.S. dollars, converted from the published
thousands. Each year uses the same report's Note 6 receivable table and
Note 16 rollforward. Collections means the **Note 16 Fund Balance with
Treasury** line named “Collections.” Disbursements is the magnitude of
its line with that label, not a count of recipients or a measure of
restitution alone. Note 16 also includes payments to tax authorities and
administrative fees in disbursements, and excludes amounts payable to
other collecting entities such as court registries or outside receivers.

| SEC fiscal year | Gross receivable at close | Net receivable at close | Net/gross | Collections during year | Disbursements during year |
| --- | ---: | ---: | ---: | ---: | ---: |
| [2024, Note 6](https://www.sec.gov/files/sec-2024-agency-financial-report.pdf#page=99) / [Note 16](https://www.sec.gov/files/sec-2024-agency-financial-report.pdf#page=119) | 2,091.338 | 506.481 | 24.218% | 1,696.453 | 346.480 |
| [2025, Note 6](https://www.sec.gov/files/sec-2025-agency-financial-report.pdf#page=66) / [Note 16](https://www.sec.gov/files/sec-2025-agency-financial-report.pdf#page=82) | 7,550.677 | 205.383 | 2.720% | 1,604.097 | 136.473 |
| [2026, Note 6](https://www.sec.gov/files/sec-2026-agency-financial-report.pdf#page=70) / [Note 16](https://www.sec.gov/files/sec-2026-agency-financial-report.pdf#page=89) | 6,883.826 | 188.008 | 2.731% | 237.421 | 900.040 |

Gross receivables rose from 2024 to 2025 while net receivables fell
because the allowance rose more than gross. The net/gross fraction is a
**valuation of the stock still on the books**, not the proportion of
orders paid or an estimated payment probability from this analysis.
Note 1.I describes a large-case tier assessed individually and historical
collection rates for the remaining age-based tiers. In FY2026 Tier 1 was
94.72% of gross, with net/gross of 1.297%; the remaining over-30-day tier
had 25.728%. This is not a causal comparison of young versus old cases:
tier membership and estimation method differ.

## Cash reconciliation

In FY2026, the year's collections could cover at most $237.421 million
of the $900.040 million in disbursements even if every dollar collected
went to them. At least $662.619 million cannot be accounted for by
that year's collections alone. This is a lower bound from aggregates,
not a trace of which dollars, settlements, orders, or vintages financed
any specific payout.

The FY2026 Treasury cash account also has outward transfers of
$66.527 million to the Investor Protection Fund and $128.823 million to
the General Fund. Across those uses and disbursements, new collections
alone fall short by $857.969 million; even the reported opening Treasury
balance plus those collections fall short by $345.118 million. The
reported net cash inflow from purchases and redemptions of Treasury
securities is $822.257 million. The closing Treasury cash balance,
$477.139 million, reconciles exactly at displayed precision. Net
securities activity is not a second sanction collection. The benchmark
checks other cash, investments, net receivables and their closing asset
sum separately, so the same stock is not counted twice as a new receipt.

The FY2026 report repeats the FY2025 Note 16 column exactly. As printed,
the FY2025 opening investment stock differs from FY2024 closing by
+$1 thousand. FY2026 opening other cash, investments and net receivables
differ from FY2025 closing by −$1 thousand, +$1 thousand and +$1 thousand,
respectively. The benchmark preserves these publication-precision
differences rather than silently treating them as new receipts or
attributing their cause. The within-year identities reconcile.

## Formal and calibration limits

[Lean 4](../lean/SecEnforcementLedger.lean) checks the minimal shortfall
bound under nonnegative cash accounting, a gross-to-net ranking
reversal condition, and the FY2026 integer arithmetic. It does not
verify the PDF extraction, establish case linkage, or prove that
sanctions deter executives. Python independently extracts the pinned
PDFs when provided, cross-checks the repeated comparator, and checks
displayed stock and flow identities.

This is **empirical aggregate accounting**, not a fitted simulator,
a case-level recovery estimate or a causal governance result. A future
calibration would need case identifiers and dated orders, receipts,
reopened balances, write-offs and distributions, including the actual
collecting entities. Across governance arms, read each stage under the
same holding, budget, and reporting conditions; do not treat an order as
a receipt or an agency's assets as its discretionary budget. No model
defaults, frozen worlds or simulation results change here.

```sh
python3 -m empirical.sec_enforcement_ledger.benchmark | diff -u validation/sec_enforcement_ledger/report.json -
python3 -m empirical.sec_enforcement_ledger.benchmark --source-dir /path/to/three-pinned-pdfs | diff -u validation/sec_enforcement_ledger/report.json -
python3 -m unittest discover -s empirical/tests -p test_sec_enforcement_ledger.py -v
```

For one selected case with a linked approval and final accounting, see
the [North East Capital Fair Fund bridge](SEC_NORTHEAST_FAIR_FUND.md).
Those records distinguish authorized and successful dollars without
revealing dated individual payouts.

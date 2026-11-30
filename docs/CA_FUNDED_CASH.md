# California General Fund: funded cash and temporary loans

The [California State Controller archive](https://www.sco.ca.gov/ard_state_cash.html)
provides an observed stock/flow check that the [QTAX reserve](QTAX_QUARTER_END_RESERVES.md)
and [clearing](QTAX_CAPPED_CLEARING.md) exercises do not: actual disbursements,
month-end funded cash, temporary loan flows, and outstanding internal debt for
one treasury. QTAX totals are a different fiscal quantity. This series neither
replaces them nor identifies an interstate transfer cap.

## Observed figures

The projection covers all 12 month-ends in FY 2025–26 and July–October 2026,
the latter an incomplete FY 2026–27. Both July 2026 vintages are retained; the
replay uses the revised one, which reduces July closing cash by $5.350 billion
and reconciles with August. Each of the 16 selected months reconciles both cash
and debt, at publication precision (integer USD thousands), across opening
stocks, actual month flows and published year-to-date totals.

| Month | General Fund ending cash | Net temporary loan flow in month | Outstanding GF temporary loans | Reported unused borrowable resources |
|---|---:|---:|---:|---:|
| August 2026 | $27.379B | $0 | $0 | $86.507B |
| September 2026 | $0 | +$0.326B | $0.326B | $102.666B |
| October 2026 | $0 | +$3.907B | $4.234B | $101.503B |

October's $125.955 million combined cash includes the Special Fund for Economic
Uncertainties and is not General Fund cash. Unused borrowing capacity is not
cash or an outstanding loan. No positive temporary debt at a monthly endpoint
in FY 2025–26 does not establish that no borrowing occurred within a month.

## Fixed-flow replay, not an estimate of default

For each month, hold fiscal-year opening cash, reported cumulative receipts and
reported cumulative disbursements fixed; omit only cumulative net temporary
loan flow. The negative part of the resulting signed balance is a mechanical
endpoint gap. There is no behavioral reaction, alternative funding, or
adjustment of outlays. Outlays are the recorded cash flows, not an accrual
or obligations calendar. The assay does not recover any intramonth peak,
binding capacity limit, unpaid bill, or behavioral response. Cash is funded
cash as recorded by the Controller; recording timing can differ across reports.

In FY 2025–26 every observed endpoint has zero gap. Through September 2026,
the monthly and completed-quarter samples agree at $326.448 million. Adding
October raises the observed-month maximum to $4.234 billion. That is a
difference in how soon the larger gap becomes visible, **not** evidence of a
missed peak when both samples have the same end date. The quarter ending
December is not observed here.

For a fair regime test, keep fiscal obligations, liquid cash, temporary debt,
and borrowing access distinct. Give modeled treasuries comparable exogenous
flow shocks and separately vary access to internal support rather than
embedding a liquidity advantage in the regime label. This single California
trace is a retrospective benchmark for accounting and timing behavior. It does
not calibrate sovereign exit or identify a monarchy/democracy effect, and it
does not alter the frozen simulation study.

## Reproduction and formal scope

Run `python3 -m empirical.ca_funded_cash.replay` from the repository root. It
uses a compact offline projection with each official PDF URL and SHA-256.
For re-extraction, download the PDFs listed in `observations.json` verbatim
as `RELEASE.pdf`, place a whitespace-separated `RELEASE URL` map named
`sources.tsv` alongside them, and run
`python3 -m empirical.ca_funded_cash.extract DIRECTORY` with Poppler installed.
Compare both the projected cells and source digests. The extractor takes
current-year actuals from A1 (stocks and cumulative totals), month receipts
from A2 and month disbursements/loans from A4. It selects the first actual
attachment when estimates are shown against multiple baselines and uses
table headings because April 2026 mislabels the A2 footer. The snapshot is
bounded to these releases; schema or accounting drift should be reviewed,
not silently reconciled.

`lean/FundedCashBridge.lean` proves signed cash/debt roll-forward,
cancellation in cash less debt, and a bound on the fixed-flow gap when the
closing stock and net loan flow are nonnegative and initial temporary debt is
zero. Its regression checks include signed repayment and the September and
October arithmetic. Lean does not certify the source, extraction, accounting
scope, empirical interpretation, or behavior in an alternative regime.

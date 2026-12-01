# Monthly benefit payment ledgers do not identify daily liquidity

The [claims pooling fixture](POOLED_CLAIM_MOMENTS.md) shows why aligned
settlement windows matter. The U.S. Department of Labor's **ETA 8401**
provides a real monthly payment-account benchmark, but its balances and
checks-issued amounts do not reveal which days people needed or received
benefits.

## Frozen source and scope

The [DOL CSV](https://oui.doleta.gov/unemploy/csv/ar8401.csv) dated by
retrieval on December 1, 2026 has one public row per Oregon and Washington
month-end for 2019–2020: all 48 selected rows, with no duplicates. The
projection records the raw-file SHA-256 and retains signed whole dollars,
as published, for the ledger and funding-source entries. The public file
does not expose the account identifiers on the form. One row per month
does not establish that either state used one bank. The [reporting
instructions](https://oui.doleta.gov/dmstree/handbooks/401/5th/hb401_5.pdf#page=127)
distinguish this payment account from the broader fund, account for multiple
banks, and exclude specified trade-adjustment payments.

The [data map](https://oui.doleta.gov/dmstree/handbooks/402/402_4/4024c6/4024c6.pdf#page=66)
identifies opening balance c5, deposits c6, checks issued c7, ending balance
c8, sum of calendar-day closing ledger balances c18, and printed average
c9. The projection also retains the deposit categories c11–c14 and
checks-issued categories c15–c17. It omits the reported ratio c10.

## Empirical check

In each state all 23 links from ending balance to the next opening balance
match exactly. At the displayed whole-dollar precision, 17 of 48 ending
balances differ by one dollar from opening plus deposits minus checks
issued; all others reconcile exactly. The deposit component sum differs
from the printed total by one dollar in 24 rows, and the checks component
sum in 17 rows. Every printed average is within one dollar of the exact
reported daily sum divided by calendar days. The replay preserves signed
residuals, rather than rounding them away or claiming to know each cause.

| State | 2019 checks issued | 2020 checks issued | Peak month in 2020 |
| --- | ---: | ---: | --- |
| Oregon | $519,851,213 | $6,204,944,262 | July ($1,049,077,614) |
| Washington | $1,062,868,050 | $12,579,698,488 | May ($2,818,507,882) |

The largest observed **same-month** sum was $3,682,813,779 in May 2020.
Adding the two states' separate peaks would give $3,867,585,496, not a
concurrent observation. Oregon's reported average daily balance was
negative in all 24 months, Washington's in 3 (all in 2020). These are
signed ledger values, not bank overdraft or household arrears estimates.
Neither monthly alignment nor a negative average identifies the lowest
balance, the dates of unpaid claims, or the effect of pooling. Checks
issued are dollar flows, not requests or amounts received by recipients.

## Formal and synthetic check

A separate three-day fixture opens with `b` units, deposits `2b` on day
two, and pays `b−m, 2m, b−m` on the three days. For any integer
`0 ≤ m ≤ b`, the closes are `m, 2b−m, b`, with minimum `m`. Pad with
identical no-transaction days at `b` to fill a calendar month. The totals,
end balance, sum and average daily close all coincide while the minimum
varies, even with nonnegative closes. The example does not imply a payment
was missed when cash hit zero. Lean 4 checks the witness arithmetic,
including the padded daily sum, and proves that the cash bridge telescopes
only with its residuals preserved. It does not verify the public records,
bank-level constraints or household outcomes.

For a regime-neutral fiscal stress test, use reported monthly throughput
as a calibration target and treat daily shortage or delay separately.
Daily aligned deposits, issues, available balances and queued obligations
would be needed to test the latter. No defaults, regime effects or new
scientific world runs are included.

`python -m empirical.ui_payment_ledger.replay` reproduces the report.
`python -m empirical.ui_payment_ledger.freeze PATH_TO_AR8401_CSV` reproduces
the observation given the raw vintage; a fresh download can differ.

The [Title XII advance benchmark](UI_TITLE_XII_ENDPOINT.md) studies interim
repayable financing and terminal debt separately from checks issued.

# Voucher lease-up fell even within the same reporting agencies

For an exit mechanism, issuing permission and actually securing a
destination are different stages. The [NYU Furman Center study and its
HUD administrative-data methods](https://furmancenter.org/files/Success_Rates_in_the_Housing_Choice_Voucher_Program_508.pdf)
track **new** Housing Choice Voucher searches through lease-up within one
year. This audit checks the [public companion workbook](https://furmancenter.org/files/blogs/success-rates-by-pha_2018-2022.xlsx),
a release of aggregate public housing agency (PHA) by issuance-year
records, not the underlying HUD microdata. It asks whether the workbook's
2018–2022 decline survives withheld rates and changing agency weights.

## Empirical release and missing-cell bounds

The workbook has 6,148 PHA-year records. Rows with a rate have a known
number of search events and a displayed rate at 0.1-percentage-point
resolution. Other rows give an exact event count or `<= 10` but no rate.
A blank outcome is not zero. Neither repeated searches nor lease-up at
the current home identify people who moved.

| Issuance year | Numeric rate rows | Search events on those rows | Event-weighted rate on numeric rows | All workbook rows, feasible rate |
|---|---:|---:|---:|---:|
| 2018 | 918 | 192,994 | 66.93% | 65.28–67.75% |
| 2019 | 923 | 202,174 | 66.83% | 65.21–67.63% |
| 2020 | 849 | 143,047 | 67.03% | 64.31–68.36% |
| 2021 | 985 | 226,339 | 59.49% | 58.43–60.21% |
| 2022 | 973 | 241,397 | 58.77% | 57.69–59.52% |

For a displayed rate, enumerate the integer success range compatible
with its event count and a closed half-unit rounding tolerance (either
half-tie convention). In a withheld row, leave successes anywhere from
zero to the number of events and treat `<= 10` as allowing up to ten
events. For each year's minimum, choose the smallest compatible number
of disclosed successes, set every withheld count band to its maximum
and assign all withheld events to failure. For the maximum, choose the
largest compatible disclosed success count and assign all withheld
events to success at the same count maximum. These extremes are
attainable under the declared row-local assumptions. They do not cover
agencies or searches absent from the workbook or errors in the method
used to define search outcomes.

The **2022 minus 2018 change is −10.05 to −5.75 percentage points** under
this completion rule. The ranges are not sampling intervals.

**Do not substitute the paper's Exhibit 3 for the workbook denominator.**
Its 2021 and 2022 printed points (58.0%, 57.3%) are below even the
corresponding workbook lower endpoints after allowing a half display unit
on each paper figure. This comparison is conditional on one-year release
rates being simple count ratios at the displayed resolution and on the
declared missing-cell bounds. It does not establish an error in the
study. The public table does not establish identical inclusion,
weighting or aggregation for the headline estimates. The study screen
excluded agencies with insufficient issuance quality; the selected
sample underrepresents small and rural PHAs. The workbook audit is not a
national re-estimate.

## Fixed-support accounting, not a causal model

For the endpoints, 844 agency codes have a numeric rate in both years;
74 have one only in 2018 and 129 only in 2022. This is visibility in the
release, not agency creation, closure, or the same people in both
periods. On the matched agencies, compute the four means from each
year's rates with each year's normalized search-event weights. Average
the two orders of changing rates and changing weights. Add the
between-year difference in the full versus common released-row means
to restore the full numeric-row comparison.

| Contribution to the change on numeric release rows | Percentage points, using displayed rates |
|---|---:|
| Changing rates within the 844 common PHAs | −8.232 |
| Changing search-event shares among those PHAs | +0.081 |
| Changing full-minus-common support offsets | −0.010 |
| Total change | −8.161 |

The [exact report](../empirical/voucher_pha_leaseup/report.json)
also retains integer-rounding bounds for each component, using each
PHA-year's feasible success counts consistently wherever its rate
appears. Separate component extrema need not occur together. Changing
rates within the same PHA codes explains most of the decline in this
arithmetic decomposition; it does not hold housing markets, search
composition, timing rules, or household characteristics fixed.

[Lean 4](../lean/VoucherLeaseupCoverage.lean) verifies the cleared
inequalities for the all-row extremes and the two-order decomposition
identity. It neither certifies the workbook extraction nor proves a
causal attribution. The empirical observation is a program-specific
one-year completion benchmark among new voucher searches. It does not
measure denied attempts, legal portability, relocation, welfare, or
comparative political performance. No society-model worlds or parameters
changed. Use the benchmark to keep permission and completion separate,
and to test whether agency composition alone can explain observed shifts.

```sh
curl -fL https://furmancenter.org/files/blogs/success-rates-by-pha_2018-2022.xlsx -o /tmp/voucher-pha.xlsx
python3 -m empirical.voucher_pha_leaseup.benchmark /tmp/voucher-pha.xlsx > /tmp/voucher-pha-report.json
cmp /tmp/voucher-pha-report.json empirical/voucher_pha_leaseup/report.json
python3 -m unittest discover -s empirical/tests -p test_voucher_pha_leaseup.py -v
```

For the separate published time-to-lease-up checkpoints, see the
[fixed timing profile transfer test](VOUCHER_LEASEUP_TIMING.md).

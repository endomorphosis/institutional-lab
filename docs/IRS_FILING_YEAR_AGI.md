# Which filing year defines migration income?

The [endpoint holdout](IRS_ENDPOINT_HOLDOUT.md) scores year-2 adjusted gross
income (AGI). A different question is whether the **same groups of movers**
look like net income gains or losses when measured from their year-1 returns.
The IRS gross migration files report both measurements. This is a test of
what the empirical target measures, not a forecast or a regime comparison.

## Protocol

Use the IRS SOI [2022–23](https://www.irs.gov/statistics/soi-tax-stats-migration-data-2022-2023)
and [2023–24](https://www.irs.gov/statistics/soi-tax-stats-migration-data-2023-2024)
gross migration CSVs. Select the all-income total (`AGI_STUB=0`) and
all-age fields (suffix `_0`) for all 50 states and DC. For inflows and
outflows, retain the matched return count and the two AGI sums; no sum over
strata, zero filling, or pooling across waves. Each directional cohort is
defined by matched filings, not by an exact move date. The two waves have
different cohorts. AGI is in nominal $1,000 and the return count is not a
person count. See [IRS guide §E.5](https://www.irs.gov/pub/irs-soi/2324inpublicmigdoc.pdf).

For filing-year (j), net AGI is inbound minus outbound AGI. The change in
net is the inbound cohort's AGI change minus the outbound cohort's change.
That identity holds on the same reported groups even if their individual
incomes are unavailable. Report strict opposite-sign reversals separately
from any transition to or from zero.

## Results

| Wave | State with strict AGI reversal | Filing-year 1 net | Filing-year 2 net |
|---|---|---:|---:|
| 2022–23 | Kentucky | +$20.821m | −$120.563m |
| 2022–23 | Mississippi | +$47.363m | −$64.470m |
| 2023–24 | Rhode Island | +$80.907m | −$8.456m |

In this frame, net return and net AGI signs oppose one another in 9 of 51
jurisdictions for each filing year in 2022–23, but the sets differ. In
2023–24 the counts are 10 and 9, respectively. Washington has more inbound
than outbound filings in both waves (+8,565 and +6,884). Its gross-frame
net AGI stays negative as the income year changes: −$2.462bn to −$557.557m
in 2022–23, and −$1.143bn to −$417.001m in 2023–24.

## Do not substitute this for the domestic route benchmark

The gross file excludes returns with adjusted gross deficit and has no
separate Other Areas row. The guide discusses foreign returns in national
totals separately. Do not infer a strictly domestic denominator from the
state row labels. The published gross state rows are not a closed bilateral
domestic ledger: relative to domestic code 97 their summed directional
return counts are larger in both waves, but relative to U.S.-plus-foreign
code 96 their counts are smaller. For 2023–24 those respective differences
are +30,705 inbound and +63,424 outbound versus −43,496 inbound and −49,163
outbound. AGI residuals are also nonzero. These comparisons do not identify
which returns or rules produced the residuals.

One net AGI sign per wave differs between year-2 gross and year-2 domestic
margins: Hawaii in 2022–23 and Rhode Island in 2023–24. Rhode Island's full
domestic year-2 net is +$0.966m even though its companion gross year-2 net
is negative. Washington's domestic year-2 values are −$265.134m and
−$184.688m. Its count/AGI sign contrast survives, but its magnitude depends
on both the income year and the source frame.

Filing-year AGI differences are not income effects caused by migration;
they also reflect any other changes in the matched filers' nominal income.
Do not equate AGI with tax receipts, portable wealth, or welfare.
Neither the amounts nor the sign reversals validate a simulator or test
neomonarchy directly. The benchmark's practical implication is to label
the income year and cohort before comparing model outcomes to data.
The two windows are inside the IRS enhanced series; do not pool with older
windows without a comparability analysis. [IRS series index](https://www.irs.gov/statistics/soi-tax-stats-migration-data)

`lean/FilingYearAgi.lean` verifies signed ledger arithmetic and the exact
strict reversal thresholds. Python verifies source bytes, rosters and
the aggregate comparisons. Replay with the two gross CSVs and the four
state CSVs:

```sh
python3 -m empirical.irs_filing_year_agi.assay /path/to/six/pinned/csvs
```

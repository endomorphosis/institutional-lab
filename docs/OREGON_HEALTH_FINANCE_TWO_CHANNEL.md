# A contribution share is not the amount at risk

Oregon's Universal Health Plan Governance Board published five
**static** revenue options. [Tables R7–R8](https://www.oregon.gov/uhpgb/Documents/reports/2026-UHPGB-legislature-report/2026-report.pdf#page=40)
show the top income group's household contribution (HHCC) share rising
from **30.7% to 33.9%** from option 1 to option 2. Its share of combined
household and employer payroll contributions (EPT) falls from
**20.5% to 19.0%**. That comparison does not tell us what happens when
household and workplace liabilities respond differently.

## Same-basis modeled amounts

The [November 13 Swanson memo, Part 4E](https://www.oregon.gov/uhpgb/Documents/reports/2026-UHPGB-legislature-report/Resources/Expenditure-revenue-technical-memo.pdf#page=33)
reports both component totals and top-group shares on the same **2022**
model basis. Multiplying each total by its printed share yields the
following approximate attributed amounts in millions of dollars. The
group is the report's roughly top 1% by income. Employer amounts are
attributed to the group by the memo, not taxes observed on these
households.

| Option | Household | Employer payroll | Combined |
| --- | ---: | ---: | ---: |
| 1 | 3,263.717 | 736.459 | 4,000.176 |
| 2 | 2,768.613 | 941.303 | 3,709.916 |
| 3 | 2,067.263 | 941.303 | 3,008.566 |
| 4 | 3,259.830 | 941.303 | 4,201.133 |
| 5 | 2,908.520 | 941.303 | 3,849.823 |

These decimals reproduce multiplication of rounded inputs; they are
not dollar-level estimates. All five reconstructed combined shares are
compatible with the final R8 shares to the reported precision under an
independent half-unit rounding envelope. We do not apply these shares
to the report's separate **2032** LRO projections (R4).

## Illustrative exposure, not a forecast

Let `x` be the fraction of the top group's attributed household
liability lost and `y` the fraction of its attributed employer payroll
liability lost. Apply the same pair of fractions in each option, leaving
other liabilities fixed. Option 2 minus option 1's modeled loss is
`−495.104*x + 204.844*y` million dollars. For `y > 0`, option 2
loses more only when `x/y < 51211/123776` (about **0.414**).
At 10% household loss and no employer loss, option 2 loses about
**$49.5M less**; at 10% employer loss and no household loss it loses
about **$20.5M more**. This explains why option 2 can have a higher
household *share* but a lower absolute household exposure.

Independent ±0.05 percentage-point and ±$0.5M envelopes on the
displayed inputs give a conservative crossover interval of **0.386
to 0.443** (rounded). Below the exact lower endpoint or above the exact
upper endpoint, the sign is robust to this rounding model. This is not
a confidence interval. The [receipt](../empirical/oregon_health_finance/report.json)
retains nominal contrasts and bounds for all ten option pairs. Equal
printed payroll coefficients for options 2–5 are nominal ties, not
proof of equal unrounded amounts.

[Lean 4](../lean/TwoChannelRevenueLoss.lean) checks the two-channel
difference, the exact arithmetic threshold on the displayed inputs,
and the linear error envelope. It does not establish actual liabilities
or the behavioral response. No tax base retention parameter is fitted.
The [IRS public $200k-plus group](https://www.irs.gov/statistics/soi-tax-stats-migration-data-2023-2024)
is not the report's $571k-plus group and cannot identify its migration
response. Nor does this quantify changes in
payroll-tax credits, spending, earnings, employer relocation, tax
receipts, or the ranking of governance regimes. No simulator settings
or society worlds changed.

```sh
python3 -m empirical.oregon_health_finance.assay
# Optional: verify and re-extract official pages using pdftotext.
python3 -m empirical.oregon_health_finance.assay --pdf-dir /path/to/pinned/pdfs
python3 -m unittest discover -s empirical/tests -p test_oregon_health_finance.py -v
```

The [source manifest](../empirical/oregon_health_finance/sources.json)
gives exact URLs, filenames, pages and PDF checksums for re-extraction.

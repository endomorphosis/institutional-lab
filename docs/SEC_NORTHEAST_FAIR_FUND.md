# North East Capital Fair Fund: a case-linked custody bridge

The SEC's North East Capital, LLC and Anthony T. Vicidomine record, file
3-15429, links four published documents for one closed fund. It is an
illustration of different administrative measures, not a representative sample,
a benchmark recovery rate, or an account of investor welfare.

| Stage | Documented dollars |
| --- | ---: |
| 2013 order: disgorgement + prejudgment interest + civil penalty | $189,415.00 + $6,717.04 + $150,000.00 |
| Amended plan: all reported payments to Commission | $346,892.06 |
| Amended plan: postjudgment interest excluded from Fair Fund | $220.61 |
| Amended plan: Fair Fund basis less reserve | $346,671.45 − $5,801.45 |
| 2016 authorized distribution | $340,870.00 |
| 2026 accounting: respondent receipts + fund earnings | $346,782.73 + $614.39 |
| 2026 accounting: successful distributions + expenses + residual | $340,316.00 + $6,914.34 + $166.78 |

The plan-era Fair Fund basis equals the original order total ($346,132.04)
plus $539.41 in additional prejudgment interest; the $220.61 postjudgment
interest was expressly excluded and directed to Treasury. Neither should
be conflated with closing investment/interest income. The $111.28
difference between the closing reported respondent receipts and the
plan-era basis is visible but these records do not allocate its source.
It is not the $220.61 excluded amount. Closing expenses consist of $750.00
in DC taxes, $20.89 in investment bank fees, and $6,143.45 in tax
administration fees and expenses.

Closing resources and uses both equal $347,397.12. The authorized amount
exceeded successful distributions by $554.00: resources exceeded the
earlier plan basis by $725.67, expenses exceeded the earlier reserve by
$1,112.89, and $166.78 remained. The closure order authorized transfer of
that residual and future returns to Treasury; it is not a dated Treasury
receipt or evidence of any one mechanism (e.g. uncashed payments).

The order date was August 16, 2013; the plan approval date June 17, 2016;
and authorization June 28, 2016. Closure release is dated November 10,
2026, while the SEC archive row lists November 11. Authorization to the
dated closure release was 3,787 days, not a payment, successful
redemption, or individual wait clock. No dated investor cash-flow
schedule is inferred.

The [source pins](../empirical/sec_northeast_fair_fund/sources.json)
identify the four SEC PDFs, including the original Exchange Act release
70223 as archived under Securities Act release 9442. The plan approval
date is cross-checked from the PDF disbursement order and the SEC archive;
its separate approval PDF is not needed for this fixture. The
[report](../validation/sec_northeast_fair_fund/report.json) records exact cents.
To independently replay, download the named PDFs with their original
basenames and use Poppler:

```sh
python -m empirical.sec_northeast_fair_fund.benchmark --source-dir /path/to/official/pdfs
python -m unittest discover -s empirical/tests -p test_sec_northeast_fair_fund.py
```

[Lean](../lean/SecFairFundCustody.lean) checks the conditional balanced
stock identity and the sign criterion in integer units. Those are formal
arithmetic facts, not source authentication, legal interpretation, or
an estimate of behavior, deterrence, enforcement capacity, or how any
political regime performs. This selected case requires a published final
accounting and does not support a cohort rate. No simulation worlds or
parameters change.

# A zero year-end balance can hide repayable federal liquidity

The [payment account benchmark](UI_PAYMENT_LEDGER.md) observes checks
issued. This benchmark observes a different quantity: outstanding
federal Title XII advances to state unemployment programs. Borrowing
adds a liability. It is not the same as a grant, a draw on local
reserves, an issuance to a claimant, or receipt by a household.

## Observations and reconciliation

The [U.S. Department of Labor's 2021 solvency report, Table 3](https://oui.doleta.gov/unemploy/docs/trustFundSolvReport2021.pdf#page=63)
covers 53 jurisdictions: 50 states, D.C., Puerto Rico and the U.S.
Virgin Islands. Its [glossary](https://oui.doleta.gov/unemploy/docs/trustFundSolvReport2021.pdf#page=67)
distinguishes the January 1, 2021 outstanding balance, maximum of
observed month-ending balances from January 1, 2020, and gross
advances over the reporting period. The frozen projection retains all
rows and dates the maxima for the four jurisdictions missed by the
snapshot, using their separate state pages. The source PDF's SHA-256
is checked before extraction.

**22** jurisdictions had positive reported month-end peaks. **18**
had positive January 1 balances. The snapshot misses 4 of the 22
(18.2%). This counts exposure in reported **stocks**, not necessarily
new borrowing in 2020: a positive peak need not reflect a new draw,
and a draw repaid before a month-end need not appear in the peak.

| Jurisdiction | Peak month-end balance | Gross advances | Jan. 1 balance |
| --- | ---: | ---: | ---: |
| [Delaware](https://oui.doleta.gov/unemploy/docs/trustFundSolvReport2021.pdf#page=15) | $32,907,572 | $32,907,572 | $0 |
| [Georgia](https://oui.doleta.gov/unemploy/docs/trustFundSolvReport2021.pdf#page=17) | $814,999,880 | $970,200,000 | $0 |
| [Indiana](https://oui.doleta.gov/unemploy/docs/trustFundSolvReport2021.pdf#page=22) | $94,416,171 | $225,218,996 | $0 |
| [Virginia](https://oui.doleta.gov/unemploy/docs/trustFundSolvReport2021.pdf#page=53) | $69,554,746 | $121,491,175 | $0 |

All four maxima are dated **November 30, 2020**. This makes their sum
of **$1,011,878,369** an attained concurrent balance and their aggregate
peak over reported month ends. It is not a national borrowing peak.
Gross advances for these four sum to **$1,349,817,743**; they are a flow
over the entire period, not the maximum net balance. The data do not
identify a daily peak or total interest cost.

Table 3 reports zero at both measurement points for Oregon and Washington.
That is not a claim about all public or private financing, or a quantitative
bridge to the earlier payment-account data. New York's January 1 stock is
printed $1 above its maximum month-ending stock. That difference is flagged,
not overwritten or explained away, and does not change the four-state count.

## Model and proof boundary

In a synthetic debt-only ledger, drawing 5, drawing 5, repaying 5, then
repaying 5 leaves balances 5, 10, 5, 0. Alternating the same advances and
repayments leaves 5, 0, 5, 0. Both have zero opening and closing balances
and identical gross draws and repayments, but peak liability differs.
There is no interest, rollover or such behavior assumed for the states.

Lean 4 proves that summing site maxima gives an upper bound over dates
and that the bound is attained if all sites reach their maxima together.
It verifies the scaled interleaving arithmetic and selected sums, not the
accuracy of the administrative report or that the model of debt applies
to a particular society. A regime-neutral fiscal comparison should retain
gross advances and repayments, dated outstanding principal and financing
costs, rather than using terminal debt to infer how liquidity was financed.
These observations do not establish unmet claims, a causal policy or
regime effect, or who received relief. No new scientific world runs or
simulator defaults are introduced.

`python -m empirical.ui_title_xii.replay` reproduces the report. To recover
the frozen observations using Poppler, run
`python -m empirical.ui_title_xii.freeze PATH_TO_2021_PDF`.

# A private bank takeover does not date the start of deposit protection

When an institution fails, its customers may be served by a temporary
public operator before a private buyer takes over. A comparison of
institutional exit mechanisms should record the original institution's
closure, temporary deposit assumption and later transfer separately.
Neither an administrative transfer nor continued service shows that a
customer chose the new institution.

## Observed: 2008–2025 FDIC failure code and deposit-size composition

The pinned [BankFind export](https://banks.data.fdic.gov/bankfind-suite/failures)
contains 558 rows in the declared window. Excluding 13 assistance rows
leaves 545 failures. BankFind code PA marks a purchase and assumption
category, not a contemporaneous purchaser/service timestamp. This audit
retains the original PI, PO and DINB categories separately. Per the
[API dictionary](https://api.fdic.gov/banks/docs/failure_properties.yaml),
QBFDEP is the last eligible reported deposit stock before the effective
date, including foreign-office deposits. Figures below weight events by
that stock in nominal dollars, **not** by balances assumed, insurance
paid, customer count, actual access, or inflation-adjusted exposure.

| Scope | Failures | PA-coded | PA share by count | PA share by pre-failure deposit weight |
|---|---:|---:|---:|---:|
| 2008–2025 | 545 | 505 | 92.66% | 95.87% |
| 2023 | 5 | 5 | 100% | 100% |
| Excluding 2023 | 540 | 500 | 92.59% | 92.34% |

## Documented exceptions: two PA rows had intervening bridge banks

The FDIC's [November 2023 final rule, p. 83330 and notes 4–6](https://www.govinfo.gov/content/pkg/FR-2023-11-29/pdf/2023-25813.pdf#page=2)
describes the FDIC-operated bridge routes for Silicon Valley and
Signature. It is not a transaction-level receipt ledger.

| Failure | BankFind failure date | Bridge agreement | Private agreement announcement | Effective private agreement |
|---|---|---|---|---|
| Silicon Valley Bank | March 10 | March 13 | March 26 | March 27 |
| Signature Bank | March 12 | March 12 | March 19 | March 20 |

The original bridge documents date the
[Silicon Valley transfer](https://www.fdic.gov/bank-failures/bridge-transfer-agreement-silicon-valley-bank-santa-clara-ca#page=1)
and the [Signature transfer](https://www.fdic.gov/resources/resolutions/bank-failures/failed-bank-list/signature-ny-transfer-agreement.pdf#page=2).
The later [First-Citizens contract](https://www.fdic.gov/bank-failures/purchase-assumption-agreement-silicon-valley-bank-santa-clara-ca#page=1)
and [Flagstar contract](https://www.fdic.gov/system/files/2024-07/signature-ny-p-and-a.pdf#page=4)
supply effective dates. The final rule dates the Silicon Valley
transaction to March 27 and cites the March 26 release; Signature's
March 19 release preceded the March 20 effective agreement. Effective
private agreements were 17 and 8 calendar days after the respective
original failures. These are not durations of unavailability. Silicon
Valley had an FDIC deposit insurance national bank arrangement for
insured deposits before its bridge agreement; see final-rule note 1.
The final rule also says the Signature private agreement excluded
approximately $4 billion in former digital-asset business deposits and
records the announced direct FDIC provision. It does not show actual
receipt for those accounts. Neither carveouts nor later balances can
be deducted from the earlier Call Report stocks to infer a transfer.

## Conditional bound: among PA-coded events only

The two documented bridge cases rule out counting those PA events as
same-closing-date private deposit assumptions. With no initial route
coded for the other PA events, even assigning **every** unclassified PA
event a same-day private route gives these upper bounds:

| PA scope | Count upper bound | Pre-failure deposit-weight upper bound |
|---|---:|---:|
| 2023 | 3/5 (60%) | $176.62B / $440.61B (40.09%) |
| 2008–2025 | 503/505 (99.60%) | $652.52B / $916.51B (71.20%) |

The 2023 maximum is much lower by deposit weight because the two named
failures account for $263.99B of that year's reported stock. The
unclassified counts are not verified same-day cases. The logical lower
bound from this coding alone is zero; the bound is sharp only in the
sense of the known exclusion mask, not a claim that the remaining
events were free to follow any route. No same-day bound is asserted for
PI, PO or DINB, and no market share or deposit-transfer volume inferred.

Lean verifies the weighted exclusion inequality and that a public bridge
clock cannot be substituted for a later private agreement clock given
the stated date ordering. An independent SQL replay checks the source
partition and arithmetic; it does not verify each depositor's account
history. No simulation calibration/defaults changed. A model can
consider both faster public continuity and effective private turnover
without counting the same event twice or treating it as voluntary exit.

## Replay

From the repository root:

```sh
python empirical/fdic_resolution_clock/replay.py > /tmp/fdic-clock.json
cmp /tmp/fdic-clock.json empirical/fdic_resolution_clock/report.json
python -m unittest empirical.tests.test_fdic_resolution_clock -v
```

The exact export is stored as `bankfind.csv`; `sources.json` pins it
and the external documentation. To verify downloaded documents
and a downloaded export use `--rule`, `--definition` and `--raw`.
`bridges.json` is a sourced transcription of the two predesignated
cases, not an automatic PDF extractor.

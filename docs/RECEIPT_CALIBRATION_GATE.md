# Check the measurement before trying to calibrate receipt

An institutional model may need the share of people who receive a usable
payment or remedy before an exit option expires. The observation used
to check it must measure that same thing. A faster mean payment, a
receipt reported by a later interview, and a favorable judgment do not
measure it. Using one as the other can reward a regime for issuing
orders instead of delivering.

The opt-in `compare_descriptors` function checks declared setting,
cohort/denominator, observation unit, outcome, statistic, weighting,
clock, follow-up, and comparison. A fixed-day clock requires an
explicit time origin and whether its threshold is inclusive. Unknown
values do not match one another. Even if every field matches, synthetic
results and conditional bounds are not published observations. The
function never authorizes fitting; it does not attest that caller
metadata are true, that underlying records link, or that a result
transports to another place, population or institution.

## Worked check

The target asks for a count share of all owed NREGS individual-weeks
reported paid within 14 days of study-week end, with complete
follow-up through that inclusive cutoff. This is a proposed target,
not an assertion that the trial recorded it.

| Input | Result against the requested target |
| --- | --- |
| [Smartcards Table E.2](SMARTCARD_PAID_YET_WEIGHTS.md), 0.9 displayed weighted share by interview | Rejected: included estimation weeks, different weights and observation clock, and no verified fixed-day follow-up. |
| [Smartcards Table 2](SMARTCARD_PAYMENT_DEADLINE.md), displayed mean lag 34 and mean deviation 12 days | Rejected: duration statistics on captioned estimation weeks, not a count at a deadline; the guard leaves unknown weighting and follow-up explicit. |
| [Housing Court randomized offer](COUNSEL_POSSESSION.md), reported assignment contrast for coded actual possession in complaints at intake, compared to its own descriptor | Matches for a descriptive check only. The judgment contrast fails on event; broader intake actual possession fails on cohort. The 74% vs 66% published rates are not permanent residence, actual force, or treatment-on-the-treated. |

The full replay has nine comparisons: six fail on differing or unknown
metadata, two match metadata but fail because the inputs are synthetic
or conditional, and one matches its published definition for descriptive
checking only. This is not a pass rate over a population of studies.
To build a real day-14 receipt check, link the due record and actual
receipt date, know who is in the denominator, and distinguish unpaid
obligations from those without adequate follow-up. To fit a parameter,
also specify a transport model or holdout design and uncertainty;
nothing here establishes a regime effect.

## Evidence, computation, and formal scope

- **Evidence:** The [source pins](../validation/receipt_calibration_gate/source-pins.sha256)
  bind six existing audit files. No raw cases, new empirical estimates,
  pooled counts, or simulation changes.
- **Computation:** The [frozen protocol](../validation/receipt_calibration_gate/design.md)
  and [deterministic report](../validation/receipt_calibration_gate/report.json)
  show exact descriptor comparisons, not a calibration run.
- **Lean:** Seven theorem audits and three examples check a finite
  abstraction of known-field identity, evidence labels, and denial of
  fitting. They neither certify source semantics nor prove Python
  refinement.

```sh
python -m validation.receipt_calibration_gate.assay | cmp validation/receipt_calibration_gate/report.json -
python -m unittest discover -s tests -p test_receipt_calibration_gate.py -v
```

For the specific Smartcards input gap, see the [day-14 coverage audit](SMARTCARD_DAY14_COVERAGE.md). It checks public dictionaries and synthetic coverage rules, not a reconstruction of the trial cohort.

The [invoice-weight audit](NHS_INVOICE_WEIGHTS.md) is a worked application: weighting by invoice value is not weighting by count, and a paid-in-year measure cannot establish coverage of all owed invoices.

The [charge-enforcement audit](CCRB_CHARGE_ENFORCEMENT.md) applies the same checks to recommendations, service of charges, and imposed discipline, without interpreting a resolved-case fraction as an enforcement parameter.

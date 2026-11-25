# Brazil audits: uncertainty is shared across enforcement outcomes

Brazil's municipal audit lottery is a field example of political
accountability. [Avis, Ferraz and Finan, Table 4](https://berkeley-econ.github.io/ffinan-site/papers/published/Finan_PoliticalSelection.pdf#page=54)
separates three recorded legal outcomes rather than treating them as
independent studies. This benchmark replays **joint uncertainty in a
later estimate-level reanalysis**, not the original regressions from
municipal records.

## What the paired draws show

We use [Peter Hull's public covariance release](https://github.com/peterdhull/twfe-replication/blob/7bb57ee4d523612be2a95fc1648efb7b5e1b0911/docs/data_dictionary.md),
block `S05-B01`, one declared joint block with 999 draws. We select the
baseline static estimates for the three labeled specifications:
crackdown (Table 4 column 1), conviction (column 3), and legal action
(column 5). These short outcome names are the archive's labels. The
authors' May 2017 table note describes prosecution for the column
headed convictions, so the label alone does not certify coding.
Each estimate is expressed relative to its **own** outcome's archive
standard deviation. The three method rows are alternative estimators
on the same study, not three independent studies.

| Baseline estimator | Crackdown | Conviction | Legal action | Conviction/legal-action draw correlation |
| --- | ---: | ---: | ---: | ---: |
| Two-way fixed effects (TWFE) | 0.02323 | 0.02802 | 0.03345 | 0.927 |
| Callaway–Sant'Anna (CSA) | 0.02268 | 0.02630 | 0.03233 | 0.946 |
| Borusyak–Jaravel–Spiess (BJS) | 0.02498 | 0.03108 | 0.03782 | 0.955 |

Subtracting the two **standardized** coefficients for legal action
and conviction gives the following descriptive comparison:

| Estimator | Difference | Paired SE | SE if covariance set to zero | Pointwise 95% normal interval |
| --- | ---: | ---: | ---: | ---: |
| TWFE | 0.00543 | 0.00579 | 0.02140 | [−0.00593, 0.01679] |
| CSA | 0.00602 | 0.00632 | 0.02713 | [−0.00636, 0.01840] |
| BJS | 0.00675 | 0.00430 | 0.02009 | [−0.00169, 0.01518] |

Setting covariance to zero makes the SE of the difference 3.7–4.7
times as large. Keeping covariance does **not** establish a nonzero
difference in any row. The direction reverses for an average
of the same two standardized coefficients: for TWFE, zeroing covariance
would report SE 0.01070 rather than 0.01485. This is an uncertainty
diagnostic, not an estimator for a composite legal outcome.

## Use in Institutional Lab

Compare simulated effects against a **vector** of separately defined
and standardized outcomes, and preserve their empirical covariance
if combining discrepancies. Do not count highly correlated estimates
as independent evidence. In particular:

- A correlation between bootstrap **estimates** is not the probability
  that two sanctions happen in the same municipality-year. It is not
  a calibration for the event overlap in the [dual-audit model](DUAL_AUDIT_SIGNALS.md).
- Subtracting one standardized coefficient from another does not give
  the probability of a crackdown without a conviction. The archive
  does not provide raw-scale fits, outcome scaling, the case-level
  union/intersection, or enough records to verify common regression
  rows and outcome coding for that decomposition.
- The benchmark does not recover the original microdata, validate
  conditional sanction rates or migration behavior, or establish how
  a particular constitutional regime performs.

The [pinned report](../empirical/brazil_audit_covariance/report.json)
includes the three within-estimator covariance matrices. The replay
checks the external archive hash, reconstructs sample covariance from
all joint draws, and checks each contrast SE both from its paired
draws and from the corresponding quadratic form. Zero off-diagonals
are a deliberately counterfactual comparison, not an assumption
about the field data. Intervals are pointwise and not adjusted for
multiple comparisons.

```sh
curl -fL https://raw.githubusercontent.com/peterdhull/twfe-replication/7bb57ee4d523612be2a95fc1648efb7b5e1b0911/data/covariance/S05-B01.npz -o /tmp/S05-B01.npz
python -m empirical.brazil_audit_covariance.replay /tmp/S05-B01.npz > /tmp/brazil-audit-covariance.json
diff -u empirical/brazil_audit_covariance/report.json /tmp/brazil-audit-covariance.json
python -m unittest empirical.tests.test_brazil_audit_covariance -v
```

Replaying the external NPZ uses NumPy without pickle support. Neither
the third-party archive nor its code is redistributed here.

The [2004 election disclosure benchmark](BRAZIL_ELECTION_DISCLOSURE.md)
covers a different response and shows how to bound uncertainty when
the paired covariance is not released.

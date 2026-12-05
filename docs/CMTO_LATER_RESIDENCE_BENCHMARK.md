# CMTO: initial lease-up versus later residence

**Empirical benchmark, not a simulator fit.** In the Seattle and King County
Creating Moves to Opportunity (CMTO) trial, the estimated treatment-control
difference in high-opportunity residence was **37.2 percentage points at initial
lease-up and 31.3 points at the final snapshot** in the panel that does not
condition on leasing. The authors report a **−5.9 point change (SE 6.6)**.
This is not evidence that exactly 5.9% returned, or that the effect was unchanged.

## Replay both published panels without mixing denominators

Each entry is the displayed adjusted treatment percentage minus the displayed
control percentage. Day one is the **initial lease measure**, not a common
census date; the figures label February 7, 2019 as the average initial move date.

| Time | Appendix Figure 5: no lease-up condition, T / C | Gap (pp) | Figure 6: leased subsample, T / C | Gap (pp) |
| --- | ---: | ---: | ---: | ---: |
| Initial lease measure | 53.8 / 16.6 | +37.2 | 63.5 / 19.7 | +43.8 |
| 2020-02-07 | 52.6 / 17.9 | +34.7 | 63.8 / 21.9 | +41.9 |
| 2021-02-07 | 50.6 / 17.8 | +32.8 | 60.8 / 21.1 | +39.7 |
| 2022-02-07 | 50.1 / 18.8 | +31.3 | 58.6 / 22.4 | +36.2 |
| Initial-to-final change (reported SE) | | −5.9 (6.6) | | −7.6 (7.3) |

[Appendix Figure 5](https://www.aeaweb.org/content/file?id=20485#page=37)
removes conditioning on leasing and refers back to the methods of
[Figure 6](https://economics.mit.edu/sites/default/files/inline-files/creating-moves-to-opportunity.pdf#page=30),
which excludes households whose final locations could not be tracked after
voucher transfer or program exit. The article reports about 84% voucher
continuation in its persistence discussion, not separate tracking rates for
each arm under a common weighting. A nonsignificant difference in
transfer or termination rates does not establish equal coverage.

Following the Figure 3 plotting convention, the treatment bar is the raw control
mean plus a housing-authority fixed-effect estimate, not a raw treatment
cell count. The sources checked (including the [publisher's replication
deposit](https://doi.org/10.3886/E193486V1)) did not supply matching
arm-by-authority observed and missing counts for these endpoints. The
[prior CMTO benchmark](CMTO_DESTINATION_BENCHMARK.md) uses Figure 3's +37.8
points for its initial lease measure. Do not subtract that value from the
later-residence gap here. Do not combine the displayed margins as if they
were person-level transitions or use the reported SE to reconstruct the
underlying counts.

## Hypothetical tracking sensitivity, not an empirical bound

For a binary outcome, let `pT,pC` be observed rates in treatment and control
and `qT,qC` be the associated observed fractions, all defined with weights
compatible with the same target-cohort comparison. The full-cohort
difference lies between
`qT*pT - qC*pC - (1-qC)` and `qT*pT - qC*pC + (1-qT)`.
The endpoints assign all missing outcomes to opposing extremes. Bounds on a
change subtract the other date's opposite endpoint. That gives attainable
extremes only if unknown binary outcomes may vary freely across dates,
without restrictions on individual transitions.

For illustration, treating the Appendix bars *as if* they were compatible
observed rates gives these intervals in percentage points:

| Assumed coverage T / C at both dates | Final difference | Final minus initial difference |
| --- | ---: | ---: |
| 75% / 75% | [−1.525, +48.475] | [−54.425, +45.575] |
| 80% / 80% | [+5.04, +45.04] | [−44.72, +35.28] |
| 85% / 80% | [+7.545, +42.545] | [−39.905, +30.095] |

The hypothetical equal-coverage break-even for a strictly positive final
lower bound is coverage **greater than 1000/1313 (about 76.16%)**. Even
when the final sign holds in a scenario, the direction of change need not.
These are assumption checks, not confidence intervals. None uses the
reported voucher-continuation figure as an observation-coverage rate.

## Use in the Lab

The observed endpoint is residence in **any qualifying high-opportunity
area** at each snapshot, not remaining in the same neighborhood, returning
to one's origin, or permanently exiting a jurisdiction. The published
figures are a useful benchmark for tracking an initially defined cohort
over time, not evidence about a political regime. No model parameter, world
or simulation result changes here. [Lean](../lean/CmtoResidenceCoverage.lean)
proves the scaled difference interval and two-date endpoint arithmetic;
it does not verify study data, statistical uncertainty or assumptions.

The [exact replay report](../empirical/cmto_later_residence/report.json)
pins both publication PDFs, figure pages and display units. Tests can
also extract both raw chart pages with `pdftotext`, using their date columns.

```sh
python3 -m empirical.cmto_later_residence.replay
python3 -m unittest discover -s empirical/tests -p test_cmto_later_residence.py -v
```

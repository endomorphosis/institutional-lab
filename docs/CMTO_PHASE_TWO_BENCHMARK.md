# CMTO Phase 2: placement and destination responded differently

[Phase 1](CMTO_DESTINATION_BENCHMARK.md) showed a large estimated effect on
where vouchers were used and little estimated effect on whether they were
used. The later Seattle and King County multi-arm trial offers a useful
countercheck: it found sizable estimated changes in overall voucher use as
well, while the strongest destination effect came from the full package.

| Phase 2 assignment | High-opportunity lease | Any voucher lease | Other voucher lease |
| --- | ---: | ---: | ---: |
| Control | 12.5% | 65.8% | 53.3% |
| Information and financial incentives | 21.4% (+8.9 pp) | 89.3% (+23.5 pp) | 67.9% (+14.6 pp) |
| Reduced services | 26.3% (+13.8 pp) | 82.3% (+16.5 pp) | 56.0% (+2.7 pp) |
| Full services | 53.3% (+40.8 pp) | 89.7% (+23.9 pp) | 36.4% (−16.9 pp) |

Source: [Figure 8](https://opportunityinsights.org/wp-content/uploads/2019/08/cmto_paper.pdf#page=100)
and [Appendix Figure 10A](https://opportunityinsights.org/wp-content/uploads/2019/08/cmto_paper.pdf#page=110)
of the CMTO author manuscript. Changes are versus the same Phase 2 control.
Both panels use the full Phase 2 analytic sample of 287 and report control
means plus housing-authority-adjusted treatment effects. Rates are rounded,
not raw counts. Other lease is the residual of the two compatible
unconditional outcomes. The replay preserves the published robust standard
errors for both original effects. It does not assign a standard error to
their difference without the cross-outcome covariance. A voucher not used
before expiry says nothing about moves outside the program.

## What must change under the plug-in rates?

For full services, every joint table matching the displayed control and
treatment margins has **at least 23.9% gaining any voucher lease** and
**at least 6.6% switching from another voucher lease to a lease in a
high-opportunity area**. The first lower bound is the net lease-up gain;
any losses would require more gains. The second follows because only 46.7%
of households could come from the control states other than an ordinary
voucher lease, but full services needs 53.3% in the high-opportunity state.
The sharp ranges for these two cells are 23.9–34.2% and 6.6–53.3%,
respectively. The two minima cannot hold together. Each high-opportunity
lease under treatment comes from one of the three control states. At most 12.5% can come from
households retaining a high-opportunity lease. The rest must come from
another voucher lease or from no voucher lease. Since gains in any lease
include the latter group, gains plus other-to-high switches must total at
least 40.8%. At the minimum 23.9% gain, the switch floor is 16.9%; at the
maximum 34.2% gain, it is 6.6%. The replay constructs a joint table attaining
the floor at every feasible gain. Lean checks the inequality and witnesses.

Information and reduced services have a zero lower bound on the
other-to-high cell; that is not evidence of no switching. The observed
total placement point estimates do not rank the three arms in the same
way as high-opportunity placement. Neither that ranking nor the derived
residuals are pairwise significance tests.

Phase 2 full services changes the high-opportunity lease rate by 40.8
points, versus 37.8 in Phase 1. Estimated any-lease effects differ more:
23.9 points versus 0.5. Phase assignment was not randomized between those
cohorts and times; neither that comparison nor these bounds identifies
why the results differ. The endpoints are sharp **conditional on the
rounded point estimates**, not confidence bounds or observed person-level
transitions.

For the exit model, this gives a second target: one mechanism can change
placement and destination by different amounts, and the two rates need
not transport together across settings.

```sh
python -m empirical.cmto_destination.phase_two
python -m unittest empirical.tests.test_cmto_phase_two
```

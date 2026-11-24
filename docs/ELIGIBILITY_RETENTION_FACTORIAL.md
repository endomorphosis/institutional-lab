# When does a continuation prize buy service?

The [selection bounds](ELIGIBILITY_SELECTION_BOUNDS.md) show why pooled
outcomes need not identify what eligibility does at a fixed roster. This
crossed, two-period experiment supplies the missing cells. It isolates
an incentives mechanism to test before adding it to the
three-jurisdiction model. It does not yet simulate migration, competitive
jurisdictions, elections, or hereditary succession.

## Design

Each incumbent first chooses to idle, provide service, or redirect effort
to a visible but unproductive display. They know the rule and their own
costs but do not see the score shock before choosing. Next period, a
committed rule keeps them only if they are legally eligible and their
score passes. Otherwise the same replacement is used. A passing score
pays the incumbent a private continuation prize only if it produces
renewal. The reported expectations enumerate every point on a common
eight-point uniform grid; there is no Monte Carlo sampling noise.

| First-period action | Capable / costly private cost | Passing chance, service-aligned / gameable | First-period public value |
| --- | ---: | ---: | ---: |
| Idle | 0 / 0 | 2/8 / 2/8 | 0 |
| Service | 1 / 4 | 6/8 / 6/8 | +4 |
| Display | 1.5 / 1.5 | 2/8 / 7/8 | −1 |

Both score rules are committed; only the visibility of display changes.
Incumbents maximize expected private prize minus effort cost. Ties go to
idle, then service, then display. The two starting rosters have capable
shares of 1/4 and 3/4. In each, the same four slots and all eight score
draws are used at both eligibility settings. Screening changes type mix,
not the reward rule, shock, or measured outcomes within a type.
Continuing with a capable incumbent adds 2 units above the replacement's
second-period public value; keeping a costly incumbent subtracts 2.
This continuity effect is kept separate from current public service.
Public value excludes private effort costs and the office prize; these
enter choice, not the stated public-welfare measure.

## Results at a private renewal prize of 6

The ineligible cells all have zero service, display, retention and
incremental public welfare. The table gives the eligible cells, hence
also each within-roster eligibility effect in this assay.

| Score rule, roster | Service | Retained | Current public welfare | Continuity | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Service-aligned, unselected | 1/4 | 3/8 | +1 | 0 | +1 |
| Service-aligned, screened | 3/4 | 5/8 | +3 | +1 | +4 |
| Gameable, unselected | 0 | 7/8 | −1 | −7/8 | −15/8 |
| Gameable, screened | 0 | 7/8 | −1 | +7/8 | −1/8 |

Screening improves the eligible public-welfare result by 3 units under
the service-aligned rule and 7/4 under the gameable rule. The latter
improvement comes entirely from continuity, not better behavior. The
gameable rule renews more often on both rosters, yet makes both worse
relative to ineligibility with the specified parameters.

For a capable incumbent under the gameable rule, the payoff advantages
of service over idle and display over service are, respectively,
`R/2 - 1` and `R/8 - 1/2`. Idle is chosen at `R ≤ 2`, service at
`2 < R ≤ 4`, and display after 4. So increasing the stake in office
can first induce service, then **crowd it out**. When the score is
service-aligned, display cannot beat idle and service persists above 2.

## Verification and limits

[Lean 4](../lean/EligibilityRetention.lean) proves that the policy
maximizes private payoff for all three available actions, and proves the
ineligible result and both capable-incumbent thresholds for integer
prizes. Python evaluates exact rational prizes and verifies the
fractional switches near the boundaries. The
[pinned report](../validation/eligibility_retention/report.json) includes
all factorial cells and the interactions. Replay with
`python -m validation.eligibility_retention.assay`. The tests check the
enumeration against a separate expected-value calculation.

The proof verifies this decision kernel, not model fidelity or empirical
prevalence. The [digital-testing replay](DIGITAL_TESTING_AUDIT_BENCHMARK.md) separately
benchmarks the divergence of an official score from an external measure.
The U.S. governor estimates do not calibrate these costs,
passing probabilities, or continuity values. A richer experiment should
measure how resident exit, estate values, or external review affect the
relative visibility of real service and display, and should allow those
incentives and successor quality to vary separately. A separate
[three-jurisdiction mechanism check](SCORE_EXIT_CAPACITY.md) tests resident
information and receiving capacity with the renewal rule held fixed.

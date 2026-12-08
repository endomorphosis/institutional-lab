# Additional inspections: findings, enforcement and outcomes

[Duflo, Greenstone, Pande and Ryan (2018)](https://doi.org/10.3982/ECTA12876)
randomized 960 high-pollution-potential plants in Gujarat to receive extra
environmental inspections or continue under the regular inspection system.
The extra inspections were randomly targeted within the treatment arm;
the regulator continued discretionary inspections under its existing budget
in both arms. The experiment therefore identifies assignment to that
bundle, not the isolated effect of discretion or of introducing inspections
where none existed. Third-party audit reform was separately randomized
among eligible plants.

This benchmark verifies published cells against the [article PDF](https://bpb-us-w2.wpmucdn.com/campuspress.yale.edu/dist/7/2986/files/2019/06/Econometrica-2018_Value-of-Regulatory-Discretion_Duflo-Greenstone-Ryan-Pande.pdf),
not underlying plant records. It extends the
[monitoring benchmark](AUDIT_MONITORING_BENCHMARK.md) by keeping actual
scrutiny, detected violations, enforcement actions, and an independent
end-line outcome separate. They need not move in proportion.

The separate [Table I risk-set benchmark](GUJARAT_PENALTY_RISK_SETS.md)
tracks coded action counts across rounds, not assignment effects.

## Which outcomes responded?

These are the adjusted assignment effects and reported standard errors
from Table II, not mere differences of rounded arm means. Panels A and C
have 480 plants per arm. The perception panel has 388 control and 403
treatment observations, and the 2010 perceived inspection count is not a
measure of the full sample's actual inspections.

| Outcome | Adjusted effect | SE |
| --- | ---: | ---: |
| Actual annual inspections | +1.71 | 0.11 |
| Recalled 2010 inspections | +0.71 | 0.11 |
| Any reading collected | +21 percentage points | 3.2 pp |
| Any recorded reading above the limit | +22 percentage points | 3.1 pp |
| Citations | +0.200 | 0.037 |
| Closure warnings | +0.077 | 0.027 |
| Closure directions | +0.042 | 0.033 |
| Bank guarantees | +0.0042 | 0.017 |
| Equipment mandates | +0.013 | 0.014 |
| Utility disconnections | +0.0021 | 0.013 |

The penalty results are not evidence of exactly zero effects. To check
whether the increase in citations was bigger than the increase in each
of the four penalty counts, use differences of the adjusted count effects
within the same panel. Although the covariance is not published,
Cauchy–Schwarz gives `SE(a − b) ≤ SE(a) + SE(b)`. The report uses this
upper bound, widens the endpoints by half the last displayed place in
each coefficient and standard error, and uses the upward-rounded normal
critical value 2.50 for four simultaneous comparisons. Under nominal
asymptotic normal inference, with no covariance or independence assumption
between contrasts, the family-wise envelopes are:

| Citations minus | Adjusted effect difference | Simultaneous 95% envelope |
| --- | ---: | ---: |
| Closure directions | +0.1580 | [−0.0250, +0.3410] |
| Bank guarantees | +0.1958 | [+0.05325, +0.33835] |
| Equipment mandates | +0.1870 | [+0.0515, +0.3225] |
| Utility disconnections | +0.1979 | [+0.06535, +0.33045] |

Three contrasts exclude zero simultaneously.
Closure directions exclude zero only in a separate, nominal 95%
comparison. These are differences between treatment effects on counts,
not probabilities of converting a citation into a penalty, and they
neither identify who faced multiple actions nor describe their severity.
An increase in the chance of detecting a violation is likewise not an
increase in true violations.

## Do the two monitoring interventions add up?

Table III B measures 4,168 plant-by-pollutant outcomes with plant-clustered
standard errors. The standardized pollution coefficients are −0.105
(SE 0.0839) for inspection assignment, −0.187 (0.0849) for audit
assignment and +0.286 (0.142) for their interaction. Adding only the
main effects gives −0.292; including the interaction gives a fitted
joint-versus-neither contrast of −0.006. The paper reports a joint-effect
p-value of 0.97 (§3.2); its covariance is unavailable from the cells,
so the report does not reconstruct a joint interval. The corresponding
compliance contrast is +0.0289, versus +0.0654 if the interaction were
ignored. Neither point comparison is proof of equivalence or of any
particular mechanism behind the interaction.

For the society model, these observations constrain a scenario across
multiple endpoints. Avoid tuning enforcement to either inspection
counts or citation counts alone, and do not assume two monitoring
channels have additive effects. Do not copy these coefficients into
political-regime parameters: the intervention, institutional setting,
selection of plants, treatment horizon, and outcome units are specific.
The authors' targeting explanation and structural counterfactuals are
separate from the randomized assignment estimates captured here.

## Reproduce

```sh
python -m empirical.regulatory_discretion.benchmark
python -m empirical.regulatory_discretion.verify_pdf /path/to/article.pdf
python -m unittest empirical.tests.test_regulatory_discretion
```

The first command reproduces the [pinned report](../empirical/regulatory_discretion/report.json).
The second requires Poppler and the PDF whose URL and SHA-256 are pinned in
[published_cells.json](../empirical/regulatory_discretion/published_cells.json).
It checks all 18 rows of Table II and six effect/SE pairs of Table III B.
The [replication package](https://doi.org/10.7910/DVN/TPYSRO) was not
used; the direct data download requires a guestbook response.

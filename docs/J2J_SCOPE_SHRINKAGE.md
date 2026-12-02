# Can partial pooling rescue cross-border stability forecasts?

The [OR–WA J2J holdout](J2J_STABLE_TRANSFER.md) found that estimating
scope-specific stability rates separately improved same-state workplace
switch scores but worsened partner-state scores in both destinations.
That compares two extremes. A less noisy middle ground might help if
the direction of the training correction is right but its size is wrong.

## Observation and score

Use the same pinned Census J2J R2026Q3 **2024** aggregate rows and
chronological split. Fit Q1–Q2 by destination and transition class
(continuous employment or brief nonemployment), either pooling the
two observed scopes or fitting same-state and partner-state separately.
Do not use overlapping all-origin subtotals. The observed binary outcome
is the Census stable-to-stable subset of the relevant switch class, not
post-switch retention. Score aggregate counts per event in Q3 and Q4
separately and together. Classification of a switch is assumed known
at scoring.

For each class, let `p` be the pooled rate and `p+d` the separate
scope rate. A common scope weight `w` across classes gives
`p + w*d`, where 0 is fully pooled and 1 is fully separate.
For a cell of `n` events with `y` stable events, the total Brier
score change is `2*w*d*(n*p-y) + n*w*w*d*d`. Aggregate and divide
by event counts to get `w*(A+w*B)`, where `A` is the initial slope
and `B` is nonnegative curvature. Negative means better than pooled.
For nonzero curvature, positive weights improve exactly when
`w < -A/B`, restricted to `(0,1]`. A zero-curvature row has
unchanged predictions. [Lean 4](../lean/J2JScopeShrinkage.lean) proves
the squared-error expansion and the sign criterion on a common integer
scale. It does not authenticate Census coding or the Python scores.

## Empirical sensitivity

| Partner-state route | Q3: scope weights that improve | Q4: scope weights that improve | Pooled Q3–Q4 best weight, in hindsight |
| --- | ---: | ---: | ---: |
| Into Oregon | None | None | 0% |
| Into Washington | More than 0, below 13.38% | More than 0, below 63.03% | 17.56% |

Cutoffs are rounded here; the [report](../empirical/j2j_scope_shrinkage/report.json)
keeps exact fractions. For Oregon, both initial slopes are positive:
even an arbitrarily small move toward the separate fit worsens the
score. For Washington, the slopes are negative in both quarters even
though full separation worsens both scores. A weight strictly below
the Q3 cutoff improves both Washington quarters if positive. The
pooled-window optimum exceeds that cutoff and therefore fails to
improve Q3 by itself. No common positive weight improves every
partner-state quarter and destination; for same-state switches, every
positive weight up to full separation beats the pooled anchor in
these four destination-quarter rows.

**Use in calibration:** retain scope-specific scoring rather than selecting
a single blend from event-dominated aggregate metrics. These curves
evaluate Q1–Q2 forecasts but the break-even and optimal weights use
Q3–Q4 outcomes. They are retrospective diagnostics, not out-of-sample
validation of a selected weight. These are counts of switches, not
distinct people, household moves, or causal effects of a border or a
regime. One year and two destinations cannot justify a general pooling
rule. No new data or model worlds were run, and no simulation parameters
were fitted or changed.

Reproduce: `python3 -m empirical.j2j_scope_shrinkage.assay`.

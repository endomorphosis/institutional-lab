# Can one modeled shift match three Brazil audit outcomes?

The [Brazil audit covariance replay](BRAZIL_AUDIT_OUTCOME_COVARIANCE.md)
showed that the joint estimate uncertainty changes the precision of
particular contrasts. This follow-up asks what that means for a model
that predicts the **same standardized effect** on all three outcomes.
It uses the existing frozen rounded point vectors and covariance matrices
from the reanalysis of Table 4 of Avis, Ferraz and Finan. No regressions,
new draws, event records or worlds are run.

Let `y` be the crackdown, conviction and legal-action effect estimates
in the pinned order. Each is divided by its own archived outcome standard
deviation. A candidate `c` predicts `(c,c,c)`; equality here does not mean
an equal raw probability change. Evaluate squared discrepancy
`(y − c·1)ᵀ Σ⁻¹ (y − c·1)` under the full covariance and under a diagnostic
that retains variances but drops all covariance. The implementation
checks both matrices for positive definiteness and obtains the quadratic
coefficients through an exact rational factorization of the rounded
inputs. The quadratic has the form `A c² − 2 B c + C`; its best common
effect is `B/A` and its minimum score is `C − B²/A`. Smaller is closer
by the specified metric. The three estimators are alternatives on the
same study, not independent evidence to pool.

## Observational calibration diagnostic

| Estimator | Best common effect, full / diagonal | Minimum discrepancy, full / diagonal | Zero-effect discrepancy, full / diagonal |
| --- | ---: | ---: | ---: |
| TWFE | 0.00530 / 0.02854 | 4.160 / 0.210 | 5.476 / 10.290 |
| CSA | 0.00191 / 0.02686 | 3.271 / 0.141 | 3.761 / 6.433 |
| BJS | 0.00160 / 0.03059 | 9.409 / 0.495 | 9.754 / 16.417 |

Keeping covariance reduces the score of the zero-effect candidate but
increases the best achievable discrepancy on the equal-effect line in
every estimator. In all three, the diagonal metric prefers its fitted
positive common effect to zero; the full metric reverses that comparison
on **those same two candidates**. The diagonal optima have full scores
29.43, 86.79 and 122.48 respectively. That reversal does not make zero
the best full-covariance fit: the smaller full-covariance optimum still
improves on zero. These fitted values and scores use the same data
and do not validate a forward prediction.

[Lean 4](../lean/AuditCommonEffectProfile.lean) proves the cleared
completed-square identity and its lower bound. It does not verify the
covariance, the archive, the factorization in Python, or statistical
inference. The report uses exact fractions of the retained decimal
inputs, not extra precision in the original research. This is not a
formal test of a null, of equal true effects, or of goodness of fit:
no reference distribution or p-value is supplied.

A future model with separately defined outcomes should preserve their
joint uncertainty rather than replace them with one parameter fitted
under coordinate independence. This diagnostic says nothing about
overlap of sanction events, an individual transition probability,
or effects of neomonarchy versus voting. No simulator defaults change.

Reproduce: `python3 -m empirical.brazil_audit_covariance.profile`.
[Exact report](../empirical/brazil_audit_covariance/profile_report.json).

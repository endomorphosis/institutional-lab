# Does a local workplace-switch benchmark transfer across the border?

The [Oregon–Washington J2J benchmark](J2J_WORKPLACE_SWITCHES.md) reports
flows by workplace direction. This follow-up asks two distinct questions:
does the apparent stable-to-stable share survive aligning the mix of
transition classes, and do more specific forecasts score better on later
quarters? Use only the frozen 2024 aggregate rows from Census R2026Q3;
the earlier report verifies the byte hashes of the raw release. This pass
does not re-download or add observations.

## Define comparable events

At each destination, compare switches from a job in the same state to
switches from a job in the other state in this pair. The published
all-origin subtotal overlaps both rows and does not enter either fit or
score. In the [Census schema](https://lehd.ces.census.gov/data/schema/V4.14.0/lehd_public_use_schema.html),
`EES` is the stable-to-stable subset of `EE` (continuous employment);
`AQHireS` is the corresponding subset of `AQHire` (brief nonemployment).
Neither subset is added again to its denominator. “Stable” is the
source's classification of both jobs, not an in-survey prediction of
retention after the switch.

For the full-year **description**, first use the observed continuous
versus brief-nonemployment mix within each route. Then apply the same-state
mix to the partner-state rates, within each destination. The difference
between the raw and reweighted partner rate is the composition term at
partner rates; the remaining gap compares class-specific rates using
same-state weights. This is one specified standardization, not a causal
decomposition or a unique credit assignment.

| Destination | Same-state stable share | Partner-state share | Partner at same-state mix | Raw gap | At same mix |
| --- | ---: | ---: | ---: | ---: | ---: |
| Oregon | 57.20% | 57.97% | 57.82% | +0.77 pp | +0.62 pp |
| Washington | 58.23% | 60.37% | 60.45% | +2.14 pp | +2.22 pp |

In Oregon the partner rate is higher for continuous switches (60.49%
versus 58.79%), but lower for brief gaps (52.60% versus 54.09%).
Consequently the positive standardized Oregon gap is specific to the
chosen weights; it need not be positive under every common mix.
[Lean 4](../lean/J2JClassMix.lean) verifies the denominator-cleared
mix shift, the envelope between class gaps, and opposite-sign endpoint
witnesses. It does not verify source coding or the fitted scores.

## Holdout: more detail does not necessarily transfer

Fit on Q1–Q2, score on Q3 and Q4 separately and together, without refitting.
Three nested forecasts condition on destination only, destination plus
transition class, and all those plus route scope. Compare on the same
reported events using ordinary binary Brier loss, `(p-y)^2`, with each
event equally weighted within its scoring cell. Conditioning on transition
class presumes it is available at scoring; this is not prediction of a
future switch or of employment after a known residential move.

| Q3–Q4 destination and origin scope | Events | Destination minus class Brier | Class minus class+scope Brier |
| --- | ---: | ---: | ---: |
| Oregon, same state | 147,960 | −0.000456 | +0.000084 |
| Oregon, partner state | 10,967 | −0.000165 | −0.001758 |
| Washington, same state | 250,249 | +0.000031 | +0.000022 |
| Washington, partner state | 11,572 | +0.000030 | −0.000608 |

Positive means the more detailed forecast improved. The addition of
scope improves the same-state score but worsens the partner-state score
in **both** destinations and **both** held-out quarters. The large
same-state event counts and small local improvements are not a reason
to omit the partner-state scores. Adding transition class alone fares
worse in all four groups in Q3 and better in all four in Q4. That is a
warning against a blanket modeling rule, not a formal significance test.

These are aggregate switches in one year, not distinct people or
independent repeated observations. This retrospective chronological
split does not establish why rates changed, a durable prediction
advantage, a household's ability to exit, or effects of an institution.
No regime is ranked, no defaults changed and no worlds ran. For a
workplace portability layer, report scoring by route and class rather
than assuming that fitting more detailed rates calibrates sparse routes.

Offline [receipt](../empirical/j2j_stable_transfer/report.json):
`python3 -m empirical.j2j_stable_transfer.assay`.

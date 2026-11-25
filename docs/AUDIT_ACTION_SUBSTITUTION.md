# Deterring the observed violation can move it elsewhere

The [two-audit experiment](DUAL_AUDIT_SIGNALS.md) changed the rule for
combining reports about one deviation. This follow-up instead lets the
officeholder switch between two deviations. It compares policies that
target the original action, optimize an average, or deter every feasible
deviation, holding the penalty and limit on wrongful charges fixed.

## Model

An officeholder chooses compliance, a visible deviation with private
gain 3, or a quieter deviation with gain 1.5. A reviewer sees a single
signal from the action-dependent distribution below and commits to a
charge probability for each signal. A charge costs 10. The officeholder
knows the rule and chooses the action with the greatest expected payoff.
Compliance is normalized to zero separately under each rule, so charges
on compliant actors are included when calculating both deviation gains.

| Action | Ordinary | Visible marker | Quiet marker |
| --- | ---: | ---: | ---: |
| Compliance | 80% | 10% | 10% |
| Visible deviation | 20% | 70% | 10% |
| Quiet deviation | 55% | 10% | 35% |

If charge probabilities for the three columns are x, y, z, the chance
of charging compliance is (8x+y+z)/10. The visible and quiet deviation
margins are 3+6x−6y and 1.5+2.5x−2.5z, respectively. Charging on the
ordinary signal increases both margins and consumes the budget, so one
can set x=0. These signal names and probabilities are synthetic; a
marker is not conclusive evidence of a violation.

## What happens with a 15% wrongful-charge cap?

| Objective | Charge probabilities (x, y, z) | Visible margin | Quiet margin | Unique best response |
| --- | --- | ---: | ---: | --- |
| No charges | (0, 0, 0) | +3 | +1.5 | Visible deviation |
| Deter only the original deviation | (0, 1, 0) | −3 | +1.5 | Quiet deviation |
| Minimize the equally weighted mean margin | (0, 1, 1/2) | −3 | +1/4 | Quiet deviation |
| Minimize the worst margin, deterministic | (0, 1, 0) | −3 | +1.5 | Quiet deviation |
| Minimize the worst margin, randomized | (0, 21/34, 15/17) | −12/17 | −12/17 | Compliance |

The average-optimal rule gives more weight to the marker with the larger
effect per unit of the cap. Its average margin is −11/8, well below zero,
but the actor is not drawn from that fixed mix. It chooses the positive
margin. The worst-deviation rule balances the two incentives and deters
both with the same 15% cap. For any rule at that cap, five times the
visible margin plus twelve times the quiet margin is at least −12.
Thus at least one margin is at least −12/17. The balanced rule attains
equality; the result is not just a sampled candidate.

## Sharp thresholds and scope

Under a randomized rule, making both margins nonpositive requires
y≥0.5 and z≥0.6 even with x=0. Exactly 11% suffices for weak deterrence
with both deviations tied with compliance; any rational cap strictly
above 11% permits both margins to be strictly negative. A deterministic
rule must charge on both markers to deter both and therefore requires
at least 20%. These are thresholds in this model, not proposed legal
standards or evidence that randomly charging people is desirable.
Risk neutrality, full commitment, fixed gains, known conditional laws
and two exhaustive deviations are all substantial assumptions.

The measurement implication is to record outcomes by feasible action
and hold the baseline cohort fixed. A drop in the originally measured
violation is not sufficient to establish a drop in all misconduct.
The [Gujarat benchmark](REGULATORY_DISCRETION_BENCHMARK.md) separates
detection and sanctions empirically but does not estimate substitution
across these actions. No empirical effect or regime ranking is inferred.

[Lean](../lean/AuditActionSubstitution.lean) checks the sharp rational
budget thresholds, the mean and worst-margin bounds with witnesses,
and the deterministic budget requirement. The Python assay solves
the piecewise-linear objective by exact vertex enumeration. Tests
independently enumerate policies on a grid including the exact point
and check the continuous frontier formula at more than 200 caps.

Replay: `python -m validation.audit_action_substitution.assay`.
[Exact cases](../validation/audit_action_substitution/report.json).

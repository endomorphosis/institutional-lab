# Audit evidence and the incentive to comply

This one-decision control separates coverage from evidence quality. It is
not a new term in the population engine. The earlier
[audit benchmark](AUDIT_MONITORING_BENCHMARK.md) records a bundled field
intervention, not the conditional signal rates needed by this control.
[Credible enforcement](CREDIBLE_ENFORCEMENT_FORMAL_SCOPE.md) instead starts
with an executor who observes the action and then chooses whether to act.

## Assumptions and result

An officeholder chooses comply or misconduct. Let G be the immediate
gain from misconduct after any fixed exit-related difference in payoff.
Audit coverage a is the same under either action. An audit generates
a binary flag with probability t given misconduct or f given compliance.
An unaudited case cannot be charged through this mechanism. Conditional
on an audit, a publicly precommitted deterministic policy makes a
binary charge decision on each of flag and no flag. The cash penalty L
is fixed and nonnegative, the target is risk-neutral, and implementation
of the decision is assumed. No inference from raw case prevalence is
required, because t and f are specified by action.

With flag-only penalties, expected charges under misconduct and
compliance are aLt and aLf, respectively. The resulting deviation
margin is G − aL(t − f). Negative means compliance is strictly
preferred, zero is indifference, and positive favors misconduct.
Wrongful charges reduce deterrence because they lower the payoff to
compliance, not because each of them lets one misdeed pass unnoticed.

The four possible rules have conditional sanction probability
differences 0, t − f, f − t, and 0. Thus the best feasible deviation
margin **within these four rules and absent other constraints** is
G − aL|t − f|. This is an incentive bound, not endorsement of
punishing on no flag, and does not account for the level of harm to
compliant people. Legal protections, false-charge limits or no ability
to commit can remove the mathematical optimum.

| Coverage | Flag if misconduct | Flag if compliant | Margin with flag-only rule |
| ---: | ---: | ---: | ---: |
| 50% | 80% | 10% | −1.5 |
| 50% | 80% | 50% | +0.5 |
| 100% | 80% | 80% | +2 |
| 50% | 10% | 80% | +5.5 |

All rows use G=2 and L=10. The first two hold exit, coverage, sanction
size and true-positive rate constant, but flip the sign. In the third
row the two signal distributions are identical, so **every** rule
leaves the deviation margin at +2 despite universal auditing. In the
fourth row the fixed flag-only rule makes misconduct even more
attractive than no audit. Flipping the rule in that synthetic reversed
signal example yields −1.5; this simply illustrates that the label
of a signal does not determine how informative it is.

## Verification and use

Lean proves the four-rule differential ceiling, exact attainment, the
strict threshold over those rules, the equal-rate no-deterrence result,
and the backwards-flag witness condition. Its integer expression
multiplies the expected payoff by a positive common denominator.
If rates are represented by integer numerators over D, use
coverage numerator for a, conditional rate numerators for t and f,
and D² for the denominator; scale cash payoffs to the same units.
Lean arithmetic already covers signed G and does not verify an
endogenous executor, legal constraints, or empirical parameter values.
The Python reference checks probability domains and is tested against
an independent two-draw outcome enumerator and the Lean examples.
Run `python -m empirical.audit_monitoring.signal_discipline` for the cases.

To compare constitutional rules, hold exit opportunities fixed and
run the same signal matrix under each regime before varying coverage.
Record false charges and actual consequences separately from flags.
For an empirical implementation, validating flags against independent
evidence or random verification is needed before assigning t or f;
the observed fraction of audits with findings is neither rate.
This control does not itself estimate error rates, deterrence in the
field, welfare effects, or a ranking of regimes.

The [two-channel follow-up](DUAL_AUDIT_SIGNALS.md) compares how different
rules combine signals on the same case when their errors can overlap.

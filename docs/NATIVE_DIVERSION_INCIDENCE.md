# Who bears the cost of a one-shot diversion?

The [placement experiment](NATIVE_DIVERSION_PLACEMENT.md) tracked the
focal incumbent. This follow-up replays its **same 72 contexts and 288
arms** and fixes the entire cohort of people alive before tick one.
It separates the first settlement's directly observed payments from
downstream food, consumption and survival. It does not change simulator
behavior or select new seeds.

## First-stage incidence

In all 144 request/control pairs, the focal bank paid exactly one extra
unit to the incumbent at the first settlement. No other first-settlement
focal-bank payment changed. Thus downstream losses aren't an immediate
cancellation of a resident rebate or title dividend under this fixed
cap-five fixture. The opening roster, incumbent and pre-settlement
digest match across all four arms of each context.

## The incumbent and the opening population disagree

All numbers are signed request-minus-control contrasts. “Meals” counts
food units actually eaten, not discrete meals. The interaction
subtracts the closed contrast from the open one. The cohort is fixed by
opening residence, even if people later migrate or die. The incumbent is
excluded from both other-person groups.

| Cohort | Terminal food, closed | Terminal food, open | Terminal food, interaction | Cumulative meals, interaction | Terminal survivors, interaction |
|---|---:|---:|---:|---:|---:|
| Incumbent | +36 | +60 | +24 | +12 | +1 |
| Other initial focal residents | −56 | −44 | +12 | +36 | +6 |
| Initially elsewhere | −14 | −227 | −213 | −36 | +1 |
| All opening people | −34 | −211 | −177 | +12 | +8 |

The −177 is concentrated: one seed/placement/site contributes −159 over
the two environments. Dropping those two rows as a post-hoc diagnostic
leaves −18, not a new primary estimate. Across contexts the whole-cohort
food interaction is negative in 24, zero in 32, and positive in 16.
There are 238 negative, 1,690 zero, and 232 positive person-by-context
food interactions. These are repeated synthetic paths, not independent
people or estimates of uncertainty. The +8 survivors is the difference
between two paired contrasts, not eight uniquely attributable lives.

More meals and more survivors alongside less terminal food make a
single welfare ranking unjustified. Terminal stock is zero for a
deceased person; excluding deaths or reclassifying by final residence
would change the estimand. Later entrants are excluded from the opening
cohort; their terminal headcount and food were separately unchanged
within all pairs, which does not assert they consumed the same amount.
The experiment measures **downstream incidence within the simulation**,
not empirical spillovers or a causal ranking of governance regimes.

The [pinned report](../validation/native_diversion_incidence/report.json)
retains matched incidence by context. For every opening person, net
stock changes from final native observations telescope to the actual
terminal balance, and measured meals equal the native per-person meal
accounting. Every incumbent contrast also reproduces the separate
[stock observer](NATIVE_INCUMBENT_STOCK.md).

Lean checks the [cohort accounting implication](../lean/OpenEndpoints.lean):
if an incumbent gains stock while the entire opening cohort loses stock,
other members must lose more than the incumbent gained. The numerical
witness checks the table’s arithmetic, not simulator dynamics.

Replay: `python -m validation.native_diversion_incidence.assay`.
Independent check: `python -m validation.native_diversion_incidence.independent_review`.

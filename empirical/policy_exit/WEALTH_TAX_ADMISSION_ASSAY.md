# Admission engine to annual outflow: matched synthetic assay

[The earlier design check](WEALTH_TAX_DESIGN.md) applied Equation 4's
arithmetic to constructed cells. Here the cells **come from realized
moves** made under the existing `joint_admission_policy.compare`
serial-priority admission engine, using its fixed-order assignment
result only. No random-order payoff or frontier result enters the
observer. This is an assay of a small existing allocation engine, not
the integrated society simulator or a calibration of Sweden.

## Paired inputs

Each group/year cell resets five persons to identical initial sites:
four start in O and one in C. O is the study-shaped domestic boundary;
B and C are outside it. Each synthetic calendar year has two ordered
phases and fixed start, interior and closing snapshots. The year labels
2005–2008 locate pre/post indicators for the arithmetic. They do not
convert any simulator step to a historical calendar observation.
Groups and annual starting risk sets are assigned, never inferred
from simulated assets. Separate matched resets are not a longitudinal
simulation of the same residents across consecutive years.

Exact synthetic log net-of-tax inputs are −.008 for controls in all years
and −.012 / −.007 for treated before / after the synthetic 2007 reform.
The values are given directly as log inputs, not raw tax fractions. The
imposed request rule is: both policy-sensitive origins apply to C only
when the current input is strictly less than −.010. This is not a fitted
preference model or a mechanism inferred from Sweden. Neither the
threshold nor the quotas were set to match the published coefficient.

In phase 1 the routine resident applies to B, which has one slot.
The closed arm offers zero C admissions; the open arm offers one.
The two policy-sensitive applicants, when active, compete for that seat
under a fixed order. In phase 2 the routine resident returns to O and
the C starter also applies to O. O offers two new admissions. Other
inputs, priority, initial state and rule are identical in the paired arms.
These are exogenous **new-admission quotas for each phase**, not total
occupancy caps, dynamic capacity or housing stocks. “Denial” here means
an applicant remains unassigned after that phase, not an estimate of
unobserved preferences, nonapplications or actual barriers.

## Ledgers, endpoints and fitted toy contrast

The report retains applications, committed moves, denials and snapshots.
Replaying only accepted moves must recover both interior and end sites.
A second check equates endpoint out-movers with distinct start residents
who left O minus those who returned to O by close. An overseas starter
moving to O is not in the gross-outflow denominator. The routine resident's
departure counts in the event ledger, but its return cancels in the study-
shaped annual endpoint. All group-year denominators equal four.

For each arm, the [exact design](WEALTH_TAX_DESIGN.md) is run on the
observed group-year annual cells, with equal toy cell weights and the
prescribed group/post controls. Both have first stage 1/200. The closed
arm has zero reduced form and slope even though policy-sensitive
applications and denials change. The open arm has one of four domestic
starters end outside O in treated pre years and none in treated post
years; reduced form −1/4 and slope **−50**. The discrete sample is very
small, and this synthetic magnitude is not compared to the Swedish
estimate as an error or external fit. The mechanism uses a supplied
demand threshold and a supplied quota, not factual institutional
admissibility or an effective estimate of latent exit.

Run `python3 -m empirical.policy_exit.wealth_tax_admission_assay` to reproduce
the aggregate and synthetic-path receipt. The predecessor design receipt
is hash-pinned. See [WEALTH_TAX_TARGET.md](WEALTH_TAX_TARGET.md) for the
actual target's typed matching requirements; this assay does not satisfy
them and makes no claim about net fiscal effects, ruler incentives or
owner discipline.

See [the fallback routing extension](WEALTH_TAX_ROUTING_ASSAY.md) for an
allocation replay that separates destination switching from aggregate outflow.

# An active comparator for the same finite food budget

More movement under assistance does not establish that relocation readiness was
the best use of the food. This addition compares the existing readiness rule
with one specific alternative allocation rule, using the same 120-unit outside
escrow, at most 20 units released at the same point in each tick, and the same
initial integrated world. It is a feasible model comparator, not an estimate of
the optimal opportunity cost or a claim about social welfare.

Run `python3 -m institutional_lab.budget_allocation_comparator`. Four twelve-tick
pairs retain the inherited abundant/constrained environments, seeds 0 and 1,
and fixed initial regime placement. Existing simulator defaults and earlier
reports remain unchanged.

## What differs

The **readiness** arm uses the prior rule unchanged: ascending-PID private
arrival-plus-adult-transport top-ups, followed by rotating-site public treasury
top-ups with any remaining allowance.

The **lowest-private-stock** arm gives each available unit to the living person
with the lowest current private food stock, breaking ties by PID. The stock is
updated after each unit before choosing the next recipient. Every released unit
goes to a person; there is no public-bank top-up, household relocation condition,
adult transport allowance or target destination. Dependents are eligible as
individual stock holders, not according to an estimated household need scale.

The recipient receives ordinary private food under the actual engine rules.
This is not forced consumption, an immediate meal, a guarantee of nutritional
benefit, or a ban on migration. Grants arrive before migration but after the
current tick's consumption phase, so they cannot improve that already-completed
meal. Later consumption, saving, migration, taxation, deaths and inheritance
follow the unchanged engine. Extra private stock can itself enable later
movement; this is not a movement-isolated treatment.

The alternative is therefore called an allocation comparator, not a nutritional
treatment with a proven dose-response. Lowest stock is a declared targeting
rule, not measured hunger, utility, physiological need or an optimal policy.

## Matched resources and timing

Each arm has its own identical finite outside escrow. Both exact journals debit
that escrow and credit only named food accounts. No refill, borrowing or free
production occurs. Combined world-plus-escrow conservation is checked every tick,
and released food alone increments the world conservation baseline.

All four retained pairs release exactly 20 units at ticks 1–6 and zero at ticks
7–12. Both arms thus spend exactly 120 units with identical release dates and
zero unused balance. Matching is checked from actual releases, not presumed from
the common cap. A high-budget one-tick control retains 980 of 1,000 units unused;
a zero-budget control reproduces identical ordinary outcomes across the rules.
If a general run loses all living recipients, the private-stock rule retains its
escrow instead of granting food to nonexistent people. The output explicitly
reports whether release schedules match, so equal-dose interpretation must not
be extended automatically to other scenarios.

The resource opportunity cost considered here is the alternative use of the
same food at the same release dates. Neither arm finances that food internally,
and the model omits its cost to the outside source, administrative cost and other
possible allocation rules. Unspent private/public balances are not counted as
consumed meals or as demonstrated welfare gains.

## Retained alternative-minus-readiness outcomes

| Environment / seed | Person-moves | Founder meals | Surviving founders | All-person meals | Final living people |
|---|---:|---:|---:|---:|---:|
| abundant / 0 | -5 | +12 | +1 | -16 | -1 |
| abundant / 1 | -3 | -6 | -2 | +16 | -3 |
| constrained / 0 | 0 | +2 | +2 | +23 | +4 |
| constrained / 1 | +4 | +12 | 0 | +51 | +1 |

The same-resource alternative does not uniformly dominate readiness on these
outcomes. In abundant seed 0 it improves fixed-founder meals and survival while
reducing all-person meals; in abundant seed 1 it does the reverse for meals and
reduces founder survival. In constrained seed 1 it also increases movement,
despite having no transport-specific allocation. These are seeded model results,
not an inferred welfare ordering or proof of a migration channel.

Fixed-founder outcomes retain the original cohort even after death, count actual
meals including death ticks, and use the same twelve-tick horizon. Survivor-selected
rates and exposed-person rates remain separate. Later entrants are not assumed
matched across arms; all-person totals combine changing population and per-person
outcomes. Person-moves count events, not unique migrants.

## Endogenous paths and verification

Both worlds are deep clones of one initialized world; the comparator changes only
the release-rule dispatch. All named RNG streams begin independently at identical
states. Closing streams diverge at tick 2 in every retained pair. Continuous RNG
pairing does not provide common individual shocks after histories diverge.
Grant-induced actual private stock changes can enter later migration score
observations. Current historical score rows are not rewritten by the grant.

Tests verify exact unit-by-unit lowest-stock allocation and PID ties, exhausted
and unused balances, zero-dose identity, matched retained release schedules,
source/recipient accounting, full report reproduction and exact parity between
the readiness arm and its previous retained run. Every tick checks conservation.

The comparison does not isolate a natural direct or indirect effect of migration,
estimate empirical nutrition, identify the optimal use of assistance or establish
institutional superiority. It answers a narrower question: how these two explicit
allocation rules perform on the same externally supplied resource and timing in
four persistent model trajectories.

## Fresh-seed replication

[The frozen-policy validation panel](BUDGET_SEED_VALIDATION.md) retains eight new deterministic seeds per environment, all paired outcomes and sign/tie counts. It preserves this development report unchanged and separates repeatable mobility from mixed fixed-founder survival.

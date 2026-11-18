# Joint integer household and resident-slot controls

## Gap and declared constraints

The household-only template can miss its fractional resident-slot target: the
retained 1,000-household allocation has 2,412 slots versus an expected 2,455.63.
`institutional_lab.controlled_households.allocate(profile, households, resident_slots)`
adds a bounded, exact two-control alternative. It uses the same observed PUMS
joint, not independently synthesized type, size and income marginals.

The admissible household-size counts are deliberately restricted: each of the
20 size counts must be either the floor or ceiling of its source-proportional
quota. Integral quotas cannot change. Within this **size quota box**, the method
requires both the exact household total and exact resident-slot total and minimizes
the sum of absolute size-count quota errors. Equal objectives choose the
lexicographically smallest tuple of sizes rounded upward.

This is not a global optimizer over arbitrary household populations. A requested
pair of totals can be impossible inside the box but possible outside it. For
example, source size weights (8,1,1) and 10 households have exact size quotas
(8,1,1), hence only 13 slots in the box. The supported allocation (7,2,1) has 14
slots but violates the box. The result reports `feasible_within_size_quota_box`
and every reachable resident-slot total. Infeasibility returns `cells: null` and
`diagnostics: null`, not a silently relaxed template. Reachable totals can have
holes; minimum and maximum alone are not used to decide feasibility.

## Solver and conditional joint allocation

Let q_s be the exact household quota for size s. Start with all floors. For each
nonintegral q_s, rounding upward adds one household, s slots, and changes L1 error
by 1 − 2 fractional_part(q_s). A dynamic program over the number of upward choices
and added slots finds the best objective and tie tuple for each reachable total.
There are only 20 sizes and at most 210 added slots, so the state space is bounded
independently of the requested population size. Fraction arithmetic avoids
floating-point comparisons in objectives and ties.

Once each size count is fixed, Hamilton largest-remainder allocation distributes
that count among the observed type/income cells **conditional on that size**.
Canonical source ordering breaks ties. No source-zero cell becomes positive.
The two totals reconcile exactly. Conditional cell quotas have error below one,
but errors against the original, unconditioned joint quotas need not: a regression
fixture has original-cell error 1.01 households. Both errors and original-joint
TV are reported rather than inheriting an inappropriate global quota guarantee.

This second stage is not jointly optimized with the first. Type and income
marginals can move; their actual counts and original expected quotas are retained.
No claim is made to minimize global joint TV, fit every margin, preserve template
IDs across sizes, or provide a household formation process.

## Retained empirical-input diagnostic

The four resident-slot targets are chosen in advance by rounding each same-source
expected slot total to the nearest integer, half upward. They are **not** an
independent ACS person-population control from another universe. The source remains
the integrity-verified 2024 occupied-housing joint; no raw microdata are re-extracted.

| Households | Household-only slots | Controlled slots | Original-joint TV: household-only → controlled |
|---:|---:|---:|---:|
| 30 | 63 | 74 | 0.351815 → 0.386226 |
| 100 | 228 | 246 | 0.139638 → 0.152841 |
| 1,000 | 2,412 | 2,456 | 0.022252 → 0.023351 |
| 10,000 | 24,508 | 24,556 | 0.003149 → 0.003251 |

All four declared control pairs are feasible within their size quota boxes.
Matching the additional resident-slot control costs some joint-distribution fit
in every retained case; neither method is silently declared universally better.
The complete controlled 1,000-household template, all reachable totals, exact
objectives and conditional/marginal diagnostics are retained in
`validation/controlled_households/report.json`. Earlier reports are unchanged.

## Reproduction, verification and limits

Run `python3 -m empirical.v21.controlled_households`. Tests independently enumerate
small quota boxes, including every feasible total, L1 optimum and tie tuple; cover
infeasible boxes, holes, source support, exact total controls, conditional versus
original-cell error, row order, empty cases, invalid inputs and retained reproduction.
The DP is tested software with an explicit mathematical construction, not a
machine-checked refinement proof.

The outputs are synthetic integer household descriptors. Reported sizes and
income bins do not identify occupants, age, kinship, wages, wealth, labor states,
group-quarters residents or behavioral dynamics. No survey uncertainty, causal
institutional result or calibrated integrated-person population is inferred.
This remains an opt-in finite-composition input, not an engine default change.

# v0.4 results: resource pressure, inherited behavior and institutional copying

## Bottom line

The implemented neo-monarchy approximation does **not** exhibit a universal
advantage in these tests. Resident-vote sites retain more people in the measured
non-scarce main-factorial cells. But the experiments also contradict the shortcut
that fair/cooperative behavior must win: profitable private extraction strongly
favors the abstract defection allele, and pure defectors can be highly viable.
Scarcity overwhelms all three mechanisms in the main panel and cannot rank them.
These are model results, not historical evidence or a general ESS theorem.

All results below use the final randomized-owner initialization. Ownership is not
tied to the first two cultural strategies; the initially appointed delegate is a
nonowner when possible. Exact engine/runner/output hashes are recorded in
`examples/stress_v04_provenance.json`. Earlier development outputs were overwritten
and are not the results reported here.

## Completed experiments

| Panel | World runs | Independent design |
|---|---:|---|
| 48-cell main factorial | 4,320 | 30 seed blocks/cell, 3 cyclic assignments/block |
| Bidirectional allele challenges | 5,184 | 36 seeds/cell, every founder position used once |
| Institutional challenges | 6,480 | 30 seed blocks/cell, all 3 challenger positions |
| Pure C/D viability controls | 2,160 | 30 seeds/cell |
| Prespecified subtotal | 18,144 | All 30 ticks; all resource balances checked |
| Post-hoc accountability=0.5 coverage | 2,160 | 24 cells ×30 seeds ×3 assignments |
| **Total** | **20,304** | Source hashes match in all panels |

## Resource and institutional outcomes

Each society begins with 12 founders. The table averages all 16 prespecified
pressure combinations within each ecology, retaining extinct sites and assigning
outcomes to their **initial** regime. It is a descriptive marginal comparison,
not a claim that every environment or political mechanism is represented.

| Ecology | Initial mechanism | Final population/site | Mean nutrition fraction | Mean biomass-limited actions |
|---|---|---:|---:|---:|
| Abundant | Neo-monarchy | 7.13 | 0.828 | 0 |
| Abundant | Resident vote | 18.58 | 0.927 | 0 |
| Abundant | Hereditary | 14.58 | 0.900 | 0 |
| Constrained | Neo-monarchy | 3.25 | 0.810 | 18.24 |
| Constrained | Resident vote | 4.99 | 0.886 | 40.15 |
| Constrained | Hereditary | 3.98 | 0.866 | 35.79 |
| Scarce | All three | 0 | 0.572–0.581 | 42.46–44.05 |

Nutrition fraction is cumulative food consumed / maintenance demand, not utility
or total production. More limited actions can accompany a larger surviving
population, so that column is not itself a ranking of efficiency. It verifies
that physical limits actually bind. Abundant worlds have no extraction shortfall;
constrained and scarce worlds do. In the scarce main panel every site is extinct
by tick 30: this is a severe survival floor, not special evidence against one regime.

Population differences, alternative minus neo-monarchy, using seed-block paired
means after marginalizing over the 16 cells:

- Abundant resident vote: **+11.45**, approximate t95 **[10.82, 12.07]**.
- Abundant hereditary: **+7.45**, **[6.85, 8.05]**.
- Constrained resident vote: **+1.74**, **[1.45, 2.03]**.
- Constrained hereditary: **+0.73**, **[0.52, 0.94]**.
- Scarce: **0** for both contrasts, because all populations vanished.

These intervals concern synthetic seed variation only, with no multiple-comparison
correction. The detailed 48-cell tables retain interactions and null results.

## Private extraction pressure changes the result's mechanism

The treatment is **private foraging yield**, not a purely psychological temptation
parameter. Cooperative gross extraction is four units; private yield is one or
five, capped by actual biomass. Thus high private yield changes material returns.

| Ecology | Private yield | Neo population | Resident-vote population | Hereditary population |
|---|---:|---:|---:|---:|
| Abundant | 1 | 0.17 | 2.80 | 1.02 |
| Abundant | 5 | 14.09 | 34.36 | 28.14 |
| Constrained | 1 | 0.20 | 1.04 | 0.47 |
| Constrained | 5 | 6.30 | 8.94 | 7.48 |

Cooperation rates fall when private extraction becomes attractive, even as more
people survive. In abundant pure-strategy controls, all-D with yield five finishes
with mean total population **130.26** from 36 founders and **0/180** world extinctions.
All-D with yield one has **180/180** extinctions. All-C averages **48.17** people,
with **52/180** extinctions under the pooled regime/accountability controls. This
rules out structural impossibility of defector reproduction at the high-yield
setting; it does not establish that real-world exploitation increases prosperity.

## Accountability is not a guaranteed population improvement

In the abundant, private-yield-five, genetic-expression-0.5, exit-0.1 corner,
raising accountability from zero to one changes neo-monarchy population from
**15.34 to 14.33**, while nutrition fraction changes **0.893 to 0.898**. The paired
population difference is **−1.01**, t95 **[−4.89, 2.87]**: inconclusive. This illustrates
why monitoring/discipline and welfare/population objectives must not be conflated.
Institutional copying responds to recent per-person nutrition, not total
population or a theorem-proven social welfare function.

## Post-hoc partial-accountability mechanism coverage

The main accountability endpoints do not exercise detection of profitable diversion:
zero never detects it, while one deters it under the assumed risk-neutral rule.
A separately labeled **post-hoc** slice adds accountability 0.5 in every one of the
24 remaining-factor cells, without changing the engine or choosing favorable outcomes.
It contains 2,160 additional worlds, not part of the prespecified 18,144.

| Ecology | Initial mechanism | Mean final population | Detected diversions across720 site-runs | Total controller turnovers |
|---|---|---:|---:|---:|
| Abundant | Neo-monarchy | 7.23 | 7,471 | 10,199 |
| Abundant | Resident vote | 18.18 | 8,658 | 13,109 |
| Abundant | Hereditary | 14.14 | 8,500 | 3,153 |
| Constrained | Neo-monarchy | 3.20 | 7,246 | 9,831 |
| Constrained | Resident vote | 4.80 | 8,083 | 11,568 |
| Constrained | Hereditary | 4.02 | 7,937 | 3,163 |

Detected diversion and turnover mechanisms now actually occur. Turnover counts
include death/succession and institutional adoption, not only accountability removal;
they cannot independently identify removal's causal benefit. The partial-accountability
slice does not reverse the broad population ordering. Scarcity again leaves almost
no population (one surviving neo-monarchy resident across720 site-runs, zero in the
other two initial-mechanism categories).

## Individual inherited-allele challenges

These are abstract inherited action bits, not ethnic traits or empirical human
genes. Mating is local and exit disabled, so the lineage cannot leave its founder's
group. Report focal-group outcomes separately from whole-world outcomes.

For abundant environments, private yield five and accountability one (108 runs per
row, pooling the three homogeneous regimes over 36 seeds):

| Rare allele | Expression | Group extinct | Allele lost | Mixed | Allele fixed in focal group |
|---|---:|---:|---:|---:|---:|
| Defection bit among cooperation bits | 0, neutral marker | 42 | 34 | 31 | 1 |
| Defection bit among cooperation bits | 1, expressed | 18 | 19 | 40 | 31 |
| Cooperation bit among defection bits | 0, neutral marker | 0 | 40 | 67 | 1 |
| Cooperation bit among defection bits | 1, expressed | 3 | 105 | 0 | 0 |

The corresponding expressed cooperation allele also has zero surviving carriers
in the constrained/high-yield/accountability-one panel. These outcomes are not
consistent with inevitable selection for cooperation in this model. Global
fixation may additionally reflect extinction of disconnected resident groups,
not invasion into them. Across all 5,184 allele runs, focal-group outcomes were
3,544 extinctions, 970 allele losses, 446 mixed states and 224 fixations.

## Groups and institutions

There were **5,827 actual paid institutional adoption events** across 6,480
institutional-challenge worlds. Final outcomes were 1,885 mixed-rule worlds,
1,643 with the challenger absent, 791 where the challenger rule occupied all
surviving sites, and 2,161 world extinctions. The latter two outcomes must not be
conflated: dominance can result from rival extinction, not successful copying.

For neo-monarchy challengers specifically, it occupied all surviving sites in
30/720 abundant and 63/720 constrained trials; its rule was absent in 468/720 and
407/720 respectively. These are one-among-three finite challenges, not rare-mutant
ESS tests. Group persistence and founder reproductive success are measured;
independent biological group fission is not implemented. Institutional transmission
is a stipulated cultural copying mechanism. No social-level ESS is certified.

## What this tests about neo-monarchy, and what it leaves open

The implemented owner-voting/removable-executive mechanism fails to dominate these
matched alternatives. It is a conditional counterexample to a universal superiority
claim **inside this model**, not a disproof of every possible neo-monarchic design.
The finite proposal menu, owner objective, demographic rules, monitoring technology,
private extraction productivity and institutional copying criterion all matter.
Endogenous markets for shares/land, long-run executive learning, contractual
commitment, conflict, group fission and broader strategy spaces remain open.

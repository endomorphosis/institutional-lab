# v0.6 strategic-society pilot results

## What changed, and what the experiment establishes

The completed study contains **1,692 world executions**, twelve independent seed
blocks, three ecologies and 30 ticks. Its added decisions have observable physical
consequences: agents consider forgone work, institutions approve funded actions,
soldiers can refuse, agreements lock/return/forfeit real food, and credit moves
existing food rather than creating it. Learning and stipulated ideological
preferences affect decisions, but neither is an optimal-strategy solver.

The clearest findings are:

- **Accounting for work changes conflict sharply.** In abundance, the v0.6
  reference ends with population 84.50 versus the unchanged v0.5 reference's
  11.75. Removing only work-opportunity valuation reduces v0.6 population by
  40.00 [−51.36, −28.64] and increases raids by 14.67 [10.12, 19.21]. The broad
  v0.6–v0.5 difference combines several mechanisms; it is not all a work effect.
- **Both peaceful and conflict-bearing runs remain viable at the default ample
  resources.** All twelve abundant reference and armed-peace worlds retain living
  populations. Eight reference worlds have a raid in the second half and survive.
  That is finite-run coexistence, not stable cycles, a pure-raider niche or ESS.
- **Escrow has a narrower result than “treaties create peace.”** Under the
  prespecified high-loot challenge, it produces fewer treaty breaches than cheap
  talk, but there is no precise population benefit. Default fighting is already
  sparse without treaties, and default escrow has no observed breaches.
- **Authorization is not a simple antiwar switch.** Bypassing *defense, treaty
  and raid* votes together lowers abundant raids yet sharply increases spending
  and lowers population. This bundled intervention does not isolate war voting.
- **No resource-independent institutional ranking emerges.** Resident voting
  and hereditary control outperform neo-monarchy on population in the abundant
  mixed-regime reference; constrained contrasts have opposite mean signs and
  intervals crossing zero. Every scarce world reaches an extinction floor.

These are results of explicit synthetic rules, **not empirical conclusions about
real governments, human ethnicities or doctrines**. They establish finite-run
learned behavior and testable mechanisms, not evolutionary stability, Nash
optimality, broad human realism or political superiority.

## Design and uncertainty

The complete fixed menu is in [STRATEGIC_EXPERIMENTS.md](STRATEGIC_EXPERIMENTS.md).
The study has 468 homogeneous resident-vote mechanism worlds, 648 separate
mixed-regime worlds, and 576 sensitivity worlds. Repeated reference settings
across panels are not extra independent evidence and are not pooled. Every world
starts with 36 founders. Physical initialization is matched within ecology/seed.

Tables report seed-block means. Intervals are descriptive approximate Student-t
95% intervals for **paired seed differences**, unadjusted for multiple comparisons.
For mixed-regime comparisons, three assignments are averaged inside each seed;
there are twelve independent blocks, not thirty-six. Wide intervals crossing zero
are inconclusive, not proof of equivalence. All extinct sites are retained.

## 1. Population and individual mechanisms

Final population, including descendants:

| Scenario | Abundant | Constrained | Scarce |
|---|---:|---:|---:|
| v0.6 reference | 84.50 | 18.58 | 0.00 |
| unchanged legacy v0.5 | 11.75 | 8.17 | 0.00 |
| v0.6 layer disabled | 11.75 | 8.17 | 0.00 |
| armed peace | 86.33 | 19.67 | 0.00 |
| demilitarized | 96.42 | 19.67 | 0.00 |
| no defense | 96.50 | 20.67 | 0.00 |
| no work-opportunity valuation | 44.50 | 14.08 | 0.00 |
| bundled authorization bypass | 48.50 | 14.25 | 0.00 |
| no treaties | 76.42 | 18.75 | 0.00 |
| cheap-talk agreements | 81.58 | 17.33 | 0.00 |
| no policy learning | 77.83 | 20.33 | 0.00 |
| no ideological utility preferences | 67.83 | 20.75 | 0.00 |
| no credit | 58.33 | 16.17 | 0.00 |

All **564 scarce executions** end extinct, including sensitivity and mixed-regime
panels. This is a scarcity floor; their cumulative actions, births, consumption and
population-time still differ. Private-food inequality at extinction is undefined,
not zero. The low-productivity sensitivity is also near collapse even in abundance,
so viability is not guaranteed by the word “abundant.”

Selected population contrasts, intervention minus v0.6 reference except the first:

| Contrast | Abundant [95% interval] | Constrained [95% interval] |
|---|---:|---:|
| v0.6 reference − legacy v0.5 | +72.75 [65.42, 80.08] | +10.42 [6.19, 14.64] |
| no opportunity valuation − reference | −40.00 [−51.36, −28.64] | −4.50 [−8.62, −0.38] |
| bundled authorization bypass − reference | −36.00 [−47.32, −24.68] | −4.33 [−9.86, 1.20] |
| no defense − reference | +12.00 [2.80, 21.20] | +2.08 [−3.85, 8.01] |
| no credit − reference | −26.17 [−39.40, −12.93] | −2.42 [−6.84, 2.01] |
| no policy learning − reference | −6.67 [−21.27, 7.93] | +1.75 [−3.33, 6.83] |
| no ideological preferences − reference | −16.67 [−26.97, −6.37] | +2.17 [−4.77, 9.10] |

Ablations are not additive components of the broad v0.6 improvement. They alter
subsequent resource availability, demography, counterparties and random-event
paths. No supported universal benefit of policy learning follows here. Ideology
vectors are arbitrary preferences over raid payoff, solidarity and promises—not
semantic doctrines or innate advantages assigned to social labels.

### Realized actions and consent

Reference means per world:

| Measure | Abundant | Constrained | Scarce |
|---|---:|---:|---:|
| Deliberated raid proposals | 91.83 | 84.08 | 20.42 |
| Realized raids | 1.75 | 1.00 | 3.17 |
| Raid loot | 9.00 | 7.00 | 19.00 |
| Direct combat deaths | 0.25 | 0.08 | 1.00 |
| Defense food expenditure | 170.00 | 132.33 | 9.25 |
| Displaced worker-ticks | 9.92 | 5.25 | 17.33 |
| Raid rejected only by institution | 1.83 | 1.08 | 0.83 |
| Raid rejected only by soldiers | 9.25 | 8.50 | 3.17 |
| Raid rejected by both | 79.00 | 73.50 | 13.25 |
| Treaties signed | 4.25 | 3.17 | 0.75 |
| Treaty breaches | 0.00 | 0.00 | 0.00 |
| Combat-experience policy updates | 1.75 | 1.00 | 3.17 |
| Credit food issued | 400.50 | 199.50 | 32.50 |
| Credit food repaid | 267.33 | 98.58 | 2.08 |
| Credit food defaulted | 108.33 | 93.17 | 30.42 |

The three rejection categories are disjoint and reconcile exactly to total raid
rejections. A proposal is not a raid, a vote is not soldier consent, and a policy
copy is not necessarily a changed or improved policy. The scarce reference has
no second-half raids, despite early fighting.

Credit values are cumulative principal flows, potentially relending the same food,
not new production, net income or gains to lenders. At the horizon, outstanding
claims reconcile the remainder. Defaults include borrower death. The model has no
interest market, enforcement court, collateral or full financial system.

### Why the bundled bypass is not “voting prevents war”

`no_authorization` bypasses approvals for **defense expenditure, treaty funding
and raids together**, retaining physical financing and soldier willingness. In
abundance it reduces raids from 1.75 to 0.17 but increases defense spending from
170.00 to 755.33 and treaty signings from 4.25 to 24.08. Population falls from
84.50 to 48.50. Its effect is not an isolated estimate of war authorization.

The ample-resource reference and armed-peace control survive in all twelve seeds;
the constrained counterparts do too, although below founder population. Default
reference late conflict plus survival occurs in 8/12 abundant and 4/12 constrained
worlds. This does not demonstrate permanent coexistence, a productive predator
specialization or recovery of the failed v0.5 pure-raider niche.

## 2. Agreements and the high-loot activation challenge

At default raid-loot cap 12, escrow minus cheap talk changes abundant population
by +2.92 [−5.70, 11.54], and constrained population by +1.25 [−3.77, 6.27].
Abundant escrow actually has **0.83 more raids** [0.07, 1.60]. Therefore these
runs do not justify the blanket claim that collateral creates peace. Default
escrow breaches are unobserved, not proven impossible.

The predeclared stress raises the loot cap to 36 while retaining the actual
victim-stock bound. It was chosen before recorded outcomes to challenge mechanisms
when work opportunity would not mechanically dominate every potential raid.
It does not create food or replace the default parameterization.

Abundant high-loot means:

| Scenario | Population | Raids | Treaties signed | Breaches |
|---|---:|---:|---:|---:|
| escrow reference | 65.58 | 11.00 | 11.17 | 0.83 |
| bundled authorization bypass | 46.25 | 1.67 | 24.83 | 1.67 |
| no treaties | 58.58 | 11.08 | 0.00 | 0.00 |
| cheap talk | 55.67 | 13.17 | 14.08 | 3.92 |
| no policy learning | 62.17 | 11.17 | 16.33 | 1.25 |

High-loot escrow minus cheap talk:

| Outcome | Abundant [95% interval] | Constrained [95% interval] |
|---|---:|---:|
| Treaty breach count | −3.08 [−5.32, −0.85] | −2.00 [−3.23, −0.77] |
| Realized raids | −2.17 [−6.85, 2.52] | −0.17 [−3.01, 2.68] |
| Final population | +9.92 [−9.33, 29.16] | −0.75 [−4.95, 3.45] |

Escrow signing itself is less frequent, so breach counts are **not** breach
probabilities standardized to equal treaty exposure. “No treaties” necessarily has
zero treaty breaches and is not evidence of greater trustworthiness. The escrow
custodian is stipulated to enforce deposits without corruption or strategic
failure; these results do not show how credible enforcement emerges endogenously.

Under high loot, learning minus fixed policy changes abundant population by
+3.42 [−15.78, 22.61] and constrained population by −0.08 [−4.42, 4.25]. Learning
is active, but its population advantage remains inconclusive.

## 3. Separate institutional-order and burden results

Mixed-regime reference population by original assignment, rotations averaged:

| Ecology | Neo-monarchy | Resident vote | Hereditary control |
|---|---:|---:|---:|
| Abundant | 15.47 | 25.08 | 26.03 |
| Constrained | 7.36 | 6.11 | 6.47 |
| Scarce | 0.00 | 0.00 | 0.00 |

| Rival − neo-monarchy | Abundant [95% interval] | Constrained [95% interval] |
|---|---:|---:|
| Resident voting | +9.61 [5.29, 13.93] | −1.25 [−2.83, 0.33] |
| Hereditary control | +10.56 [3.97, 17.15] | −0.89 [−3.25, 1.47] |

These contrasts do not establish that hereditary control beats resident voting,
a regime winner across resources, or real-world welfare superiority. Initial
regime is intent-to-treat; interacting sites and assignment rotations are not
independent replicates. Public stores and escrow are unlootable, private stores
are lootable, and institutional rules differ in control and voting membership.
These modeling choices can affect the comparison.

Agency is not reduced to population. In abundant mixed-regime reference worlds,
mean private institutional levies total 111.97 food: 51.36 from **nonvoters**,
60.56 from dissenting voters and 0.06 from approving voters. In constrained
worlds the corresponding totals are 84.17, 36.42, 47.67 and 0.08. These are
world-wide funding-incidence totals, not regime-specific tax rates. Funding is
matched to the actual authorized decision and ballot membership, rather than
inferred from regime labels. In the homogeneous resident-vote reference all
private levy food is paid by dissenting voters in these seeds: approving
majorities can authorize costs borne by other residents.

The inherited `group_conflict.defense_costs` field allocates purchased service to
beneficiary groups, **not exact taxpayer incidence**. Funding events are the
incidence record. Neither consent counts nor survival alone constitute a human
welfare measure.

Final living-person private-food Gini averages 0.556 in the abundant reference
and 0.594 in the constrained reference. This excludes public stores, escrow and
credit claims; it is not total wealth inequality. Extinction is null, not equal
prosperity, and distribution comparisons explicitly report missing seed blocks.

## 4. Sensitivity and remaining limits

Noise-free current signals still use potentially biased pooled learned success
beliefs; they are not perfect intelligence or foresight. Noisy minus noise-free
signals increases raids by 3.08 [0.90, 5.27] in abundance and 3.67 [2.16, 5.18]
under constraint. Population differences are −8.25 [−17.92, 1.42] and −1.58
[−6.34, 3.17], respectively: the survival consequence remains imprecise.

Other prespecified sensitivities underscore non-universality:

- Doubled work-opportunity weight produces no abundant or constrained raids in
  these seeds. Halving it produces 3.33 and 3.25 raids, respectively.
- Zero raid fees raise raids to 9.67 and 11.00. Eliminating a cost need not improve
  aggregate survival: abundant population is 66.50, versus 84.50 in reference.
- Private-foraging output 3 yields mean population 1.33 abundant / 0.25 constrained;
  output 7 yields 120.42 / 23.67. The default output 5 is not a universal viability
  guarantee, and scarce worlds remain extinct at every tested setting.
- Extending treaty-protection valuation from one to five ticks changes abundant
  population by +5.00 [−7.56, 17.56] and constrained population by +2.42
  [−1.99, 6.83]. This parameter does not make one-tick guard services last longer
  and does not implement a general planning horizon.

The model still lacks geography, fronts, territorial conquest, professional armed
forces, conscription, production specialization, arms technology, market prices,
endogenous enforcement credibility, strategic deception and calibrated semantic
political doctrines. Forecasts and imitation are bounded hypotheses, not best
responses or complete counterfactual planning. No experiment here tests rare
invasion, an ESS, long-run equilibrium or empirical human predictive accuracy.

## Reproduction and audit

```sh
python examples/generate_strategic.py --workers 4 --seeds 12 --horizon 30
python validation/v06_experiment_verification.py
python -m unittest discover -s tests -p 'test_strategic_experiments.py' -v
```

All 1,692 resource ledgers balance; escrow and credit account identities reconcile.
All 321 condition/counter zero-control checks pass. The disabled new layer exactly
matches legacy outcomes in all 36 corresponding worlds, and **144 legacy-arm
worlds match archived v0.5 results**. Nine v0.6 reference samples, spanning all
panels/ecologies, replay exactly. The experiment suite has 23 passing tests in
normal and optimized Python. Historical v0.5 files and engine sources are unchanged.

A two-tick, one-seed wiring smoke was excluded from the recorded analysis. A
wording-only protocol clarification made the bundled authorization bypass explicit;
the same final design was regenerated under its final source digest, without
changing conditions, seeds, settings or numerical results. Earlier runs were not
pooled. The pre-run timestamped design freeze, all source/file hashes and replay
records are retained with the outputs.

Artifacts:

- `examples/strategic_v06_design.json` — pre-run frozen menu, seeds and source hashes.
- `examples/strategic_v06_mechanisms.json` — 468 compact raw runs, paths and exemplars.
- `examples/strategic_v06_institutions.json` — 648 runs, three assignments per seed.
- `examples/strategic_v06_sensitivity.json` — 576 runs, including active high-loot controls.
- Corresponding `_summary.json` files — all contrasts and activation checks.
- `examples/strategic_v06_artifacts.json` and `strategic_v06_provenance.json` — output
  digests, source verification, conservation checks, historical matches and replays.

Final design freeze: `2026-10-29T19:49:04.864441+00:00`.

Final combined source SHA-256:

`ccbb655a6f5f1f7859325d5e9447842cce0b9c885392f788c70e8de9f301545e`

| Source | SHA-256 |
|---|---|
| `institutional_lab/strategic.py` | `9795d8a178a7729ef23e1f96cd0dea814404eb208259af392071a3f15a4d9309` |
| `institutional_lab/conflict.py` | `cc8399cc499b050de8cfa184261156b48507b7dfe7ac05c4c57c24dcb2ad265c` |
| `institutional_lab/multilevel.py` | `887eb7c440ac9bdfdceb7d5f35c7a27e72b483b603706c2510be95c2a8a753e7` |
| `institutional_lab/strategic_experiments.py` | `3cb80e78abfc955f79f742a544b4aa8dae94a6a59578c444cd666ddb85e9e530` |
| `institutional_lab/conflict_experiments.py` | `e41775a93e7b9cc62f018a62de9bf8b2acc5adda755509e1eaa95d9c0991493b` |
| `institutional_lab/stress_experiments.py` | `373b8a879b2e41e409f5386d52ddaeb2944d03d755f0363b6c8405fbcb53da5e` |
| `examples/generate_strategic.py` | `4a4f517ebe90b233add11634aa28e36f09161d8eb8efda8d02897ea9363a1cab` |
| `docs/STRATEGIC_EXPERIMENTS.md` | `43490c7cbfc27f86cd6d2d3f88c5e7aa5c76d7c712906fec90d337a2bba7d959` |
| `validation/v06_experiment_verification.py` | `b33f52e7e96d348a81286303db699a4a815455a0b3a9b794ce3700112f887c8e` |

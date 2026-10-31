# v0.5 conflict/ecology pilot results

## What the pilot establishes

The added mechanisms are operational and physically accounted for, not merely
labels: theft and aid transfer existing food; raids transfer food, kill combatants
and displace production; guarding, badges and verification consume real food.
The completed pilot contains **2,052 worlds**, all with zero resource-ledger
imbalance, with **12 independent seed blocks**, three resources, and 30 ticks.
Nine archived runs, spanning all panels, reproduce exactly from their seed/config.

The strongest findings are synthetic cost/viability effects, not evidence that a
particular real ethnicity, ideology or political system wins. The pilot does not
establish an ESS, empirical disproof, or sustained predator–prey cycles.

- Conflict plus its supporting costs sharply reduce population in abundant and
  constrained settings. Armed peace is distinct from demilitarization: recurring
  guarding costs continue even when nobody attacks.
- Removing attack costs increases realized attacks and can worsen aggregate
  survival. Costless-action ablations are not realistic institutional alternatives.
- Badge verification reduces food reaching spoofing recipients in these seeds,
  without establishing a population benefit. Universal prior-contribution
  screening is a separate policy, not the same anti-spoofing intervention.
- Identity alignment and the three identity-focus treatments do not yield a
  precise, stable ranking in this small pilot. There is likewise no clear
  institutional population ranking under the full-conflict reference.
- Nonproducing raiders fail the viability test at these parameters. Productive
  raiders can persist longer, but raiding reduces both their own and their victims'
  population relative to the matched peaceful-production control.

## Interpretation of numbers

Values below are seed-block means. Bracketed intervals are descriptive approximate
Student-t 95% intervals for *paired seed differences*, unadjusted for the many
comparisons. They describe stochastic variation in this model, not empirical
uncertainty. In counterbalanced panels the three assignments are averaged inside
each seed; they are not three independent replicates. All extinct sites are kept.
All numerical settings and the complete scenario menu are in
[CONFLICT_EXPERIMENTS.md](CONFLICT_EXPERIMENTS.md).

## 1. Conflict, peace, costs and identity

Final total population, out of 36 initial founders. All three sites use resident
voting in this mechanism-isolation panel.

| Scenario | Abundant | Constrained | Scarce |
|---|---:|---:|---:|
| reference | 11.75 | 8.17 | 0.00 |
| disabled_v04 | 100.75 | 24.08 | 0.00 |
| armed_peace | 55.00 | 13.83 | 0.00 |
| demilitarized | 92.33 | 21.83 | 0.00 |
| no_theft | 11.75 | 7.33 | 0.00 |
| no_raids | 58.58 | 14.33 | 0.00 |
| no_defense | 15.08 | 8.50 | 0.00 |
| no_attack_costs | 1.50 | 1.00 | 0.00 |
| no_casualties | 19.50 | 6.92 | 0.00 |
| no_identity_bias | 17.33 | 8.00 | 0.00 |
| no_identity_preferences | 19.50 | 9.33 | 0.00 |
| aligned_identities | 15.00 | 7.58 | 0.00 |
| hostility_enabled | 12.17 | 8.33 | 0.00 |
| aligned_hostility | 13.17 | 7.92 | 0.00 |
| ancestry_focused | 19.25 | 7.25 | 0.00 |
| ideology_focused | 16.75 | 9.08 | 0.00 |
| organization_focused | 15.75 | 8.17 | 0.00 |
| unverified_badges | 13.00 | 8.83 | 0.00 |
| verified_badges | 11.92 | 8.08 | 0.00 |
| all_recipients_screening | 17.25 | 10.58 | 0.00 |
| no_spoofing | 13.75 | 8.58 | 0.00 |

All 252 scarce mechanism worlds end at zero population. That is a **scarcity floor**,
not proof that identity, defense or institutions are equivalent: their cumulative
births, deaths, consumption and attack paths still differ. The ample-resource
layer-disabled control remains viable, so universal collapse was not imposed on
all treatments.

Selected population contrasts, intervention minus full-conflict reference:

| Contrast | Abundant paired difference [95% interval] | Constrained |
|---|---:|---:|
| disabled_v04 − reference | +89.00 [+78.98, +99.02] | +15.92 [+11.21, +20.62] |
| armed_peace − reference | +43.25 [+31.99, +54.51] | +5.67 [+0.87, +10.46] |
| demilitarized − reference | +80.58 [+73.14, +88.03] | +13.67 [+8.99, +18.34] |
| no_defense − reference | +3.33 [-7.97, +14.64] | +0.33 [-3.92, +4.59] |
| no_attack_costs − reference | -10.25 [-13.62, -6.88] | -7.17 [-9.77, -4.57] |
| no_casualties − reference | +7.75 [+1.09, +14.41] | -1.25 [-4.76, +2.26] |

These contrasts are not additive causal decompositions: changing one cost changes
later production, reproduction, scarcity and who is available to interact.
In abundance, removing attack fees raises mean raids from 17.58 to 26.00 and theft
attempts from 7.83 to 51.08; combat deaths rise from 6.67 to 9.08. Conversely, no
additional paid guarding permits more attacks but does not give a precise net
population benefit. Combat participation displaces productive work on both sides.

**Observed activation, not just configured probabilities.** Reference means per
world over all 30 ticks:

| Measure | Abundant | Constrained | Scarce |
|---|---:|---:|---:|
| Aid transfers | 14.42 | 12.50 | 2.08 |
| Theft attempts | 7.83 | 6.25 | 0.92 |
| Food stolen | 14.50 | 15.50 | 2.50 |
| Raids | 17.58 | 16.08 | 4.33 |
| Raid loot | 48.17 | 60.58 | 10.83 |
| Combat deaths | 6.67 | 5.50 | 1.75 |
| Guard food spent | 291.50 | 266.50 | 86.50 |
| Displaced worker-ticks | 90.42 | 82.92 | 22.67 |
| Spoofed badges | 53.83 | 49.08 | 17.83 |
| Aid food to spoofing recipients | 1.00 | 0.67 | 0.08 |
| Badge checks | 0.92 | 1.08 | 0.33 |

All zero-mechanism controls pass their observed-action checks. Some individual
runs do not activate rare mechanisms; the archives retain both total events and
nonzero-world counts. Counts of badges are repeated acquisitions, not unique
people, and an attack opportunity is not necessarily a financed or profitable
attack.

### Identity alignment and separate hostility

The zero-weight treatment fixes affinity at 0.5; it therefore changes mean
permitted generosity, not just pairwise variation. `no_identity_preferences`
instead disables new-layer in-group aid favoritism and out-group target hostility.
The inherited tag-conditional cultural action rule remains separate. Default
out-group hostility is zero: in-group aid preference does not automatically imply
hostile targeting.

| Final-population contrast | Abundant [95% interval] | Constrained |
|---|---:|---:|---:|
| Aligned − cross-cutting, default hostility | +3.25 [-4.83, +11.33] | -0.58 [-3.48, +2.31] |
| Aligned − cross-cutting, hostility enabled | +1.00 [-7.09, +9.09] | -0.42 [-3.10, +2.26] |
| Alignment × hostility interaction | -2.25 [-11.01, +6.51] | +0.17 [-4.15, +4.48] |

The ancestry-, ideology- and organization-focused arms all use total weight one,
but their abundant population contrasts versus reference have wide intervals:

- `ancestry_focused`: +7.50 [-2.45, +17.45].
- `ideology_focused`: +5.00 [-2.78, +12.78].
- `organization_focused`: +4.00 [-5.75, +13.75].

These arbitrary labels have matched initial marginal counts; they are not real
ethnicities, doctrines or formal organizations. Physical groups are not ethnic
populations, and no social label is assigned a predator, worker or military role.
There is no supported intrinsic ranking of human groups here.

### Green-beard-like badge spoofing and verification

Verification probability one still has accuracy 0.9. Its default scope tests badge
claims based on prior cooperative work attempts; it does not certify altruistic
quantity, motives or genetics. No verified-condition spoofing recipient obtained
aid in these particular seeds, but checks are sparse and this is not a guarantee
that spoofing is eliminated. A paid, spoofable badge unlinked to the abstract
inherited allele is a **signaling analogue**, not a genetic green-beard result.

| Verified badges − unverified badges | Abundant [95% interval] | Constrained |
|---|---:|---:|
| Aid food to spoofing recipients | -3.00 [-4.23, -1.77] | -2.08 [-3.09, -1.08] |
| Final population | -1.08 [-8.78, +6.62] | -0.75 [-4.53, +3.03] |

Checking all recipients, rather than badge claimants, causes an additional 4.83
unknown-evidence rejections per abundant world [3.21, 6.45], with a population
difference of +5.33 [−7.96, 18.62] versus badge-only checking. These unknowns are not
counted as known defectors or deceptive badges. No welfare superiority of universal
screening follows from this noisy population contrast.

## 2. Separate mixed-regime comparison

This panel rotates neo-monarchy, resident voting and hereditary control through
three sites. It keeps the original institutional question available without
confounding the homogeneous-rule identity assay. Full-conflict reference,
initial-regime population differences after within-seed rotation averaging:

| Rival − neo-monarchy | Abundant [95% interval] | Constrained |
|---|---:|---:|
| resident_vote | +0.03 [-2.10, +2.16] | +0.61 [-1.17, +2.39] |
| hereditary | +0.39 [-2.88, +3.66] | +0.58 [-0.86, +2.02] |

The scarce reference is an extinction floor for all regimes. These finite-horizon
population comparisons neither establish equivalence nor identify a winning
institution. The full archives also retain births, deaths, production, consumption
and the disabled, demilitarized and verified-badge scenario interactions.

## 3. Predation, prey harm and dependence

Roles here are explicit work/raid interventions, rotated independently of social
labels. There are 12 founders in the designated raiding site and 24 in the two
producer sites. Aid, theft and badges are disabled. Pure nonproducing raiders have
zero harvest participation; productive raiders retain production opportunities
but fighters forgo work on raid ticks.

Abundant-resource means:

| Scenario | Raider final population | Producer final population | Raider loot | Raider gross harvest | Raider population-time / founder |
|---|---:|---:|---:|---:|---:|
| reference | 0.00 | 37.75 | 8.89 | 0.00 | 4.08 |
| no_raids | 0.00 | 47.36 | 0.00 | 0.00 | 4.19 |
| productive_raider | 1.83 | 20.08 | 53.58 | 572.28 | 16.08 |
| productive_no_raids | 20.08 | 40.17 | 0.00 | 1961.78 | 44.26 |
| prey_production_disabled | 0.00 | 0.00 | 7.67 | 0.00 | 4.05 |
| no_defense | 0.00 | 52.86 | 43.03 | 0.00 | 6.09 |
| no_casualties | 0.00 | 42.89 | 7.19 | 0.00 | 4.22 |
| no_attack_costs | 0.00 | 19.44 | 40.42 | 0.00 | 5.14 |

Population-time sums post-tick living counts, including descendants, divided by
initial founders; it is not an individual lifespan or a genetic-fitness estimate.
Loot is a transfer, gross harvest includes food subsequently spent on effort, and
initial food stocks are not included in the loot/harvest fraction.

**Corner viability failure is explicit.** Every pure nonproducing raider site is
extinct by tick 30 in all three resources, including no-defense, no-casualty and
zero-raid-fee controls. Under the abundant reference it obtains only 8.89 food in
cumulative loot and has population-time 4.08/founder, versus 4.19 with raiding off.
Thus this parameterization does not demonstrate a viable obligate-predator niche.
Up-front financing, guard expenditure, maintenance, combat and forgone production
can all bind. It must not be described as evolution selecting against a human
ethnicity or an intrinsically parasitic group.

**The productive control distinguishes prey harm from predator success.** Enabling
raids for an otherwise productive site changes final population as follows:

| Productive raids − productive no-raids | Abundant [95% interval] | Constrained |
|---|---:|---:|---:|
| Designated raider population | -18.25 [-21.69, -14.81] | -4.25 [-5.67, -2.83] |
| Producer population | -20.08 [-26.47, -13.69] | -3.33 [-5.55, -1.11] |
| Raider population-time / founder | -28.18 [-31.94, -24.43] | -10.72 [-13.07, -8.37] |
| Producer population-time / founder | -16.85 [-20.42, -13.28] | -5.40 [-7.01, -3.78] |

In abundance, productive raiders receive 46.64 loot in ticks 1–15 but only 6.94 in
ticks 16–30; their producer populations and own production also decline relative
to peaceful controls. This is a resource/demographic feedback observation, not an
identified oscillatory cycle or proof that decreasing loot is caused solely by
prey depletion: declining raider capacity, financing and target defenses also
change. A raid attempt count alone would miss those changes.

Removing prey harvest artificially causes both roles to disappear while virtually
all loot comes from early initial stores. This tests dependence on victim
production as a boundary condition, not a calibrated natural shock. Pure-raider
failure in the normal-producer control means the supply-removal arm is not by
itself evidence of a successful predator niche being destroyed by prey depletion.

## What is still missing

The model lacks geographic fronts, diplomacy, conquest, strategic foresight,
endogenous defense budgets, arms production/technology, empirically estimated
identity structures and semantic political doctrines. The raid abstention margin
is myopic loot minus fees and casualty aversion; it omits the full opportunity
cost and future demographic damage. Raiding's poor returns do not disprove a
forward-looking equilibrium strategy that the model does not implement.

Population at one horizon is not ESS, rare invasion fitness, institutional
selection or empirical political performance. The next justified modeling step
is to compare effort-aware/adaptive raid and defense decisions, then perform
prespecified sensitivity and viability checks—not to promote these pilot contrasts
to a universal ranking.

## Reproduction, verification and provenance

Final recorded command:

```sh
python examples/generate_conflict.py --workers 4 --seeds 12 --horizon 30
python -m unittest discover -s tests -p test_conflict_experiments.py -v
```

The runner's 17 design/aggregation/integration tests pass. All 2,052 stored resource
ledgers balance. Nine run summaries replay exactly, and all three archives have
the same engine/analysis provenance. The earlier development run without separate
badge-verification scope was discarded and not pooled with these outputs.

Artifacts:

- `examples/conflict_v05_mechanisms.json` — 756 worlds, 63 cells.
- `examples/conflict_v05_institutions.json` — 432 worlds, 12 cells, three assignments.
- `examples/conflict_v05_ecology.json` — 864 worlds, 24 cells, three assignments.
- Corresponding `_summary.json` files retain all contrasts and activation checks.
- `examples/conflict_v05_provenance.json` records artifact SHA-256 hashes,
  balanced-ledger validation and the nine exact replay samples.

SHA-256 source provenance (also embedded in each archive):

| File | SHA-256 |
|---|---|
| `conflict.py` | `cc8399cc499b050de8cfa184261156b48507b7dfe7ac05c4c57c24dcb2ad265c` |
| `multilevel.py` | `887eb7c440ac9bdfdceb7d5f35c7a27e72b483b603706c2510be95c2a8a753e7` |
| `conflict_experiments.py` | `e41775a93e7b9cc62f018a62de9bf8b2acc5adda755509e1eaa95d9c0991493b` |
| `stress_experiments.py` | `373b8a879b2e41e409f5386d52ddaeb2944d03d755f0363b6c8405fbcb53da5e` |

Combined source digest:

`c89230d5cdfb6ee16b7203f482bbf422ae612f02e3b75deb839992a1568afdd6`

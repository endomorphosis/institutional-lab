# v0.5 conflict experiment protocol

This is a synthetic, finite-horizon mechanism assay extending the separately
versioned v0.4 biomass/food ecology. It does **not** estimate real ethnic groups,
ideologies, governments, human genetic differences, or an evolutionarily stable
strategy. No prior engine result is replaced by these new panels.

## Fixed design and physical matching

The recorded pilot uses seeds 0–11, 30 ticks, and all three existing resource
settings: abundant (initial biomass 300, capacity 500, maximum regrowth 120),
constrained (60, 100, 20), and scarce (20, 50, 5), per group. Actual growth is
stock-limited; none of these numbers guarantees a nutritional surplus.

Every world begins with 36 founders in six groups and three societies. Private
foraging output is set to 5, the viable high-temptation v0.4 setting rather than the
structurally nonviable low-output D control. Exit and political copying are off,
so treatment contrasts are not silently reclassified by migration or institutional
adoption. Remaining demographic, cultural and conflict parameters are retained in
each run's complete configuration. These assumptions are not empirically calibrated.

The initial physical-state hash must match across scenarios and assignments inside
each ecology/seed. Social identity is a separate state: alignment changes the joint
association of ancestry-like labels, ideology and organizational membership while
preserving their marginal counts. It does not rewrite behavior alleles or earlier
v0.4 tags. Physical groups are not ethnic populations: they can contain several
ancestry-like labels, and no label is assigned a military or production role. Initial social hashes are retained separately where exposed by the engine.

The scenario menu is fixed before the recorded complete pilot. Exploratory smoke
runs validate wiring and mechanisms; they are not pooled into the seed analysis.

## 1. Mechanisms: 756 worlds

All three sites use resident voting, removing a political-regime confound. Twenty-one
scenarios × three resources × twelve independent seeds:

| Scenario | Change from the reference |
|---|---|
| reference | Enabled conflict defaults, cross-cutting identities |
| disabled_v04 | Entire added conflict layer disabled; historical-engine parity control |
| armed_peace | No theft or raids, but recurring defense expenditure remains |
| demilitarized | No theft, raids or defense expenditure; aid remains possible |
| no_theft | Theft attempt probability zero |
| no_raids | Raid attempt probability zero |
| no_defense | Defense investment zero |
| no_attack_costs | Theft and raid material costs zero; other harms remain |
| no_casualties | Direct combat casualty probability zero |
| no_identity_bias | All three identity-similarity weights zero |
| no_identity_preferences | No in-group aid preference or out-group target hostility |
| aligned_identities | Align social labels rather than cross-cut them |
| hostility_enabled | Out-group target-weight parameter one (default is zero) |
| aligned_hostility | Same hostility parameter with aligned labels |
| ancestry_focused | Similarity weights (1, 0, 0) |
| ideology_focused | Similarity weights (0, 1, 0) |
| organization_focused | Similarity weights (0, 0, 1) |
| unverified_badges | No badge verification |
| verified_badges | Verification attempted with probability one; accuracy is not assumed perfect |
| all_recipients_screening | Verify every prospective recipient at probability one, separately from badge-claim verification |
| no_spoofing | No deceptive badge acquisition |

The three identity-focus arms have identical total weight. The neutral-weight arm
replaces all pairwise affinity by 0.5; it changes average generosity as well as
removing variation. The no-identity-preferences arm instead removes in-group aid
favoritism and out-group target hostility. Neither removes every label association:
badge-based recipient preference and cultural learning remain explicit separate mechanisms. A badge
is not proof of cooperative behavior. Verification has its own cost and errors. Its default scope checks visible badge
claims, not every needy recipient. Universal prior-contribution screening is a
separate arm: a child or inactive person with unknown contribution evidence is not
thereby a deceptive badge carrier. Verification checks prior cooperative work
attempts, not a measured quantity of altruism or an inherited gene. Inherited v0.4
tag-conditional cultural behavior is not removed by these new-layer preference
ablations.
The main comparison asks what each intervention changes, not which named human
identity is intrinsically more cooperative or aggressive.

A conflict-disabled reference is useful for compatibility but removes several
mechanisms together. The demilitarized and individual ablation arms prevent
mistaking that broad intervention for a clean estimate of war alone. Zero-cost and
zero-casualty cases are diagnostic bounds, not realistic policy recommendations.

## 2. Institutional interaction: 432 worlds

Reference, disabled-v0.4, demilitarized and verified-badge scenarios, resource3,
twelve seeds, and three cyclic assignments of neo-monarchy, resident voting and
hereditary control to sites. This keeps the original institutional comparison
available **separately** from the homogeneous-rule mechanism assay.

Each regime occupies each site once within a seed. Initial regime is the
intent-to-treat assignment. Rival-minus-neo-monarchy outcomes are first averaged
over the three assignments; they are not 36 independent observations per cell.
World-level intervention contrasts use the same seed-block aggregation.

## 3. Predation/dependence diagnostic: 864 worlds

These are assigned behavioral production/raid rates, not biological species,
ancestry classes, or permanent group essences. In the reference, one designated
site has harvest participation zero and raid probability one; the other two have
harvest participation one and raid probability zero. Theft, aid, badge spoofing and
verification are off (the interpersonal phase is disabled) to prevent their
transfers or badge costs from masquerading as raiding income. Defense and direct combat risks remain enabled. The roles are rotated
through all three physical sites independently of social labels.

Eight scenarios × resource3 × twelve seeds × three assignments:

1. Reference raid-dependent work allocation.
2. No raids: test dependence on access to predatory transfers.
3. Productive raider: permit own harvest as a fallback; participating raiders still
   forgo production while attacking.
4. Productive no-raids: same full harvest opportunity but no raids, completing the
   2×2 production/raid-access control.
5. Prey production disabled: stop the producers' harvest too. This artificial
   supply-removal control tests dependence on victim production, not a natural
   exogenous shock or demographic species distinction.
6. No defense.
7. No direct casualties.
8. No raid material cost.

Retain per-role population, births, deaths, harvest, consumption, group extinction,
biomass, population-time, first/second-half loot and per-founder measures alongside
role-level inbound/outbound loot and production histories. Exact group histories
are also retained for seed-0/assignment-0 exemplars. A producer has twice the number of initial groups in this
setup, so unnormalized producer/raider totals must not be compared as fitness.

The loot fraction is loot divided by gross harvest plus loot; it excludes initial
stores and does not subtract effort, guard or attack costs. It is not a net dietary
dependence estimate. Raider income, prey production and depletion must be read
together. Attack
frequency alone is not predator–prey dynamics. Disappearance of a designated
raiding site can reflect up-front financing failure, defensive deterrence, age,
starvation or casualties. It does not show an ESS or predator–prey cycles. Report
inactive predation conditions and scarcity floors rather than hiding them.

## Analysis, activation, missing values

The independent unit is an initial seed. Sites and individuals interact; ticks are
repeated observations; assignment rotations reuse initial worlds. None is treated
as a new replicate. Every condition requires the same seed set and its complete
assignment set. Population and extinction remain defined after groups disappear.
Undefined ratios are null; if a metric is missing in any assignment, its whole seed
is excluded from that contrast and the missing-seed count is explicit.

Reported intervals are descriptive approximate Student-t 95% intervals across
seed-block paired differences. They describe model stochastic variation, not
empirical uncertainty, and are unadjusted for many simultaneous comparisons. Planned verification contrasts, alignment-by-hostility interactions and
production-by-raid-access interactions are computed within each matched seed before
forming intervals. No
significance-based filtering, p-value selection or blanket political ranking is
performed. Twelve blocks are a pilot, not decisive evidence.

Actual action counters are audited. Each scenario reports total and nonzero-run
counts for transfers, theft, raids, combat deaths, defense, verification, spoofing
and displaced productive work. Disabled controls are checked for zero realized
actions. A configured nonzero probability with zero observed actions is labeled
`not_observed`, not interpreted as an active mechanism.

## Reproduction and provenance

```sh
python examples/generate_conflict.py --workers 4 --seeds 12 --horizon 30
python -m unittest discover -s tests -p 'test_conflict*.py' -v
```

Use `--panel mechanisms`, `--panel institutions`, or `--panel ecology` to rerun one
panel, and `--output-dir PATH` to avoid replacing a recorded artifact. Full outputs
are `examples/conflict_v05_{mechanisms,institutions,ecology}.json`; corresponding
`_summary.json` files omit raw runs and seed blocks.

Every archive records complete per-run configs, seeds, physical/social hashes,
resource ledgers, compact site/group metrics, retained trajectories, and SHA-256
hashes of `conflict.py`, `multilevel.py`, `conflict_experiments.py`, and
`stress_experiments.py`. A source change during a panel aborts it, forcing a rerun.
Recorded numerical findings and exact hashes belong in `CONFLICT_RESULTS.md`.

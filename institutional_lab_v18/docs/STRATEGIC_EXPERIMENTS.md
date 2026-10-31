# v0.6 strategic-society experiment protocol

## Scope and fixed design

This is a **synthetic finite-run mechanism assay**, not a simulation calibrated to
real societies, an optimal-strategy proof, an ESS certificate or a political
ranking. The v0.5 files and results are not replaced. Its failure to identify a
precise full-conflict regime ranking, and extinction of its nonproducing raiders,
are starting observations rather than targets to reverse.

The recorded design uses **seeds 0–11, 30 ticks and all three inherited ecologies**:
abundant (initial biomass 300, capacity 500, maximum regrowth 120), constrained
(60, 100, 20), and scarce (20, 50, 5), per group. Regrowth remains stock-limited.
Every world starts with 36 founders, six groups and three societies. Private
foraging output is 5, as in the v0.5 recorded pilot. Exit and institutional copying
are disabled to isolate the added conflict-decision mechanisms. All other
parameters, including social learning, are retained in each complete run config.

Initial physical-state hashes must match within each ecology/seed across every
scenario and institutional assignment. Social hashes are retained separately;
arbitrary inherited labels are not production, military or ideological essences.
The same seed does not synchronize all subsequent draws once paths diverge.

The menu below is fixed **before recorded final runs**. Short wiring, conservation
and parity smoke tests are not pooled into the analysis. All conditions, including
inactive mechanisms and extinct populations, are reported. Model parameters are
not retuned to produce a desired institutional winner or viable pure-raider niche.

## 1. Homogeneous-rule mechanisms: 468 worlds

All three societies use resident voting. Thirteen scenarios × three ecologies ×
twelve independent seeds:

| Scenario | Change from v0.6 reference |
|---|---|
| reference | Complete bounded strategic layer with escrow-backed agreements |
| legacy_v05 | Actual unchanged `ConflictConfig` / `conflict.run`, not a relabeled v0.6 arm |
| disabled_v06 | New layer disabled; exact inherited outcome parity required |
| armed_peace | No raids or theft; defense institutions, aid and finance remain |
| demilitarized | Armed peace plus defense investment zero |
| no_defense | Defense investment zero; raids remain available |
| no_opportunity_cost | Work-opportunity weight zero in raid deliberation; actual displaced work still happens |
| no_authorization | Bundled bypass of defense, treaty and raid authorization; physical financing and volunteer constraints remain |
| no_treaties | No treaty proposals, agreements, escrow or treaty breaches |
| cheap_talk | Bilateral agreements without material escrow |
| no_policy_learning | No within-group policy updates or policy copying |
| no_ideology_preferences | Equalized strategic preference weights; labels and inherited cultural rules remain |
| no_credit | No credit issuance or repayment/default process |

The disabled layer and legacy engine must match exactly on physical/social hashes,
resource ledgers, conflict counters, site/group outcomes and aggregate paths. The
legacy branch retains its original fixed-opportunity raid logic. v0.6 instead
lets every capable group deliberate; its inherited `raid_probability` field is
inactive and is **not** interpreted as a v0.6 aggression control.

The `no_authorization` arm bypasses all three institutional decisions, not just
war approval. Its population effect cannot be attributed solely to blocking or
allowing war: spending on defense and diplomacy also changes.

The broad reference-minus-legacy contrast combines several new mechanisms; it is
not a clean estimate of any one. Single-factor ablations distinguish components,
but their contrasts need not add because demography and resources respond.

Prespecified contrasts supplement scenario-minus-reference comparisons:
reference minus legacy; disabled layer minus legacy; escrow minus cheap talk;
cheap talk minus no treaties; armed peace minus demilitarized. All metrics are
retained, not just selected endpoints.

## 2. Separate institutional-order assay: 648 worlds

Reference, legacy-v0.5, armed-peace, no-authorization, no-treaties and cheap-talk
scenarios × three ecologies × twelve seeds × three cyclic assignments of
neo-monarchy, resident voting and hereditary control. Each rule occupies each
physical site once. This question is separate from the homogeneous-rule mechanism
assay; residents in different institutions interact within the same world.

Initial regime is the intent-to-treat assignment. Rival-minus-neo-monarchy
population, births, deaths, extinction, harvest, consumption and maintenance
contrasts are first averaged over rotations **inside each seed**. This creates
twelve independent seed blocks, not thirty-six independent institution samples.
World-level escrow-minus-cheap-talk and authorization-minus-bypass contrasts are
also computed within seed after averaging rotations.

## 3. Sensitivity and viability: 576 worlds

Sixteen scenarios × three ecologies × twelve seeds; all sites use resident voting.
The reference is unchanged. One-at-a-time bounds are:

- Noise-free current signals: intelligence noise 0; noisy current signals: noise 1.
- Half and double work-opportunity weights: 0.5 and 2.
- No direct combat casualties; zero material raid fee.
- Short and long treaty-protection valuation horizons: 1 and 5.
- Lower and higher private-foraging outputs: 3 and 7.
- High-loot-opportunity stress: raid-loot cap 36 (actual loot remains bounded by
  victim stores), plus four matched arms removing authorization, removing treaties,
  replacing escrow by cheap talk, or disabling policy learning. These five cells
  were added before any recorded outcome run because a cap of 12 can make the
  forgone production of a three-person party dominate its possible expected loot.
  The stress is an activation challenge, not a retuned default or a favorable
  political example.

These are controlled heuristic sensitivities, not empirical parameter confidence
intervals. The security-horizon parameter values treaty protection only; one-tick guard
service does not borrow benefits from future ticks. It is not tree search, full foresight,
forecast correctness or proof of strategic optimality. Noise-free current inputs
are not oracle beliefs: pooled learned success estimates can remain biased. Noise-free-signal and
zero-cost cases are diagnostic limits, not realistic policy recommendations.
Productivity changes do not change the initial resource stocks.

Prespecified within-seed contrasts are noisy minus noise-free current signals, long
minus short treaty-protection valuation, and high minus low productivity; within high-loot stress,
authorization minus bypass, escrow minus no treaties, escrow minus cheap talk,
and learning minus fixed policy. No sensitivity is selected
because it yields a more attractive finding.

## Outcomes and activation

World/site/group populations, births, deaths, extinctions, harvest, consumption,
maintenance need, nutrition fraction, biomass and extraction shortfall are retained.
Conflict outcomes include realized raids, loot, casualties, aid, defense spending
and lost worker-ticks. New counters expose raid proposals/authorization/rejection,
work choices, defense deliberation, treaty proposals/signing/breaches/expiry,
escrow movements, policy updates/copies and credit issuance/repayment/default.
Forecast sums are labeled as model estimates, **not realized action counts**.

Distribution metrics report the final living residents' private-food Gini, food per
living person and top-quintile share (top `ceil(n/5)` residents), with the complete
private-food histogram retained. Public stores, escrow and unpaid credit claims
are excluded: this is not total wealth or income inequality. Extinct populations
have null inequality, not perfect equality; living people with all-zero holdings
have Gini zero by convention but undefined food shares. Survivor-only distribution
contrasts explicitly retain missing-block counts and are not overall welfare.

Funding events are matched to their same-tick authorized decision. Actual private
levies for defense/diplomacy/escrow are partitioned into approving-voter,
dissenting-voter and nonvoter food; public-treasury funding is separate. Private
raid fees and interpersonal transfers are outside this particular levy measure.
Raid refusals are partitioned into institution-only, soldier-only and joint
rejections; the categories must sum to the engine's rejection counter. These
metrics reveal modeled agency and burden without treating voting rights or
resources as a sufficient human-welfare measure.

Every condition reports mechanism totals and nonzero-world counts. No-treaty,
no-credit, no-learning, cheap-talk-escrow and physical no-conflict/no-defense
controls must have their expected counters exactly zero. A nonzero configured
mechanism with no realized events is `not_observed`, not an established effect.

Paths supplement endpoints: minimum population, population-time per founder,
first/second-half raid count and loot, and the number of surviving societies are
reported. `conflict_and_survival` means at least one second-half raid and nonzero
world population at the horizon; it is a modest finite-run coexistence diagnostic,
not long-run stability or a viable obligate-predator class. Population-time includes
descendants and is not lifespan or genetic fitness. Half intervals split at
`ceil(horizon/2)`; odd horizons have unequal lengths, so raw counts are not rates.

Full world paths are retained for every run; complete group trajectories and
conflict/strategic event histories are retained for seed-0/rotation-0 exemplars in
every scenario/ecology. This makes individual decisions inspectable without
mistaking ticks for replicate experiments.

## Statistical unit, missingness and uncertainty

The independent unit is one initial seed. Every condition requires the same seed
set and complete assignment set. Rotations are averaged before any interval.
Undefined ratios are null; one missing assignment metric excludes the entire seed
for that contrast and is explicitly counted. Extinction zeros are never dropped.

Intervals are descriptive approximate Student-t 95% intervals over paired
seed-block differences, with no multiple-testing correction. They describe model
seed variation, not empirical uncertainty. Twelve blocks is a pilot. Do not infer
equivalence from a wide interval crossing zero, and do not rank real regimes from
this model's names. Scarcity floors are reported alongside cumulative outcomes.

## Reproduction, provenance and historical checks

```sh
python examples/generate_strategic.py --workers 4 --seeds 12 --horizon 30
python -m unittest discover -s tests -p 'test_strategic_experiments.py' -v
python validation/v06_experiment_verification.py
```

Use `--panel mechanisms|institutions|sensitivity` and `--output-dir PATH` for a
partial or non-replacing rerun. Recorded files are
`examples/strategic_v06_{mechanisms,institutions,sensitivity}.json`; companion
summaries omit raw runs/seed blocks. All three panels total **1,692 worlds**.

Archives contain the complete frozen cell menu and its digest, full per-run
configuration, seed, rotation, physical/social hashes, ledgers, compact raw
outcomes, paths, activation audits and analysis. SHA-256 provenance covers
`strategic.py`, inherited engines, both experiment runners, statistics,
`generate_strategic.py`, the experiment verifier and this protocol. A change during a panel aborts it;
final panels must share one source digest. Generated results are not included in
the source digest, avoiding circular self-hashes.

Before its first world run, the generation command writes
`strategic_v06_design.json` with a UTC freeze timestamp, all selected cell menus,
seed list, horizon and source digest. The generated artifact manifest lists this
freeze record and all output digests. A separate verification
record checks source hashes, all ledgers, disabled-layer parity and exact replay
samples; historical v0.5 archive comparisons use original seeds/settings and
unchanged v0.5 sources. Numerical findings, activation limits and remaining model
gaps belong in `STRATEGIC_RESULTS.md`, not retroactive changes to this protocol.

# v0.4 stress experiment protocol

These panels test synthetic mechanisms, not historical governments or human genetic
claims. All conditions and controls were specified before the recorded full runs.
Exploratory development runs were used to establish viable positive controls and
physically distinct resource inputs, not to choose a preferred winning regime.

## Fixed design

The main factorial has 48 cells:

- Resource inputs: abundant, constrained, scarce.
- Private-foraging payoff/defection temptation: 1 or 5 units, versus cooperative
  gross extraction of 4. Actual extraction is limited by available biomass.
- Abstract inherited allele expression probability: 0 or 0.5. This is not an
  empirical human heritability parameter.
- Effective accountability: 0 or 1.
- Exit attempt probability: 0 or 0.1, with actual food cost and capacity limits.

Each cell uses 30 seeds and three cyclic assignments of neo-monarchy,
resident voting, and hereditary control to the three sites: 4,320 worlds of
30 ticks. Genetic mutation (0.01), cultural learning (0.05), cultural mutation
(0.01), and institutional learning (0.1) remain distinct fixed defaults.

Resource inputs per group (initial biomass, capacity, maximum regrowth/tick) are
abundant (300,500,120), constrained (60,100,20), scarce (20,50,5).
Potential regrowth is a cap, not guaranteed actual output. Realized gross harvest,
maintenance demand, biomass-limited actions, and extraction shortfall are retained.
Gross harvest includes food later spent on effort and other costs; harvest divided
by maintenance alone is not a net nutritional surplus measure.

The low temptation=1 case deliberately makes private foraging insufficient to pay
both effort and maintenance. The high=5 case permits private surplus and reproduction,
so defector failure is not built into all conditions. Homogeneous viability controls
check this directly. Earlier development value 3 was replaced before the full runs
because it could not sustain reproduction after effort and maintenance.

## Genetic-expression challenge

One founder's abstract allele is reversed in an otherwise homogeneous inherited
population. Both directions are tested, in each ecology and homogeneous regime,
with both temptation and accountability settings. Expression=1 is paired against
expression=0, where the marker cannot affect action. Genetic/cultural mutation,
cultural learning, exit and institutional copying are disabled. Culture is C for
resident gene=1, D for resident gene=0.

There are 36 seeds per condition, cycling the focal position across all 36 founders
exactly once. Total: 5,184 worlds. The two expression treatments share the same
initial physical and genetic state. Outcomes distinguish global extinction, loss
of the focal allele, its fixation among remaining individuals, and mixed allele
states at the horizon. Per-tick allele counts and genetic-event accounting permit
separating transmission, birth, death, mutation and cultural behavior.

Expression changes ecological feedback and population sizes, so the neutral marker
control is measured, not assumed to have the constant-population fixation baseline
1/N. A 30-tick coexistence or disappearance result is not a formal ESS certificate.

Mating is restricted to the current group and migration is disabled in this assay.
The mutant lineage therefore cannot leave its founder's group. Focal-group carrier
counts, population, frequency and outcomes are reported separately. A globally fixed
allele can reflect extinction of the other disconnected groups, not invasion into
those groups. This is a structured within-group challenge plus between-group survival
comparison, not a well-mixed 36-founder invasion experiment.

## Institutional challenge

One challenger society is placed among two incumbents, in both directions for all
three mechanisms. All three challenger locations are counterbalanced inside each
seed. Ecology, accountability and exit vary; temptation=5, genetic expression=0.5,
and institutional learning=0.3 are fixed. No institutional mutation occurs.
There are 30 independent seed blocks per cell: 6,480 worlds.

This starts at one-third institutional frequency, not infinitesimal rarity.
Institutional copying is a costly cultural procedure, not reproduction of a
societal organism. Record original-site outcomes, rule occupancy, institutional
lineage occupancy and adoption events separately. Occupying all surviving sites
can happen because rivals died, not because anyone adopted the rule. No group-
or society-level ESS is inferred from those observations.

## Viability controls

All-C and all-D populations, both temptation levels, both accountability settings,
all ecologies and all three homogeneous regimes: 2,160 worlds over 30 seeds.
No mutation, cultural/institutional copying or migration. These controls expose
structural demographic failures rather than silently treating them as selection
against a preferred target.

## Analysis unit and missing outcomes

Main comparisons use the INITIAL assigned regime (intent-to-treat); final adopted
regimes are recorded separately. Averaging rotations inside each condition/seed
prevents treating repeated sites and ticks as independent observations. Contrasts
are alternative minus neo-monarchy, with descriptive approximate Student-t 95%
intervals across independent seed blocks. These describe stochastic variation in
this model, not uncertainty about real nations. Many exploratory contrasts are
reported, with no multiple-testing correction or significance-based selection.

Population, deaths, births and other site totals retain extinct sites. Final allele
frequency is undefined after extinction; it is stored as null and the missing
seed blocks are reported. A metric comparison requires all rotations present and
finite for that seed. Population-extinction outcomes are never dropped just because
allele frequency is missing.

Local maturations per original founder are not founder-specific reproductive
success: migration changes site composition. Founder-origin parenthood records
follow founders after migration. Parenthood counts credit both parents and are
not unique offspring counts or transmitted genetic copies.

## Reproduction

```sh
python examples/generate_stress.py --workers 4
python -m unittest discover -s tests -p test_stress_experiments.py -v
```

Outputs are `examples/stress_v04_{factorial,alleles,institutions,viability}.json`
and corresponding summaries. Run-level summaries, parameters, initial hashes,
seeds, ledgers and challenge trajectories are retained. Complete main-factorial
individual events can be reconstructed from the deterministic engine and seeds;
they are not all duplicated in the archive. `--panel` selects one panel.

## Post-hoc mechanism-coverage supplement

After inspecting main endpoint coverage, a separately labeled accountability=0.5
slice was added across all24 remaining-factor cells,30seeds and3rotations:2,160
worlds. This activates detected profitable diversion rather than assuming controller
removal was exercised at q=0 or1. It changes neither engine nor main factorial and
is not falsely presented as prespecified. Run `python examples/partial_accountability_stress.py`,
then `python examples/summarize_stress.py` to rebuild combined provenance/overview.

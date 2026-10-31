# Operational multigeneration experiments (v 0.2)

This is a small, uncalibrated, finite-menu constitutional model—not a simulation
validated against political institutions, a forecast, or evidence of a political
winner. Corporate shareholder control is not hereditary monarchy. Resident
plurality is not an entire democracy; a declared objective is not demonstrated
expertise; unanimity with a default is not general anarchy.

## Reproduce

```sh
python -m institutional_lab.cli society --seed 0 --horizon 60
python -m institutional_lab.cli paired --seeds 3 --horizon 60
python -m unittest discover -s tests -v
```

Python APIs: `run_experiment(seed=0, horizon=60, assignment=RULE_ORDER,
migration=False, mutation_probability=0.0, material_weight=2)` and
`paired_experiments(seeds=range(3), horizon=60, migration=False, material_weight=2)`.
The last three experiment parameters and paired migration parameter are keyword-only.
All runs, failed batches and extinct sites remain in the output.

## What actually changes

Four sites inhabit one finite-resource world with one energy grid. Each starts
with six people, four mature and two dependent. Site endowment differences are
fixed independently of constitutions. The same food, care, production,
regeneration, spoilage and demography rules apply everywhere. Each mature adult
provides three labor units per abstract tick. Governance costs one labor unit.
Harvesting, care, governance, mining and migration compete for labor. Policies
reserve at most 20 energy/site; default solar supply is ample, so this scenario is
not a shared-energy scarcity experiment. No capital construction is proposed.

Every authorized executive submits the same two policies: care before mining,
or mining before care. Both prioritize food. Mining is capped at four units.
The mechanism chooses actual orders and allocations, not a label-only bonus:

* Shareholder: plurality weighted by issuer-specific share ownership.
* Resident vote: one vote per mature living resident.
* Technocratic: maximizes declared score `4*food + 3*care + mined_material`.
* Voluntary: unanimous first choices, otherwise the care-first default.

Common reported utility is `4*own_food + 3*own_care + care_for_own_children +
material_weight*own_dividend_claim`. The default material weight 2 is arbitrary,
not fitted to evidence; callers can vary it. Dividend claims are bookkeeping
returns on newly mined material: material stays in the issuer's stock, and is
not paid out or consumed. They are not additional physical material. No inferred
belief, strategic voting, private information, bargaining or learned preference
is claimed. Ties use deterministic lexical ordering.

Adults enroll on maturation or arrival. Each issuer starts with ten shares;
shares retain their issuer when an owner migrates, and nonresident adult owners
retain shareholder votes. Dead owners' claims transfer to their first living
adult child (including nonresidents), otherwise first local adult. If neither
exists the estate retains them. This common explicit probate rule conserves
shares; no ownership disappearance is used to predetermine failure.

A deceased executive is replaced using the same constitution. The common
candidate score is age/seniority, not measured competence. Candidates are local
living adults, and a live eligible member petitions. If no replacement is
available, only existing stored food is rationed: no executive production or
care is authorized. Replacement preserves stocks. All labor budgets, estates,
franchises and vacancies are updated before approval on the shared pre-tick
snapshot. Approved batches commit once atomically. An infeasible batch is
recorded, then a no-production/no-allocation fallback advances time: rejection
cannot freeze aging or hide extinction.

## Generations and mobility

Ticks are abstract, not years: maturity 4, gestation 2, maximum age 24. Each site
requests at most one rotating adult pair every three ticks, with conception
probability 0.75. All adults may gestate. Births inherit neutral markers with
mutation probability 0.02. Markers have no productivity, entitlement or fertility
effect. Genealogy depth and parent–offspring maturation events accompany
individual lifetime economic returns and reproductive outcomes. A child can
contribute two parental maturation events; this is not a unique-child count.
Institutional persistence, extinction, succession/replication and optional
exogenous rule mutation are reported separately. Persistence means a site's
population remains alive, not satisfaction, legitimacy or institutional quality.
This is not a demonstrated evolutionary stable strategy or endogenous
institutional selection process.

Optional migration checks every eighth tick for an adult non-executive with a
strict gain in stored-food-per-resident minus utility cost 1. Origin must afford
both the current food allocation and move. One candidate per batch may move,
carrying food 1, physically consuming food 1 and labor 1. The atomic mobility layer
reserves origin assets, feeds at origin and moves residence/assets at tick end.
Babies born in that tick remain at the gestator's pre-move site; no automatic
family transfer. Admission/capacity policies are available in the mobility API,
not exercised here. Default scenario can produce zero moves: enabling the option
does not fabricate migration. Individual securities never change issuer.

## Matched comparison and limitations

The paired runner executes four cyclic assignments per seed. Every assignment
has exactly the same initial physical/population hash: stocks, ages, identities,
parentage, neutral markers and ownership. Cycles counterbalance fixed sites, but
are not all 24 permutations or a randomized empirical trial. Initial seeds match;
once policies produce different births/deaths the shared demographic random
stream is consumed differently. **No pathwise common-random-number guarantee**
is claimed. Migration creates spillovers, so site outcomes are not independent.

Default material_weight 2 produces only occasional disagreement in this benign
endowment. Agreement is a result, not evidence that these real-world political
systems are equivalent. There is no forced winner, significance claim or survivor
filter. Sensitivity to utility weights, scarcity, default policies, estate law,
proposal menus and demographic assumptions is essential before interpreting even
model-internal comparisons. The example JSON records raw model output, not proof.

## Included run observations (not comparative political evidence)

`python examples/generate_societies.py` recreates the full seed 0 baseline,
compact four-assignment runs for seeds 0–2, and material-weight/mutation/migration
diagnostics. Compact files omit tick traces, not extinct sites or dead people.

At horizon 60, seed 0 has 54 births and 55 deaths; seed 1 has 54 births and 56
deaths; seed 2 has 43 births and 50 deaths. These demographic totals are identical
across each seed's four assignments. In seed 2, site S3 becomes extinct at tick
54 under every assigned rule. These failures remain in all four outputs. Maximum
pedigree depths are 5–6. Across these 12 runs there are no rejected batches;
forced infeasible batches and extinction accounting are tested separately.
Policies mostly agree (0–4 production-first choices per run). Material utility
weights 0, 2 and 5 on seed 0 do not change the reported births/deaths. Default
migration diagnostics can have zero committed moves; a separate unequal-food
fixture tests a real movement with conserved issuer shares and charged costs.
These largely null differences are not suppressed or reframed as a winner.

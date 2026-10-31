# v0.11: predeclared viability screening and clean invasion controls

This is a two-stage synthetic mechanism study. No profile is fitted to human
fertility, life expectancy or genetic data. The original scientific files and selection rule were frozen before diagnostic
outcomes. Two engineering corrections were requested during execution: include
treaty escrow in total edible stocks and align held-out burn-in with the72-tick
diagnostic age. The first attempt completed before a requested stop took effect.
A terminal-log check inadvertently exposed its no-profile selection after those
correction requests. The entire original attempt and its19 exact frozen sources
are retained in `validation/v11_superseded_attempt_20261030T045513`. The corrected
freeze/replay is therefore **not an untouched preregistration or an independent
second sample**. It changes no diagnostic physical parameters, profiles, seeds or
selection order; all384 complete engine hashes are compared with the first attempt.
A second-stage freeze still precedes any genuinely held-out challenge. No political winner, payoff advantage or significance result
is used to select a profile.

## Diagnostic stage

Run 384 worlds: eight profiles × three resource environments × four fertility–care
resident vectors × four discovery seeds (100,101,102,103), each for 72 ticks.
The four vectors 00,01,10,11 assign fertility and investment independently. Every
world starts with the same mixed three-regime assignment; selection does not rank
or privilege a regime. All other inherited dispositions retain paired independent
founder draws. Record every society separately, including abandoned societies.

The eight profiles are in this fixed order:
1. Full mechanisms, bond cost1, maximum age12.
2. Full mechanisms, bond cost1, maximum age24.
3. Full mechanisms, bond cost0, maximum age12.
4. Full mechanisms, bond cost0, maximum age24.
5–8. The same order with conflict disabled, resistance disabled, and social
expression off. This is a bundled low-friction ablation, not a pure war-cost
parameter. It leaves reproductive care, paid bonds, resource planning and actual
baseline franchises/allocations in place. It is not a claim that low friction is
politically or morally preferable.

All profiles have zero initial minerals to ask whether a renewable economy can
support the tested population without a temporary exhaustible subsidy. Growth,
stock and food accounting remain the unchanged v0.10 engine. Doubling maximum
age changes an explicit life-history assumption; it is not empirical calibration.
Mutation and cultural innovation are off, while horizontal learning and costly
institutional copying remain. Exit is blocked in this bounded study.

### Fixed operational gate

Demographic conditions use the final twelve ticks:
- Final population at least12 and adults at least6.
- At least one maturation and maturations at least as numerous as deaths of
  agents who were adults at the beginning of their death tick.
- Final population at least75% of the population twelve ticks earlier.

Resource conditions use the final twenty-four ticks:
- Every group occupied at the endpoint has positive renewable stock.
- Across those occupied groups, summed regrowth is at least summed harvest over
  the window. Empty-group regrowth cannot compensate for occupied-group losses.
- Edible food stores in societies occupied at the endpoint do not decline across
  that same window; treasury or household drawdown cannot substitute for renewal.
  Record global and per-society food changes and the selected accounting boundary.
- Total edible inventory, including treaty escrow, does not decline globally over
  the same24 ticks. Escrow release cannot make consumption of prior stores look
  like sustainable fresh production.

These are explicit finite operational criteria, **not** a stationary-distribution
or asymptotic-growth test. They allow population variation and pool societies.
Report all gate components, founder survivors, each site's population/adult/role
counts, stock changes, food sufficiency and inventory trends. A profile passing
this gate need not sustain every government or every reproductive strategy.
Seventy-two ticks exceed all founders' maximum lifespans in both profiles.

For each environment, choose the first profile in the fixed order for which at
least one of the four resident vectors passes in at least three of four discovery
seeds. Keep all four resident pass rates for every profile, including later
passing profiles that were not selected. At most one profile per environment is
selected, never whichever produces the highest fitness or best political result.
If none passes, select none, publish the failure map, and do not expand or relax
the grid to manufacture a viable case.

## Held-out challenge stage

Freeze selected profiles, all conditions and source hashes before held-out seeds
1000–1007 are run. Seeds are disjoint from discovery. Each world has72 burn-in
ticks and48 follow-up ticks, with three cyclic regime/site assignments averaged
within seed. The same operational gate is checked at the end of burn-in, plus
presence of an adult at the deterministically selected focal site. A failed prefix
is retained as unexposed; it is not counted as mutant defeat. Passing a discovery
screen does not ensure all held-out residents or sites pass.

### Complete four-vector menu

For each selected profile, test all four homogeneous fertility–care resident
vectors. Each resident has three alternative-vector introductions and one shared
neutral-origin arm. This is 4×4×8×3=384 worlds per profile. The focal adult is
chosen by a fixed seed/site index before observing future outcomes.

Both locus origins are traced in every arm, but the main ancestry comparison
uses only the loci actually changed: a single-locus origin for one-bit mutants,
and their intersection for two-bit mutants. Keep both marginal origin paths,
all four actual phenotype counts/frequencies, and joint ancestry trajectories.
An unchanged allele inherited from a resident can preserve a mutant phenotype
without preserving a focal ancestry tag. A recombinant phenotype can disappear
and return. Therefore origin loss is not automatically strategy extinction, and
joint ancestry is not a single linked gene. No universal scalar combines allele
transmission, pedigree persistence and societal welfare.

All twelve directed changes are covered, including high-fertility/low-care versus
low-fertility/high-care. This exhausts these four binary vectors, not continuous
fertility schedules, conditional strategies, all other loci, or every mutant.

### Actual status-quo institution controls

For each selected profile, compare three named franchise-rule installations with
one untouched-rule control:4×8×3=96 worlds. The initial population has independently
drawn reproductive loci. Record the complete actual regime configuration after
burn-in, not merely its initial assignment.

Institution-origin labels are reset identically as behavior-neutral tracing
metadata. The neutral arm does **not** restore or otherwise change any actual
constitution, controller, resources, people or RNG state. A treatment changes only
the selected site's franchise rule, leaving the controller in office. If the
requested rule already is the actual incumbent, label it a no-change treatment.
This is a finite one-of-three intervention, not an epsilon-rare mutant.

Compare occupied sites retaining both the focal origin and its effective rule,
and origin persistence separately. Report the actual incumbent and composition,
no-change counts and conditional descriptive results. Pooling evolved incumbents
estimates installation versus an evolved mixture, not a homogeneous X-against-Y
ESS. No government is declared stable from its name or persistence alone.

The maximum held-out budget is 3×(384+96)=1,440 worlds. The combined maximum is
1,824 worlds. If fewer profiles pass, the smaller predeclared experiment is the
result, not permission to substitute a failed profile.

## Pairing, inference, retention and stopping

Paired arms must share a hash of the complete pre-intervention instance state,
including every Random state, hidden cache, pedigree, resources and bond state,
and the same focal actor/site. Different paths after intervention need not retain
synchronized random draws. Controls must preserve actual regimes exactly.

Independent seeds, not agents, ticks, rotations or societies, are replication
units. Primary statistics average all three rotations inside each held-out seed.
Undefined exposure-dependent metrics remain undefined. Report approximate95%
Student-t intervals as unadjusted descriptive simulation uncertainty, not human
population confidence intervals. No extra seeds/horizons are added for significance.

For every world retain complete configuration, snapshot history, ledgers, phenotype
counts, prestate evidence, full-report/state hashes and event-stream hashes.
Challenge worlds also retain marginal/joint origins and institutional trajectories.
Complete new-layer histories are retained for discovery seed100 in every cell and
held-out seed1000/rotation0 in every cell. Legacy all-world histories are omitted
and require exact replay. Gzip JSONL shards contain at most64 worlds and12MB.

Prespecified exact replays use the first profile/resident11/seed103 in each
environment for diagnostics. For each selected profile, replay joint10→01,
institutional statusquo and installation of neo-monarchy at seed1007/rotation2.

All inherited engines, v0.10 experiment code and its protocol remain unchanged.
The current package-version metadata deliberately advances to0.11. Study-specific
source files, helper, tests and this protocol were initially frozen before outcomes;
the disclosed correction freeze precedes replay but follows original outcome
exposure. It must not be represented as an unseen-outcome validation sample. Stop
when the fixed diagnostics, selected held-out assays, accounting checks, independent
replays and complete report are finished. A null or no-pass result is an outcome.

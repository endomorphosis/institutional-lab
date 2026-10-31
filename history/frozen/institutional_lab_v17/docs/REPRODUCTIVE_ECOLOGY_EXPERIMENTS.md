# v0.10 predeclared reproductive and resource-strategy pilot

This protocol is frozen with the executable model and tests before the main
outcomes. Development smoke runs establish API, accounting, activation and runtime
only. They are not study observations and do not choose winning parameters.

## Interpretation

Five hypothetical inherited binary dispositions separate fertility/birth spacing,
parental investment, status-based mate choice, concurrent pair-bond capacity, and
resource stewardship. They are not identified human genes, ethnic categories,
clinical diagnoses, or a claim that humans fall into r/K types. Status choice is
not concurrent partnership, kinship is not a marker/tag, and institutions have no
genome. All mating has the model's bilateral availability/acceptance constraints.
The baseline symmetric two-parent reproduction is not a human gestation model.
A separate complementary-role sensitivity requires opposite abstract roles and
assigns the birth interval to role 0 only. Roles are independently drawn, not
ethnic types or identified sex-linked genes; role-conditioned results are
descriptive small-sample checks, not human sex-specific estimates.

The main aim is a map of conditional invasion and failure, not selecting the
highest-population treatment and calling it an ESS. With finite mineral stocks,
the tested economy is generally nonstationary. Its outcome is transient strategy
persistence, not an equilibrium ESS. The mineral-free renewable comparison also
needs a demonstrated stationary resident distribution before any asymptotic ESS
interpretation; this short pilot does not establish one.

## Fixed suites

The complete pilot is **2,952 world-runs**. All assays use a fixed 12-tick resident burn-in and 36 subsequent ticks. No world
is restarted, extended, or excluded because a strategy lost or an interval was
inconclusive. All three original ecological resource levels are retained.

1. **Individual introductions: 1,440 worlds.** Five loci, both directions (one
   allele into a homogeneous opposite-allele resident background), intervention
   versus a same-locus neutral-origin control, three ecologies, seeds 0–7, and
   three cyclic assignments of the three governance regimes to physical sites.
   The other new loci have their independently generated, paired founder values.
2. **Pedigree-cluster interventions: 288 worlds.** Investment and stewardship,
   both directions and neutral controls, three ecologies, seeds 0–3, and the
   three regime rotations. After burn-in, select a focal adult and its living
   adult parents, children and shared-parent siblings. The cluster can span
   physical groups; it is not an ethnic or marker-defined group. Report its
   actual size, overlap with physical groups, excluded immature kin and initial
   fraction. Tag each cluster member at the same locus and sum disjoint inherited
   source tags. This coordinated finite perturbation is not a rare individual
   mutation or a group-fission process, and cannot prove group-level ESS.
3. **Institution interventions: 324 worlds.** Each of the three regimes is a
   uniform resident background. Compare two challenger regimes and a same-regime
   neutral institution-origin control, three ecologies, seeds 0–3, and each of
   three focal physical sites. A challenger replaces one of three institutions
   after burn-in; this is explicitly a finite 1/3 intervention, not epsilon-rare.
   Origin labels are reset identically in paired arms before the intervention.
   Adoption/copying thereafter follows the model's existing costly procedures.
   The experimental replacement itself is an external intervention, not a claim
   that real regime change is free or automatically legitimate.
4. **Complementary-role introductions: 288 worlds.** Pair capacity and status
   choice, both directions and neutral controls, three ecologies, seeds 0–3 and
   three regime rotations. Record the focal adult's role and report secondary
   within-role contrasts with explicit exposed counts. Do not pool this with
   symmetric reproduction as though the fitness functions were identical.
5. **Two-locus combinations: 288 worlds.** Fertility + investment and pair
   capacity + status choice, high/high into low/low and the reverse, each with a
   neutral control, three ecologies, seeds 0–3 and three rotations. Introduce both
   loci in the same adult. Retain each marginal origin path, the intersection of
   the two independently inherited origins, and joint phenotype frequency. An
   independently recombining combination is not an indivisible inherited bundle;
   its two origin counts must not be summed as if they were distinct people.
6. **Assumption stress panel: 324 worlds.** Nine profiles, three ecologies,
   seeds 0–3 and three rotations: reference; regrowth fraction .05 rather than .2;
   initial minerals zero; parental care budgets and birth endowment zero;
   strict upward choice (status threshold -1); permissive status acceptance
   (threshold 10000, while ranking preferences remain); planning horizon 1;
   zero bond-maintenance cost; and cheap exit (probability .3, cost 0). These
   check bounded mechanisms, not all possible interactions or individual
   invasion differences under every assumption. In the symmetric model,
   mutually strict upward requirements cannot both be met. That is a stated
   preference-compatibility failure, not a universal prediction about humans.


Genetic mutation at all modeled loci and cultural innovation mutations are zero
in introduction suites; existing horizontal cultural learning and institutional
copying remain. Exit is blocked in the main introductions; the separate cheap-exit profile is
a limited sensitivity check. Holding it fixed is not
proof that results hold under open migration or competing jurisdictions. Full
resolved configurations and all initial matching hashes are retained.

## Resident viability and matching

The focal adult is selected from a predeclared rotating physical site and then
from sorted eligible adults using seed-dependent indexing, without looking at
future outcomes. A viable introduction requires a living adult at that site.
Report, separately, population and adult counts at burn-in, births and maturation
during burn-in, food adequacy, whether all residents are near the imposed maximum
age, and focal-site absence. A positive population alone is not an equilibrium or
proof of reproductive replacement. If no focal adult exists, retain both paired
worlds as `not_introduced_no_eligible_adult`; do not turn this into mutant loss.

The complete pre-intervention report/state hash must match between mutant and
neutral control, including the focal person's age, food, parental status, bonds,
genomes, pedigree and all resources. The rare allele changes only the focal locus;
the neutral arm attaches an origin label without changing its value. As paths
diverge, shared starting RNG seeds no longer imply synchronized subsequent draws.

## Outcomes and independent units

Report same-locus origin mass and adult origin mass, their time integrals and
frequencies, reproductive/matured offspring outcomes, allele frequency, origin
loss, world extinction, fixation and right censoring. Frequencies in an extinct
population are undefined, never zero or a success. Distinguish an origin tag
following a transmitted locus from generic pedigree ancestry. Birth counts are
not reproductive value, and founder survival at a horizon exceeding maximum age
is structurally zero rather than evidence of genetic neutrality.

Report each physical group's and society's population, maturity/reproduction,
food sufficiency, resource stocks/exhaustion, regime persistence and institutional
origin spread. Kin-cluster copies cannot be interpreted as group reproduction
because groups do not fission/reproduce in this model. The inherited institution-origin label can persist through an internal regime
change, so report both label occupancy and joint label-plus-challenger-rule
occupancy, as well as the actual regime path. Institutional persistence,
biological reproductive success and welfare can disagree; no scalar combines
these into a universal social fitness value.

Average the three rotations/focal sites within each seed before contrasts. The
independent replication unit is the seed, not an individual, tick, group or
rotation. Report all predeclared contrasts, approximate two-sided 95% Student-t
intervals, missing seed blocks and the number of viable introductions. Four-seed
secondary suites are low-powered. Intervals are descriptive simulation variation,
unadjusted for multiplicity, not empirical uncertainty about human populations.

For each locus/environment report both directional paired contrasts. A positive
rare-v-neutral origin contrast is finite-horizon invasion evidence under that
resident background. Both positive directions suggest frequency-dependent
coexistence may be possible, but do not prove it. Both negative directions suggest
bistability may be possible, but do not prove it. An unresolved contrast remains
unresolved; equality, extinction and no exposure cannot establish ESS.

## Exact analytical companion

Separately evaluate symmetric two-strategy payoff matrices with exact rational
arithmetic. For row-player payoffs, resident R is a pure ESS against M precisely
when RR > MR, or RR = MR and RM > MM. Exact ties in both conditions are neutral,
not strict ESS. Include coordination/bistability, anti-coordination/mutual
invasion with an interior ESS, dominance, neutrality and a second-condition ESS.
Exhaustively check all 625 integer matrices over [-2,2], each ordered resident,
against a sufficiently small exact rational mutant share. These are true
conditional statements about those games, not a proved reduction of the ABM or
an empirical conclusion about human society. A separate resource-restraint
game expresses payoffs in hypothetical reproductive-value units: R/R = u+2b-c,
R/O = u+b-c-k, O/R = u+b+g-p, O/O = u+g. Here b is ecological benefit, c the
restraint cost, g private overharvest gain, p conditional sanction and k its
enforcement cost. With nonnegative p and k, restraint is ESS exactly when
b+p > c+g. Include cases where restraint alone, overharvest alone, and both
pure strategies are ESS. These parameters are not fitted from the ABM.

## Freeze, retention and stopping

Freeze the engine inheritance chain, experiment runner, exact-game classifier,
this protocol and experiment tests. Save resolved design, Python version and
UTC timestamp before running outcomes; reject source changes during the study.
Retain deterministic gzip JSONL shards of at most 128 worlds in fixed design
order, each capped at 12,000,000 compressed bytes. A size-cap failure is reported,
not resolved by silently discarding fields. Retain compact rows for every world with configuration, intervention,
matching, all food/mineral/new-locus conservation ledgers, final full-report hash,
complete introduction paths, aggregate event counters and full event-stream hash.
Retain complete new-layer events for seed 0 / rotation 0 in each condition only.
Legacy all-world event histories are deliberately omitted and reproducible from
source/seed; this is not a claim that compact accounting reconstructs them alone.

Predeclared replays use final seed/rotation 2: abundant individual high-fertility;
constrained kin high-investment; abundant complementary-role high-capacity;
abundant high fertility/investment bundle; abundant resident-vote challenger
into neo-monarchy; and scarce renewable-only resource profile. Stop once all frozen worlds, invariant checks, independent analysis,
formal checks and replays complete and all results (including null and opposite
results) are delivered. Do not expand seeds/horizons to get a desired verdict.

## Development checks outside the study

Nonstudy seed 1009 tested fixed API/accounting/runtime at 12+36 ticks in abundant
individual fertility, constrained kin investment, abundant complementary pair
capacity, abundant uniform neo-monarchy and scarce resource reference. Runtimes
were approximately .18–1.75 seconds each before final audits. These smoke worlds
are not included as data and were not used to tune a preferred strategy.

Secondary exposure-conditioned contrasts average viable paired rotations within
each seed and report their counts. Primary complete-assignment contrasts remain
undefined if any rotation is undefined. Do not silently replace one estimand
with the other or treat failed resident establishment as mutant loss.

Matured-parenthood after introduction can include children conceived before the
intervention and maturing afterwards; it is a post-introduction outcome, not a
claim that every such child inherited the introduced allele. Same-locus origin
paths supply the separate genetic transmission measure. Record first mineral
depletion only for initially positive mineral stocks; renewable-only starts at
zero and is not counted as an extraction-induced depletion event.

A two-locus origin intersection can disappear and later reassemble while both
marginal origin labels survive. Bundle irreversible origin loss therefore
requires loss of at least one marginal origin; transient joint absence and
reassembly are separate counters. Do not apply single-locus absorbing-loss
logic to recombining joint genotypes.

The raw count of sites currently using the named challenger regime is a
descriptive level only: a neutral resident starts in three sites while a
challenger starts in one. It is excluded from paired contrasts. The joint
origin-plus-rule occupancy starts from the same one-site exposure in both arms
and is the primary institutional-persistence contrast.

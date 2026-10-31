# v0.11: viability screening and clean intervention limits

This extension addresses assay design, not the discovery of human reproductive
or political genes. It preserves the v0.10 physical model unless an explicitly
identified new module says otherwise. A viable synthetic baseline and a correctly
paired control improve an experiment's interpretation; they do not make its
parameters empirically calibrated or establish an evolutionary stable strategy.

## Demographic viability before strategy comparison

A population that survives to an arbitrary endpoint can still be headed toward
extinction. A long-lived founder cohort, stored food, temporary mineral capital,
a favorable demographic phase, or hard population caps can conceal failure of
replacement. Viability diagnostics must retain population, births, deaths,
surviving maturation, juvenile/adult and reproductive-role composition, nutritional
adequacy, renewable stocks and nonrenewable depletion over the declared window.
They must distinguish a reproductive cohort from merely crossing maturity age.

A predeclared finite viability gate is a screening rule, not a proof of a
stationary resident distribution, bounded variance, long-run replacement or
resistance to arbitrary ecological shocks. A population can pass one finite
window and fail later. Conversely, a stringent screen can reject a potentially
viable but fluctuating population. Report the thresholds, pass/fail components
and all candidate outcomes rather than only the chosen baseline.

If baseline candidates are selected using simulations, separate discovery seeds
from held-out invasion seeds, freeze the selection rule before discovery outcomes,
and freeze the selected candidate set before invasion outcomes. No candidate may
be chosen because it favors a desired government or reproductive strategy. Report
what conditioning on the feasibility screen changes: conclusions apply to the
selected resource/demographic assumptions, not all candidate environments. A
failed held-out resident is retained as a failed assay; do not retune or restart
it until it survives. Selecting synthetic budgets is not empirical calibration.

## Institutional controls

The status-quo arm must keep the constitution actually present at the intervention
time, not restore the label assigned at initialization. Endogenous replacement
can change constitutions during burn-in. Record the complete actual pre-regime
configuration, controller, resources, population and introduction site. Compare
arms from the same full pre-intervention state, including random-generator state
where continuation depends on it.

An origin label can be attached in both arms without constituting a governmental
replacement. The label is a tracing device, not a biological gene. An introduced
institution may retain its lineage label after its rule changes, so report both
label persistence and label-plus-rule persistence. A challenger identical to the
actual incumbent is a no-change case, not a novel invasion. Regime-neutral
continuation should be checked against an uninstrumented continuation to establish
that tracing itself does not alter physical or political dynamics.

Replacing one of three institutions is a finite intervention, not an infinitesimal
mutant. If the installation is imposed externally, the experiment does not model
its real political cost, consent or legitimacy. Measured outcomes concern the
specified installed rule, incumbent background and endogenous replacement system.
They cannot establish the superiority of all real-world monarchies or democracies.

## Reproductive strategy space

Fertility and parental investment have four binary combinations. Enumerating all
four resident vectors and their specified alternatives closes the omission of
high fertility/low care versus low fertility/high care, but not every life-history
strategy. Age-specific schedules, continuous budgets, conditional plasticity,
partnership responses and alternative reproductive roles remain outside a four-
strategy menu unless explicitly implemented.

Under independent inheritance, two strategy loci are not a permanently inherited
package. Retain marginal locus-origin paths as well as the joint intersection and
actual strategy-vector frequencies. A missing joint combination can reassemble
while its component origins survive. Do not equate temporary joint absence with
irreversible loss or sum two locus-origin copies as two individuals. Introducing
two variants simultaneously is a coordinated finite perturbation; it is not two
independent tests or necessarily a naturally frequent mutation.

A joint ancestry tag is not the phenotype itself. In a 00 resident population,
a 10 challenger can produce a 10 child by transmitting fertility 1 while the
resident parent transmits care 0. That child has the challenger strategy but not
both challenger-founder origin tags. Report the actual four strategy-vector
counts/frequencies and the changed-locus allele paths in addition to ancestry.
Otherwise neutral segregation of an unchanged locus can be mistaken for loss of
the adaptive strategy. Even when both loci change, recombination can spread or
reassemble phenotypes through descendants with different origin combinations.

## Fitness and inference

Individual mature offspring, a named allele's transmitted copies, related-family
persistence, institutional replication, societal population and welfare are
separate outcomes. Pedigree relatedness does not turn a spatial or ethnic group
into a reproducing genetic unit. A Price decomposition can partition a measured
change but does not alone identify causal group selection.

Finite replicated invasion results can reject a restricted stability claim by
showing invasion under its stated assumptions. Failure to resolve a difference
cannot certify ESS. The standard game-theoretic ESS condition also requires the
second-order comparison when mutant and resident tie against residents. An
age-structured, environmentally changing simulation needs an appropriate invasion
fitness definition and resident ecological attractor; a short-run count cannot
substitute for these. Exact analytical companion results must identify their own
payoffs, admissible strategies and assumptions rather than claim automatic
refinement of the full simulation.

Repeated ticks, descendants, rotations and related groups are not independent
replicates. Retain declared independent seed blocks, missing exposure, extinction,
selection and censoring denominators, all planned contrasts and multiplicity
qualifications. Fixed sample sizes and horizons must not be extended in response
to an unfavorable or inconclusive outcome. Validation establishes implementation
consistency, not truth of the behavioral or biological assumptions.

## Executed v0.11 accounting revision and independent audit

The completed original attempt is retained under
`validation/v11_superseded_attempt_20261030T045513/`. It was not aborted:
terminal-status inspection exposed its no-selected-profile result. The requests
to include treaty escrow in the food screen and to match the heldout burn-in to
72 diagnostic ticks preceded that exposure. The corrected repeat was explicitly
authorized as an accounting revision, not an unexposed new experiment. All 19
archived source hashes match the original freeze. All 384 original/corrected
full engine report hashes, complete state hashes including RNG state, and physical
configs match exactly. The repeat supplies no additional independent replicates.

The implemented gate checks population and adult floors, recent surviving
maturation and adult replacement, population retention, positive occupied-group
stocks, occupied-group biomass nondepletion over 24 ticks, occupied-society
available-food nondepletion over 24 ticks, and global total-food nondepletion over
24 ticks **including funded treaty escrow**. The escrow regression funds and
settles actual treaties, consumes released food, and establishes that flat
available food cannot conceal a decline in total food. This is an accounting
fixture, not a natural-outcome estimate. Last-12-tick 80% renewable coverage is a
descriptive field, not the final pass criterion.

One of 384 worlds passes the corrected screen. None of the fixed profiles reaches
at least three passing discovery seeds out of four for any resident strategy in
its ecology. Consequently both heldout invasion panels contain **zero worlds**.
There are no executed invasion-effect estimates, institutional rankings, or
stationary ESS findings. A single finite pass is not an ecological attractor or
an empirically calibrated human society. Failing this screening menu does not
prove that no viable parameterization exists.

`validation/v11_independent_results.py` does not import the experimental runner or
viability helper. It independently verifies both source/artifact sets, stage
links, all 384 complete snapshot histories, gate checks, food/mineral/allele
ledgers, all-four-strategy census and fixed-order selection. It reuses only the
previous independent event-accounting verifier to reconstruct 96 retained detailed
worlds: 242,230 behavioral events and 14,603 trait events. Six additional direct
engine replays across all three ecologies match both full reports and full states.
The result is retained in `validation/v11-independent-results.json`.

Neutral-control, segregation and full-strategy-design unit tests establish those
implementation properties. Because no heldout panel ran, they are not empirical
evidence that any challenger resists invasion or defeats an incumbent. Next work
should diagnose independently justified demographic/ecological mechanisms and
calibration targets before declaring a new, separately frozen exploratory design;
it should not relax this failed gate or silently select a favorable seed.

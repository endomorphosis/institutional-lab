# v0.9 predeclared social-genetics pilot

## Status and interpretation

This document is the design, not an outcome-dependent argument. Its SHA256 is
frozen with executable sources before the main runs. The separate results report
may be written afterwards; the design and model are not retuned to select a
preferred regime or favorable trait result. Debugging/smoke runs test invariants
and API integration only, and are not main-study observations.

All loci are hypothetical binary variables in a synthetic model. There is no
identified human gene, estimated human heritability, innate ethnic behavioral
type, or empirical political conclusion. Social ancestry labels, cultural tags,
kinship, arbitrary visible markers, inherited dispositions, learned norms, and
institutional rules are distinct variables. A state has no genome. `state`
expression means inherited preferences of individual actors can affect their
choices through an institution, not that institutions are biologically inherited.

## Questions and fixed budget

The main pilot consists of **864 world-runs**, each **60 ticks**, with independent
seeds **0–7**, three ecologies (abundant, constrained, scarce), and all three cyclic
assignments of the existing regimes to physical sites. The starting population is
36, in six groups of six, as in v0.8. Rotations and sites are correlated repeated
observations within a seed, not independent replications.

1. **Expression panel (288 worlds):** new social-trait expression `off`,
   `individual`, `state`, or `both`, with the same inherited starting traits,
   people, identities, political states, resources and legacy mechanisms.
2. **Introduction panel (576 worlds):** for each new exploitation and resistance
   locus, introduce one high allele into a low background and one low allele into
   a high background. Each has its own same-background, same-focal-founder,
   same-locus **neutral origin-marker** control. Thus there are eight arms per
   ecology, not comparisons to a globally expression-disabled drift world.
3. **Controlled mechanism assay:** no population-fitness claim. Visible-marker
   matching is compared to mismatching, with recognition error 0, .25 and .5 and
   helpful vs non-helpful marker-bearing recipients (false beards). Each of the
   eight seeds uses 128 keyed recognition observations per dyad with no physical
   time evolution; these are probability probes, not 128 biological replicates.
   A separate
   linked/unlinked inheritance comparison uses expression-off abundant worlds,
   8 seeds, 8 ticks, zero linked recombination versus unlinked recombination .5,
   no new-trait mutation, and initial marker/recognition/help haplotypes 000
   and 111 alternating by founder ID. These extra 16 worlds check transmitted
   sources/recombinants, not long-run evolutionary equilibrium.

The main configurations use temptation 5, blocked exit, institutional learning
.1, institutional mutation 0, linked marker/help inheritance, and otherwise the
frozen v0.9 defaults. This is a narrow initial pilot, not an exit-cost robustness
study. The complete resolved configurations are retained per world. No parameter
is calibrated to make a rule, genotype or cultural strategy win.

`off` disables only the new v0.9 social expression. It deliberately leaves v0.8
cultural politics and the older genotype/culture/ecology mechanisms intact. It
is **not** a claim that all inherited behavior or all politics is absent.

In introduction worlds, new social mutation, older trait mutation, older genetic
mutation, cultural mutation, attitude mutation and ideology innovation are zero.
Horizontal cultural learning remains present and separately measured. The
nonfocal new loci remain identically generated across each matched pair. The
focal founder is `12 * ((seed + rotation) % 3) + ((5 * seed) % 12)`.
Within each seed this covers all three physical sites and all three initial
regimes; over eight seeds every physical group receives four focal founders.
Both local groups and founder positions are covered (positions 0 and 5 occur
slightly more often because eight is not divisible by six). Global initial
frequency is 1/36 and focal-group initial frequency is 1/6. Resource, age,
identity, old/new genome, attitudes and political starting-state matching are
checked before the intervention. High and low introductions have different
resident backgrounds and are never pooled as interchangeable perturbations.

## Predeclared estimands

Primary whole-world outcomes are final population, births, matured offspring,
deaths, consumed food divided by maintenance need, and founder matured
parenthood events. Parenthood events count two parents for one child; they are
not unique children or transmitted focal-locus copies. Final resources are
secondary, not a sufficient biological-success endpoint.

Primary introduction outcomes are final living same-locus origin-marker mass,
marker mass-time, focal founder offspring, focal founder matured offspring,
focal founder survival, and mutually exclusive loss/world-extinction/fixation/
right-censoring fate. Exact-zero loss is distinguished from world extinction;
empty populations have undefined frequencies, not zero-valued frequencies or
fixation. A low origin-marker count by 60 ticks is not an ESS or inevitable
long-run loss claim.

Selection decomposition retains survival and reproduction components separately
from Mendelian source sampling and mutation. The trait ledger records inherited
birth copies, directional mutations, deaths and interventions, with census
closure checked by the engine. Whole-world migration redistributes people but
cannot create allele copies. Founder genotype contrasts are descriptive
associations, not randomized allele-treatment estimates. The paired rare-vs-
neutral comparisons, not unadjusted final allele frequency, identify the tested
finite-horizon intervention contrast.

Cultural attitudes, political grievance/resistance norms, cultural copying,
institutional adoption and initial-regime site outcomes are separately labeled.
An allele-frequency change is not automatically a cultural change, and neither
is automatically an improvement in welfare. Initial-regime outcomes remain
intent-to-treat by starting site even when the institution changes.

## Planned contrasts and uncertainty

Within each ecology: individual-minus-off, state-minus-off, both-minus-off,
both-minus-individual, both-minus-state; plus the factorial interaction
`both - individual - state + off`. Introduction contrasts compare each rare
variant only to its named same-background neutral control, in both directions.
All three initial regimes are reported without choosing a winning regime by
looking at outcomes.

Average the three rotations **inside each seed**, then compute treatment minus
baseline for that seed. Report the mean, sample SD and approximate two-sided
95% Student-t interval across eight independent seed blocks. These intervals
are descriptive model seed variation, unadjusted for multiplicity, not empirical
confidence about humans. All planned contrasts are retained, not only intervals
excluding zero. A frequency missing due to extinction excludes the entire seed
from that metric's paired contrast and the missing count is reported; population
and survival retain extinct worlds as defined zeros. Identical initial seeds do
not synchronize subsequent random numbers after treatment histories diverge.

## Source freeze and retention (declared before outcomes)

Run `python -m institutional_lab.social_genetics_experiments --workers 4` from
the repository root. The runner refuses to overwrite its design-freeze JSON. It
hashes the engine inheritance chain, statistical helpers, runner, this protocol,
and experiment tests before outcomes, and rechecks after each panel. Any source
change invalidates the batch; no outcomes are silently mixed across versions.

Write gzip JSONL one world at a time, not a giant all-world history. Every world
retains its complete resolved configuration, intervention, seed and rotation;
pre-intervention matching hashes; full-report SHA256; exact resource and new
trait ledgers; event counts/numeric aggregates/event-stream SHA256; biological,
cultural and institutional metrics; founder outcomes by initial new genotype;
and (where applicable) the complete origin-marker path.

**Audit subset fixed now:** seed 0, rotation 0 in every condition. Retain complete
new social-trait birth/death/intervention events, complete new behavioral events,
including the new fields on political participation, and complete new selection
decomposition for these 36 main-study worlds. Do not
retain the bulky all-world legacy political history. Exact frozen-source replay
can regenerate it. This is a deliberate lossy storage protocol, not a claim that
the compact ledger alone reconstructs every event without running the model.

**Replay subset fixed now:** final seed, rotation 2, `scarce/both` and
`scarce/rare_high_resistance`. Regenerate and require the entire compact row and
full-report hash to match exactly. Publish replay attestations and artifact
SHA256s. Each compressed raw part must remain below 30 MB; target all new study
artifacts below 50 MB. No prior version's result is overwritten.

## Limits and stopping condition

Stop once all frozen cells complete, accounting/matching/activation checks pass,
controlled mechanism assays complete, two deterministic replays match, and all
results including null/opposite-direction outcomes are reported. Do not extend
seeds or horizons because an interval is inconclusive. This bounded pilot cannot
establish universal institutions, human genetic causation, ESS, rare-mutant
resistance against every strategy, or cultural/biological inevitability.

Nonstudy throughput smoke: seed 1009, 60 ticks, abundant/both was used only
for runtime/accounting/API validation before freeze, not for outcome selection.

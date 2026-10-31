# v0.7 gene–culture–institution competition protocol

## What this can and cannot decide

This is an **uncalibrated synthetic mechanism and finite-horizon invasion pilot**.
It asks whether specified inherited and culturally transmitted bias mechanisms
change realized competition, resource outcomes and institutional imitation under
three existing governmental procedures. A result can reject a claim *inside this
specified model* or identify parameter-dependent evidence. It cannot establish
that actual humans have these loci, that ancestry predicts behavior, that one
real-world ideology is genetically encoded, or that a government is universally
superior. Neither survival nor absence of a successful tested invader is an ESS.

The menu is fixed before the recorded outcome runs; wiring and conservation
smoke tests are excluded. No condition is dropped because its mechanism fails to
activate, its population disappears or its political result is inconvenient.
Prior-version engines and artifacts are not replaced.

## Shared fixed design

- **Independent seeds:** 0–7, eight blocks; a modest pilot with broad uncertainty.
- **Horizon:** 90 model ticks, not 90 human years; founders and descendants are
  followed beyond the prior 30-tick assay. Age and reproduction are stylized.
- **Ecologies:** all three inherited environments: abundant (per-group initial
  biomass/capacity/maximum regrowth 300/500/120), constrained (60/100/20), scarce
  (20/50/5). Regrowth remains stock-limited, so nominal capacity is not guaranteed
  carrying capacity or a claim of demographic viability.
- **Founders:** 36, in six groups and three societies, with the inherited matched
  physical states. Private-foraging output is 5. Exit probability is zero in Panels A/B (varied in Panel C) to keep
  territorial outcomes interpretable; local mating remains spatially structured.
- **Governmental assignments:** all three cyclic permutations of owner-voting
  neo-monarchy, resident voting and hereditary control. Each occupies each site
  exactly once per seed. They select procedures, not productivity bonuses.
- **Institutional imitation:** 0.1 opportunity by default; institutional mutation
  zero. Imitation is an explicitly separate copying process, not biological
  society reproduction or evidence of governmental welfare improvement.
- Full configuration, initial physical/social/latent-trait hashes, exact resource
  ledger and source hashes are retained. Physical/social states match across
  scenarios and assignments. Latent traits match before interventions within each
  resident-background family. A seed does not synchronize every later draw after
  pathways diverge.

## Panel A: multichannel competition, 360 worlds

Five scenarios × three ecologies × three assignments × eight independent seeds.

| Scenario | Intervention |
|---|---|
| reference | Full genetic, cultural, environmental and institutional channels |
| zero_genetic_expression | Existing cooperation-bit strength and new bias genetic weight set to zero; new centered traits retain neutral remainder |
| zero_horizontal_cultural_learning | New attitude learning plus existing strategy, ideology, organization and policy peer-copy rates zero |
| both_zero | Both preceding controls |
| zero_institutional_imitation | Institutional-learning rate zero only |

For the **new centered bias phenotype**, removed genetic weight is a neutral
contribution and does not give extra responsiveness to culture or environment.
The **inherited cooperation-bit decision rule is different**: setting its
`genetic_strength` to zero routes public-production decisions entirely through
the cultural strategy instead of the previous genetic/cultural mixture. Thus
this arm jointly removes new bias expression and replaces the inherited
cooperation-bit decision channel by culture; it is not a pure single-locus effect. The zero-learning
control removes **horizontal peer learning**, not vertical parental transmission,
innovation, mutation, within-group experience-based strategic updates or
institutional imitation. Those processes remain separately named. The genetic
control removes expression, not inheritance, recombination or mutation. Thus
these are distinct interventions, not two labels for the same disabled model.

Reference mutation and learning rates are inherited from the new configuration;
all numerical values are serialized. Genetic bits are abstract test loci, not
empirically estimated human variants. The social ancestry marker is not a genetic
or cultural type. Integrated expression magnitudes, final mean expressed phenotypes, copied
attitudes and actual action counters are checked, rather than inferring activation from nonzero parameters.

## Panel B: two-sided rare introductions, 864 worlds

Twelve scenarios × three ecologies × three assignments × eight seeds. An
introduction occurs at tick zero into founder `seed % 36`, before any action,
reproduction or selection. Every paired mutant and neutral run has the same age,
food, ownership, prior offspring, resident rules, latent background and founder
position. The mutation does not grant food, strength, status or demographic
advantage; its intended phenotype effect is not artificially equalized away.

Every founder starts with cultural attitudes `(0.5, 0.5, 0.5)` in the order
help, hostility, verification. Inherited help and hostility loci start at zero,
except that reverse genetic assays set the **tested** resident locus to one.
Other loci are matched random draws. The six prespecified contrasts are:

| Resident background | Rare intervention | Matched baseline |
|---|---|---|
| Help locus 0 | One founder help 0→1 | Neutral origin tag at help locus, allele remains 0 |
| Help locus 1 | One founder help 1→0 | Neutral origin tag at help locus, allele remains 1 |
| Hostility locus 0 | One founder hostility 0→1 | Neutral origin tag at hostility locus, allele remains 0 |
| Hostility locus 1 | One founder hostility 1→0 | Neutral origin tag at hostility locus, allele remains 1 |
| Cultural profile (0.5,0.5,0.5) | One founder profile (0.75,0.75,0.5) | Same profile with a neutral cultural-origin label |
| Cultural profile (0.5,0.5,0.5) | One founder profile (0.25,0.25,0.5) | Same profile with a neutral cultural-origin label |

The cultural profiles change help and hostility jointly; their difference is not
attributed to either component separately. The two neutral cultural arms are
intentional duplicate controls, not extra independent evidence.

Clean assays set inherited and new genetic mutation, strategy mutation, attitude
mutation and ideological innovation to zero. Ideology strategic-preference
weights are disabled to isolate the new attitude mechanism; ideology/organization
labels can still be copied and affect affinity. Resident cultural learning and
institutional imitation remain active in mutant and matched neutral worlds. These
are interventions in an evolving resident society, not equilibrium invasion
fitness estimates. They test only these loci/profiles and starting backgrounds.

### Correct neutral baseline and fate accounting

Genetic origin tags follow the **same sampled parental origin at the tested locus**
as the inherited allele. A neutral introduction retains the resident allele and
resident expression rules. It is not an expression-off world with a different
ecology, and it is not the count of all genealogical descendants. With local
mating, age differences and unequal realized reproduction, no `1/36` fixation
probability is assumed. The measured neutral path is the baseline.

Cultural origins propagate as **fractional influence mass** under selected-parent inheritance and
peer attitude averaging. That quantity is neither a categorical count of cultural
converts nor biological fitness. Exact marker paths include tick zero and the
full horizon. Report finite marker/influence growth, first observed exact-zero loss,
local/global extinction and finite-horizon censoring separately. No small positive
cultural mass is rounded down to zero. Local fixation and global fixation are
reported separately; a rare founder is initially 1/6 locally and 1/36 globally.
Fate is loss if that occurs before world extinction, otherwise world extinction,
otherwise observed global fixation, otherwise right-censored at the horizon. Extinct worlds
have zero marker mass and population but undefined frequencies, not a surviving
neutral population or evidence that one allele defeated another. A loss concurrent
with world extinction is classified as extinction, not selective elimination.

## Panel C: institutional robustness, 432 worlds

Six scenarios × three ecologies × three assignments × eight seeds. They retain
Panel A's full coevolution mechanisms. The six configurations are blocked-exit
reference; cheap exit (opportunity 0.1, cost 0); costly exit (0.1, cost 4); cheap
exit with short owner continuation horizon (0.2 rather than 0.8); cheap exit with
weak accountability (0.1 rather than 0.5); cheap exit with strong accountability
(0.9 rather than 0.5). These settings are identical for all three governments.

Prespecified comparisons are cheap minus blocked exit, costly minus cheap exit,
short-horizon minus cheap-exit reference, weak/strong accountability each minus
cheap-exit reference, and strong minus weak accountability. This avoids evaluating
only a blocked-exit version of a theory that relies on exit. The continuation
parameter is a **proxy in a bounded allocation rule**, not a functioning capital
market, endogenous discount rate, price discovery or solved long-run ownership
value. The comparisons do not establish those stronger mechanisms.

**Total recorded worlds: 1,656.** The signal/help linkage option remains disabled
in outcome panels. Controlled recombination tests belong to engine verification,
not a claim that arbitrary labels prove green-beard altruism.

## Outcomes: no single political score

Biological reproduction is births, direct offspring and matured offspring.
Direct-offspring totals count parental credit (a child can credit both parents);
they are not interchangeable with the number of newborns. Genetic
selection/transmission accounting remains distinct from public-food production.
Cultural copies and attitude-profile origin influence measure cultural spread.
Final ideological labels, organization labels and strategy counts are retained
separately, globally and by current group. An attitude-origin marker is not a
marker for a whole doctrine, political label or inherited mind. Institutional
adoptions, accumulated institutional descendants and occupied sites retaining an
initial institutional lineage measure three different imitation outcomes.

Population, population-time per founder, minimum population, resource production,
consumption, maintenance need, nutrition fraction, extinctions, private-food
inequality, actual levies/consent categories and conflict casualties are recorded
as welfare-relevant proxies. Final allele frequencies, learned attitudes and
expressed phenotype means are reported separately, with null values at extinction.
Integrated genetic-expression magnitude is exposure, not a count of behavior
changes; actual aid/hostility/verification choices are separate counters. They are **not** a complete welfare measure and are
not collapsed into a preferred weighted ranking. Cumulative histories remain
available even when a scarcity floor erases endpoint differences.

Every initial regime has its own population, births, matured offspring, deaths,
harvest, consumption, population-time, private-food and institutional-copying
outcomes. These are **initial-assignment intent-to-treat** site comparisons;
later copied regimes do not relabel the site or silently move a failure to a rival.

## Statistics and missingness

Within each ecology/scenario, average the three assignment rotations **inside**
each seed. Treatment minus matched-neutral/reference differences and rival minus
neo-monarchy comparisons then have eight independent seed blocks, not 24 sites,
90 ticks or hundreds of people as independent replications. Means, sample standard
deviations and approximate Student-t 95% intervals summarize model-seed variation.
They do not quantify empirical population uncertainty. There is no multiplicity
adjustment; all declared outcomes/contrasts remain available and isolated intervals
must not be treated as confirmatory significance tests.

A missing metric in any assignment makes that metric's whole seed block missing,
with the count retained. Extinction is a defined zero population/count, not a
missing observation. Frequencies and survivor-only inequalities can be undefined;
those values stay null rather than being optimistically imputed. Missing runs,
duplicate rotations, changed matched initial states, nonfinite outputs and
nonconserved ledgers fail validation rather than silently reducing the design.

## Reproduction and storage

```
python examples/generate_coevolution.py --workers 4 --seeds 8 --horizon 90
python -m unittest discover -s tests -p 'test_coevolution_experiments.py'
```

The generator writes a dated frozen design **before** its outcome run, hashes the
engine/inherited engine/statistics/runner/generator/this protocol, checks those
hashes again after every panel, writes compact lossless gzip JSON for raw reports,
and writes readable JSON summaries plus an artifact hash manifest. `mtime=0`
makes gzip bytes deterministic. Heavy prior-version artifacts need not be copied
into a v0.7 delivery archive. The results narrative is separate from this frozen
protocol; editing a narrative does not change the declared analysis recipe.

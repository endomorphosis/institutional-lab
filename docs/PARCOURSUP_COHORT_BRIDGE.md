# Parcoursup 2025: do the two sides of an offer-to-acceptance ratio line up?

A society model needs to distinguish getting an available alternative from
taking it. The two counts used to calibrate take-up must cover comparable
people and choices. This study tests a necessary count condition for that
comparison. It neither estimates take-up by group nor changes any parameter.

## What was published

The [Ministry’s 2025 formation export](https://data.enseignementsup-recherche.gouv.fr/explore/dataset/fr-esr-parcoursup/)
and [field dictionary, pp. 8–9](https://data.enseignementsup-recherche.gouv.fr/api/datasets/1.0/fr-esr-parcoursup/attachments/methodologie_opendata_2025pdf/#page=8)
count offer recipients classified as terminal-year students by
general, technological or vocational track, with subgroup counts of
reported aid. On the final-acceptance side, comparable-looking fields
refer to *new baccalaureate holders*. Those labels are not treated as an
observed join between individuals. The source also has residual “other”
categories. Reported aid is not a continuous income measure.

The 14,252 formations contain 4,140,259 formation-candidate offer
recipients and 660,752 formation-candidate eventual acceptances.
They are not nationally unique people. All required counts and the
classification sums reconcile. Some offer subtype cells are serialized
as integral decimals; the parser does not coerce fractional or blank
values to counts. The same three source digests as the
[offer-clock study](PARCOURSUP_OFFER_CLOCK.md) are required.

| Classification | Offer recipients | Eventual acceptances |
|---|---:|---:|
| Reported aid, terminal-year vs newly qualified | 570,691 | 99,070 |
| Other terminal-year vs other newly qualified | 2,701,298 | 386,180 |
| Other candidates | 868,270 | 175,502 |
| General, terminal-year vs newly qualified | 2,487,183 | 331,739 |
| Technological, terminal-year vs newly qualified | 529,658 | 94,552 |
| Vocational, terminal-year vs newly qualified | 255,148 | 58,959 |

The first three rows form the aid partition. The qualification partition
uses the last three rows plus the same “other” total. Neither partition
identifies specific people moving between labels.

## Capacity is compatible; linkage is untested

**No formation has more final acceptances than same-label offer recipients
in either classification.** That holds even without pooling formations.
The lower bound on count mismatches is therefore zero in both tests.
It means the published counts could be arranged with no label changes.
It does **not** show that any given accepted offer was recorded on both
sides under the same label, so we do not use the proportions as estimates
of group-specific take-up.

Here is a deliberately synthetic illustration. Two labels each have
two offer recipients and one final acceptance. The counts fit a
same-label match for both acceptances; they equally fit a match in which
both acceptances have crossed labels. Neither count table alone selects
one explanation. In the actual data the witness matrices in the report
are diagonal because they minimize necessary mismatch, not because
linked candidate histories were observed.

More generally, for a given group, if demand exceeds its same-label
offer count by d, at least d acceptances must be covered from outside
the label under the conditional assumption of a common within-formation
offer universe. Assigning the smaller count diagonally in every group
and filling the remainder from unused offer capacity attains the sum of
these positive parts. Surplus and deficit labels are disjoint after the
diagonal assignment. Summation over formations preserves their constraints;
pooling first can hide a deficit. The independent small-table replay
checked positive as well as zero defects, although the observed file
contains none. The two classification tests are not additive.

## Replay and limits

Use the exact raw files and names from the [source manifest](
../empirical/parcoursup_offer_clock/sources.json):

```sh
python -m empirical.parcoursup_cohort_bridge.benchmark --sources /path/to/raw \
  --output /tmp/cohort-bridge.json
cmp /tmp/cohort-bridge.json empirical/parcoursup_cohort_bridge/report.json
python -m unittest empirical.tests.test_parcoursup_cohort_bridge
```

[Exact result](../empirical/parcoursup_cohort_bridge/report.json) ·
[Locked design](../empirical/parcoursup_cohort_bridge/design.md) ·
[Lean statements](../lean/ParcoursupCohortBridge.lean).
A separate SQLite reconstruction checks the raw cells and computed results.
Lean checks when a deficit is necessary, how diagonal capacity and pooling
behave, and the synthetic counterexample. It does not certify individual
linkage, the CSV, or Python refinement.

Run453 found that group offer-origin timing could not be determined even
among eventual accepters. Here the denominator check clears a necessary
capacity test, but to estimate take-up one would still need matched
formation and offer-recipient status at both stages (including
non-accepters), or an official matched-cohort cross-tabulation. No linked
timing, enrollment, causal disparity, displacement or political outcome
was measured.

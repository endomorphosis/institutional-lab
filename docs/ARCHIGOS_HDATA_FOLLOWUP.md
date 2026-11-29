# Can a second archive extend the modern leader-spell observation window?

The [Archigos benchmark](ARCHIGOS_SPELL_CLOCKS.md) left 97 of 196 effective
leader spells beginning in 2010–2015 unresolved at five years. Stockholm
University's [H-DATA Leader Survival Dataset](https://www.su.se/english/research/research-catalogue/research-projects/6/h-data--/datasets)
extends through 2022 and includes dated office exits. Its office spell is not
automatically an Archigos effective tenure. In particular it can include
multiple officeholders and partition one person's effective tenure into
separate offices. The [codebook](https://www.su.se/download/18.6f0acc5f19a7bc9dc1f1f87c/1763742572148/Codebook%20Leader%20Survival%20Data_last%20update%2020250225%20%28pdf%29Codebook%20Leader%20Survival%20Data_last%20update%2020250225.pdf)'s office-type field distinguishes sole de facto leaders. Its exit categories draw on Archigos, so agreement is not
independent corroboration of the source coding.

**Linkage.** Keep only H-DATA non-interregna coded as sole de facto leader
(office types 0 and 4) with explicit certainty for office type, birth year and
start date, and complete day/month/year. For an Archigos spell require exactly
the same birth year and start day and that the normalized Archigos name tokens
appear consecutively in the primary H-DATA name (accents folded; no alias or
fuzzy matches). The 1950–1974 Archigos cohort anchors a polity crosswalk:
unique candidates with equal exit dates generate code pairs. A pair needs two
distinct Archigos leaders and no competing pair for either code even at one
leader. Holdout and right-edge links require the crosswalk, one unique
candidate, and no target-row reuse across both cohorts. No forecasts, outcomes
or entry strata were refit. The report is aggregated; raw records are not
redistributed.

In the resolved 1980–2009 cohort, only 99 of 954 spells linked, and of those
81 also matched on end date. At five years in either exit definition, of
the 99 links, 89 agreed on non-event and 4 on event, 2 had an H-DATA event
against an Archigos non-event, and 4 had no clear H-DATA label. Explicit office
transitions (1c/5e) are not adjudicated as exits, but the codebook also permits 1b on forced
row splits, and its broad irregular code 5 includes deaths in battle. The
grouped labels are not identical definitions. No linked H-DATA office
extending beyond five years contradicted a confirmed Archigos event within
five years in this subset. That does not validate links for unlinked polities
or establish that apparent office survival guarantees continued effective tenure.

**Sensitivity, not imputation.** In the right-edge cohort, 19 of 196 spells
linked. For an unresolved Archigos incumbent, test the assumption that a
matched sole-leader office row with a certain, exact end strictly after the
horizon establishes continuing effective tenure through it. Treat just these
as non-events in a separate sensitivity case. Do not fill from an H-DATA office
exit before the horizon, merge adjacent offices, or replace any Archigos
observation. The original bounds remain the primary empirical result.

| Horizon and exit definition | Would resolve | Remain unresolved | Conditional Brier gap, pooled minus entry-split |
| --- | ---: | ---: | ---: |
| 1-year strict | 1 | 20 | [−0.00642, +0.00292] |
| 1-year broad | 1 | 20 | [−0.00620, +0.00347] |
| 5-year strict | 5 | 92 | [−0.04752, +0.01509] |
| 5-year broad | 5 | 92 | [−0.04808, +0.01608] |

All candidate fills were regular entries. This selective overlap does not
rank the forecasts on the recent cohort, even under the conditional
continuation assumption. A looser crosswalk would need independent
validation of whole effective tenures, not merely more date/name matches.
No estimated default, regime classification, or causal inference changes.

**Lean 4:** LeaderFollowupBounds proves that fixing a previously unresolved
additive score to an admissible value nests the bounds when the other
contributions and denominator are fixed. It does not certify the data,
matching algorithm, or effective-tenure assumption.

**Replay:** Download the source-pinned Archigos Stata 14 and H-DATA
2025-02-24 CSV releases; source SHA-256 hashes are enforced. With pandas
2.2.3, run:

    python3 -m empirical.archigos_hdata_followup.assay Archigos_4.1_stata14.dta hdata.csv

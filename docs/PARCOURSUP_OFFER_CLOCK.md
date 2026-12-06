# Parcoursup 2025: when a chosen offer was issued is not when it was accepted

[Run 451](EXIT_HOLD_DISPLACEMENT.md) isolated a mechanism where a fallback
reservation can keep a second person from using a seat before their deadline.
This empirical benchmark checks what published French admissions aggregates
can and cannot measure about that timing. It does not estimate displacement.

## Observed counts

The [Ministry's 2025 export and its dictionary](https://data.enseignementsup-recherche.gouv.fr/api/datasets/1.0/fr-esr-parcoursup/attachments/methodologie_opendata_2025pdf/#page=8)
count when eventual accepters received the offer, not when they accepted it.
The pinned CSV contains 14,252 non-apprenticeship formations, each with a
unique formation code and complete required margins. The campaign column
says 2025 on every row; the methodology dates the extraction October 7, 2025
and the campaign through September 10, 2025. The catalog blurb contains a
conflicting “session 2024” label. The CSV has 118 columns; the dictionary's
description counts 115 variables. All seven used fields are present as
documented. No absent value was made zero.

There are **4,140,259 formation–candidate offer recipients** and **660,752
eventual formation acceptances**. A candidate can be counted in different
formations' offer totals. These are not nationwide distinct applicant counts
or subsequent registrations. There are 43 formations with zero offers and
179 with zero acceptances, kept in the panel. The four exclusive bins for
offers that were ultimately accepted are 255,337 at opening, 215,468 between
opening and the pre-baccalaureate marker, 119,256 between that marker and
the main-phase-end marker, and 70,691 remaining after the last marker.
We preserve the publisher's cutoffs rather than impose a universal date
on “pre-baccalaureate.”

| Published origin cutoff | Share of eventual acceptances issued by cutoff | Share of **all** offer recipients compatible with these margins |
|---|---:|---:|
| Opening of the main phase | 38.64% | 6.17%–90.21% |
| Pre-baccalaureate marker | 71.25% | 11.37%–95.41% |
| Main-phase-end marker | 89.30% | 14.25%–98.29% |

For each cutoff with accepted origins `E`, final acceptances `A` and offer
recipients `P`, the margin-only range is `[E, E + P − A]`. The timing of the
other `P − A` offers is not supplied. In the joint four-bin envelope, each
unknown offer contributes to exactly one bin: the admissible shifts are any
nonnegative integer vector summing to `P − A`. The individual bin maxima
cannot all be attained together. These are not uncertainty intervals around
a sample estimate; they are partial-identification bounds from the available
margins, without unobserved timing restrictions. This construction assigns
one comparable origin to each formation–candidate unit, using the chosen
offer's origin for an eventual acceptance. It is not a bound on the time
of each candidate's first-ever offer if the same formation issued multiple
offers to the same person. The phase overlap below uses only eventual
accepted choices and does not require extending the origin convention to
unaccepted offers.

## The administrative phase label is not an origin cutoff

The [official calendar](https://www.parcoursup.gouv.fr/sites/default/files/database/documents/2025-05/livret-phase-admission-parcoursup-2025-1017.pdf#page=9)
has the complementary phase starting June 11 before the main phase ends
July 10; it also describes archived waiting-list offers after the main
phase. The export's phase of admission and its offer-origin markers
are separate published concepts. Among 58,174 acceptances classified
in the complementary phase, at least **25,175 (43.28%)** originated
before the published main-phase-end marker under the formation margins.
Pooling the margins first makes that lower bound vanish.

| Overlap among eventual acceptances | Sum of sharp formation bounds | Bounds if all margins are pooled first |
|---|---:|---:|
| Complementary-phase label + early origin | 25,175–56,658 | 0–58,174 |
| Main-phase label + later origin | 37,692–69,175 | 12,517–70,691 |

Here the two published phase counts reconcile with total acceptances in
every formation. Conditional on the phase labels partitioning that group,
the second overlap count is the first plus 12,517 (70,691 later origins
minus 58,174 complementary acceptances). The two intervals are not
independent. Selective and nonselective rows also retain separate
bounds in the [exact report](../empirical/parcoursup_offer_clock/report.json).
These formation-preserving bounds do not impute who was offered a seat
or when any individual accepted it.

## What was checked

- **Evidence:** Read all 14,252 raw rows, retaining each published
  formation code and selectivity label. Three exact [official source pins](../empirical/parcoursup_offer_clock/sources.json)
  cover CSV, dictionary and schedule. A separate SQLite calculation
  reproduced the complete report. No raw personal histories were accessed.
- **Formal:** Lean proves a cutoff's sharp interval, jointly conserved
  unknown mass, the feasible phase-by-origin table, and why pooling can
  erase restrictions. This is not a proof of the data importer or of
  causal behavior. Nor does an unknown exact count become a measured one.
- **Model boundary:** No engine default, world, mechanism parameter, or
  local competitive effect was estimated or changed. There is no linked
  timing of holds, refusals, reoffers, eligibility deadlines or who
  occupied a vacated seat. Program registrations are not observed here.
  Those would be needed for a displacement benchmark.

Replay from the repository root with the pinned files beside one another:
`python -m empirical.parcoursup_offer_clock.benchmark --sources /path/to/inputs --output /tmp/offer-clock.json`.
Compare to the retained report; any source drift fails closed.

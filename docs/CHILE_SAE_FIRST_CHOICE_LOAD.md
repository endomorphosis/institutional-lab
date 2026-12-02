# Chile's school admissions: national seat totals hide congestion at listed destinations

A model of exit should not treat every vacant slot as available to every
resident. The [bilateral admission fixture](STABLE_EXIT_ADMISSION.md) shows
why a feasible place can go unused. This benchmark measures a related but
different gap in a real assignment system: capacity at the program people
ranked first, and whether they got that program, another listed program, a
continuity fallback, or no initial placement.

## Observed 2025 admissions, from the 2024 application archive

The [Chilean Ministry of Education archive](https://datosabiertos.mineduc.cl/sistema-de-admision-escolar-sae/)
indexes the regular-stage A1 program offers, C1 ordered applications and
D1 outcomes by **application year**. The 2024 download covers 2025 admission.
We verified the archive and the three tables and dictionaries by SHA-256. Join
programs on school, level and composite course code. Use D1 **initial**
destination, not the post-response/wait-list fields. Within each applicant's
list, the first submitted choice is the lowest recorded rank after excluding
system-added continuity rows. An initial match to a system-added row is a
separate fallback endpoint. All 473,482 D1 records had a submitted choice.
No initial positive destination was unlinked to its C1 list.

For each first-listed program, count applicants who ranked that exact program
first, and compare this demand with A1's published vacancies. The denominator
in each row is applicants, not schools, and is grouped by their first choice.
Details of the allocation rule, eligibility tiers and capacity revisions are
not inferred from this ratio.

| First-listed program | Applicants | Exact first | Later submitted | Continuity only | Unassigned |
|---|---:|---:|---:|---:|---:|
| Positive vacancies, first demand ≤ vacancies | 208,413 | 90.23% | 5.34% | 3.12% | 1.31% |
| Positive vacancies, first demand > vacancies | 232,505 | 25.14% | 37.29% | 25.83% | 11.75% |
| Zero published vacancies | 32,564 | 0.15% | 31.96% | 54.37% | 13.52% |

The 79,168 program rows total **1,113,257** published vacancies, 2.35 per
applicant; 350,199 of those vacancies are at programs that no one ranked
first (not necessarily vacant after assignment). The replay gets
**439,038 initial assignments and 34,444 unassigned**, matching the
[preprint's Table S1](https://arxiv.org/html/2610.28471v1#A7.SS1).
Its exact-program split was **246,560 first**, **108,227 later submitted**,
and **84,251 system-added continuity**. Do not treat all assignments as
successful moves to a submitted destination.

[Ministry Apuntes 83, pp. 4 and 10](https://bibliotecadigital.mineduc.cl/bitstream/handle/20.500.12365/21635/APUNTES%2083_2025_fd01.pdf?isAllowed=y&sequence=1#page=10)
agrees on total applicants, vacancies, and the rounded unassigned rate of
7.3%. It reports 52.7% first, 21.5% later and 18.6% guaranteed continuation.
The explicit exact-program joins here give 52.1%, 22.9% and 17.8%,
respectively, rounded to one decimal. The discrepancies exceed ordinary
rounding, so retain both series. This run did not reproduce the graph's
category construction or determine why the splits differ.

## Formal result and scope

Summing program-level positive parts of (first demand minus vacancies) gives
**173,487**, versus zero if seats and requests are pooled first. This is a
shortfall under a *within-program first-choice* comparison, not a count of
unassigned people or a causal decomposition. The raw pairs include **50**
first assignments above published capacity when positive excess is summed
program by program, including 48 first assignments with zero vacancies.
Published vacancies are therefore not imposed as a hard ceiling on D1.
Allowing for the observed excess leaves an arithmetic lower bound of
**173,437** known-program first-choice misses, versus **226,922** observed.

Lean 4 proves two accounting inequalities for finite lists of program rows:
the pooled positive shortfall cannot exceed the sum of local positive
shortfalls, and the local sum cannot exceed first-choice misses plus
positive excess first assignments above published capacity. It proves
neither the accuracy of the records nor a theorem about the assignment
algorithm. The observed strata are descriptive, not evidence that priority
caused the differences. Other applicants' later choices can compete for
seats, some seat types have special eligibility, family processing may
reorder the submitted list, and origin guarantees may add placements.
The data record an initial school assignment, not uptake, final enrollment,
residential exit, payoffs or regime performance. No simulation defaults
change. The 2025 application archive (2026 admission) is not used; a replay
would need to account for that cycle's distinct tie-breaking rules.

## Reproduction

Download the pinned archive from the link in `source.json`, confirm its
SHA-256 and extract A1, C1, D1 and their dictionary PDFs into a private local
directory. No student-level data are checked in. The CLI verifies the six
extracted input hashes and writes only aggregate JSON to standard output:

```sh
python3 -m empirical.chile_sae.benchmark /path/to/extracted-2024-archive
python3 -m unittest discover -s empirical/tests -p test_chile_sae_first_choice.py
```

The full test suite checks the retained aggregate and bounded fixtures without
downloading student-level data. A separate raw-data oracle checks the joins
and observed counts.

For the separately observed post-response stage, see the
[paired wait-list replay](CHILE_SAE_WAITLIST_TRANSITIONS.md).

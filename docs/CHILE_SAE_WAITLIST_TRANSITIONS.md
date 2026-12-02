# An initial assignment is not a wait-list outcome or enrollment

The [first-choice load benchmark](CHILE_SAE_FIRST_CHOICE_LOAD.md) stopped
at initial assignment in Chile's centralized school admissions. This
follow-up connects the initial and post-response destinations where
both stages are observable for the same applicant. It provides a
measurement template for the Lab: distinguish initial offer, later
routing, response, and actual completion. A later offer does not itself
establish completed exit.

## Observed 2025 admissions

Use the same [Ministry of Education application archive](https://datosabiertos.mineduc.cl/sistema-de-admision-escolar-sae/),
2024 application year for 2025 admission. The D1 dictionary, page 2,
defines the post-response program as the destination after the applicant
response and wait-list run. The post wait-list response code is distinct
from the destination. The C1/D1 replay again uses the exact school,
grade and program codes and the lowest submitted rank excluding
system-added continuity rows. It does not reconstruct an effective
priority or preference list.

Of 473,482 applicants, **117,409** have a recorded post wait-list
response: 82,965 accepted their initial place while waiting (initial
code 2) and 34,444 were required to wait because they had no initial
place (code 6). The other **356,073** have blank post-response and
post-destination fields: 249,997 initially accepted without waiting,
32,400 rejected, and 73,676 did not respond. A blank post field is not
an observed unassigned endpoint. Explicit post code 6 is. Do not use
the paired panel as a nationally representative or random sample.

| Initial → later recorded program | Exact first | Later submitted | Continuity only | Unassigned |
| --- | ---: | ---: | ---: | ---: |
| Exact first | 24 | 6 | 0 | 0 |
| Later submitted | 2,681 | 40,375 | 0 | 0 |
| Continuity only | 1,494 | 1,625 | 36,760 | 0 |
| Unassigned | 1,321 | 2,637 | 0 | 30,486 |

No destination in either column set was unlinked to C1. The all-applicant
initial counts reconcile to the earlier replay.

- Of 34,444 initially unassigned applicants, **3,958 (11.49%)** had a
  later destination. Their post-response codes record **2,204 accepts**,
  334 declines, and 1,420 no responses. The remaining 30,486 are recorded
  as unassigned. Recorded acceptance is not enrollment.
- All 82,965 initially assigned applicants in the paired panel still had
  a recorded destination; **7,406** had a different program, of whom
  7,307 changed schools and 99 changed only the program within their
  school. Counting gains and losses of any destination too, **11,364**
  changed program or place status, against a net gain of 3,958 places.
- Exact-first placements rose from 30 to 5,520 in the paired panel:
  **5,496 gains and 6 losses**, net +5,490. A raw submitted-rank change
  is not proof that the wait-list algorithm downgraded a preference or
  that an applicant is worse off.

## Formal check and evidence limit

Lean 4 proves that the difference between two matched binary endpoint
totals equals gains minus losses; the number who switch the endpoint
equals the absolute net change plus twice the smaller directional count.
The first-choice counts are exact arithmetic fixtures in the Lean
regressions. Lean does not certify the source rows, Python join, or
allocation rules. The data are observed administrative records, not
a causal estimate of wait-list processing, a political exit estimate,
or a change to simulation defaults. Enrollment, later admission
rounds, and reasons for changes are not measured here.

## Reproduction

Verify and privately extract the pinned archive from
[the source manifest](../empirical/chile_sae/source.json) as in the
earlier benchmark. Here only C1, D1 and their dictionary PDFs are
required. The program verifies all four checksums and writes only
aggregate counts; it does not retain student-level files in the repo.

```sh
python3 -m empirical.chile_sae.waitlist /path/to/extracted-2024-archive
python3 -m unittest discover -s empirical/tests -p test_chile_sae_waitlist.py
```

The [retained aggregate](../validation/chile_sae_waitlist/report.json)
preserves both code distributions and the full paired matrix, including
the zero unlinked row and column.

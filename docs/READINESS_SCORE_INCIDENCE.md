# Which households gain, lose or change an exit under readiness grants?

The [readiness factorial](MIGRATION_READINESS_FACTORIAL.md) found that extra
receiving seats alone changed no completed moves; liquidity changed many.
Its net totals do not show whether the added moves went to destinations with
a strictly better opening score, or whether baseline movers were displaced.
This audit joins that factorial's eight arms to the independent
[opening-score definition](OPENING_EXIT_OPPORTUNITY.md).

At each of the same 48 phase openings, label each household by whether it has
any strictly positive destination margin, only observed nonpositive margins,
or incomplete comparisons with no known positive one. Compute those labels
once, before changing any capacity or bank or personal stock. Compare the
**same exact household and origin** to the baseline for every arm. Label each
household-phase as no move in either arm, added move, lost move, switched
destination, or same move. A switch was a move in both arms, not an addition
or loss. A separate count evaluates the opening score of the actual route:
having some better option at opening is different from taking it.

On all arms the denominator is 1,624 household-phases: 651 with positive
opening evidence, 949 with only nonpositive margins and 24 incomplete.
Unlike the fixed first-phase adult audit, this includes *all* households at
each opening, including later entrants. Repeats are exposures, not unique
households, and the 48 openings come from four baseline trajectories.

| Extra seats | Public grant | Private grant | Added | Lost | Switched | Net added | Added to positive opening route |
|---|---|---|---:|---:|---:|---:|---:|
| No | No | Yes | 102 | 4 | 14 | 98 | 92 |
| No | Yes | No | 73 | 0 | 20 | 73 | 72 |
| No | Yes | Yes | 390 | 2 | 21 | 388 | 353 |
| Yes | No | No | 0 | 0 | 0 | 0 | 0 |
| Yes | No | Yes | 156 | 3 | 14 | 153 | 146 |
| Yes | Yes | No | 80 | 0 | 20 | 80 | 79 |
| Yes | Yes | Yes | 442 | 2 | 21 | 440 | 405 |

The full treatment moved 503 household-phases versus 63 in the baseline.
But it did not simply add 440 moves while preserving the original choices:
two baseline moves disappeared and 21 changed destination. Of the 442
additions, 37 went to a route that was not better by the opening score. Of
those, 22 households had no better option at opening and 15 had a better
option elsewhere. This is not a waived preference rule: the engine still
checks strict advantage at request time. Earlier moves can change applicant
classes, so request-time scores need not match the opening scores. This
audit does not attribute each change to a unique upstream event.

This is a paired, one-phase, model-internal comparison. The grants are free
outside endowments, not funded policies, and only the baseline continues.
The exercise does not estimate real willingness, a lasting policy effect,
economic gains or losses, or which constitution is preferable.

```sh
python -m validation.readiness_score_incidence.assay
python -m validation.readiness_score_incidence.independent_review
python -m unittest discover -s empirical/tests -p test_readiness_score_incidence.py
```

The audit checks the archived factorial's baseline outcome against a live
baseline replay at every phase, including request and closing-state hashes,
and checks the trajectory's overall observation hash. The existing factorial
regression separately replays all eight full intervention arms. An
independent SQLite recount joins the prior opening audit to the archived
move journal, reproducing every stratum and selected-route count across
the eight arms.

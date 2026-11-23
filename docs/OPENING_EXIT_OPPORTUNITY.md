# A fixed adult cohort from opening scores to completed moves

A migration request is not evidence that its household strictly prefers the
destination. In the integrated engine, candidate processing can reach a
governance or payment check before it checks whether observed score advantage
exceeds the transport threshold. Counting request rows as demand therefore
counts retries and can count destinations that were not even better at opening.

This **read-only synthetic audit** records every other site's score comparison
for every household the engine constructs at phase opening, before any request
changes resources or authority. A comparison needs observations within the last
12 ticks for *each* member's claimholder/executive class at both sites.
The exact margin is 12 times the sum of member score differences, minus one
quarter of the posted transport fee for the household. The score uses meals
consumed plus one quarter of net food-stock change. The posted fee is included
even if the household cannot pay it. A tie is not a strict advantage.

- **Strict advantage:** at least one destination has a positive margin,
  even if another comparison is missing.
- **Incomplete comparisons:** none is known to be strictly better and at
  least one comparison is missing. Missing is not zero or disinterest.
- **No strict advantage:** every alternative is observed and none is strictly
  better.

Each comparison is joined to the actual request outcome, if any, using the
phase, exact household and destination. A household can send several requests
and can commit at most once in a phase. An early rejection is merely the first
check that failed, not the only barrier or proof that relaxing it would
induce a move. Earlier moves can change the class of later applicants, even
with observation history frozen. Opening evidence is not a reconstruction of
every request's then-current inputs.

## Same-cohort accounting

The denominator is the adults alive when the **first migration phase** opens,
not everyone initialized and not all people observed later. The audit follows
those adult IDs through 12 phases; children belong to their guardian's
household when comparing scores, but do not form separate adult observations.
Later maturation and births do not add IDs to the denominator. Adults who die
remain in the original denominator but stop contributing phase rows. A
completed move is any committed transfer in the horizon, including a move
followed by a return or by death. “Never moved” means not observed to commit
within this horizon, not that a living adult continued to look unsuccessfully.

| Environment | Seed | Opening adults | Any request | Ever strict advantage | Ever moved | Ever strict advantage, never moved |
|---|---:|---:|---:|---:|---:|---:|
| Abundant | 0 | 30 | 30 | 25 | 18 | 7 |
| Abundant | 1 | 30 | 30 | 30 | 11 | 19 |
| Constrained | 0 | 30 | 30 | 29 | 15 | 14 |
| Constrained | 1 | 30 | 30 | 26 | 15 | 11 |

In these four fixed-placement paths, 1,553 of 2,141 requests from the cohort
targeted a site with a nonpositive **opening** margin. Of 983 first rejections labeled `moving_food`, 690
also had a nonpositive opening margin. Counting those rejections as demand
that a subsidy would unlock is not justified. All 120 opening adults
appeared in a request but only 110 ever had a positive opening margin; 51 of
those 110 never moved during the horizon. At the distinct adult-phase level,
444 of 1,112 observations had a positive margin and 381 of those 444 had no
commit in that phase. There were 63 commitments by 59 distinct adults. Only 39
of the 120 adults were alive at the end, making mortality and exposure
especially important here. Counting attempts, time exposures and people as if
they had the same denominator would obscure these distinctions.

This is a measurement bridge to the questions raised by the [renter](RENTER_EXIT_OBSTACLES.md)
and [mortgage](NSMO_EXIT_READINESS.md) benchmarks, **not** a mapping from their
answers to simulation rates. An exact score advantage is not stated
willingness or evidence of a person's search, a simulated tick is not a
survey period, and the four synthetic paths neither identify real barriers
nor rank constitutions. The [readiness factorial](MIGRATION_READINESS_FACTORIAL.md)
is a separate intervention; this audit does not change any rules.

```sh
python -m validation.opening_exit_opportunity.assay
python -m validation.opening_exit_opportunity.independent_review
python -m unittest discover -s empirical/tests -p test_opening_exit_opportunity.py
```

The report generator compares each tick's complete engine report and all RNG
states to an uninstrumented world. The independent check reconstructs the
roster and arithmetic directly from raw state and observation rows of a
plain engine, then joins its unmodified journal. It reproduces all 3,248
candidate records, including out-of-cohort households, and independently
counts the principal distinct-ID results.

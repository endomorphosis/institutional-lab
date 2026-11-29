# What a pooled mobility score hides in the 2025 SIPP panel

This is a **post-hoc shape diagnostic** on the same 7,650 eligible adults
in incoming 2025 Wave 1 (calendar 2024). It is not a new holdout, a
refit, or a change to the [frozen point ranking](PANEL_TRANSPORT_2025.md)
or its [survey-weight uncertainty check](PANEL_BRR_2025.md).

## Method

For each history let K count the edited mover flags over February–December.
Separate the pair sum into K=2 (one pair per history) and K≥3
(choose(K,2) pairs per history). Also count triples via choose(K,3).
The [Lean triple identity](../../lean/MobilityTripleCount.lean) verifies
the deterministic falling-factorial count for Boolean histories only.

We use the same December primary weight and 240 Fay BRR rows. Every
replicate recomputes the 11 monthly probabilities and the matching
predicted count shape for the same three fixed multipliers. For multiplier
M the two-point model activates with probability 1/M, then uses independent
monthly probabilities M times the observed weighted rates. Its triple sum
is M² times the sum of the 165 distinct monthly-rate products.
The main exploratory contrast is observed minus predicted K≥3 pair
contribution for the prior incoming-panel candidate. Differences are
paired by replicate; approximate 95% normal limits use the Census Fay
variance rule described in the [prior BRR check](PANEL_BRR_2025.md).
All displayed intervals are pointwise, exploratory, and unadjusted;
this is not the previous simultaneous ranking rule.

For the status diagnostic, count each observed pair or triple once:
all participating AMOVER=1, at least one 2–8 and no 9, or at least
one 9. The denominator and eligible histories are unchanged. The
[SIPP dictionary](https://www2.census.gov/programs-surveys/sipp/tech-documentation/data-dictionaries/2025/2025_SIPP_Data_Dictionary.pdf#page=3240)
identifies AMOVER as the status flag for the mover recode. The
[Census Users' Guide, Table 3-2](https://www2.census.gov/programs-surveys/sipp/tech-documentation/methodology/2025_SIPP_Users_Guide.pdf#page=33)
distinguishes reported (1), imputation or mixed input (2–8) and flags
whose component statuses would need review (9). This does not erase any
moves, identify which components were imputed, or assert that code 9 is
reported or imputed. It also does not tell us that edited events did not occur.

## Results

| Survey target or frozen model | Pair sum from exactly two | Pair sum from three or more | Triple sum |
|---|---:|---:|---:|
| Observed | .00528780 | .00239157 | .00079719 |
| Prior incoming Wave 1 | .00623680 | .00083241 | .00029300 |

The aggregate receipt includes all three models. Each underpredicts the
point contribution from three or more flagged months, including the pooled
model that overpredicts total pairs. The prior incoming candidate
overpredicts the exactly-two contribution by .00094901 and underpredicts
the three-or-more contribution by .00155916; cancellation shrinks its total
pair-sum error. The three-or-more gap has a Fay SE of .00161785 and
approximate 95% interval [−.00161177, .00473010]. All 240 replicate
contrasts were positive, but their signs are not a probability of the gap
or a substitute for the interval.

There were 34 adults with exactly two flagged months (23 public sample
units) and four with three (three units); none had more. The latter
supply 31.14% of observed pair mass. One public sample unit contributes
58.59% of that tail pair mass. Dropping one unit at a time without
refitting places the **observed-only** tail pair contribution between
.00099092 and .00239645; this is not a survey-design interval. Every
observed contributing pair and triple has at least one status 2–8 and
no 9. A reported-only construction would consequently retain no
positive pair or triple contribution, not a valid estimate of true mobility.

Sparse support, highly concentrated sample-unit weights, allocation,
nonresponse and redesign limit what this can say. It does not identify a
dynamic process, validate a national estimate, or show how political exit,
admission or ruler discipline works. Simulator defaults remain unchanged.

## Reproduction

Place the same five pinned primary and replicate Census files used in
[PANEL_BRR_2025.md](PANEL_BRR_2025.md) in one directory. Run
`python3 -m empirical.sipp_mobility.panel_tail_2025 INPUT_DIR`.
The code checks point count-distribution parity and all 241 former
aggregate rows plus the join audit. The new [receipt](../../validation/sipp_panel_tail_2025/report.json)
stores 241 aggregate count/status rows in the old exact weight units.
No individual identifiers or history rows are saved.

The [residence/status follow-up](PANEL_RESIDENCE_2025.md) finds that all
eligible transitions, flagged or not, have AMOVER=7. This label does not
distinguish the repeat-tail group from the rest of this cohort.

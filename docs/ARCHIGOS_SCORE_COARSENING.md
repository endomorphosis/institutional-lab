# Which part of a leadership trajectory is predicted better?

The [Archigos joint-trajectory benchmark](ARCHIGOS_JOINT_TRAJECTORIES.md)
compares forecasts of effective leader spells at one and five years.
Its absorbing forecast beat the product forecast conditioned on legal
paths on the nine-path Brier target in 1980–2009. That result does not
say it better predicts every feature of the trajectory.

This audit asks four separate questions without fitting another model.
Take exactly the two published entry-specific forecasts, both of which
assign zero probability to impossible paths. Map both probabilities and
realized labels to each of four targets: full path (nine categories);
early exit by year one, later exit by year five, or continuing (three);
five-year exit category or continued control (five); and any exit by
year five or continuing (two). The last counts exit from that spell,
not whether a leader later returned. Aggregate probabilities **before**
scoring. Scores use the sum of squared probability errors on each
target, comparing both forecasts against the same possible outcome.

## Historical source and exact score comparison

The source is the same pinned [Archigos 4.1 release](https://rochester.edu/college/faculty/hgoemans/data.htm)
used in the original benchmark. There are 652 training starts, 944 held-out
starts, and 196 right-edge starts under the same cohort and entry rules.
Positive values mean the coherent forecast scores better; negative favors
the already legal-conditioned product. All scores within each cohort
use the same denominator, including all partially observed spells.

| Target | 1980–2009 paired Brier gap | 2010–15 archive completion bounds |
|---|---:|---:|
| Full path | +0.012138 | [−0.135748, +0.085385] |
| Timing | +0.041197 | [−0.112529, +0.144902] |
| Five-year exit category or continuing | **−0.002286** | [−0.073733, +0.047926] |
| Any exit by five years | +0.007168 | [−0.044034, +0.055066] |

Thus the positive path result survives reducing the question to
timing or whether the spell ended. It reverses when only the
five-year category matters. That target favored the coherent forecast
in its training cohort (+0.007603), so the change on the held-out
cohort is not a training advantage. Neither forecast changes between
targets. This identifies a distinction between what is predicted,
not a new best model for current leaders or an improvement in
underlying archive labels.

All four right-edge targets still have 97 unresolved spells. Choose
one compatible path per spell for an illustrative equal-weight average
of the four unnormalized score gaps. The exact combined range is
[−0.091511, +0.076341]. Optimizing each target separately permits
[−0.091511, +0.083320]. The upper endpoint falls when a spell cannot
take different paths for different targets. Even the tighter range
does not identify a winner. These are allowed-completion ranges, not
confidence intervals, and the equally weighted blend is not tuned.

## Proof and limitations

[Lean 4](../lean/ArchigosScoreCoarsening.lean) checks squared-error
merging, a finite ranking-reversal example, and the inclusion of shared
scores in separate component bounds. It does not formalize the source
or reproduce the forecast arithmetic. Python and the separate raw-source
checker reproduce all target scores and nested ranges exactly.

An institutional simulator benchmark should report timing and exit
category separately rather than assume that a win on the full path
certifies both. The cause category is archival coding, rather than
a causal attribution. The score is descriptive and retrospective,
does not rank regimes or estimate treatment effects, and changes no
simulator settings. No new worlds were run.

```sh
python3 -m empirical.archigos_score_coarsening.assay --source /path/to/Archigos_4.1_stata14.dta
python3 empirical/archigos_score_coarsening/independent.py --source /path/to/Archigos_4.1_stata14.dta
python3 -m unittest discover -s empirical/tests -p test_archigos_score_coarsening.py -v
bash lean/check.sh
```

[Exact report](../empirical/archigos_score_coarsening/report.json).

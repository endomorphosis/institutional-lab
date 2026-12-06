# A leadership spell cannot exit twice

The [competing-risk benchmark](ARCHIGOS_COMPETING_RISKS.md) predicts five
leadership outcomes separately at one and five years. A simulator needs
a joint trajectory, not two independent draws: if an office spell ended
irregularly by year one, that same spell cannot still be active at year
five or end regularly then. Reentry would be a new spell.

## Frozen joint forecasts

Use the same [Archigos 4.1 archive](https://rochester.edu/college/faculty/hgoemans/data.htm),
entry definitions, and 652 training, 944 holdout, and 196 right-edge
regular/irregular-entry spells. The chronology and the anniversary
convention are unchanged. Of the 25 pairs of horizon outcomes, nine
are coherent: four early terminal outcomes that stay terminal with the
same cause, four terminal outcomes that first occur after year one but
by year five, and continuation at both horizons.

For each entry type, the two true training marginals already determine
the joint law **under absorption**. An early exit's mass is its one-year
incidence; a later exit of the same type has mass equal to five-year
minus one-year incidence; continuing at both horizons has mass equal
to five-year continuation. This reconstruction does not add fitted
parameters. It rejects declining cumulative incidence for any cause.

Compare that coherent law with two frozen baselines:

1. Multiply the same two marginals, treating horizons as independent.
2. Renormalize that product over the nine legal paths. This removes
   impossible paths, but generally changes the input marginals.

Score all distributions on the same 25-coordinate unnormalized
multiclass Brier loss, with all impossible realized labels excluded.
Use the same possible path for both forecasts when bounding a paired
score gap. Positive baseline-minus-coherent means the coherent forecast
scores better.

## What changed

The independent product assigns **16.71%** impossible mass to
regular-entry predictions and **29.26%** to irregular-entry predictions,
despite reproducing both marginal forecasts exactly.

| Comparator | 1980–2009 holdout improvement | 2010–15 right-edge bounds |
|---|---:|---:|
| Independent product | +0.023818 | [−0.097640, +0.088087] |
| Product conditioned on legal paths | +0.012138 | [−0.135748, +0.085385] |

The ordering does not follow from the scores' construction:
the coherent forecast also beats the renormalized legal-path baseline
on the older holdout, but neither right-edge interval identifies a
winner. Among right-edge spells, 99 have one legal completion, 76 have
five, and 21 have nine. These are data-dependent identification bounds,
not uncertainty intervals for population forecast performance.

A separate check takes the mean of the two previous marginal
pooled-minus-entry score gaps. One coherent path per spell gives a
right-edge range of [−0.039829, +0.031496], **exactly the same** as
averaging the separately optimized marginal bounds here. Among the
21 spells uncertain at both horizons, both choices of marginal extreme
can be attained by legal paths; the other ambiguous spells already
have a fixed one-year outcome. This equality is not general, and it
does not make independent horizon draws coherent. A test fixture
demonstrates a case where coupling strictly tightens a marginal bound.

Lean checks that absorbing path mass is determined by the two margins
and that separate horizon extrema bound a shared path's score. Python
checks nonnegative normalized fitted distributions and computes the
empirical paired bounds. This is a retrospective archive benchmark,
not evidence of regime effects, causes of exits, forecast accuracy
for today's leaders, or a change to the simulator's settings.

```sh
python3 -m empirical.archigos_joint_trajectories.assay /path/to/Archigos_4.1_stata14.dta
```

The [year-one landmark benchmark](ARCHIGOS_LANDMARK.md) conditions these
paths on continued control at the first anniversary and bounds scoring
when incomplete follow-up also leaves landmark membership unresolved.

The [return-clock benchmark](ARCHIGOS_RETURN_CLOCK.md) tests whether
a previously held spell improves these path forecasts beyond entry type.

The [constant annual clock benchmark](ARCHIGOS_ANNUAL_CLOCK.md) checks
whether repeating the same first-year competing risks can replace the
separate five-year fit.

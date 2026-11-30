# Leadership clocks as competing outcomes

The [binary leader-clock benchmark](ARCHIGOS_SPELL_CLOCKS.md) scored
irregular departure versus everything else. For a succession model, a
regular departure is different from incorrectly predicting that a leader
is still in office. Does distinguishing those outcomes change where
the archive supports separating entry types?

## Data and score

Use the author-hosted [Archigos 4.1 release and codebook](https://rochester.edu/college/faculty/hgoemans/data.htm)
with the existing archive SHA, spell validation, calendar anniversary
rules, and chronology. Fit pooled versus regular-entry/irregular-entry
forecasts on the same 652 resolved 1950–74 starts. Do not refit on the
944 scored 1980–2009 held-out spells or 196 right-edge 2010–15 spells.
Foreign-imposition and unknown entry codes remain outside both forecasts.

By each inclusive horizon, predict one of five mutually exclusive
outcomes: regular departure, irregular departure, foreign departure,
other known terminal departure (natural death, ill health, or suicide),
or continuing in office at the horizon under the existing date convention.
A known departure on the anniversary is included. A terminal row whose
exit category is unknown but dated by the horizon may take any of the
four departure labels, not continuing. Being recorded in office only
until an earlier cutoff permits all five labels. The codebook defines the
terminal unknown category; no selected spell in these windows uses it at
either horizon. The right-edge unknowns arise from incomplete follow-up.

Use the unnormalized multiclass Brier score, the sum of squared errors
across the five probability coordinates. Positive pooled-minus-split
means lower loss for the entry-split forecast. When the label is
unresolved, compute the *paired* gap for each admissible label using that
same label for both predictions. The smallest and largest row gaps can
be chosen independently across spells for this per-horizon identification
interval. This makes the endpoints sharp conditional on those sets and no
extra constraints; it does not say both horizons' endpoints can be
attained simultaneously, and is not a confidence interval.

## Results

| Horizon | Held-out Brier improvement | Largest positive coordinate | Right-edge bounds |
|---|---:|---|---:|
| 1 year | +0.004085 | Continuing +0.002273 | [−0.006784, +0.009589] |
| 5 years | +0.016875 | Regular departure +0.009445 | [−0.072874, +0.053403] |

Entry-specific forecasts improve the full-outcome score in the resolved
holdout. At one year, improved continuation prediction contributes more
than the irregular-exit coordinate (+0.001906). At five years, regular
and irregular departure (+0.007630) provide nearly all the net gain.
The other-terminal coordinate worsens slightly at both horizons.
A coordinate contribution is evaluated over **all** scored spells, not
just those with that realized outcome. The multiclass and prior binary
scores are on different scales; the irregular coordinate alone reproduces
the prior strict binary improvement exactly.

Twenty-one right-edge spells are unresolved by one year and 97 by five.
Both intervals span zero, so the newer spells still cannot rank these
forecasts without additional evidence or assumptions. These results favor
a fuller calibration target for leadership simulations, not a particular
set of hazard coefficients. The archive covers effective leader spells,
not institutional ownership, and regular/irregular entry is not a regime
classification. Repeat leaders, state coverage, coding differences and
uncontrolled selection all limit interpretation. This is observational
prediction, not a regime or causal result; no model defaults change.

`lean/CompetingExitBounds.lean` checks that candidate restrictions preserve
valid bounds and that separate row witnesses give the sharp integer-scaled
sum endpoints. It does not verify the input data, forecast estimates, or
the censoring interpretation.

```sh
python3 -m empirical.archigos_competing_risks.assay /path/to/Archigos_4.1_stata14.dta
```

The [joint trajectory benchmark](ARCHIGOS_JOINT_TRAJECTORIES.md) enforces
that the same leadership spell cannot exit twice, and checks whether
coherent trajectories narrow the two-horizon score bounds.

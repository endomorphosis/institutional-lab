# How much new levy survives when parcel data are missing?

[The preceding Oregon parcel test](OREGON_PARCEL_COMPRESSION.md) shows
that equal aggregate assessed value, market value and baseline tax can
mask different amounts of replacement funding. Rather than choose
one distribution of tax headroom, compute the exact worst and best case
given only its total in a restricted planning model.

## Inputs and result

Assume a positive number n of comparable parcels, unchanged claims
outside the two local options, no baseline local-option compression,
and the same nonnegative increase d in one option's claim on each
parcel. Assume that the initiating fund reimburses the other option for
its full incremental loss. Define parcel slack s as its headroom **after**
the old claims; the known aggregate is S, the sum of those nonnegative
slacks. This S is not a reported Portland aggregate, nor generally
inferable from aggregate values alone if baseline compression is unknown.

The net increment on a parcel is the combined increment, which is
min(s, d). Without knowing the split of S, the sharp bounds are
**min(S, d)** and **min(S, n × d)**. Concentrating all slack on one parcel
attains the lower bound; filling each in turn up to d, with any surplus
on the last one, attains the upper. Lean proves both bounds and
attainment for nonnegative integer units with positive parcel count.
Rational dollar inputs represented on a common exact grid obey the same
accounting. Python verifies the two endpoints against exhaustive
enumeration on a separate small integer grid.

## What can be decided from the totals?

In the two synthetic Oregon cases, the old combined claims are $120
per parcel. Total slack above baseline is $80; the claim increases by
$60 per parcel. The possible net increment is bounded by **$60 and $80**.
The earlier $157,000/$165,000 market-value split attains $60; the
$161,000/$161,000 split attains $80. Therefore:

- A $60 target is guaranteed within these assumptions.
- A $70 target, or even exactly $80, depends on the parcel distribution.
- An $81 target cannot be funded under any allocation of that slack.

These are identification bounds, not a confidence interval, a city
forecast, or a claim that any particular property will change value.
This model does not cover unequal claim increases, existing compression,
additional levy interactions, assessment changes, or collection timing.
An exit experiment using an aggregate base alone should not treat a
fiscal threshold inside the interval as determined.

Replay: `python -m empirical.regional_tax_base.parcel_headroom_bounds`.

# Remaining reproductive value and current female age composition

The newborn replacement calculation uses no initial population counts. This
addition asks a different accounting question: how much *remaining discounted
daughter production* does the stationary renewal model assign to each current
female age, and to the retained female age distribution? The traditional
mathematical term **reproductive value** is used only for this defined demographic
quantity. It is not human worth, welfare, economic value or a policy objective.

Run `python3 -m empirical.v20.reproductive_value` to reproduce
`validation/reproductive_value/report.json`. It retains all101 female source age
bins, including100+, for both the empirical table and previously fitted interior
fertility schedule. No source data, default model, fitted parameter, earlier
report or integrated society mechanism changes.

## Defined quantity and integration

For the previously calculated stationary renewal root r, female survival l and
birth intensity m, define conditional value at age a:

    v(a) = integral_a^50 exp(-r*(t-a)) * l(t)/l(a) * f*m(t) dt.

Here f=1000/2045 is the existing rounded female share of births. The renewal root
makes v(0) approximately1. This normalization arises from the root equation; the
implementation retains its raw floating-point result rather than silently
forcing it to1. With negative r the exponential increases the weight of later
births. This is demographic renewal discounting, not a financial discount rate.

For a cell of width d, constant hazard h and fertility m, put g=h+r. Backward
integration from v(50)=0 gives:

    v(start) = exp(-g*d)*v(end) + f*m*d*exprel(-g*d)
    mean_cell(v) = v(end)*exprel(-g*d) + f*m*d*exprel2(-g*d)
    exprel(z) = (exp(z)-1)/z
    exprel2(z) = (exp(z)-1-z)/z²

The continuous limits are exprel(0)=1 and exprel2(0)=1/2. Stable small-argument
series avoid cancellation. The table schedule is integrated exactly under
within-year constant hazards and fertility, apart from floating-point error.
The fitted curve remains midpoint-constant within48 cells/year. These are the
same approximations as the earlier renewal model, not new calibration choices.

Current population is assumed uniform within each closed single-age bin. Its
weight is the integral of v across that age year, not v at the birthday. The
report gives both birthday and within-age mean values to make that difference
visible. Female counts times these means sum to the aggregate. Male counts do
not enter this female-only accounting model. Ages50+ have zero future fertility
in the declared schedule, so their weight is zero; no statement about people’s
worth, social contributions or actual fertility outside the proxy is implied.

## Retained accounting results

Using2024-07-01 female counts and stationary2024 rates:

| Schedule | Aggregate value, newborn-equivalent units | Mean value per current female |
|---|---:|---:|
| Empirical table |55,512,743.11|0.32317482|
| Fitted interior |55,784,312.21|0.32475580|

These are **not predicted future birth counts**: they are conditional discounted
expectations summed over a declared current age distribution. The aggregate is
linear in counts, while each age weight depends only on the stationary rates.
Doubling every female count doubles the aggregate but leaves the mean unchanged.
The fitted/table difference is a model-comparison result, not evidence that one
schedule forecasts better. No threshold for policy decisions is defined.

## Boundaries and checks

Existing limitations remain: stationary period rather than actual cohort rates,
no migration or behavioral feedback, rounded birth-sex ratio, and assignment of
the45+ birth numerator to ages45..49 as a reporting proxy. Uniform within-age
counts are an approximation. Population age composition is now represented in
this scalar, but the scalar is not a projection of actual population momentum or
an exact invariant of the separate finite-step demographic engine.

Source and normalized files are verified against the retained manifest; source
manifest and frozen-fit hashes accompany the report. Hash consistency does not
independently authenticate extraction. No new data fitting, target-year outcome,
uncertainty interval, formal theorem or institutional/ESS claim is added.

Tests independently integrate forward annual survival/fertility tails at every
birthday, compare within-age means with Simpson quadrature, check12/48-step table
agreement, population scaling and empty counts, cancellation-safe moments,
mutation/input guards and full report reproduction. Zero fertility has no finite
renewal root and is rejected for this normalized-value diagnostic.

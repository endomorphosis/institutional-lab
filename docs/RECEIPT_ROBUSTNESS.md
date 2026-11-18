# Forecast ranking depends on the assumed owner receipts

The [decision-focused exit diagnostic](EXIT_DECISION_DIAGNOSTIC.md) used
stipulated E/U/N net receipts6/1/2. Those receipts were not empirically estimated.
This addition checks **every nonnegative receipt vector up to scale**, represented
by x_E+x_U+x_N=1, rather than choosing another favorable example. It is an
assumption-robustness test of an empirical forecast input, not a calibration of
owner income or institutional exit behavior.

Run `python3 -m empirical.v24.receipt_robustness` to reproduce
`validation/receipt_robustness/report.json`. All existing24 endpoints, three
forecast methods and both equal-state/origin-stock weightings remain. No source,
forecast, earlier report, fitted parameter or default model changes.

## Decision score becomes a quadratic form

The one-period game and19/20 discount remain unchanged: retention produces
expected next-period receipts; extraction produces immediate gain and certain
affordable departure. Gains are now uniformly weighted over[0,1], which contains
all discounted retention values for unit-sum nonnegative receipts. For forecast
row p and observed comparator row q, mean regret is:

    ((19/20)*(p-q) dot x)² / 2.

Averaging over the declared states/endpoints produces x'Q_method x. A pairwise
score difference is x'(Q_first-Q_second)x. Negative favors the first method;
positive favors the second. One common receipt vector is used across all states
and endpoints, rather than allowing a target-specific choice.

The earlier6/1/2 mapping normalizes to(2/3,1/9,2/9). Scores have different units
and gain normalization from the earlier report; their magnitudes are not directly
comparable. The positive rescaling preserves ranking at that receipt direction.
Uniform gains remain a scenario distribution, not an empirical estimate.

## Exact global bounds, not a grid search

The core solver enumerates stationary points on every nonempty face of the
three-state simplex: vertices, edges and the full triangle. On a face it solves
2Qx=lambda*1 together with sum(x)=1 and rejects negative coordinates. All
arithmetic is rational, including witnesses and objective values.

A global extremum either lies on a boundary or is stationary in its face. When
the constrained stationary system is singular, a stationary family has a
zero-curvature tangent direction. Moving along it preserves the quadratic value
until reaching a smaller face, already enumerated. Thus singular interiors need
no separate representative. The report retains every nonsingular feasible
candidate as well as extrema. This mathematical argument and tests are not a new
Lean certificate or external authentication of the data.

## Retained result: pooled versus lagged is not uniformly ordered

For **lagged minus expanding-pooled** regret:

| Weighting | Global minimum | Global maximum | Maximum witness(E,U,N) |
|---|---:|---:|---|
| Equal-state |−0.000100900403|+0.000012137505|(0,0.16826448,0.83173552)|
| Origin-stock |−0.000007193289|+0.000000830761|(0,0.16287293,0.83712707)|

Both minima occur at(0,1,0). Positive maxima exhibit receipt assumptions under
which pooled is better, despite lagged winning under the earlier6/1/2 mapping.
Neither model is uniformly better over this declared receipt domain. The extreme
vectors need not be economically plausible: they stress an uncalibrated
transport assumption rather than estimate or recommend one.

For both weightings, lagged and pooled each have nonpositive score difference
against identity persistence for every permitted receipt vector. Their maximum
difference is exactly zero at equal receipts(1/3,1/3,1/3). Equal receipts make
labor state irrelevant, so every stochastic transition row produces the same
value. This is weak score dominance within this game/data/weighting domain, not
strict dominance, a stock-forecast verdict, or an institutional ranking.

## Scope of the fair-test claim

The analysis prevents presenting a favorable arbitrary receipt mapping as a
receipt-independent conclusion. It does not identify the correct mapping.
Nonnegative receipts exclude possible fiscal losses or subsidies; unit-sum
normalization excludes the all-zero vector (where every comparison trivially
ties). Other gain distributions, discounts, horizons, policy-dependent labor
transitions or departure responses require different analyses. No worst-case
receipt vector is fitted back into the mechanism or selected as a policy.

Observed next-month rows are normalized rounded CPS core transitions, not causal
institutional outcomes or individual realized payoffs. Data were already
inspected and revised; overlap prevents treating cases as independent trials.
Costs, ownership, receipts, affordability and extraction responses remain
stipulated. No empirical owner-income calibration, uncertainty interval, causal
exit mechanism, welfare ranking or ESS is established.

Tests cover convex/concave interior optima, boundary optima, singular constant
and rank-deficient families, exact witnesses, randomized rational matrices with
independent grid containment, input guards, common-receipt ties and retained
reproduction. Independent review reconstructs source-based quadratic matrices
and extrema separately.

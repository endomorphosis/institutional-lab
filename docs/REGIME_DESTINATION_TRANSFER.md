# Destination forecasts on simulated linked-founder endpoints

This benchmark brings the **conditional destination scoring rule**, not real
state destinations or population estimates, from the ACS route project to
the synthetic simulation panel. It asks a narrow predictive question: given
that an opening founder survives to the closing census and is at a different
site after eight ticks, can the destination be forecast on a held-out seed?
It does not score the chance of moving, intermediate crossings, who survives,
or any real outcome. There is no mapping from a simulation site to a U.S.
state, nor an assumption that eight ticks represent one year.

## Fixed comparison

The existing event replay links founder identities to closing rosters and
produces a start-site × end-site table in each of the 96 worlds. Pin that
artifact and use all of the 48 exit-enabled worlds. All 48 exit-disabled worlds
have zero eligible endpoints and no defined destination score. In four folds
hold out an entire seed, including all six permutations of the three opening
regimes and both environments. For each environment, train on that environment
only, on the other three seeds (18 worlds). Neither outcomes from the held-out
seed nor intermediate crossing counts enter training. This is a retrospective
cross-validation of the existing simulation panel, not a preregistration.

Each forecast assigns probability to the two alternative physical sites.
The methods are uniform; pooled historical inbound site counts (excluding the
traveler's origin from the available destinations, but not subtracting its
historical contributions to the other destinations); physical origin →
physical destination counts; and opening-origin regime → opening-destination
regime counts, translated back to sites using the world's opening placement.
The last method uses opening labels, not a regime acquired after the outcome.
The three learned methods add one count to both alternatives. Score the same
realized endpoints for every method with full one-hot Brier loss (lower is
better; uniform has loss 0.5). Report the mover-pooled average and the
equal-physical-origin average (pool within origin before averaging); do not
invent a score when an origin has no eligible observations for that summary.

## Synthetic result

| Forecast | Mover-pooled Brier | Equal-physical-origin Brier |
|---|---:|---:|
| Uniform | 0.50000 | 0.50000 |
| Pooled inbound sites | 0.45653 | 0.46581 |
| Physical-origin persistence | 0.45330 | 0.46193 |
| Opening-regime routes | 0.50652 | 0.50812 |

Across 475 linked endpoint movers (103, 180 and 192 by physical origin),
physical-site history has the lowest combined score. It beats uniform on
three of four mover-pooled seed blocks but loses badly on seed 881 (0.73090 vs
0.50000). Under equal-origin weighting in the constrained environment, the
pooled-inbound method narrowly beats physical-origin persistence (0.43134 vs
0.43222), reversing their mover-pooled ordering there. The benchmark therefore
keeps all fold and environment scores rather than selecting a single favorable
aggregate. The site-origin method beat uniform at just one physical origin
(site 1: 0.30851 over 180 movers). Results are descriptive, with four seed blocks and widely shared
training sets; neither the number of people nor the number of worlds is an
independent sample size for inference.

This does not show that physical site is causal, that regime never predicts
destinations, or that neomonarchy performs better or worse. The opening-regime
forecast is a simple count model, not an institutional policy model; survivor
selection and conditioning on an endpoint move are explicit. An institution-
aware addition should be compared to simple site baselines on the same
observation frame, including under changing geography, capacity and shocks.
Lean checks the two-destination add-one normalization/order properties and
the exact counted one-hot loss identity. It does not verify this simulator,
these numerical rankings, or empirical calibration.

Run `python -m validation.regime_destination_transfer.assay` to regenerate the
exact rational report. The linked endpoint source has its own native replay.

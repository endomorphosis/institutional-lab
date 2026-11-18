# Decision-focused empirical transition test for an exit-discipline bridge

Forecast fit is not the same as choosing a useful action. This diagnostic asks
whether the existing origin-only labor-transition forecasts imply different
choices in a deliberately stipulated one-period exit-discipline game. It tests
an empirical *input to* the mechanism bridge, not the causal mechanism itself.

Run `python3 -m empirical.v24.exit_decision_diagnostic` to reproduce
`validation/exit_decision/report.json`. Source verification and the labor CSV
hash are retained. All24 eligible next-month endpoints, three initial E/U/N
states, three existing forecast methods and seven declared gains0..6 appear.
No source, forecast method, earlier report or default institutional model changes.

## Explicit game and evidence boundary

A synthetic owner chooses:

* **Retain:** the resident stays and generates next-period net receipts.
* **Extract and depart:** the resident certainly leaves before next-period
  receipts, and the owner receives an immediate stipulated gain g.

Net receipts in E/U/N are6/1/2 scenario units, discounted by19/20 for one period.
For a forecast row p, predicted retention value is(19/20)*sum(p_j*reward_j).
The owner retains on a tie. For scoring only, the next month's normalized
observed core row q supplies the analogous expected retention value v. The
comparator chooses whichever of v and g is larger; regret is that payoff minus
the evaluated payoff of the forecast-selected action.

Receipts are not observed wages, taxes or owner income. Departure affordability,
demand, sufficient capacity, extraction response, ownership and unchanged labor
transitions under retention are assumptions. CPS E/U/N transitions are not
employer changes, institutional exits or randomized policy outcomes. The target
row is an aggregate expected-value comparator, not an individual realized payoff
or an identified potential outcome. Thus the test cannot validate actual owner
incentives, exit deterrence or institutional causality.

## Fair forecast timing and comparisons

Expanding-pooled and lagged transition rows use only information available at
each origin. Persistence is the identity transition matrix, not a claim that stock
persistence predicts individual transitions. Origin training/prediction hashes
are retained. Altering the final target's core row changes scoring but cannot
change any frozen action or prediction in the test fixture.

Always-retain and always-extract baselines are scored alongside every forecast.
Two state weightings are retained: equal-state and origin-stock shares. The latter
are available at the origin but are not the measured core-origin exposure shares.
Endpoints receive equal weight. Overlapping/reused survey observations are not
independent trials. The revised-vintage data were already inspected: this is a
development diagnostic, not pristine holdout validation.

## Gain sensitivity, without selecting a favorable threshold

The report gives decisions/regrets at integer gains0..6 and integrates regret
under a declared uniform gain distribution on[0,6]. Both predicted and observed
retention values lie within that interval. For predicted threshold p and target
threshold v, the integral-average regret is exactly:

    (p-v)² / 12.

Always-retain regret is(6-v)²/12; always-extract regret is v²/12. These follow by
integrating the triangular loss between thresholds. Uniform gains are a scenario
weighting, **not an empirically estimated gain distribution**. The integrated
score is therefore a squared projected-value error with explicit decision units,
not an independent empirical discovery about the distribution of policy stakes.

## Retained results

| Mean uniform-gain regret | Equal-state | Origin-stock |
|---|---:|---:|
| Expanding pooled |0.000409143|0.000036970|
| Lagged |0.000242126|0.000024350|
| Identity persistence |0.064141473|0.006420118|
| Always retain |0.788038499|0.520603903|
| Always extract |1.138697980|1.686635037|

Lagged has lower integrated regret here, but no model is selected or retuned.
Importantly, pooled and lagged choose **identical actions at all504 integer-gain
state/endpoint combinations**, and both have zero regret at those grid points.
Their integrated difference comes from gains between grid points. Identity
persistence has positive regret at72 of504 points. These are descriptive counts,
not independent statistical successes/failures, and do not discredit persistence
as a *stock-share* forecast.

This distinction matters for a fair mechanism test: an apparently better input
forecast need not change the declared institutional decision at a given stake.
Conversely, a scenario's gain distribution can determine which small forecast
errors matter. Neither a tiny integrated regret nor superiority to constant
policies establishes empirical validity of the synthetic action-response rules.

## Verification and limits

Exact fractions are used for probabilities, values, choices and regrets. Tests
independently integrate piecewise-linear losses across all49 integer threshold
pairs, verify tie behavior and malformed inputs, check that outcomes do not choose
actions, perturb the final target and reproduce the complete retained report.
Independent review reconstructs fits and scores directly from the CSV.

No uncertainty interval, source-error model, causal institutional effect,
individual treatment effect, welfare ranking, evolutionary stability or
whole-society validation is established. The analysis deliberately separates an
empirical forecasting check from assumptions still needed for a fair future test
of institutional mechanisms.

[Receipt robustness](RECEIPT_ROBUSTNESS.md) bounds forecast ranking over every
nonnegative unit-sum E/U/N receipt mapping, rather than assuming6/1/2 is identified.

[Gain robustness](GAIN_ROBUSTNESS.md) removes uniform-gain averaging as a
universal ranking assumption, retaining exact threshold jumps and limiting bounds.

[Transition uncertainty and robust decisions](ROBUST_EXIT_DECISION.md) replaces
a point row with sharp total-variation scenario bounds and distinguishes
consensus decisions from deterministic minimax-regret choices.

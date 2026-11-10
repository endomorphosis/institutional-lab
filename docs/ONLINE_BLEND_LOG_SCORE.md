# Frozen forecasts under a second proper scoring rule

This companion evaluates the unchanged pooled, lagged, identity and online-blend
transition matrices on the same 24 monthly endpoints as the
[matched Brier report](ONLINE_BLEND_BRIER.md). It neither changes the blend's
training objective nor smooths, refits or selects forecasts. All existing Brier
results remain intact.

For a predicted row p and observed conditional row q, expected log loss is
`-sum(q log p)`, observed entropy is `-sum(q log q)`, and excess log loss is
`sum(q log(q/p))`, the KL divergence from q to p. Units are nats. Entropy is an
algebraic property of the supplied survey row, not estimated irreducible
population uncertainty. Every method receives equal-row, origin-stock and
realized-core-origin weightings. Equal-month summaries and a separate pooled
realized-core-mass summary are retained, with paired blend-minus-baseline
comparisons. Realized weights use outcomes and never enter forecasts.

Equal-row mean excess log loss in this inspected development sample:

| Method | Nats |
| --- | ---: |
| Expanding pooled | 0.001037768 |
| Lagged | 0.000754548 |
| Online blend | 0.000698586 |
| Identity | positive infinity |

The blend has lower equal-row log loss than lagged, reversing their equal-row
Brier ordering. It also has lower stock- and realized-core-weighted log loss.
This is sensitivity to the scoring rule, not evidence that one metric should
replace another or that the blend is universally superior. Log loss penalizes
small assigned probabilities differently from squared error. All methods and
weightings remain visible.

## Zeros and numerical scope

Zero observed mass contributes zero, including when prediction is zero.
Positive observed mass at a zero forecast gives `positive_infinity` in JSON;
there is no epsilon smoothing. Zero-weight rows are omitted before aggregating,
so zero times infinity never becomes NaN. Comparisons use `negative_infinity`
and `undefined_infinity_minus_infinity` explicitly where appropriate. The
identity transition baseline is infinite for every observed row here; this
does not discredit persistence as a stock forecast.

Rows must be normalized exact rational distributions within the existing
128-bit input budget. Extreme fractions outside that budget fail explicitly.
Logs use numerator/denominator logs rather than first rounding a positive
probability to zero. Scores use floating arithmetic, compensated summation and
1e-12 reconciliation checks. Tiny signed roundoff remains visible. Absolute paired differences at most
1e-12 are counted as numerically indistinguishable, not exact ties; wins and
losses require differences outside that tolerance. Raw differences remain in
the report. This tolerance is heuristic, not a rigorous error bound. This is not
an exact-rational or interval-certified logarithm calculation.

## Reproduce

```sh
python -m empirical.v24.online_blend_log_score --output /tmp/online-blend-log-score.json
python -m unittest tests.test_online_blend_log_score -v
python -O -m unittest tests.test_online_blend_log_score -v
```

The CLI verifies retained local source hashes, protects the empirical input
tree and refuses overwrites. The report hashes both upstream evaluations,
checks forecast provenance and exact endpoint matching, and retains predictions,
observations, weights and blend training metadata. Tests independently sum
one-hot losses, reconcile summaries and pooled scores, exercise zero/infinity
and invalid inputs, and check provenance, nonmutation and CLI protections.
The large regenerable report is not committed.

These revised, rounded, seasonally adjusted aggregate survey flows are not
independent individual histories. Endpoints and reused histories are dependent,
and this scoring diagnostic follows inspection of the same development sample.
It establishes no fresh holdout, real-time forecast, IID confidence interval,
individual calibration, demographic fairness, causal institutional effect,
whole-society validation or new Lean proof. Local hashes do not authenticate
observations externally.

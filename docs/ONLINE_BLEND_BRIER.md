# Evaluate the existing blend under matched Brier weights

This companion report closes a comparison gap: the
[origin-only online blend](ONLINE_TRANSITION_BLEND.md) was scored on equal-row
excess Brier and stock total variation, while the
[realized-core diagnostic](TRANSITION_BRIER_DIAGNOSTIC.md) gave its pooled,
lagged and identity baselines additional exposure-weighted scores. All four
methods now receive the same three row weightings on exactly the same 24
origin/target pairs, December 2022–November 2024 origins and January
2023–December 2024 targets. This compares this existing model family; it is not
a search across every labor model or an optimizer.

The blend is unchanged. Its lagged weight still minimizes equal-row excess
Brier over up to six previously completed pairs on the fixed 0.001 grid, with
the existing tie and cold-start rules. Past matrices stay frozen at their
original information sets. No new objective, fitted parameter, training window
or retrospective exposure enters a prediction. The original forecast, Brier,
online-blend and realized-core reports and their provenance hashes remain
unchanged. The new report records hashes of its two upstream evaluations and
checks their common forecast provenance.

## Different weights answer different questions

For predicted transition row p and observed conditional row q, the expected
multiclass Brier score is the q-weighted sum of the squared prediction error
against each possible one-hot destination, without division by three. It equals
`1 - sum(q*q) + sum((p-q)*(p-q))`. The report retains expected Brier, the supplied
observed-distribution term and excess Brier separately for every state and model.

- **Equal rows:** E, U and N each receive weight one-third, regardless of their
  represented mass. This is the unchanged blend's training objective.
- **Origin stock weights:** the observed E/U/N stock shares at the forecast
  origin. These are available then but do not identify core-origin exposures.
- **Realized core-origin weights:** target-month core row masses divided by
  total target-month core mass. These are retrospective, outcome-dependent
  evaluation weights, not inputs available at the prediction origin.

For each of these weightings, the report gives every endpoint equal weight in
its summary. A separate pooled realized-core summary weights endpoints by their
observed core mass. Its expected Brier is exactly the sum of all target-month
cell masses times the corresponding one-hot prediction loss, divided by the
total core mass across endpoints. This is a different estimand from the
equal-month mean, not a precision adjustment or a correction to that mean.

## Retained development results

All values below are dimensionless excess Brier. Smaller is better for the
specified weighting and this inspected sample.

| Matrix | Equal-month, equal rows | Equal-month, origin stocks | Equal-month, realized core | Pooled realized core |
| --- | ---: | ---: | ---: | ---: |
| Expanding pooled | 0.000689237 | 0.000061615 | 0.000061637 | 0.000061754 |
| Lagged | 0.000430473 | 0.000042670 | 0.000042682 | 0.000042701 |
| Identity | 0.130369276 | 0.012835219 | 0.012838930 | 0.012838235 |
| Unchanged online blend | 0.000432240 | 0.000039635 | 0.000039649 | 0.000039686 |

The blend remains slightly worse than lagged when the three origin states are
weighted equally. It has lower mean excess Brier than lagged under both stock
and realized-core weighting. This reversal is an effect of the evaluation
weights, not an improvement made to the predictions. Against lagged, equal-row
endpoint counts are 11 wins, 2 ties and 11 losses; realized-core counts are
12 wins, 2 ties and 10 losses. The report retains paired mean differences and
counts against every baseline, plus pooled-mass score differences. Negative
differences favor the blend. Counts are descriptive, not independent trials.

The common observed-distribution term cancels in model comparisons within an
endpoint, so excess and expected Brier produce the same paired differences.
No weighting or subset is selected to claim a globally superior model. Stock
forecasting is a different target: these results do not overturn the existing
stock-persistence benchmark or the blend's unfavorable equal-row comparison.

## Reproduce and check

```sh
python -m empirical.v24.online_blend_brier --output /tmp/online-blend-brier.json
python -m unittest tests.test_online_blend_brier tests.test_realized_core_brier tests.test_online_transition_blend tests.test_transition_brier_diagnostic -v
```

The [retained report](../validation/online_blend_brier/development.json) includes
every endpoint, state score, weighting, frozen blend matrix, fitted lagged weight
and past training pair. Endpoint pairs must match exactly: duplicates, missing
pairs, changed targets, inconsistent forecast provenance and disagreement with
the original blend's score are rejected rather than silently intersected.
CLI source checks verify the retained source bundle locally, refuse overwrites
and protect the empirical input tree.

Tests independently rebuild every prediction from the raw CSV, enumerate all
1,001 grid candidates for each blend selection, and sum exact one-hot losses.
They verify all summaries, paired differences, upstream parity, nonmutation,
endpoint/provenance guards, report reproduction and CLI protections. Rescaling
a target month's U-origin cell masses preserves its conditional row and every
prediction available through the preceding origin while changing its realized
weights and weighted scores.

## Evidence boundary

The observed flows are revised, rounded, seasonally adjusted aggregate survey
estimates. They exclude outside-universe movements and are not unique people,
independent person-trials, individual held-out histories or precision weights.
The observed-distribution Brier term is algebraic, not estimated irreducible
population uncertainty. Overlapping windows and reused observations are
dependent. No IID uncertainty interval is inferred.

These are descriptive comparisons between model predictions and empirical
survey aggregates in an already-inspected development sample. The blend was
designed after source inspection, and source revisions and seasonal factors may
incorporate later information. Origin-only code does not create a pristine
holdout, historical real-time forecast or prospective validation. Local hash
verification does not externally authenticate the survey. This work establishes
no individual calibration, causal regime effect, new Lean proof, demographic
coupling or whole-society validity.

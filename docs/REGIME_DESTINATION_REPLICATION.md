# Replicating the simulated destination forecast on fresh seeds

The earlier linked-founder benchmark compared four fixed kinds of forecast but
had only four simulated seed blocks. This replication asks whether the same
ordering transfers to eight disjoint seeds. It tests **random-seed transfer
within the same simulator and physical layout**, not transfer to a new
geography, period, or population. The destination task remains conditional on
being an opening founder who survives to the close and ends at a different
physical site after eight ticks.

## Partition and checks

- Fit each unchanged forecast once per environment on exit-enabled worlds from
  seeds 880–883 (24 worlds per environment). Forecasts are uniform, pooled
  historical inbound physical sites, physical origin → physical destination,
  and opening regime → opening regime relabeled to this world's sites. Each
  learned forecast keeps the same add-one counts and physical support.
- Test seeds 884–891 in both retained environments and all six regime
  permutations (96 worlds, all exit enabled). These are the next eight seeds
  in the sequence, not a subset selected for results. The forecasts are
  constructed and hashed before running any target world; the experiment is
  reproducible, not an externally timestamped preregistration. Test counts
  never enter the training calculation, and no model or smoothing is chosen
  from test performance. Exit-disabled worlds are not simulated in this
  replication: they were not eligible in the earlier benchmark.
- Reuse the prior opening checks, settings, and native placement runner except
  for the seeds and exit-on-only sampling. Within each fresh environment/seed,
  check that declared nonassignment openings match across placements. Use the
  linked start × close endpoint counts, not event counts; retain all 96
  endpoint matrices and trace hashes. Worlds with no eligible movers are
  included in the coverage report. No origin or seed is silently dropped:
  a score that lacks its denominator is undefined.
- Use the earlier full one-hot Brier loss. The two aggregates weight by movers
  and equally by physical origins, respectively. Report signed differences to
  physical-origin persistence on the same outcome people, plus all environment,
  seed and origin results. Eight seed blocks, not the mover count, describe
  the number of random initializations. The numerical scores are descriptive,
  not confidence intervals or evidence of real-world regime effects.

## Fresh-seed result

All 96 target worlds supplied eligible endpoints: 929 in total, with 319,
332 and 278 from physical origins 0, 1 and 2.

| Forecast | Mover-pooled Brier | Equal-physical-origin Brier |
|---|---:|---:|
| Uniform | 0.50000 | 0.50000 |
| Pooled inbound sites | 0.73193 | 0.72075 |
| Physical-origin routes | 0.74851 | 0.73755 |
| Opening-regime routes | 0.51477 | 0.51528 |

Uniform beats physical-origin persistence on six of eight mover-pooled seed
blocks and at each physical origin when pooled across the fresh seeds. The
regime-only forecast underperforms uniform overall (and in constrained
worlds), though slightly beats it in abundant worlds (0.49940 vs 0.50000,
mover-pooled). This reverses the earlier site-history win: the four original
seed blocks did not establish a transportable physical-site prior. The
training exposures also differ by design: earlier cross-validation fit three
seeds per fold, whereas this replication fits all four old seeds once. The
comparison is a failure of the frozen prior to generalize, not a decomposition
of why scores moved or a claim that physical information is useless in
principle.

## What is and is not verified

Lean's existing `DestinationSmoothing` proof checks the two-destination
normalization/order facts and exact counted squared loss. Those same identities
apply to the unchanged methods. Replay and tests check the implementation and
byte-stable report. Neither establishes population realism, causality, or
Yarvin's thesis. The real-world ACS holdout is separate.

```sh
python -m validation.regime_destination_replication.assay
```

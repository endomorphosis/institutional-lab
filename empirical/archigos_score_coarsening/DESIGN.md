# Run474 pre-result design: Coarsening absorbing leader-spell scores

Parent d6aebf3d161d9577db1ec68ddc3e49bb16f160f2; source Archigos
4.1 Stata release SHA256
3e3b4092a7ac5a7e78cd86df6e6287c69027bf6fe60c9396adf136a39b1943ad.
Use the exact published joint-trajectory file and reproduce it from
the source, with the original 1950–74 training, 1980–2009 holdout and
2010–15 right-edge cohorts. Compare the coherent and conditioned
product entry-specific forecasts, both legal and completely frozen.
Keep compatible paths (absorbing spell, not eventual leader return)
and cohort scoring denominators identical.

Predeclare four Brier targets: nine paths; early/late/continuing
timing (three); five-year exit category or continued control (five);
and any exit by five years versus continuing (two). Aggregate
probabilities and labels before scoring. Report the all-spell mean
paired score gap (conditioned minus coherent) and each target's
unresolved count. For 2010–15 use exact shared-path minima and maxima
separately per record before summing. Reproduce the nine-path result.
Also report an equally weighted blend of four unnormalized score
contrasts, under one path per record, and the separately optimized
target-range relaxation. The blend is illustrative, not tuned or
a unique definition of predictive accuracy. No selector search.

Independently reconstruct from source using separate archive labels,
fit arithmetic and coarsening (prior date parser may be reused).
Lean verifies score/coarsening scalar implications and containment
of shared-path bounds, not source coding or individual episodes.
Strongest objection: this is retrospective and all four targets
reuse the same archive and spells. A different target is a different
predictive question. No population inference, mortality attribution,
current regime ranking, causal claim, simulation or defaults.

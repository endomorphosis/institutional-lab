# Frozen demonstration protocol (v0.7)

Protocol fixed 2026-10-29 before computing the following prediction scores. This
is a retrospective, literature-informed demonstration, not a preregistered study
or a previously unseen external replication. Published results and several source
rows were inspected for schema/method validation before the split was fixed.

- Source: Durrheim et al. (2016), PLOS ONE, Study 2, S3 CSV. Only anonymous game,
  participant, randomized condition, wave, and allocation measures are retained.
- Observation: one participant's eight-round wave; three counts sum to eight.
  The authors' `ingroupfav` means in/(in+out), not in/all. Convert with
  `self = 8*selfgiving`, `in = (8-self)*ingroupfav`, `out = 8-self-in`, checking
  integer consistency. All-self waves have zero in/out, not outgroup preference.
- Split: whole games, stratified by group visibility × equal/unequal endowment.
  Sort SHA-256(`institutional-lab-v07-game-holdout:` + game ID), hold out the first
  game in each of four strata. The remaining 12 games train both models. No row,
  participant, wave, or outcome can choose its split. No held-out fitting.
- Two fixed estimators: pooled three-category frequencies and separate frequency
  tables for group visibility × participant starting status × wave. Both use a
  fixed add-one count in each category. Unseen contexts use the training pool.
- Scores: categorical log loss (natural logs) and multiclass Brier per allocated
  token, computed from observed wave counts. These are prediction scores, not
  an independent-token likelihood test. Report each held-out game's score and
  equal-game average. Four test games do not warrant a precise generalization CI.
- Also report full-data descriptive allocation shares with denominators, by
  group condition, starting status and wave, without hypothesis-test p-values.
- Do not tune either estimator, split salt or smoothing after reading scores.
  A later change requires a new exploratory version, not reuse of this holdout
  as confirmatory evidence. No society-engine parameter is automatically updated.
- Stopping outcome: reproducible ingestion, fixed split, train-only parameters,
  held-out scores, discrepancy disclosure and passing integrity/leakage tests.
  Whether the contextual model wins or loses is immaterial to completion.

These observations cannot identify genes, hereditary transmission, culture
transmission, reciprocal dyadic learning, government effects or regime rankings.

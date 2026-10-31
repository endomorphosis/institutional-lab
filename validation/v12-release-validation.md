# Validation and delivery scope — 0.12.0

Validated 2026-10-30. This release tests cohort measurement, a liquidity constraint
and juvenile timing, not empirical human genetics or governmental ESS.

## Executed checks

- 733 Python cases: 689 core/model/CLI, 39 empirical and 5 historical native.
  All 689 core cases also pass under optimized Python. Independent output audit
  uses normal Python (its internal assertion checks must remain enabled).
  The new layer adds 22 core cases: 8 implementation, 9 independent audit, 5 runner.
- Lean 4.19.0:315 named audited theorems and89 regressions, including 11 new
  statements and 11 fixtures. Complete aggregate build/axiom coverage passes.
- The reserve 2 boundary preserves complete legacy state, every RNG and reports,
  apart from the explicit new config field. Passive observation consumes no RNG
  and changes no physical state. All 29 historical modules except the intended
  package-version update remain byte-identical to v0.11.
- Controlled finite-resource fixtures distinguish maturation, hunger-gated labor,
  positive gross harvest, net-food production, fed adult survival, first observed
  reproduction, source-attributed inherited copies, death and censoring.
  A free bond does not fund a birth; food/endowment/care conservation closes.
- Twelve exploratory observational replays reproduce original v0.11 reports
  exactly. The portable script reproduces byte-identical diagnostic evidence.
  They generated hypotheses; they are not new independent population observations.

- Clean extraction of the update plus original-verification companion passes full
  `make test`, independent output audit and the50-file frozen-source guard.
  Installed0.12 wheel cohort/reserve APIs pass. Archive hashes/overlaps agree.

## Main mechanism study

- 384 distinct worlds,120 ticks each:reserve 2/0 × maturity 2/4 × four fertility–care
 vectors × three ecologies × eight seeds12000–12007. Low-friction, free-bond,
 maximum-age24, renewable-only configurations are explicit modeling controls.
- Original freeze2026-10-30T05:23:06.562289Z:
 `dc4b1c88fb02ebf81f91df81cba65871d420bf3bdd96ac23177d968086237b4d`.
 Corrected verification freeze2026-10-30T05:28:22.483170Z:
 `3ce660312edcfc9c4353efabd8d94ae6ec34bb97b3062e8fe3c5c649c5927ca3`.
- The first physical run completed but its final legacy verifier falsely failed:
 JSON round-tripping converted integer dictionary keys to strings and changed
 canonical sorting. The corrected checker uses a deep copy; a targeted regression
 covers integer keys2/10. Original source/data/failure log are retained.
- An exact same-condition replay verified all 384 complete rows and report,
 complete-state/RNG and cohort hashes identical. Only verifier/import and its
 regression changed; no physical model, observer, condition, seed or horizon was
 retuned. This is 384 distinct experiments with a verification replay, not 768
 independent samples. This correction is distinct from the retained v0.11 escrow
 accounting amendment.
- Three full-record deterministic replays and three complete legacy report/state
 checks pass. Independent audit verifies all ledgers/phenotype censuses/cohort
 timing, birth/endowment/care, parent/transmission credits, censoring and survival
 denominators,48 cell means, all matched-seed contrasts and artifact hashes.

## Results and limits

Only 4/384 worlds pass the descriptive finite gate, all abundant; no cell passes
more than 1/8 seeds. All 256 constrained/scarce worlds are extinct at horizon.
No qualifying baseline, political invasion, regime winner or ESS is established.
Maturity4 changes founder ages and remaining adult exposure as well as juvenile
length. First labor is not necessarily food production, and production is not
necessarily survival or reproduction. Cohorts—not founders with unobserved early
history—supply the birth-based endpoints. See `docs/RECRUITMENT_RESULTS.md`,
`docs/RECRUITMENT_INFERENCE_LIMITS.md` and `docs/RECRUITMENT_VERIFICATION_AMENDMENT.md`.

The observed CDC/NCHS benchmark remains a separate retained dataset. This release
fits no human demographic parameter and adds no PufferLib training/native engine.

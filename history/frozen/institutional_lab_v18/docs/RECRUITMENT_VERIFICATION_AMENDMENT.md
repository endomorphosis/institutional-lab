## Disclosed verification correction

The first frozen attempt completed all384 worlds, then its legacy identity checker failed after the first exact replay. Diagnosis showed no physical divergence: JSON-roundtripping the new report had converted integer dictionary keys to strings and changed canonical key ordering. Logical JSON reports and key-preserving complete reports matched. The checker now deep-copies the report before removing the extra config field; a targeted regression tests integer keys2/10. The first attempt, its source archive and outputs are retained. All384 exact same worlds are replayed with unchanged seeds/physical settings, followed by the three prescribed exact replays and three legacy checks. The first384-world rows, freeze and source archive remain intact. Original versus corrected compact rows, engine-report, full-state and cohort hashes must all agree. This is not a second independent physical sample. This is a disclosed post-outcome verifier amendment, not untouched preregistration. No outcome-selected parameter or gate changes are permitted.

### Verified outcome

- Original freeze:2026-10-30T05:23:06.562289+00:00, bundle `dc4b1c88fb02ebf81f91df81cba65871d420bf3bdd96ac23177d968086237b4d`.
- Corrected freeze:2026-10-30T05:28:22.483170+00:00, bundle `3ce660312edcfc9c4353efabd8d94ae6ec34bb97b3062e8fe3c5c649c5927ca3`.
- Every one of384 compact rows is exactly identical; every engine-report, complete-state and cohort hash agrees. All three prescribed exact replays and all three complete report/state/RNG legacy checks pass.
- The AST comparison removes only the new `deepcopy` import and replaces the new checker expression by its original expression; the complete runner AST then matches. The only other changed frozen source is the added integer-key regression test. Physical engines, observer, protocol, conditions, seeds and horizon are unchanged.
- Original attempt retained under `validation/v12_recruitment_original_checker_attempt/`, including its original frozen sources and all six raw shards. Original failure log: `validation/v12-recruitment-original-checker-study.log`.
- Exact proof and original-attempt artifact hashes: `validation/v12_diagnostics/recruitment_corrected_replay_identity.json`; reproducible checker: `validation/v12_diagnostics/verify_recruitment_replay.py`. Independent serialization reproduction: `validation/v12_diagnostics/checker_correction_independent.json`.

There are384 distinct scientific worlds and384 engineering replays, not768 independent observations. This correction is a v0.12 **verifier serialization** amendment, distinct from v0.11's disclosed escrow-accounting correction. No finalized verification success was claimed for the original failed-verifier attempt.

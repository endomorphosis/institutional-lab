# Independent v0.13 inference and implementation audit

## Pre-outcome inspection

The independent reviewer inspected the complete stress runner, active demographic kernel and wrapper hooks, separate owner-incentive and exact institutional-revision modules, tests, protocol, and four new Lean theorem statements. Before the full-run freeze, the reviewer found that the output filter omitted final base `trait_counts`; the run owner corrected this and added explicit measurement gaps. No full-study outcomes had been generated when the correction was requested.

All 54 effective configurations satisfy the numerical premises cap=144, maximum age=24, partnership degree≤2, fertility<2/3, and reproduction enabled. Active source inspection confirms death by maximum age occurs before pair reproduction; no wrapper introduces outside persons or rejuvenation. The ideal fresh-randomness argument therefore survives enabling conflict, resistance, social genetics and internal relocation. It remains an analytic idealization, not a theorem about every PRNG seed.

## Independent exact-chain checks

A separate rational Gaussian-elimination implementation solves the stationary linear system and the zero-mutation fixation boundary-value system, without using the production product formulas. It agrees in 48 checks across all four scenarios and N=2,3,7, with positive mutation 1/10,1/2,9/10. This complements, rather than replaces, the production tests for row stochasticity, detailed balance, neutral 1/N fixation, ESS tie cases and rare-mutation behavior.

The payoff matrix is an imposed conditional game, not an empirically fitted or physically derived model. No-self payoff averaging and the positive affine fitness mapping are internally consistent. The common fitness baseline changes finite-N selection strength. Favorable and blocked illustrative scenarios vary both E and B; they cannot identify the causal effect of exit alone. The documentation explicitly states this.

## Inference boundaries that remain

- A 432-world finite factorial is not a rare-mutant institutional invasion assay. Initial regime rotations and mutation/exit variants are not sufficient controls for causal constitutional superiority. All worlds are retained; copying uses nutrition, not solved residual returns.
- Enabled layers need not activate. Event counts and metrics describe observed activity, not successful exercise of every mechanism. Failed exit attempts, distinct removal attempts/failures and residual owner cashflow/value remain unmeasured or unimplemented.
- Empty living population is an absorbing demographic set, not a single frozen full software state. No post-extinction tail, descendants or resource history may be fabricated. Ticks are not generations.
- The uniform no-birth bound and almost-sure absorption hold only under finite capacity/lifespan, no external replenishment and ideal conditionally fresh fertility draws. Common extinction neither ranks regimes nor refutes Yarvin.
- The four new Lean results establish conditional natural-number arithmetic envelopes and cutoffs. Probability construction, conditional-event bounds, source refinement and almost-sure limit are not formally verified there.
- The separate constant-N two-strategy chain avoids demographic extinction by assumption. Positive-mutation stationarity, zero-mutation fixation, rare-mutation endpoint weights and deterministic pairwise ESS are different questions. No theorem interchanges N, time and mutation limits or upgrades this restricted game to a complete political theory.

## Completed-study artifact check

**PASS.** All 432 raw worlds, 8,383 actually executed ticks, frozen source and archived-source hashes, every listed artifact hash, all 432 unique design entries, contiguous actual-tick histories, no pre-end global extinction, population conservation, food/mineral ledger balances, and extinction/right-censoring endpoints passed. All 432 worlds became extinct; no history was padded to tick 1000. These are seeded finite observations, not an infinite-limit argument.

Observed event totals across all worlds: conflict 99,099; resistance 462,811; strategic 155,502; social 372,419; reproductive 391,991. These broad event lists include bookkeeping and do not certify that every rare action occurred. Trait-event totals: base 40,982; social 24,088; reproductive 24,088. Detailed per-event counts remain in raw rows. No extinct regime label is interpreted as living success.

Reproduce from the repository root:

```
python validation/check_independent_v13_audit.py validation/v13_full_stress
```

The exact emitted results are retained in `validation/v13-independent-audit.log`. Source modules were not modified by this audit. The checker does not independently replay all 432 worlds; the runner separately performed three exact full report/state/cohort replays.

# Infinite-horizon audit of the recruitment and integrated models

## Result and scope

For the **ideal stochastic interpretation** of every fixed historical v0.12 recruitment condition and every v0.13 integrated full-stress condition, global demographic extinction occurs almost surely in finite time. This conclusion is regime-independent and follows from finite capacity, finite lifetime, imperfect reproduction and no external replacement. It is a model boundary, **not a refutation of Curtis Yarvin, a political winner, or an institutional ESS test**. Actual Python seeded runs are deterministic; the theorem is not a proof about every PRNG seed.

Scope: `institutional_lab_v13` retains the historical 48-condition recruitment design (384 seeded worlds, 120-tick horizon) and adds the 54-condition integrated full-stress design (432 seeded worlds, 1000-tick horizon or earlier demographic absorption). The theorem extrapolates each design's unchanged transition rules beyond its observation horizon. No engine changes were made for this proof. The theorem does not apply automatically to other historical engines (the separate tag baseline has immigration), arbitrary configurations accepted by the dataclasses, external interventions, or future changes. No long simulation was used as an infinite-limit proof.

## Verified implementation premises

Paths below are relative to `institutional_lab_v13`.

| Premise | Source anchor and audit |
|---|---|
| Exactly three societies, fixed groups | `institutional_lab/multilevel.py:88–120`: constructor requires three regime entries and creates `groups_per_society` groups each. No active transition creates a new group. |
| Global living population at most 144 | `multilevel.py:21–22,42,162–163`: two groups per society, group capacity 24, founders cannot exceed capacity, capacity invariant. `recruitment_ecology.py:88–89,107–110`: births choose a nonfull existing parental group; capacity is checked anew for each pair. |
| Every person dies by age 24 | `reproductive_ecology.py:114–130`: each living person ages once per tick, death at age ≥ maximum_age, **before reproduction**. Newborns have age zero (`recruitment_ecology.py:109`). `viability_baselines.py:47–53` supplies maximum_age=24 for the selected profile. All initial ages are nonnegative (`multilevel.py:126–130`). |
| Pair degree at most two, no self-pairs | `recruitment_ecology.py:39–69` prunes excess bonds and forms only distinct, mutually accepted partners within individual limits; `reproductive_ecology.py:347–348` caps pair_limit at the configuration's partnership_limit, itself restricted to 1 or 2 (`:68`). A simple graph with ≤144 vertices and degree≤2 has ≤144 edges. |
| At most one fertility draw per pair per tick | `recruitment_ecology.py:70–114`: one traversal of funded pairs, at most one `rng.random()` fertility gate per pair. No recursive newborn reproduction or retry loop. Candidate-shuffle draws are not fertility trials. |
| Uniform positive failure chance | `reproductive_ecology.py:26–29` gives .25/.65 fertility probabilities; `recruitment_ecology.py:93–94` uses their average and fails on random ≥ average. All 48 historical and 54 integrated effective configs retain these values, so success probability is <2/3 and failure ≥1/3. Affordability, roles, intervals and nutrition only remove opportunities or successful births. |
| No outside demographic source | In the active kernel, the only person creation after initialization is the newborn insertion above. Migration (`reproductive_ecology.py:137–147`) relocates existing living persons and does not create them; the historical recruitment configs disable it; integrated conditions allow closed, cheap, or costly internal exit. Mutation changes traits, not population. Empty global population cannot form a pair and remains empty. |
| Correct active implementation | The observed MRO is RecruitmentWorld → ReproductiveWorld → SocialGeneticsWorld → ResistanceWorld → CoevolutionWorld → StrategicWorld → ConflictWorld → _ReproductiveKernel → StressWorld. `reproductive_enabled=True`; the historical low-friction profile disables conflict/resistance and social expression; the integrated profile enables full layers. Wrapper steps synchronize traits, perform conflict/politics and record outcomes, not new external people. Conflict casualties (`conflict.py:374–381`) add death, not replacement; no wrapper resets ages or resurrects people. |
| Fixed experiment parameters | `recruitment_experiments.py:25–41` selects 48 combinations, age24 low-friction profile, reserve0/2 and maturity2/4. `viable_invasion_experiments.py:87–96` fixes mutations and exit at zero. The integrated `full_stress_experiments.py:19–30` design adds three ecologies × three internal-exit scenarios × two mutation settings × three regime rotations, complementary roles, maturity4 and age24. A portable Python audit instantiated and checked the actual 48 and 54 configs separately; exact-bound output, design/config digests and source digests are in `validation/infinite_limit_bounds.json`. |

The complementary-role option used by the integrated study cannot increase pair-edge count and therefore preserves this conservative bound. Positive mutation rates (0.01 in half its conditions) change traits, not fertility-probability endpoints, maximum age, pair capacity or external entry. Institutional mutation similarly changes labels/rules without creating people. The reproductive-disabled fallback has different birth logic and requires a separate audit. Config validation permits fertility probability 1, so the theorem is not universal across all valid configs.

## Proof without an unjustified finite-state assumption

Let N_t be living population immediately after tick t, and T=inf{t≥0:N_t=0}. Let F_t contain the entire history up to t. Set M=144 and L=24. Replace fertility draws by independent uniform [0,1) random variables, fresh conditional on the complete previously revealed history; other adaptive random choices can remain in the process.

For one tick, pad its adaptively encountered fertility opportunities to M slots with unused independent uniforms. Requiring every such uniform to be ≥2/3 guarantees that every fertility gate fails, even though the gate count and candidates depend on preceding random choices. By sequential conditioning, this event has probability (1/3)^M. One may equivalently bound the first actual gate's failure, then the next conditional failure, with nonexistent gates contributing probability one. The bound does not assume independent births, fixed pairings, or independence between successive blocks.

For L ticks the same construction gives a conditional probability at least

    q = (1/3)^(ML) = 3^(-3456) > 0

of no births throughout the block. With no new entrants and at most L remaining ticks of life for anyone alive at block start, all such people are dead by block end. Aging precedes births, so there is no off-by-one survivor. Thus, from any reachable history,

    P(T ≤ t+L | F_t, T>t) ≥ q.

Applying the tower property to consecutive blocks gives

    P(T > kL) ≤ (1−q)^k       (k=0,1,2,...),
    P(T > t) ≤ (1−q)^floor(t/L) ≤ exp(−q floor(t/L)),
    P(T=∞) = 0,
    E[T] = sum(t≥0) P(T>t) ≤ L sum(k≥0)(1−q)^k = L/q.

If already extinct, T=0. The same residual-life bound holds after any finite observed history with surviving people. Total births and genealogical depth are finite almost surely because T is finite almost surely and births per tick are bounded. Consequently infinite realized descendant generations have probability zero in this ideal closed model; **ticks are not generations** and generations overlap.

No assertion that the full implementation is a finite-state Markov chain is needed: IDs, accumulated histories, resource accounts and counters need not have a demonstrated finite global bound. Absorption refers to the set N=0, not a single frozen full software state; resources and records can still evolve after population extinction.

## Exact computation and numerical meaning

The conservative bound is deliberately loose, not a useful extinction-time forecast:

- q = 1 / 3^3456 exactly; its denominator has 1649 decimal digits.
- log10(q) ≈ −1648.9310563111533833.
- E[T] ≤ 24×3^3456 exactly; log10 of this upper bound ≈ 1650.3112675528649893.

`validation/infinite_limit_bounds.json` retains the exact integer denominator and Decimal-computed logarithms (60 significant digits). Do not evaluate q or 1−q with ordinary floating-point arithmetic: q underflows and 1−q rounds to 1. Use rational/symbolic formulas or sufficient-precision arithmetic. The empirical 120-tick outcomes are much faster than this worst-case bound; they do not validate or falsify its enormous upper bound.

## PRNG qualification

The implementation uses seeded `random.Random` streams (`reproductive_ecology.py:165–167`; base stream `multilevel.py:91`). Given a seed and initial state, the trajectory is deterministic. Fresh conditional randomness is an idealization, not a property proved for the infinite Python PRNG stream. A finite internal RNG state does not by itself imply that the full simulation repeats, nor that every RNG cycle contains the relevant adaptive no-birth block. We have not enumerated seeds or proved extinction for all deterministic trajectories. If one chooses a distribution over seeds, the probability statement then concerns that seed distribution and does **not** inherit the uniform conditional bound automatically. Finite seeded extinction observations remain reproducible empirical evidence only.

## What this says about stability, and what it does not

1. **Fixed finite capacity, time first.** For any separately verified finite-capacity member with finite maximum age and a uniform failure bound, lim(t→∞) P(N_t>0)=0. Institutional labels remaining in empty societies are not living institutions or institutional evolutionary success.
2. **Population first.** The code has no specified N→∞ model family. For a hypothetical family the bound q_N typically tends to zero as capacity grows; there is no uniform-in-N convergence here. If every finite member meets the premises, lim(N→∞) lim(t→∞) P(N_t>0)=0; the reversed order, if defined, is not established. We have **not proved that limits fail to commute**, only that reversing them is unjustified.
3. **Mutation/stochastic stability.** Mutation among living descendants cannot escape global extinction. Positive trait mutation does not make this process irreducible or give a nonextinct stationary population. A stochastic-stability analysis requires a specified perturbed process, stationary measures and a mutation-limit order; external replenishment would materially change this model. We do not claim existence or uniqueness of a stationary distribution for the entire recorded software state.
4. **ESS.** Unconditional persistence to infinite time is not the ESS criterion. ESS concerns resistance of a specified resident strategy to specified rare alternative strategies under a specified fitness/dynamical model; no payoff or invasion conclusion follows from common eventual extinction. Gene transmission, adoption of institutional labels and regime demographic persistence are different outcomes.
5. **Quasi-stationarity/metastability.** Conditional-on-survival distributions, invasion while viable, and extinction-time comparisons are potentially meaningful finite-population questions. Conditioning creates survivor selection and must be reported. Existence, uniqueness or convergence to a quasi-stationary distribution has not been proved here; a long-lived sample or stable-looking average does not establish it.

A defensible next simulation should measure complete demographic survival curves, right-censored extinction times and recruitment, and only run institutional invasion tests where a separately declared viability criterion is met. This theorem does not license artificially replacing extinct populations and then describing the altered process as the unchanged closed model.

## Conditions that would invalidate this proof or require a new bound

External immigration/reseeding or resurrection; unlimited lifetime; unbounded population/group creation; an unbounded number of birth retries per tick; no uniform chance of failed fertility (e.g. success probability exactly 1 for every eligible pair); or historical/engine changes that bypass the audited aging/birth order. Some such changes can still yield extinction by another argument, but this proof would no longer establish it. Internal relocation, additional mortality, lower fertility, smaller pair capacity, more restrictive mate eligibility, or a changed regime without demographic-source changes do not defeat the bound.

## Reproducible audit command and limits

Run `python validation/check_infinite_limit_premises.py` from the project root (or pass the script's absolute path from any directory). It imports this checkout explicitly, checks both effective design families, and verifies the exact-bound artifact against current source hashes. The `--write` option regenerates the artifact only after the changes have been reviewed. No engine source is written, and Python bytecode output is disabled. The checker establishes configuration identities and exact integer/Decimal calculations; it does not turn the probabilistic bridge into a machine-checked refinement or prove absence of future implementation bugs.

Optional `--exercise` additionally forces the reproductive stream's `.random()` result to 0.999999 in each of the 54 integrated configurations, checks zero births, extinction by tick24, and continued emptiness at tick25. This passed for seed13000 with each specified rotation. The stub also affects that stream's other `.random()` uses; it is only a deterministic no-birth/aging/absorption mechanism check, not an estimate of the event probability or proof about unmodified PRNG trajectories. The theorem's adaptive conditional-uniform bridge remains mathematical.

## Lean arithmetic boundary

`lean/AbsorptionBounds.lean` proves `AbsorptionBounds.geometricHarmonic`, `rationalTailCutoff`, `recurrenceEnvelope`, and `recurrenceRationalTail`. Setting `a=3^3456−1` identifies the rational geometric factor `a/(a+1)=1−q`. The exact denominator-cleared inequalities and rational cutoffs support the algebraic tail argument; the natural-number recurrence is an arithmetic abstraction. The formalization does **not** construct this simulation's probability space, prove the conditional extinction bridge, represent arbitrary real survival probabilities as natural-number weights, establish simulator refinement, or verify seeded-PRNG extinction. The audit is recorded in `validation/v13-lean-absorption.log`.

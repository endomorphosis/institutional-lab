# What the infinite-generation analysis does and does not establish

## Answer

The implemented model does **not establish that Yarvin's ownership-and-exit
proposal is an evolutionarily stable institutional strategy**, nor does it prove
that every possible version is unstable. Three different mathematical questions
must remain separate: demographic persistence, policy incentive compatibility,
and resistance to invading institutional strategies.

## 1. Full implemented simulation

The frozen integrated study ran 432 worlds with resource use, conflict, institutions,
resistance, inherited social traits and reproduction enabled. It varied resource
environment, internal exit costs, mutation and initial regime/site assignments.
All worlds became globally unpopulated at ticks 6–63: 8,383 actual world-ticks and
4,268 births. The planned 1000-tick ceiling was never reached by a living population.
No later resource evolution or additional generations were fabricated.

This is a conditional failure of the specified synthetic economies. It is not an
empirical comparison of political systems. In particular, the existing owner
franchise does not solve a residual-value maximizing capital-market objective,
and nutrition-based institutional copying is not a derived profit-selection law.
No rare institutional challenger experiment was performed here.

## 2. Infinite-time demographic limit

Under an **ideal fresh-randomness interpretation**, the closed population has a
cap 144, maximum age 24 and birth probability at most 0.65 per eligible pair attempt.
At most 144 pair draws occur per tick. A 24-tick block in which all potential draws
fail has conditional probability at least delta=3^(-3456). No external immigration
or spontaneous population regeneration exists. Such a block removes every
individual alive at its start.

Consequently, for demographic extinction time T:

    P(T > 24k) <= (1 - delta)^k, which tends to zero.

This gives almost-sure extinction regardless of government. The bound is extremely
loose, not a realistic extinction-time prediction. The natural-language stochastic
proof and inspected code premises are documented separately. Lean verifies the
conditional recurrence/tail arithmetic, not the probability-space construction,
a refinement proof of Python, or termination of every deterministic PRNG seed.

Extinction is not the same as evolutionary invasibility. An ESS can be relevant
in a deterministic infinite-population idealization while a finite population
still faces eventual extinction. Taking time to infinity, population size to
infinity, and mutation toward zero in different orders can change the question.

## 3. Ownership, exit and policy incentives

A separate exact model states the relevant discipline condition explicitly:

    immediate deviation gain <= credible sanction
                               + discounted lost retained-ownership value.

Its components include claim persistence, the controller's residual exposure,
effective resident response and the value actually lost by abuse. Ownership alone
does not supply these premises. Conversely, weakening an express credible-exit
premise is not a counterexample to a proposition that assumes it.

A separate fixed-N revision model makes H (honor service) and D (extract/defect)
policies—not monarchy/democracy labels—compete under stipulated rational owner
returns. Exact examples produce H-only deterministic ESS, D-only ESS, bistability,
and neutrality. For N=20, the respective rare-mutation stationary all-H weights
are about 86.35%, 9.18%, 55.56%, 50%. These are properties of those illustrative
matrices, **not probabilities that Yarvin is right**. Both endpoint types can have
positive limiting weight at finite N even when one is the sole deterministic ESS.

These payoffs are not empirically fitted or extracted from the extinct simulated
worlds. The constant-population chain removes demographic extinction by assumption,
not by repairing the full model. Its exact stationary law is therefore a separate
conditional result, not a substitute for the missing full institutional model.

## Defensible conclusion and remaining requirements

There is no unconditional stability guarantee from naming a government a monarchy
or giving it shareholders. The proposed ownership-and-exit mechanism can discipline
extraction under explicit favorable conditions, and fail when those conditions are
absent. Incentive compatibility alone does not establish institutional ESS.

A stronger real-world conclusion still requires a viable calibrated demographic
baseline, an implemented residual-value objective, feasible endogenous exit and
admission/competition, and a justified institutional transmission/invasion process.
Individual inherited copies, kin persistence, resident welfare, owner returns and
institutional reproduction cannot silently share one fitness measure.

See `FULL_STRESS_RESULTS.md`, `INFINITE_HORIZON_ANALYSIS.md`,
`YARVIN_STABILITY_CLAIMS.md`, `OWNER_INCENTIVE_EXACT_SCOPE.md`,
`STATIONARY_STRATEGY_LIMITS.md`, `ABSORPTION_LEAN_SCOPE.md` and
`INDEPENDENT_V13_AUDIT.md` for assumptions, sources, exact outputs and limitations.

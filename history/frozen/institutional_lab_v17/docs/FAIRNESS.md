# Conditional cooperation and evolutionary invasion (v0.3)

## What was implemented

This is a new, deliberately small evolutionary game, **not a replication** of the linked spatial/clonal papers, an empirical study of ethnic populations, or a monarchy simulation. It is separate from the physical-resource and demographic engine. Evolution here means **cultural strategy copying** under pairwise comparison, not births or genetic change. No ethnic group is assigned inherent behavioral qualities.

The initial three-strategy proposal is tested, then challenged by a fourth strategy that exposes its omitted-strategy vulnerability. Python uses exact rational arithmetic for payoffs and the analytic tests. The finite stochastic process uses floating-point probabilities and a pseudorandom generator with recorded seeds.

## Strategies and parameters

- **E** cooperates with same-tag partners, independently of observed conduct.
- **F** initially cooperates, pays a fixed monitoring overhead, then stops helping detected defectors independently of tag.
- **D** always defects.
- **H** unconditionally cooperates without paying monitoring overhead.

`b > c > 0`: donation benefit and cost. `s`: probability of sharing a tag, analytically averaged and independent of strategy. `k >= 0`: F monitoring overhead. `l` in `[0,1]`: discounted fraction of help supplied before detecting exploitation. `a` in `[0,1]`: same-strategy assortment. The model assumes no mistaken accusations of cooperators. There is no explicit punishment, inherited tag process, endogenous reputation formation, deceptive signaling strategy, or costly construction of assortative networks. Such mechanisms require further work.

Let `v=b-c`. Row-player payoffs are:

| Actor / partner | E | F | D | H |
|---|---:|---:|---:|---:|
| E | s v | s v+(1-s)l b | -s c | b-s c |
| F | s v-(1-s)l c-k | v-k | -l c-k | v-k |
| D | s b | l b | 0 | b |
| H | s b-c | v | -c | v |

The matrix is an expected discounted payoff model, not a resource-conservation ledger. Monitoring is represented by a payoff cost; it is not connected to the simulator's labor or material stocks.

## Infinite-population analytic closure

For analytic assortment, `B[i,j]=a*A[i,i]+(1-a)*A[i,j]`. This assumes same-strategy partners remain accessible at arbitrarily low population frequency. It can represent clustered entrants or an external matching mechanism; **it does not describe an isolated individual matching with itself**. Mixed mutants in the ESS routine are mixtures in this explicitly defined effective matrix game.

F's rare-invasion advantage against E is exactly:

`(1-s)[a(b-c)-(1-a)l c]-k`.

At random matching (`a=0`) this is nonpositive, and strictly negative if either monitoring or cross-tag exploitation costs are positive. Nevertheless, established F can resist E and D whenever its resident payoff exceeds each mutant's payoff. These are distinct emergence and maintenance claims.

For the E/F/D projection, `pure_ess` implements the full pure-resident ESS criterion. It tests first-order invasion inequalities and, for tied alternatives, minimizes the second-order quadratic over their entire mixed-strategy interval, including interior extrema. Checking tied pure mutants alone would be insufficient. This routine is **restricted to E/F/D**.

### Critical robustness result

In the expanded game, H invading F has advantage **exactly k**, including under the infinite assortment closure. With positive fixed monitoring costs, an all-F population is therefore **not ESS against H**. At zero monitoring cost F and H are neutral against each other, so F still fails the strict second ESS condition against H in this model.

H is not universally successful: D exploits it. This is a second-order free-riding problem, not evidence that unconditional generosity solves exploitation. Fixation of F in a finite four-strategy run does not rebut the H invasion result: H can go extinct by chance, and the simulations have no mutation to reintroduce it.

## Finite stochastic kernel

Population size is fixed. At an attempted update, a learner and model are selected as **distinct individuals**. The learner copies the model with probability:

`logistic(beta * (model_expected_payoff - learner_expected_payoff))`.

`beta=0` is neutral copying. Negative payoffs require no invented additive fitness shift. Payoffs are expected interaction payoffs, not individually sampled donation events.

For random interactions, an actor's own individual is excluded from the `N-1` possible partners. Same-strategy matching is feasible only if a second member exists. Accordingly, **if any extant strategy is a singleton, assortment is disabled for all extant classes**. Otherwise the common configured `a` mixes within-strategy and random matching. The common fallback preserves reciprocal cross-class encounter rates. It is an explicit modeling choice with a discontinuity at singleton status, not a biological law.

The two-type and four-type processes use the same availability rule. No nonexistent agents supply cooperation. Tags are averaged through `s`, not stored on individuals.

Geometrically distributed holding times skip unchanged updates without changing the chain. The time limit counts attempted updates, not just changes. Each run records fixation, extinction or censoring (two-type), or which strategy fixed / censoring (multi-type). Censored runs are never discarded or treated as extinct.

For two-type chains, the standard exact birth-death fixation formula is evaluated in floating-point log space. The report separately includes:

- observed fixation by the time limit;
- a Wilson interval for this by-horizon event;
- bounds obtained by assigning unresolved runs either eventual failure or success;
- eventual fixation probability from the chain formula;
- the neutral eventual fixation baseline `initial_count/N`.

"Exact" describes the chain formula, not arbitrary-precision numerical evaluation. Numerical overflow is rejected rather than silently returning NaN. Neutral and selected Monte Carlo calibration are regression-tested.

## Recorded experiments

Reproduction command:

```
python examples/generate_fairness.py
```

Files: `examples/fairness_v03_results.json` (all run outcomes/seeds) and `examples/fairness_v03_summary.json` (without individual runs).

- Master seed: **20261028**.
- Population: **50**.
- Maximum attempted updates: **100,000** per run.
- Replicates: **300 per condition**.
- **16,200 runs**, zero censored in this recorded suite.
- Three prespecified scenarios: random matching; assortment `a=0.2`; and `a=0.2` with monitoring cost raised from `0.1` to `1`.
- Other parameters: `b=3, c=1, s=0.5, l=0.1`, selection intensity `beta=1`.
- Eight directed pair challenges per scenario, each with one and five initial entrants: F→E, E→F, D→F, F→D, D→E, E→D, H→F, F→H.
- Two multitype contests per scenario: E/F/D initial counts `(16,16,18,0)` and E/F/D/H counts `(12,12,12,14)`. These are not perfectly balanced because 50 is indivisible by three and four; they are fixed and disclosed, not counterbalanced experiments. The initial frequencies also differ between the restricted and expanded contests, so their win-rate difference is exploratory, not a controlled causal estimate of adding H.

Selected outcomes:

| Scenario / challenge | Initial entrants | Fixations / 300 | Chain eventual probability | Neutral baseline |
|---|---:|---:|---:|---:|
| Random F→E | 1 | 10 | 0.029432 | 0.02 |
| Random F→E | 5 | 49 | 0.195691 | 0.10 |
| Assorted F→E | 1 | 26 | 0.101762 | 0.02 |
| Assorted F→E | 5 | 158 | 0.523192 | 0.10 |
| Random H→F | 1 | 31 | 0.095808 | 0.02 |
| Assorted H→F | 1 | 36 | 0.095808 | 0.02 |
| Expensive-monitoring H→F | 1 | 173 | 0.632121 | 0.02 |

**Negative initial selection and eventual fixation above neutrality can coexist.** In the random F→E case, an isolated F initially loses relative payoff, but stochastic drift can cross a frequency threshold after which its advantage changes. The initial rare-mutant growth test, eventual fixation probability, and ESS are not interchangeable.

Multitype fixation counts, ordered E/F/D/H:

| Scenario | Restricted E/F/D | Expanded E/F/D/H |
|---|---|---|
| Random | 0 / 283 / 17 / 0 | 7 / 154 / 88 / 51 |
| Assorted | 1 / 297 / 2 / 0 | 21 / 93 / 35 / 151 |
| Expensive monitoring | 9 / 0 / 291 / 0 | 12 / 0 / 288 / 0 |

These selected examples are illustrative, not calibrated predictions or evidence for political-regime rankings. The full output includes every prespecified condition, including failures.

## Interpretation and next limits

The experiments support a conditional mechanism in the toy game: inexpensive behavior-conditioned cooperation can resist defectors and benefit from assortment. They also show a direct limitation: agents that cooperate but avoid monitoring can undermine its claimed stability. Fairness does not win automatically.

There is **no modeled monarchy** in this module, and no inference of monarchy's inevitable collapse. Regime replacement, coercion, ruler incentives, succession, and resident welfare require a separate linked institutional process. Likewise, fairness here is narrowly reciprocal cooperation, not a complete theory of distributive or procedural justice.

Before treating this as an extension of the linked studies, implement and validate their spatial baseline, then add explicit inherited tags, mixed cultural/genetic transmission, noisy information, endogenously formed networks, monitoring finance, punishment and counter-punishment. Costs and failure cases must remain visible.

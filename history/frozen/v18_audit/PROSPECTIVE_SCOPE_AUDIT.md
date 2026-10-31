# Independent v18 prospective scope audit

Status: design review only, 2026-10-30. No main v18 runs authorized or performed by this reviewer. Frozen `institutional_lab_v17` is read-only. This audit states prospective acceptance conditions, not results.

## What is being repaired

v17's focal best-response calculations hold rival rebates at zero, and its executive may divert only on the first transition. The simultaneous phase subsequently combines independently chosen policies; forecast error there is not unilateral regret. v17 correctly states this restriction. Extending the action space can test whether the restricted local recommendations survive specified deviations; it cannot establish an unrestricted constitution ranking.

## Exact estimands, before any admission

For a declared joint profile P, site i, objective U_i, finite feasible menu D_i that contains the unchanged strategy P_i, and a shared continuation distribution Q:

`R_i(P) = max[d in D_i] E_Q[U_i(d,P_-i)-U_i(P)]`.

The empirical implementation must retain each paired difference, distinguish sample maximization from an expectation, and include the unchanged strategy. No-change must have exactly zero difference under exact replay, and therefore finite-menu regret is nonnegative. Do not clamp a negative maximum caused by omitting the incumbent; that hides a malformed menu. With noisy estimates, report paired uncertainty and menu size rather than presenting maximum sample noise as expected regret.

Positive gain for a legal alternative falsifies best-response optimality for that profile/objective/menu/continuation only. Zero gain is failure to find such a deviation, not a proof of all-policy optimality, Nash equilibrium outside the menu, dynamic stability, or ESS. A finite horizon requires a declared continuation/terminal convention; it may create last-period extraction or erase long-lived capital consequences.

ESS requires a specified heritable or imitated institutional strategy, mutant introduction/frequency, interaction/assortment rule, and fitness/transmission map. In a symmetric two-strategy game, incumbent x resists y if `u(x,x)>u(y,x)`, or on equality `u(x,y)>u(y,y)`. A weak best response alone misses this second condition. v17's cooperative demographic ABM has institutional copying and mutation disabled, so demographic replacement is not institutional strategy transmission. Receipt profits, electoral scores, resource survival and biological offspring are different candidate quantities; no one is automatically institutional fitness.

## Counterfactual legality and identity

- Clone the same physical/person/history state, source and full RNG state for each baseline/deviation pair; never let a preceding run mutate another branch's inputs.
- Hold actual rival strategy objects fixed. For a feedback strategy, do not freeze its baseline realized action trace, which removes its legal response to a changed state. For fixed schedules, hold those schedules fixed, rather than recomputing neutral-rival choices.
- Hold other focal instruments fixed unless the declared deviation is a joint focal policy. Do not replace a manager-only deviation with a rebate change and call it executive regret.
- Specify whether the manager is the original person, current office, or dynasty. For original-person utility and original-person strategy, check identity at actual settlement after opening removals. A pre-step identity check may accidentally apply the old manager's action to the successor.
- Declare whether an original-person strategy resumes on later reappointment; a stationary identity policy and an incumbent-spell policy are distinct. Migration/death/removal are real states, not reasons to substitute a better surviving actor.
- Each candidate must obey the same ownership, borrowing, transfer, action timing and information constraints. A local owner cannot silently mutate global exit configuration or other jurisdictions' policies.
- Retain invalid/unfunded candidates separately from executed feasible actions. A denied illegal deviation is not evidence that a legal strategy is deterred.

## Repeated manager policy and financial objective

The minimal schedule menu must distinguish always honest, first-only, repeated while eligible, and delayed deviation, with a precise horizon-relative convention. Manager strategy selection must not read held-out shocks or outcomes. If owners anticipate a manager best response, use the declared objective and timing consistently in both planning and comparison; distinguish owner commitment followed by manager response from simultaneous policy changes.

Full *financial stake* must count the original person's actual stipends, diversion, dividends, escrow releases and rebates, subtracting actual financing costs once. Do not count heirs, unpaid escrow, government bank balances or duplicate wrappers. This is not full personal utility: it omits any consumption, leisure, survival, family, status or risk preferences unless explicitly modeled. Report component margins and identify objective changes separately from expanded strategy effects.

## Endogenous exit-control extension

A costed barrier is a separate model extension, not a reinterpretation of v17's global exit switch. Specify the decision maker and legal origin-site control, action announcement time, resource reservation order, and expiration/reapplication. Every active barrier must have actual current-tick funding receipts: real food debit/outflow and a disjoint worker unavailable for production/care/ordinary governance. Signed budget allowance alone is not a payment. No invented fine or normative penalty should predetermine the answer.

Required controls: no-barrier path exactly reproduces inherited behavior; unfunded request never activates; activation expires when not renewed; unrelated origins remain open; blocked applications retain informative rejection reasons; admission forecasts reflect changed receiving-site labor/food overhead rather than ignoring it. Exact food/material/energy and worker-allocation ledgers must still balance. Reservation priority matters: taking costs before meals, births or production changes the model and must be declared, not hidden as bookkeeping.

A profitable barrier demonstrates a commitment vulnerability only under this capability/cost/information menu. An unprofitable barrier does not establish that all coercion, administrative exclusion, capital confiscation or sovereign redefinition is unprofitable.

## Stochastic pairing and default controls

Same initial RNG state is a common-random-number coupling, not identical event-indexed exogenous shocks after state-dependent eligibility changes draw consumption. Preserve the honest description used in v17. No-change must be byte/state/receipt-identical including RNG; candidate execution order must not affect results; scoring and reporting must be pure. Common random numbers can improve paired precision but cannot create independent societies. Distinguish state seeds, planning streams, held-out streams, jurisdictions and repeated trajectories; do not count all branches as independent samples.

## Exposure, censoring and outcome taxonomy

Report planned opportunity, actual legal opportunity, funded execution, detection, effective removal, original-actor remaining exposure, and endpoint truncation separately. An actor dead before the opportunity, an unfunded diversion request, no comparable migration observations, no receiving capacity, or zero remaining compensation exposure is not a successful deterrence test. A funded negative honesty margin is an incentive failure even if a favorable channel is absent. Finite horizon without observed failure is right-censored for time-to-failure, not indefinite stability. Post-intervention death may itself be a causal consequence: do not drop it to create a surviving-actor comparison.

For migration mechanisms, distinguish no applications, applications rejected by information/liquidity/admission/barrier, actual accepted moves, and measured owner-profit consequences. A zero open-minus-blocked effect without a policy-sensitive feasible exit opportunity is nonidentification, not refutation of exit discipline.

## Empirical-method boundary

Synthetic parameter exploration is not observed calibration. A real-world evidence table should preserve source, observation unit, date, policy/outcome measurement, exposure and identification status, and explicitly mark each parameter as estimated, externally bounded, illustrative, or unidentified. Mechanism plausibility can motivate a sensitivity range; it cannot make an arbitrary one-food/one-worker barrier an empirically estimated cost. Do not pool heterogeneous jurisdictions or historical examples as independent experimental replications. Model observations remain distinct from external observed data and Lean conditional results.

## Inherited omissions that still limit both favorable and unfavorable claims

`institutional_mechanisms.py` requires fixed cooperation and disables private defection, conflict/resistance and institutional transmission. Basic allocation, birth finance, public physical capital, restricted liquidation, deterministic management succession and finite claims are common imposed rules. New local best-response tests do not endogenize these rules. They can reveal a local inconsistency in a specified proposed mechanism, but neither success nor failure speaks directly to all societies described by a political label.

## Independent acceptance-test ownership

Once the implementation API is settled, this reviewer will add independent tests under this sibling directory for: unchanged replay; objective arithmetic and wrapper deduplication; unchanged-rival policies; settlement-time actor identity; reappointment convention; infeasible/censored case classification; barrier funding/expiration/locality/resource conservation; and no held-out information in planning. Main-run admission remains gated separately.

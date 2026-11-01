# Endogenous coercion: precise formal scope

`lean/CredibleEnforcement.lean` formalizes a **two-stage finite complete-information game**, not an enforcement command presumed obeyed. This is a narrow game-theoretic layer; it is not a formal refinement of the integrated Python society.

## Moves, feasibility and physical outcomes

The ruler first complies or harms. An independent executor observes this and chooses at each history. The initial restricted game offers refusal/attempt; the **expanded game** offers stand down, execute the requested order, or capture office. Both coercive alternatives remain available after compliance. The expanded game has nine complete executor plans and eighteen ruler/plan profiles when operations are funded; only the all-refusal plan is feasible otherwise.

An attempt is available only if the executor's initial reserve covers operation cost. It consumes that cost even if force fails. Success requires strictly greater executor force; ties favor the incumbent. Successful collection is `min(ruler assets, requested seizure)`. Collection transfers resources from ruler to executor. No future wage, judicial order, signature, cryptography, or institution name commits anyone to act. Force comparison is a stipulated deterministic technology, not an empirical law of conflict.

Successful coercion removes the incumbent's office value. Execution versus capture is an actual executor choice, not an automatically obeyed appointment. Capture gives the executor its own office value plus a separately specified history-dependent capture increment. The shared success valuation and capture increment are explicit utility primitives, not resources and not empirically calibrated obedience.

## Actual payoff difference

The ruler's harmful-versus-compliant payoff difference is temptation minus the **difference of realized seizure and removal losses across both histories**. Equal coercion in both histories supplies no marginal deterrence. In particular, an abusive enforcer who coerces regardless of compliance cannot be represented as a sanction only on wrongdoing.

## Backward induction and credibility

SPE requires a ruler best response plus executor best responses at both histories, including the unreached one. The expanded executor comparison covers all three feasible actions. The formal strategic-form equivalence also quantifies over every feasible complete alternative plan; SPE implies that Nash condition.

With funding and superior force, write `E(h) = collected + successValue(h) - cost`, `C(h) = executorOfficeValue + captureValue(h)`. The lawful contingent plan (stand down after compliance, execute after harm) with ruler compliance is SPE **if and only if**:

1. `E(comply) ≤ 0` (no profitable unauthorized execution);
2. `E(comply) + C(comply) ≤ 0` (no profitable capture after compliance);
3. `E(harm) ≥ 0` (credible execution after harm);
4. `C(harm) ≤ 0` (execution is not defeated by capture);
5. `temptation ≤ collected + incumbent office value` (ruler restraint).

Weak inequalities permit ties and other equilibria. A concrete strict functioning example satisfies strict comparisons against both alternatives at both continuation histories. Its anti-capture valuation is an assumption openly visible in the input, not derived civic virtue. A counterexample proves that a favorable restricted binary equilibrium ceases to be SPE when profitable capture becomes available.

Other results exhibit a noncredible-threat Nash equilibrium that is not SPE, the harmful SPE without commitment, force/funding/refusal failures, abusive enforcement after compliance, and multiple SPE with opposite ruler outcomes under ties. The restricted binary uniqueness theorem is expressly not a uniqueness theorem for the expanded game.

## Boundaries and correspondence

- Horizon is exactly two stages; these are pure complete-information Nash/SPE results, not repeated-game, stochastic, infinite-horizon, coalition-proof, evolutionary, ESS, or real-regime conclusions.
- The one executor is an aggregate player, not a proof of coordinated compliance by a force coalition. The existing `Resistance.lean` threshold-coalition results are separate and do not fill that gap automatically.
- Available actions omit arbitrary counteroffers, sabotage, residents' responses, alternative technologies, and downstream rebellion. Additional options can invalidate these best responses, as the capture extension demonstrates.
- Accounting conservation does not prove behavioral obedience; utility does not equal reproduction or social welfare.
- Lean uses exact Int/Nat common-denominator units. Python uses exact Fractions. A common positive scaling of all money, cost and utility terms preserves comparisons; no machine-checked Python-to-Lean or integrated-engine refinement is claimed. Physical force comparisons must likewise preserve ordering. Separate tests check selected matched cases.
- Successful removal in this abstract game is conditional on the disclosed contest technology; it does not prove the incumbent actually loses control in a richer society.

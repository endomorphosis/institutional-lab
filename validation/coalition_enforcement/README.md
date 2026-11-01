# Exact multi-actor enforcement benchmark

Run from repository root:

```sh
python -m validation.coalition_enforcement.run_validation
python -m unittest tests.test_coalition_enforcement_game -v
```

`frozen_inputs.json` was written and SHA-256 frozen before the first solver run.
`run_validation.py` refuses changed inputs. `results.json` is exactly reproducible;
all money and utility are rational numbers serialized as strings. These are
constructed structural examples, not estimates of historical preferences.

## Scope and accounting

Two or three distinct actors move simultaneously after each observed ruler action.
Each independently refuses, supports the designated installation, or supports a
single declared capture claimant. An actor pays its own affordable operation cost
even if its side loses. Unavailable actors cannot participate even at zero cost.
The capture claimant must personally support capture. The winner must strictly
exceed **incumbent plus rival** force; ties preserve the incumbent. This is a
stipulated additive contest technology, not a calibrated combat model. No force
is counted on both sides. Outcome utilities apply to nonparticipants as well as
participants, so free-riding is a real deviation.

The new bounded game has **no seizures, pooling, credit, wages, side payments or
transfers**. Initial personal budgets equal final budgets plus operation spending.
Harm gain, office value and outcome preferences are utility, never spendable cash.
The v25 single-executor seizure game remains separate and unchanged. The runtime
uses abstract lawful/capture office labels; the world bridge validates the actual
existing actors and distinct lawful successor.

## Exact equilibrium meaning

The solver enumerates every feasible pure continuation profile and tests every
unilateral deviation. Complete contingent plans yield normal-form pure Nash;
SPE additionally requires a continuation Nash equilibrium at **both** histories,
including the unreached one, and a root ruler best response. All ties are retained.
An empty set is explicitly `no_pure_equilibrium`, not a fabricated refusal outcome
and not a claim that mixed equilibrium fails to exist.

A separate diagnostic enumerates feasible joint deviations under which **every
coalition member strictly improves**, with no side payments. Its absence is the
strong-Nash criterion for that continuation only. It is not recursive
coalition-proofness, evolutionary stability, or equilibrium of the whole society.

## Frozen findings

- `strict_coordination_selection`: after harm, both refusal and joint lawful
  participation are strict Nash equilibria. There are exactly two SPE under the
  same parameters: one compliant, one harmful. This is not a payoff-tie artifact.
  Joint refusal fails the strong-Nash diagnostic because both can profitably
  coordinate, but the unilateral Nash solver does not silently impose that change.
- `three_actor_free_riding`: refusal plus three two-participant volunteer coalitions
  are the four post-harm equilibria. Universal participation is not equilibrium.
- `costly_rival_stalemate`: lawful/capture rivals both spend to prevent the other's
  takeover. The incumbent survives despite both paying. Joint refusal improves both.
- `no_pure_continuation`: neither history has a pure equilibrium; pure SPE is empty.
- Other controls cover unavailable and cash-poor actors, failed strict-force ties,
  capture after compliance, exact fractions, and preservation of all indifferent
  profiles (162 complete-plan pure Nash and SPE).

Tests compare the production payoff and equilibrium solver to an independently
coded integer payoff/full-plan oracle on 64 asymmetric games, in addition to
frozen examples and resource/force invariants across every continuation profile.

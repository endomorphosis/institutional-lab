# Simultaneous strategic defense: exact one-shot continuation

This exact finite normal form models an incumbent and two or three guards choosing simultaneously. Incumbent defense is a costly choice, not force automatically applied at every outcome. An opt-in bridge now applies this kernel to actual society accounts and exhaustive conditional-equilibrium paths; see [STRATEGIC_DEFENSE_INTEGRATION.md](STRATEGIC_DEFENSE_INTEGRATION.md). Default coalition behavior is unchanged.

## Complete payoff semantics

Each guard chooses `stand_down`, `support_order`, or `support_capture`. Support requires that guard's own budget to cover its operation cost. The incumbent chooses `stand_down` or `mobilize`; mobilization requires its own budget to cover its cost. Stand-down always costs zero and contributes zero force. Zero-cost actions are feasible even at zero budget when the actor is available. Each actor has an availability flag (default true); unavailable actors may only stand down. The game also has a lawful-availability flag (default true) that removes lawful-support actions when false.

Let D be incumbent force if mobilizing, zero otherwise; L be all order supporters' force; and C be all capture supporters' force. Lawful replacement wins exactly when L > D + C. Capture wins exactly when C > D + L and the designated capture candidate personally supports capture. Otherwise the incumbent stays. Equality never dislodges it. Nonnegative force makes the winning conditions mutually exclusive. Even when the nominee does not participate, capture supporters' force still opposes the lawful bloc.

Every supporting guard pays its own operation cost regardless of success. Every mobilizing incumbent pays its mobilization cost regardless of success. Each guard receives its own lawful value under lawful replacement, its own capture value under capture, or zero under incumbent preservation, minus its paid cost. Values may be negative and accrue even to nonparticipants and losing-bloc supporters. Incumbent utility is office value if it remains, zero otherwise, minus actual mobilization cost. All costs are deducted from the payer's own budget. Outcome values and office value are noncash and cannot fund actions. There are no transfers, borrowing, seizures, pooling, or future wages.

Force, budgets, costs and office value are nonnegative exact integers, rational strings or Fractions. Float and boolean numbers are rejected. Guard IDs identify people, not vector positions; the capture candidate must be a guard ID.

## Solver

`continuation_profiles(game)` enumerates every feasible profile, at most 54. `profitable_unilateral_deviations(game, profile)` lists all strictly profitable unilateral changes while holding every opponent's simultaneous action fixed. A deviation's `guard_id=None` identifies the incumbent. `continuation_nash(game)` returns every pure profile without such a deviation. All payoff ties are retained. An empty tuple means no PURE continuation equilibrium; it is not a fabricated stand-down solution or evidence of absent mixed equilibrium. This implementation does not solve mixed equilibria.

## Hand-verified no-pure fixture

Two identical guards each have force 1, cost 1, budget 1, lawful value 4 and capture value -5. Either may be capture candidate. The incumbent has force 2, cost 1, budget 1 and office value 5.

Capture support is strictly dominated by standing down: withdrawal saves its cost and either leaves capture unchanged, permits incumbent preservation, or permits lawful replacement, each a weakly preferable gross outcome. No equilibrium uses capture support.

With incumbent stand-down and no order supporter, a guard gains 3 by supporting order. With one supporter, the incumbent gains from mobilizing, increasing utility from 0 to 4. With two supporters, either guard drops out, saves 1, and keeps lawful replacement. With incumbent mobilization, no order bloc exceeds force 2, so any supporter saves 1 by dropping out. If all guards are down, the incumbent drops mobilization and increases utility from 4 to 5. These cases exhaust the remaining profiles. All 18 profiles have a profitable deviation and there is no pure equilibrium.

## Hand-verified rival-bloc fixture

Guard 10: force 3, cost/budget 1, lawful value 2, capture value -3.
Guard 20: force 2, cost/budget 1, lawful value -3, capture value 2; designated captor.
Incumbent: force 1, cost/budget 1, office value 5.

Exactly two pure equilibria exist:

| Incumbent | Guard 10 | Guard 20 | Controller | Incumbent utility | Guard utilities | Total cost |
|---|---|---|---|---|---|---|
| Stand down | Support order | Stand down | Lawful | 0 | (1, -3) | 1 |
| Mobilize | Support order | Support capture | Incumbent | 4 | (-1, -1) | 3 |

In the first, defense cannot stop force 3 and merely wastes its cost. Guard 10's alternatives give 0 or -1 rather than 1. Guard 20's costly alternatives both give -4 rather than -3. In the second, equality 3 = 1 + 2 preserves the incumbent. Incumbent withdrawal permits lawful replacement, yielding 0 rather than 4. Either guard's withdrawal installs its disliked rival and gives -3 rather than -1; joining the rival bloc gives -4. These are strict best responses. Independent exhaustive enumeration rules out additional pure equilibria.

## Reproduction and verification

Python 3.10 or newer, standard library only. From this archive's root:

```sh
python3 -m unittest discover -s tests -v
```

```python
from institutional_lab.strategic_defense_game import (
    Guard, Incumbent, MobilizationGame, continuation_nash, terminal_outcome,
)
game = MobilizationGame(
    (Guard(10, 3, 1, 1, 2, -3), Guard(20, 2, 1, 1, -3, 2)),
    Incumbent(1, 1, 1, 5), capture_candidate=20,
)
for profile in continuation_nash(game):
    print(profile, terminal_outcome(game, profile))
```

Seven recovered tests pass. Coverage includes both hand-verified fixtures, an independent numeric-action payoff/NE oracle over 20 games (two fixtures plus an 18-game parameter grid), a 54-profile three-guard all-ties case, strict force ties, capture nominee participation, affordability, failed-operation costs, exact rational costs and individual budget conservation, plus invalid inputs. The oracle uses no production resolver, profile enumerator, action constants or deviation helper. The cumulative repository adds availability and integrated-world tests in `tests/test_strategic_defense_bridge.py`; standalone recovery results do not substitute for current integration checks.

## Limits and recovery provenance

This code was reconstructed after the prior working checkout disappeared. It preserves the prior public data model and payoff semantics, but is not claimed byte-identical to the lost working files. The seven tests were rerun in this clean standalone recovery. The earlier 51-test enforcement regression result belonged to the prior checkout, not this recovered archive. Current cumulative-checkout verification is separate from those historical recovery results; consult the release validation record.

The kernel itself has no preceding comply/harm stage, repeated play, dynamic state transition, complete contingent policy plan or selection rule. The opt-in bridge conditions preferences on actual audit history and repeats the one-shot game within full-world transitions, with explicit selection or exhaustive branching. That does not solve prior ruler choices or strategic future continuation values. Outputs are not dynamic SPE, strong Nash, coalition-proofness or ESS claims. Preferences and the additive strict force rule are synthetic primitives, not empirical estimates. No empirical calibration, Lean refinement of this kernel, or mixed-equilibrium solver is claimed. Multiple or empty pure solution sets are preserved.

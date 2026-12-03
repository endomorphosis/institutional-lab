# Joint readiness and conditional coalition discipline

The [voluntary coalition game](COALITION_ENFORCEMENT.md) distinguishes legal removal, physical ability and willingness to participate. A further calibration issue is that **individual readiness rates do not identify how often a sufficient set is ready together**. This fixture isolates that issue using the existing pure-continuation solver, without changing the world dynamics or interpreting a pure equilibrium as an observed choice.

## Synthetic experiment

The ruler chooses restraint or diversion before the readiness mask is revealed. The three actors observe the ruler's action and the mask before making simultaneous choices. A ready actor is both available and able to afford participation. Each actor has force one and pays one if participating; the incumbent has force one, so one supporter alone cannot prevail. A lawful installation after diversion is worth four to each actor, including free riders, before costs; it is worth zero after restraint. Capture is worth minus five in either history before costs. There are no transfers or side payments. The ruler gets three from diversion and retains four of office value only when the incumbent remains.

All-refusal is a pure continuation equilibrium in every mask after either action. After diversion, lawful replacement is also a pure equilibrium exactly when at least two actors are ready. When all three are ready, every pair is a lawful equilibrium, with the third free-riding. The **coordinated** convention selects a lawful equilibrium if one exists after diversion and otherwise selects refusal. The **always-refuse** control selects the refusal equilibrium after both histories. Neither convention is estimated, nor is one imposed on an actual regime.

Each of the following joint laws gives **each** actor readiness probability 2/3. The gap is expected diversion payoff minus expected restraint payoff. In the coordinated convention it equals `3 - 4q`, where `q` is the probability that at least two actors are ready. In the control it is +3 for every law.

| Joint law | How the masks are weighted | `q` | Coordinated gap |
|---|---|---:|---:|
| Sharp minimum | Each singleton 1/6; all three 1/2 | 1/2 | +1 |
| Common all-or-none | None 1/3; all three 2/3 | 2/3 | +1/3 |
| Independent | Product of the three Bernoulli probabilities | 20/27 | +1/27 |
| Sharp maximum | Each exactly-two mask 1/3 | 1 | -1 |

Strict restraint requires selected lawful replacement probability above 3/4. The independent benchmark falls below it by 1/108. Holding individual rates fixed, a different joint law can favor either action under the *same* coordinated convention. Even maximum readiness does not guarantee discipline across equilibrium selections. These comparisons change the joint distribution of readiness, not the force technology, ruler's payoff schedule or actor preferences.

## Formal result and what would calibrate it

[Lean](../lean/CoalitionReadiness.lean) counts integer masses over the eight labeled masks. If `K` is the number ready, then `2 * I(K >= 2) <= K <= 1 + 2 * I(K >= 2)`. Here `I` is the indicator (one when true, zero otherwise). With equal marginals 2/3, `E[K] = 2`, giving the sharp range `1/2 <= q <= 1`. Lean verifies both endpoints at every positive integer scale. Mixtures of the endpoint laws preserve the marginals and fill the interval. The formal results also verify the scaled payoff cutoff and that readiness at or below the cutoff cannot yield strict restraint if selected removals are a subset of ready cases. The Python enumeration, not Lean, checks the continuation-game equilibria in these masks.

**Empirical evidence:** none is added here. Calibration would require joint, decision-time observations of relevant actor capacity, funding and availability for the *same episode*, including episodes in which no order was executed. Observing readiness still would not identify which equilibrium is selected, nor whether an unexecuted order reflects incapacity, refusal or another cause. The stipulated payoffs, disclosure timing and readiness laws are not fitted. This is a one-step sensitivity diagnostic, not a new society simulation, a longitudinal prediction or a verdict on neomonarchy.

## Reproduce

From the repository root:

```sh
python3 -m institutional_lab.coalition_readiness | diff -u validation/coalition_readiness/report.json -
python3 -m unittest discover -s tests -p test_coalition_readiness.py -v
```

The report records the exact probability masses, both histories' pure continuation profiles for every mask, and the two expected-payoff comparisons.

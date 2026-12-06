# Lower worst-case regret is not lower observed regret

The [frozen exit diagnostic](ROBUST_EXIT_DECISION.md) compares two pure
actions: retain for an uncertain value in `[L,U]`, or extract for known
gain `g`. This supplement adds a randomized comparator without refitting
any forecast, changing the uncertainty balls, or simulating new worlds.
It reads the byte-pinned [existing report](../validation/robust_exit_decision/report.json)
and uses the identical 24 target months, three labor origins, three
forecasts, four scenario radii and seven stipulated gains. These are 6,048
dependent scenario cells on previously inspected aggregate data, not
6,048 observed decisions.

## Conditional model and proof

For extraction probability `p`, let `a = max(0, g−L)` be the worst
regret of retaining and `b = max(0, U−g)` the worst regret of extracting.
Expected regret as a function of the value has its maximum at an
endpoint: to the left of `g` it falls as value rises, and to the right it
rises. Thus the maximum is `max((1−p)a, pb)`. The uncertainty scenario
can depend on the rule but not on the realized random draw. If it can
respond to the realized action, the same objective is not justified.

For `a+b>0`, the equalizer sets `p=a/(a+b)`, with worst regret
`ab/(a+b)`. If both endpoint losses vanish, the implementation retains.
If exactly one vanishes, it chooses the action with no possible regret.
[Lean 4](../lean/MixedExitRegret.lean) verifies the integer-scaled
equalizer, its optimality against arbitrary rational allocations by
cross multiplication, and strict improvement over the best pure
worst-case regret when both endpoint losses are positive. This is an
arithmetic proof, not a proof of the archived forecasts, of political
behavior, or of the Python implementation as a whole.

## Retrospective replay

At radius 0.10, equal months, equal initial labor states and equal gains:

| Frozen forecast | True mixes / 504 cells | Pure → mixed mean worst regret | Pure → mixed mean regret at observed values |
|---|---:|---:|---:|
| Expanding pooled | 43 | 0.011301 → 0.008076 | 0 → 0.001499 |
| Lagged | 39 | 0.012169 → 0.008656 | 0 → 0.001743 |
| Persistence | 48 | 0.011667 → 0.007604 | 0.021502 → 0.029849 |

At this radius, both pooled and lagged cover all target values under the
assumed scenarios, yet pure actions have zero observed regret. The mixed
rule protects against other supported values at a cost on these targets.
Across all radii, 232 cells use interior probabilities. At observed values
24 of those improve and 208 worsen. These counts describe sensitivity
across overlapping scenarios; they are not independent trials. The
exact report also retains the origin-stock weighting, all no-mix controls,
and targets outside their scenario interval.

The observed inputs are revised U.S. CPS aggregate labor-transition
estimates. Receipt weights, rational gains, feasible exit, and the rule's
independent draw are modeling assumptions. Reported regret is an
expected regret under that payoff model, not measured institutional
performance, political exit, welfare, or causal evidence for or against a
regime. The result does not justify tuning a radius on these targets or
randomizing actual policy. Keep the worst-case and observed columns
separate when comparing governance mechanisms.

```sh
python3 -m empirical.v24.mixed_exit_regret > mixed-exit-regret.json
python3 -m unittest discover -s empirical/tests -p test_mixed_exit_regret.py -v
```

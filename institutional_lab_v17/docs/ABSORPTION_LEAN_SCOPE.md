# Exact Lean absorption-envelope arithmetic

From the repository root run `bash lean/check.sh` with Lean/lake 4.19.0 on PATH. Compiler: Lean 4.19.0; `import Std`, no mathlib. Four named theorems, each audited. No added axioms or proof escape hatches. Standard logical dependencies reported in `lean/audit.log` are `propext`, `Classical.choice`, `Quot.sound` only. The independent `validation/check_absorption_exact.py` regression checks use exact integers/Fraction, not floating-point approximations.

## What is proved

For natural `a,k`, `(a+k+1)*a^k <= (a+1)^(k+1)`. Consequently the geometric ratio `(a/(a+1))^k` is bounded above by `(a+1)/(a+k+1)`. For every positive rational `epsilon=p/q`, `k >= (a+1)*q` suffices for the **strict** bound `q*a^k < p*(a+1)^k`. This gives an explicit rational convergence modulus; it does not rely on a real-analysis library or compute enormous powers.

For an exact integer-weight survival sequence `s`, assumptions `s(0)<=1` and `s(k+1)<=a*s(k)` imply `s(k)<=a^k`, and hence the same cutoff for `s(k)/(a+1)^k`. This recurrence is a conditional arithmetic abstraction, not a claim that the simulator's actual path probabilities have this common denominator.

## Link to the separately audited demographic argument

The ideal fresh-uniform interpretation has Ncap=144, maximal age L=24 and at most 144 birth attempts per tick, each with failure probability at least 1/3. Conditional on any preceding history, a 24-tick no-birth block has probability at least `delta=3^(-3456)`. Aging kills everyone present at block start. Zero population is absorbing in the closed model. Therefore a probability argument gives `P(T>24*k) <= (1-delta)^k` (no independence between blocks is needed).

Set `D=3^3456` and `a=D-1`. The Lean arithmetic supplies a constructive cutoff: for every `epsilon=p/q>0`, **k>=D*q blocks**, or **t>=24*D*q ticks at block endpoints**, ensures the geometric envelope is strictly below epsilon. These worst-case bounds are enormous and uninformative about practical extinction times.

The following are **not formalized in this module**: a probability space, conditional probabilities, the demographic no-birth implication, the mapping from executable simulation to that probability space, countable-limit continuity giving almost-sure absorption, or the expected hitting-time sum. These remain mathematical reasoning grounded in the source audit, not Lean-verified simulator properties. Seeded finite-state PRNG execution is not an infinite stream of independent fresh randomness.

## Interpretation and order of limits

For every fixed finite population cap the ideal closed model is absorbed almost surely. This does not establish or refute any political regime's ESS: the absorbing empty-population class is common to all regimes. Regime comparisons require finite-horizon, conditioned-on-survival (quasi-stationary), replenished-population or explicitly defined invasion-game questions. Taking N to infinity before time to infinity is different: delta_N goes to zero and these estimates are not uniform in N. Mutation among living agents alone does not resurrect an empty population; positive-mutation stationary/stochastic-stability claims need a clearly specified recurrent/replenished model and an explicit order of the t→infinity, mutation→0, and N→infinity limits.

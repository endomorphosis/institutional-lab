# Formal algebra for decomposition reference order

`lean/DecompositionOrder.lean` proves seven integer identities in Lean 4.19.0
with Std only. These support the exact arithmetic in
`empirical.pums_mobility.decomposition` and `decomposition_order`, not a causal
interpretation of the [DC PUMS decomposition](PUMS_MOBILITY_DECOMPOSITION.md).

## Representation

Write the two weights as W0/d and W1/d and the two rates as R0/d and R1/d,
using a common **positive** denominator d. Each Lean polynomial below is d²
times its corresponding rational quantity:

- Change: `W1*R1-W0*R0`.
- Composition first: `(W1-W0)*R0`; composition last: `(W1-W0)*R1`.
- Rate first: `W0*(R1-R0)`; rate last: `W1*(R1-R0)`.
- Interaction: `(W1-W0)*(R1-R0)`.

Weights and rates may have different rational denominators; a common multiple
can represent them. The Python bridge tests exercise that conversion, but Lean
does not prove the conversion or Python execution. Probability interpretation
requires weights/rates in [0,1], and population aggregation requires weights
that sum to one. The integer identities themselves need neither restriction.

## Kernel-checked claims

1. `composition_first_path`: composition first plus rate last equals change.
2. `rate_first_path`: rate first plus composition last equals change.
3. `composition_order_gap`: composition last minus composition first equals interaction.
4. `rate_order_gap`: rate last minus rate first equals the same interaction.
5. `composition_midpoint`: the sum of both composition terms equals
   `(W1-W0)*(R1+R0)`.
6. `rate_midpoint`: the sum of both rate terms equals `(W1+W0)*(R1-R0)`.
7. `symmetric_identity`: the two midpoint numerators sum to twice the change.

The last three statements deliberately avoid integer division: midpoint terms
are obtained by dividing by **2*d²**, not by truncating an integer quotient.
These are per-cell universal equalities, not a formal theorem about the Python
iteration over 15 bins. Finite bridge tests also check the retained cell outputs.

A compiled two-cell example demonstrates a sign reversal without invalid
probabilities. For d=100, weight numerators move from (20,80) to (30,70), while
rate numerators move from (80,20) to (10,40). Composition-first and
composition-last numerators are respectively +600 and −300; total change is
−100 under both paths. This is a synthetic arithmetic example, not survey data.

## Verification and limits

```sh
bash lean/check.sh
python3 -m unittest empirical.tests.test_decomposition_formal_bridge -v
```

The module is included in the main build, theorem/axiom audit and regression
gate. Bridge tests cover endpoints, unequal denominators and signed values,
plus all 15 retained PUMS cells. They are executable checks, not a formal
refinement of Python. Lean verifies the polynomial equalities; it does not
verify aggregate extraction, source bytes, hashes, survey validity, sampling
uncertainty, cross-year dependence or the empirical sign of a contribution.
No prior report, empirical estimator, simulator default or institutional
conclusion changes. No causal attribution or statistical-significance claim
follows from this formalization.

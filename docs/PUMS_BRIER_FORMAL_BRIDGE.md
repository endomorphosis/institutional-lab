# Formal algebra behind the PUMS Brier comparison

`lean/BrierContrast.lean` proves four integer identities with Lean 4.19.0
and Std only. These support the scoring algebra used by
`empirical.pums_mobility.transfer.brier` and the
[prior-only refit audit](PUMS_MOBILITY_TRAINING_VARIABILITY.md).

For a common positive denominator d, let p=P/d be the predicted changed-residence
probability and r=R/d be the outcome share. The categorical Brier score sums
squared error over **both** changed and unchanged categories. Its expected value
is `B(p,r) = 2*(p*p - 2*p*r + r)`.

The Lean definitions are integer polynomials:

- `scaledScore P R d = 2*(P*P - 2*P*R + R*d)`, representing `d²*B(p,r)`.
- `categoricalNumerator P R d` explicitly sums both squared coordinates for
  changed and unchanged outcomes, representing `d³*B(p,r)`.

## Proved statements

1. `categorical_identity`: the explicit categorical numerator equals
   `d * scaledScore P R d`. This accounts for the factor two, rather than
   using the single-coordinate binary squared-error convention.
2. `contrast_factorization`: the paired score difference equals
   `2*(P-Q)*(P+Q-2*R)`. The outcome-only term cancels.
3. `equal_predictions`: equal predictions give zero score difference.
4. `outcome_shift`: shifting the outcome numerator from S to R changes the
   paired difference by `-4*(P-Q)*(R-S)`.

All are universal integer equalities, including signed numerators and zero or
negative d. Their interpretation as rational probability scores requires
**d > 0** and, for ordinary probabilities, numerators between zero and d.
Signed survey replicate estimates can fall outside that range; the algebra
still applies, but they are not probabilities and must not be silently clipped.

## Reproduce and boundaries

```sh
bash lean/check.sh
python3 -m unittest empirical.tests.test_brier_formal_bridge -v
```

The module is registered in the main Lean build, theorem/axiom audit and
regression gate. Tests independently compare explicit two-coordinate scores,
the scaled integer expressions and the existing Python `Fraction` calculation,
including unequal denominators, endpoints and signed values. These are finite
executable checks, **not** a formal refinement proof for Python.

The kernel proves the stated integer identities. It does not verify Python
execution, common-denominator conversion, extraction, parsing, source hashes,
CSV provenance, survey weights, sampling variance, cross-year dependence,
forecast validity, or a calibration of the society simulator. It establishes
no institutional ranking or conclusion about neomonarchy. No simulation
default or previous empirical report changes.

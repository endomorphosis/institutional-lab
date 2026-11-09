# Exact joint variation of synthetic fiscal totals

The prior ledger reports expected discounted flows. This optional calculation
also retains path variation and dependence between the two owners' cumulative
finite-window totals. It does not change their means, decisions, state law or
historical output. It is not an empirical fiscal-risk estimate.

`fiscal_moment_distribution(...)` takes the same inputs and rolling/declining
valuation choices as `fiscal_distribution`. Each owner's cumulative total includes
immediate extraction plus survivor next-period net receipts, discounted with the
existing timing. Net rewards exclude extraction. Terminal continuation PV is
**not** included; neither are destination value or resident welfare.

## Dependence-preserving exact recursion

For every current roster/labor/policy state, retain unnormalized probability p,
first moments M_i=E[C_i 1_state], and second moments S_ij=E[C_i C_j 1_state].
For a conditional branch probability q with discounted increment g_i:

- p' += q p
- M'_i += q (M_i + p g_i)
- S'_ij += q (S_ij + g_i M_j + g_j M_i + p g_i g_j)

Merge these weighted raw quantities, not conditional variances. Cumulative
receipts can differ among paths reaching the same state, so replacing them with
a single state mean would lose risk. Covariance is formed **only at terminal
aggregation**: Σ_ij=E[C_i C_j]−E[C_i]E[C_j]. Cross-time and cross-owner dependence
is preserved. Per-step variances are never added as if independent.

The exact mean must equal the existing expected-flow ledger. The symmetric 2×2
covariance has nonnegative diagonal entries and determinant; both checks are
exact, without clipping or floating repair. Aggregate owner-total variance is
Σ00+2Σ01+Σ11. Output also retains the raw second-moment matrix and aggregate mean.
Only total-component moments are provided, not separate gain/reward variances.

## Conditional results and why covariance matters

In the same source-linked three-opportunity fixture, rolling and declining modes
have identical flow moments because aging does not cross a policy threshold.
Rounded displays below are in stipulated currency squared:

| Slots | Var(owner 0) | Cov(owner 0,owner 1) | Var(owner 1) | Var(owner 0+owner 1) |
|---:|---:|---:|---:|---:|
|0|1743.851224|−1044.057266|1723.815933|1379.552625|
|1|187.210022|153.618840|875.084461|1369.532163|
|2|158.762636|−10.697746|75.672739|213.039883|

Covariance can be negative or positive. Summing owner variances alone would be
wrong for the combined total. These are exact conditional variations under
stipulated revision/labor randomness and fixed parameters, **not** parameter
uncertainty, empirical confidence intervals, observed fiscal volatility or causal
capacity effects. Capacity 0 is the modeled blocked-exit case with endogenous
policy responses, not an observed matched counterfactual. The net receipts,
extraction gains and joint fixture are synthetic assumptions; only transition
marginals have retained CPS provenance. SHED is not used.

## Timing, bounds and validation

Both realized D policies collect gain from pre-exit current resident counts at
opportunity t, including same-opportunity departing residents under the stated
ordering. Only survivors after labor transition earn the next reward. Gains use
delta^t, rewards delta^(t+1). Ticks have no empirical calendar calibration. Values
used for myopic decision-making do not solve endogenous dynamic optimization.

The same two-resident/three-tick and exact input budgets apply. Every accumulator,
raw moment, covariance product and result is checked against the existing 12000-bit
bound before serialization. No sampling, normal approximation or global integer
conversion-limit override is used. Zero ticks gives zero moments; deterministic
flows and zero-discount cases are explicitly tested.

```
python -m empirical.v24.labor_exit_fiscal_moments --output /tmp/moments.json
python -m unittest discover -s tests -p test_labor_exit_fiscal_moments.py
```

Retained report: `validation/labor_exit_fiscal_moments/stress_assessment.json`.
Tests independently enumerate unmerged policy and **nontrivial labor-transition**
paths, sum complete path receipts and cross-products, and compare exact raw and
central moments. They also check mean parity, covariance symmetry/PSD/aggregate
identities, deterministic/zero/zero-tick cases, malformed inputs and a deliberately
reduced result-cap rejection, source-linked report reproduction, CLI guards and
historical artifact preservation. The optional private accumulator leaves old
public outputs/reports byte-equivalent. No causal, welfare, whole-society or new
Lean-proof claim is introduced.

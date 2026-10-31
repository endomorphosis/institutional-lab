# v17 conditional payoff and signed allowance lemmas

Seven new named theorems in `lean/InstitutionalAllowance.lean` verify with existing Lean4.19.0. The full `lean/check.sh` passes: theorem/audit coverage, permitted-dependency checks and regressions include the new module. All new dependencies are subsets of `propext`, `Classical.choice`, `Quot.sound`. Four exact arithmetic bridge tests pass in ordinary and optimized Python. Logs: `validation/v17_formal/`. No population/branch simulation was run for this addendum; frozen v16 is unchanged.

## Proportional objectives are conditional, not constitutional evidence

`positiveScalingOrder` preserves weak ordering and ties under a strictly positive common integer scaling, even with negative payoffs. `quarterNetOrdering` applies it to aggregate and one-quarter-slot **net** returns only when both actual receipt totals and attributed costs are proportional in each candidate branch. The Int quantities can be rational discounted returns after clearing a common positive denominator.

Nominal ownership fractions alone are insufficient. Dormant escrow is not yet a paid receipt; different release times affect discounting. Financing may be borne disproportionately; the same heir can own multiple slots and must not be mistaken for one slot. Relevant horizons, discount factors, actual payability and attributed costs must match. The test uses the actual `owner_value` and `claim_slot_value` helpers with exact Fractions and demonstrates a reversal: branchA pays8 in total and charges3 to slot0, so aggregate net5 exceeds branchB's4, while slot0 net−1 is below branchB's1. All nominal shares can still be one quarter. No proportionality premise is silently inferred from a label.

When the premises do hold, exact tied rankings are a consistency control. They do **not** compare genuinely distinct constitutions, prove hereditary government equivalent to shareholder government, or establish Yarvin's mechanism. Owner-return objectives are also distinct from the resource-surplus eligibility allowance below.

## Signed allowance is not physical inventory, profit or debt

Let A0=0. For tick t, H is actual cooperative net harvest with effort already removed, C is actual physical food outflow (meals, ordinary birth cost, industry and governance), D is discretionary allocation (stipend/diversion/rebate/dividend **plus newly committed food escrow**), and M is actual late migration food expense attributed to origin. The assumed recurrence is:

`A[t+1] = A[t] + H[t] - C[t] - D[t] - M[t]`.

`signedAllowanceTelescopes` proves exactly, for every finite n:

`A[n] = sum(H) - sum(C) - sum(D) - sum(M)`.

Opening food/capital, estates and internal transfers are not extra income in this recurrence. This theorem assumes correct event classification; it does not inspect Python execution. Pre-settlement costs and late migration must not overlap in C and M. Do not charge harvest effort both in H and C. Every real food outflow must be attributed exactly once, including later extensions.

Discretionary transfer can preserve physical food inventory while reducing eligibility allowance: debit bank and credit personal food or real food escrow. Later escrow release merely relocates already committed food; it creates no new allowance and must not debit discretionary commitment twice. The transfer lemmas preserve total physical food, without identifying that stock with A.

An available-balance clamp for **spending permission** is compatible with this accounting, but clamping A itself is not. Example: start with3 earned surplus, commit3, then incur migration2; A becomes−2. The next surplus3 raises it only to1, not3. `lateExpenseDeficit` and `deficitCarryThreshold` capture this possibility and recovery threshold. There is deliberately no unconditional A≥0 theorem. A negative allowance is carried resource deficit, not automatically a physical overdraft, external debt or a reason to erase actual food stock.

## Runtime bridge and remaining limits

`tests/test_institutional_allowance_arithmetic.py` contains four small tests: exact helper proportionality and ranking; disproportional-cost reversal/pending-escrow exclusion; signed cumulative recurrence plus transfer/escrow identity; and the actual `_pflow` migration-cost hook retaining−2. The recurrence test is an arithmetic witness, **not** a program refinement proof of every accrual/settlement path. Parent/independent audits remain responsible for matching event provenance, estate exclusion, actual outflows, new escrow commitments and repeated-call protection in the full substrate.

The11,027 exact checks printed at the end of the inherited full Lean script are its existing absorption bridge, not11,027 new allowance tests. The new count is seven named theorems and four Python tests. No demographic persistence, empirical fit, political ranking, equilibrium or ESS conclusion follows from this addendum.

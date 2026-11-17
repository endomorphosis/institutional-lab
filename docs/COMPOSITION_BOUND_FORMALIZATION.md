# Formal boundary of the composition-score bound

This addition formalizes a **denominator-cleared arithmetic envelope** behind
the retrospective mobility composition audit. It does not prove the CSV parser,
the Python implementation, the provenance manifests or any statistical assumption
correct. The retained ACS report remains independently checked observational
arithmetic, not a Lean-certified dataset.

## Representation and claim

A list of natural-number pairs represents nonnegative weight mass and a
nonnegative loss offset. Its mass is the sum of first components; its score is
the sum of mass times offset. If every offset is at most a common range R, the
score is at most total mass times R.

For two such lists with equal total mass M, both scores are between zero and
M*R. Therefore their signed difference lies between -M*R and M*R. The Lean
statement expresses this with both natural-number inequalities:

- positive score ≤ negative score + M*R;
- negative score ≤ positive score + M*R.

It does not silently use truncated natural subtraction as a signed difference.
The weighted-score bound is derived recursively from individual loss bounds,
not assumed as an aggregate premise.

## Relation to the reported rational calculation

For rational normalized weights, let d(c)=target_weight(c)-prior_weight(c).
Their sum is zero. Center each rational cell loss by its minimum; this leaves
the weighted difference unchanged. Choose positive common denominators D for
weight differences and E for centered losses. The positive/negative masses are
max(D*d(c),0) and max(-D*d(c),0); each pairs with offset
E*(loss(c)-minimum_loss). These two total masses agree and equal
D*TV(target_weights,prior_weights). Their common offset bound is
E*(maximum_loss-minimum_loss).

Dividing the two denominator-cleared inequalities by D*E gives the familiar
TV-times-loss-range bound. **This translation and its connection to the Python
objects are explanatory mathematics, not a machine-checked refinement theorem
in this change.** No exported report is automatically accepted as a Lean
certificate. The Python audit separately checks its rational identities.

## Verification and scope

The new module, audit and regressions are included in the existing pinned
Lean 4.19.0 gate. All named theorems have dependency audits and use no added
axiom or proof escape hatch. Regressions include zero mass and saturated
bounds in both signed directions.

This is a deterministic envelope, not a confidence interval, statistical
significance test, calibration result or validation of a governance claim.
No mobility coefficient, simulator default or empirical report changes.

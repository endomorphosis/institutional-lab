# Joint endpoint count feasibility

`empirical.residential_mobility.joint_bounds` adds a diagnostic missing from
coordinatewise endpoint intervals: can a proposed **integer category histogram**
be assembled by choosing one permitted category for each eligible observation?
It does not change the observer, old reports, export gates or simulator.

## Conditional population and relaxation

`evaluate(previous, current, proposed_counts)` first runs the original year-apart
observer and all its history checks. Its cohort is living, known-domestic current
residents with known age at least one. Missing prior endpoints remain in this
cohort with all five candidate categories. Unknown current region or age is
reported separately, not assigned to this denominator. Proposed counts must have
exactly the five category keys, nonnegative integer (not Boolean) values, and sum
to this cohort size. This API does not accept proportions or rounded survey totals.

For each person, candidate categories come from the existing conservative
`endpoint_bounds.feasible_categories`. Choices are treated as independent here.
Shared dwelling/geography and other completion coupling remain relaxed. Thus:

- Rejection excludes the histogram even in this outer relaxation, hence also in
  any actual completion represented by those candidate sets.
- Acceptance means a category assignment exists in the relaxation, **not** that
  a consistent completed residence history exists.

`constraints(candidate_sets)` and `assess(candidate_sets, proposed_counts)` also
support abstract nonempty distinct subsets of the five categories. They do not
validate residence histories; only the snapshot wrapper does that.

## All subset inequalities

For every nonempty category subset S (31 subsets), report:

- lower count: number of observations whose entire candidate set lies in S;
- upper count: number whose candidate set intersects S.

The proposed sum in S must lie between these counts. Together with the fixed
total and integer counts, these inequalities are necessary and sufficient for
the independent assignment problem: the upper inequalities are the capacitated
Hall matching criterion applied to category slots and observation neighbors.
Lower inequalities are redundant complements, retained for readable diagnostics.
This is a mathematical argument, not a machine-checked proof of this Python code.
No per-person assignment or identifier is emitted.

For example, take two abstract observations permitting only A/B and two permitting
only C/D. Counts (A=1,B=0,C=2,D=1,E=0) satisfy every singleton interval and total 4,
but C+D=3 exceeds the two available observations. The new check rejects it;
(A=1,B=1,C=1,D=1,E=0) is feasible in this relaxation. This synthetic candidate-set
example is not an ACS result or a claim about a particular residence snapshot.

An empty cohort accepts only the all-zero count histogram. It does not define a
share or infer a zero mobility rate. Reports contain all subset bounds and all
violations, so a caller can distinguish a joint incompatibility from a marginal
one. Computation is O(31N), with no exponential dependence on the roster size.

## Verification and limits

Tests compare the criterion against explicit assignment enumeration for every
three-observation candidate combination over three categories, plus seeded
five-category examples; also cover empty cohorts, generators, malformed counts,
cohort exclusions, missing prior endpoints, input preservation, and original
history validation. Existing coordinatewise bounds are unchanged.

This is a conditional modeled-count diagnostic, not a sampling test, survey design
uncertainty estimate, ACS goodness-of-fit test, imputation, calibrated migration
hazard or evidence about institutions. No evaluator payload is emitted and
scientific validity is not established. Optional cohort membership and full
cross-record completion feasibility are not solved by this API.

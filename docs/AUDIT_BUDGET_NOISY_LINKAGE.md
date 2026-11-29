# How much erroneous audit linkage can erase the sign?

The [paired missing-outcome assay](AUDIT_BUDGET_PARTIAL_IDENTIFICATION.md) treated
one direct review as perfectly reusable for every occurrence of the same workload
key. This follow-up keeps the same 4,096 ordered draws of 100 keys, the same
stop-before-first-unaffordable rule, and the same planned-occurrence estimand. It
separates direct reviews, carried labels, and occurrences of wholly unseen keys.
No simulator or regime defaults change.

For a budget of up to *k* affected keys, allow every carried occurrence for each
affected key to have any paired contrast in [−1, +1]. Directly reviewed
occurrences, even at affected keys, retain their observations. Wholly unseen keys
stay unidentified. This covers a stale or incorrect reuse assumption, not errors
in direct reviews or linkage affecting which cases get scheduled. It does not
require error independence, conserve the overall flag rate, or impose a
one-to-one reassignment of labels. Endpoint assignments can differ.

In signed mass units, start at the perfect-linkage interval. For a carried group
of size *n* with claimed contrast *d*, the largest downward change is
*n*(1+*d*) and the largest upward change is *n*(1−*d*). Subtract the sum of the
largest *k* losses from the lower endpoint and add the largest *k* gains to the
upper endpoint, dividing each change by the same 409,600 planned occurrences.
At *k*=0 this recovers prior perfect linkage. At no trust in any carried group
it recovers the prior anonymous interval, not the distinct roster estimand.

| Work cap per draw | Direct occurrences | Carried occurrences | Carried groups | First affected-group count that loses the positive guarantee |
| ---: | ---: | ---: | ---: | ---: |
| 250 | 21,134 | 379,718 | 5,431 | 0 (already unresolved) |
| 1,000 | 90,197 | 319,403 | 5,553 | 35 (0.63% of carried groups) |
| 4,400 | 401,395 | 8,205 | 4,270 | 773 |
| 4,450 | 404,290 | 5,310 | 3,409 | 1,151 |
| 4,700 | 409,504 | 96 | 96 | None, even if all 96 are wrong |

At cap 1,000 the perfect-linkage contrast is +0.796 percentage points.
The lower endpoint at 34 affected groups is +0.0115 pp; at 35 it is −0.0109 pp.
The cutoff counts the **worst placed** affected groups, not the expected effect of
random errors. At cap 4,700 the anonymous lower endpoint is still above zero.

**Formal result.** Lean's `AuditLinkageStress` shows that the prefix of a
descending list of nonnegative integer losses is attainable and bounds every
selection of at most that many distinct entries. The replay's rational losses
and gains can be put on this integer scale by multiplication by 100. Lean does
not certify the Python replay, its scheduling rule, or linkage accuracy.

**Model result.** This is an exact conditional sensitivity calculation for
one finite synthetic replay using the prior flag generator. Intervals are
identification bounds under the stated support, not sampling confidence
intervals. No claim is made about how often the bound's endpoint occurs.

**Empirical input.** The pinned Colorado export contributes workload
multiplicities only. It supplies no true contrasts, linkage accuracy, observed
audit costs, or evidence about monarchy or the causal effect of auditing.
For a fair regime comparison, a result that relies on reusing audit evidence
should disclose the corresponding linkage assumption in each arm; verifying
an actual error budget would require independent re-review of linked records.

Replay from the repository root:
`python3 -m validation.audit_budget_noisy_linkage.assay`.

# Destination switching versus aggregate outflow

The [prior matched admission assay](WEALTH_TAX_ADMISSION_ASSAY.md) varied a
receiving quota for applicants with one destination. This paired synthetic
extension asks what happens when a second destination is a genuine fallback
and residents compete for it. It runs the existing fixed-priority allocator
in each group-year cell and applies the same annual endpoint measure and
balanced, equal-cell estimator.

Four residents start in O and one outside. Only two apply; the second always
ranks B and the first ranks C then B when the exact log net-of-tax input is
below −0.010, or B otherwise. Both regimes keep one C slot, the same priority,
starting populations and cohort-specific tax inputs. The quota at B is the
only difference. Each cohort-year is reset, all admitted moves persist to year
end by construction, and the overseas starter contributes no risk time.

| B admission slots | Treated endpoints before reform | Treated endpoints after reform | Difference in annual treated outflow | Synthetic slope |
| --- | --- | --- | --- | --- |
| One | Two (one to B, one to C) | One (to B) | −1/4 | −50 |
| Two | Two (one to B, one to C) | Two (both to B) | 0 | 0 |

The control flows within each quota scenario are unchanged; the first stage is
+1/200 in both. The policy shock redirects the first applicant from C to B in
both cases. With one B slot, this displaces the second applicant; with two,
destination mix shifts but total outflow is unchanged. A zero aggregate
elasticity therefore does not imply that neither preferences nor the
composition of destination flows responded in this model.

The inputs and admission quotas are imposed, not estimated. The exercise is
neither a fit to the Swedish coefficient nor an estimate of migration
displacement or ruler incentives. Moving to another destination is not
itself a ruler payoff statement.

Replay with
`python3 -m empirical.policy_exit.wealth_tax_routing_assay`.
The independent test enumerates all feasible placements, ranks feasible
choices lexicographically by priority, and reconstructs the comparison from
the resulting four cell means instead of reusing the allocator or 2SLS fit.

See the [timing assay](WEALTH_TAX_TIMING_ASSAY.md) for identical annual
endpoints with different dates of exit and different origin receipts.

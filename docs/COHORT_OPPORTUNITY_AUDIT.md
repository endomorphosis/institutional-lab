# Replay-verified opportunity audit

`institutional_lab.cohort_opportunity_audit.audit_opportunities(report)` reads
an existing priority, lottery or state-gated cohort trajectory. It does not
change its inputs, history, RNG stream or simulation rules. It first reconstructs
the complete report using a fresh local RNG and the declared configuration and
seed, then requires full canonical report-hash equality. This verifies internal
consistency with this implementation, **not source authenticity or historical
truth**. An attacker can provide an entirely different internally consistent
scenario; the audit does not certify that it describes real people.

Only the three current cohort schemas and exact normalized input keys are
accepted. A bounded JSON-like preflight limits nodes, depth, strings and integer
size before hashing or replay. Rational input tokens use an anchored plain
integer/fraction format, length cap, and existing arithmetic limits; scientific
notation is rejected before Fraction construction. Replay inherits the
100-resident, 12-opportunity, 1,200 person-opportunity simulator cap. One audit
performs one bounded replay plus a bounded history traversal. Oversized or
altered histories, duplicate/skipped ticks, forged counters, flags, winners,
unknown fields and mismatched hashes are rejected rather than classified.

## Exhaustive realized-policy partition

For each resident in each immutable pre-policy roster, use that opportunity's
current-state effective flags if gates exist, otherwise the baseline flags.
Evaluate demand under the **realized** owner policy, not a counterfactual:

1. **Not demanding:** realized-policy demand is false, even if affordability
   is also false.
2. **Demanding but unaffordable:** demand is true, affordability false.
3. **Eligible but rationed:** demand and affordability true, not admitted.
4. **Admitted:** eligible and among that opportunity's new departures.

These categories are mutually exclusive and exhaustive. Admission count must
equal min(free slots, eligible applicants); rationing requires free slots to
be exhausted. Priority losers and lottery losers both count as rationed.
Departures cannot recur at a later opportunity. The audit includes per-tick
ID partitions/counts and aggregate owner-by-current-labor-state counts.

`unmet_demand_person_opportunities` sums categories 2 and 3. Repeated blocked
opportunities are not distinct residents: `unique_ever_blocked_ids` is their
union. Separate ever-unaffordable-demander and ever-rationed sets can overlap
across time. An ever-blocked person may later be admitted. Neither repeated
opportunities nor distinct IDs are declared independent statistical samples.
No-demand is not treated as unmet demand; this is a classification convention,
not a welfare judgment.

## Same outcomes, different stipulated mechanisms

```
python -m empirical.v24.cohort_opportunity_audit --output /tmp/opportunity-audit.json
python -m unittest discover -s tests -p test_cohort_opportunity_audit.py -q
```

The runner verifies retained CPS sources and uses the same 20-resident fixture,
16 seeds, twelve opportunities, rewards/gains/discount and rolling valuations
as the preceding comparison. Capacity is fixed at 5; priority and lottery are
run under neutral, U-unaffordable and U-no-demand gates. There are 96 bounded
trajectories, each replayed once. Output retains compact per-run audit summaries,
IDs of departures, fiscal totals, configuration assumptions and full audit/path
hashes, not duplicate histories. Category averages are across whole runs; no
confidence intervals or person/month pseudoreplication are introduced.

Under priority, U-unaffordable and U-no-demand have identical realized exits
and fiscal totals for every declared seed. But mean unaffordable-demanding
person-opportunities are 247/16 versus zero. The 247/16 difference instead
appears in not-demanding opportunities in the second scenario. Rationed
opportunities are identical at 2351/16. These are hidden **model labels**, not
evidence that actual mechanisms have been identified. The distinction exists
because the analyst stipulated different gate meanings.

To distinguish such mechanisms empirically would require longitudinal IDs,
actual willingness/demand, affordability, eligibility rules, capacity and
admission outcomes at the relevant opportunities. CPS transition marginals
and equal aggregate exits cannot supply this missing joint information. SHED
is not used. This audit makes assumptions visible; it supplies no causal,
whole-society, fairness, resident-welfare or empirically validated explanation.

Tests cover the four-way partition, no-demand precedence, distinct people
versus repeated opportunities, state-change timing, empty/zero-tick cases,
lottery, immutable inputs/global RNG, malformed histories and safe-token/size
guards, observational equivalence, report reproduction and CLI protections.

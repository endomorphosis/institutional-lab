# Uniform-lottery admission in bounded evolving cohorts

`institutional_lab.lottery_cohort.simulate_lottery_cohort` is an explicit opt-in
alternative to `simulate_cohort`. It has the same resident schema, exact fiscal
inputs, 100-resident / 12-opportunity limits and work budget. The original
priority API, outputs and seeded trajectories remain unchanged. Both use the
same private engine, independent survivor labor, asynchronous owner revision,
rolling continuation values and persistent destination occupancy.

## Expected decision utility, then actual admission

For each counterfactual joint policy, let m be the number of current affordable
willing applicants and k = min(free slots, m). Every applicant's inclusion
probability is exactly k/m (zero if m is zero). Each owner's expected lost PV
is this probability times the sum of that owner's eligible current PVs.
Owners compare expected retained PV plus the separately stipulated current-
resident extraction gain. This is a risk-neutral myopic decision assumption,
not a fairness criterion or dynamic optimum.

After the asynchronous policy draw, a uniform size-k subset of the realized
eligible set moves once. A partial Fisher–Yates integer shuffle takes at most
k draws; it never enumerates combinations. Each ordered sample has probability
1/(m(m−1)...(m−k+1)), and each unordered subset has k! such orders, so every
subset has probability 1/binomial(m,k). No lottery RNG is consumed when k=0
or k=m. Winners are returned in canonical priority order. Priority only orders
presentation and random-number traversal in this rule; it confers no admission
advantage in the lottery **law**. Changing priority labels can change a given
seed's mapping, so seedwise relabeling invariance is not promised. Permuting
the input list without changing records does preserve output.

Only after allocation do survivors draw labor transitions and earn next-period
net rewards. Extraction uses pre-exit counts at discount delta^t; survivor
receipts use post-transition states at delta^(t+1). Both owners may receive D
gain even though only one revises. Slots cannot be reused, and there are no
returns, replacements or evictions. The new lottery does not change those
accounting conventions or add terminal continuation PV to cash totals.

## Ensembles and retained demonstration

`lottery_ensemble(residents, seeds=..., configuration=...)` reuses the existing
single-configuration run-level estimator and work/seed/bit guards. Its compact
outcomes, unbiased covariance and conditional MCSE have the same interpretation
as `COHORT_ENSEMBLE.md`; no resident/month pseudoreplication or empirical
confidence interval is introduced. The admission rule is included in normalized
configuration provenance and each full trajectory hash.

```
python -m empirical.v24.lottery_cohort --output /tmp/lottery-cohort.json
python -m unittest discover -s tests -p test_lottery_cohort.py -q
```

The verified pooled 2022–2023 CPS matrix drives the same synthetic 20-person
alternating owner 0/U and owner 1/E roster as before, all affordable and D-only
demand. Rewards 6/1/2, gain 40, discount 19/20, rolling horizon 12, noise 1/10,
initial HH, twelve opportunities and sixteen seeds 0..15 are fixed. Rules are
compared at capacities 0/5/20, with all runs retained as compact vectors/hashes.

At capacity 5, both rules have sample mean occupancy 5 and owner departures
2.1875 / 2.8125 in this seed set, but mean owner fiscal totals differ:
priority approximately 2784.53 / 2497.28 versus lottery 2377.04 / 2749.44.
Equal sample departure counts do not imply equal departure timing, identities,
labor trajectories or receipts. Neither these differences nor the apparently
unchanged counts are exact population conclusions. The blocked and sufficient-
capacity cases reproduce the same paths because no admission lottery is needed.
Reusing seeds does not establish matched causal contrasts: contested admission
changes random-number consumption and subsequent trajectories.

CPS identifies none of the ownership, affordability, demand, fiscal or admission
assumptions here. SHED is not used. The transition core previously lost to
persistence in inspected development forecasts. Equal eligibility chances are a
specified mechanism, not an empirical welfare or institutional-fairness ranking;
one monthly source transition per opportunity remains an imposed clock bridge.

Tests enumerate all subset-sampler integer tickets through m=5, independently
average small-subset utilities, replay six-person trajectories and fiscal flows,
check tiny exact-law support, blocked/ample seedwise parity, input-order
invariance, old report reproduction, and protected CLI output behavior. No
combinatorial enumeration occurs in production cohort execution.

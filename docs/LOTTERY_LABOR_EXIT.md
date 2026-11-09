# Shared admission by uniform lottery versus strict priority

This opt-in alternative changes both owners' anticipation of admission and the
realized allocation inside the evolving-labor/actual-exit process. It is not a
lottery applied after choosing policies using deterministic-priority incentives.
Existing priority APIs and retained outputs remain unchanged.

## Expected choice, realized stochastic admission

For each current counterfactual joint policy, collect all affordable willing
origin residents. If k=min(free slots,eligible count), enumerate all size-k
eligible subsets. `uniform_lottery` assigns each subset equal probability;
`priority` selects the existing deterministic first-k subset.

Risk-neutral myopic owners compare **expected retained owner PV**, plus the same
immediate extraction incentive, before knowing the lottery draw. Following noisy
single-owner policy revision, actual admission branches select a subset, occupy
slots persistently, and remove residents. Survivors then transition labor states.
Lottery probability multiplies both the next-state mass and weighted fiscal
first/second moments, preserving allocation correlations with later outcomes.
Pre-exit extraction is accumulated once per policy branch, not duplicated for
every admission outcome; survivor receipts are accumulated for every joint
policy/admission/labor branch. Terminal continuation PV remains excluded.

`admission_fiscal_distribution(..., admission_rule='uniform_lottery'|'priority')`
retains the existing two-resident/three-tick bounds, exact inputs, moment budgets
and timing. The separately callable `admission_decision` helper is also bounded
to two residents and validates the full resident schema/free slots/gains. No
release, replacement or eviction is introduced. Lotteries are fresh conditional
draws over currently free slots, not repeated chances to displace occupants.

Admission ignores priority under lottery. Existing unique priority labels still
provide canonical array order, but ID-keyed outcomes and owner fiscal moments
are invariant to changing them or permuting input records. The old priority path
is an unchanged default through the shared decision/allocation hook.

## Null baseline and separately labeled contention stress

The original source-linked initial-HH fixture is retained. Its two residents
request exit only under D, and only one owner revises at a time. With a binding
single slot, the first D request is admitted immediately; capacity is already
full before two simultaneous applicants can compete. Consequently **priority and
lottery agree in this particular HH benchmark**, including fiscal moments. With
zero or sufficient capacity they also agree. This is not a general theorem for
larger rosters, H-demand or different initial policies.

A separately labeled **initial-DD contention stress** retains the same source
matrix, fitted beliefs, residents, gains and other parameters but permits both
residents to request an available slot. At one shared slot:

| Rule | P(initial U resident moves) | P(initial E resident moves) |
|---|---:|---:|
|Priority|.975|.025|
|Lottery|.500|.500|

On a joint-eligible lottery branch each resident has exactly one-half chance.
Overall exit probabilities need not generally be one-half, because policy
revision can change who applies; the equal result here is fixture-specific.
This additional stress is explicitly not substituted for the null HH benchmark
or presented as an observed/favorable policy estimate.

Expected discounted owner totals under initial DD and one slot are approximately
40.318301/123.369737 for priority and 78.677891/81.925202 for lottery. Their combined
total variances are approximately 406.774739 and 404.823050. These are stipulated
owner-flow comparisons, not resident welfare, fairness measures, causal regime
rankings or empirical uncertainty. Source provenance remains CPS transition
marginals only; fiscal inputs, joint traits and behavioral rules are assumed.
SHED is not used, and the policy-opportunity clock is not calibrated calendar time.

## Verification and reproduction

```
python -m empirical.v24.lottery_labor_exit --output /tmp/lottery.json
python -m unittest discover -s tests -p test_lottery_labor_exit.py
```

Retained report: `validation/lottery_labor_exit/stress_assessment.json`.
Tests independently enumerate unmerged policy/lottery/nontrivial labor paths and
full cumulative fiscal totals, checking the joint state law, means and raw second
moments. Other checks cover exact subset utility, symmetric fixtures, priority/
permutation invariance, blocked/sufficient-capacity parity, bounded helper/guards,
reduced result-cap failure, historical report parity and CLI reproduction.
Sources are verified; overwrite/input-tree output is rejected. No previous source,
default/report, causal validation or Lean theorem is changed.

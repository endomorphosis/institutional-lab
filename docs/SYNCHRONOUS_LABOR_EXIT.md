# One-owner versus synchronous two-owner policy revision

The previous initial-HH, D-only-demand example never contested a free slot under
one-owner asynchronous updates: its first applicant departed immediately. This
separate exact protocol comparison allows both owners to revise before admission,
without changing the original HH fixture or pretending an equilibrium is solved.

## Same old profile, two independent choices

`revision_branches(payoffs, profile=..., epsilon=..., revision_rule=...)` validates
four exact two-owner payoff pairs and computes noisy best responses.

- **Asynchronous:** choose one owner uniformly; that owner explores or best
  responds, while the other's policy remains its old action.
- **Synchronous:** each owner independently explores or best responds to the
  **same pre-update profile**, holding the other owner's policy at its old action.
  Multiply the two action probabilities to form the realized joint profile.

Owner 1 never sees owner 0's newly drawn action. No sequential recalculation,
rational-expectations fixed point or equilibrium-selection step is introduced.
Exact ties split uniformly. At epsilon 1, synchronous profiles are each 1/4; the
asynchronous update is not the same distribution because one action stays fixed.

The joint profile then feeds **one** expected-payoff-consistent admission rule
(priority or uniform lottery), **one** simultaneous irreversible relocation, and
**one** survivor labor transition. Weighted fiscal moments include the complete
policy/admission/labor branch probability. Pre-exit gains accrue once to both
realized D policies, and net rewards exclude extraction. Terminal PV stays excluded.

Crucially, synchronous uses **two revision decisions versus one per physical
opportunity**. This is not normalized to equal decision exposure or update rate.
Differences cannot be causally attributed to simultaneity alone. The assumed
one-source-month transition per opportunity is not an estimated policy clock.

## Source-linked three-opportunity comparison

Same original HH, two synthetic U/E residents, fitted transition/valuation matrix,
net rewards 6/1/2, gain 40, discount 19/20, noise 1/10 and capacities 0/1/2. With one slot:

| Protocol / admission | P(initial U resident moved) | P(initial E resident moved) |
|---|---:|---:|
|Async / priority|.719240|.060830|
|Async / lottery|.719240|.060830|
|Sync / priority|.985029|.004733|
|Sync / lottery|.959779|.029983|

At the first synchronous opportunity, both policies become D with probability
.95×.05=.0475, so a contested allocation occurs naturally from HH. Asynchronous
cannot reach DD in one update from HH. Lottery and priority therefore need not
agree under synchronous revision. With zero or sufficient slots they agree;
with two slots synchronous moved probabilities are .987089 and .207025.

These are conditional protocol outcomes, not fairness measures, resident welfare,
causal institutional rankings or empirical forecasts. CPS supplies marginal labor
transition inputs, not fiscal rewards, joint resident traits or behavioral cadence.
The source core previously lost to persistence in development comparisons. SHED
is not used. Owner receipt variation is not empirical parameter uncertainty.

## API, bounds and preservation

`revision_fiscal_distribution(..., revision_rule='synchronous'|'asynchronous',
admission_rule='priority'|'uniform_lottery')` exposes the new comparison with
existing rolling/declining beliefs and exact fiscal means/covariance. The shared
engine uses a small branch helper rather than duplicate state dynamics. Existing
public async APIs, metadata and retained reports remain unchanged.

Bounds remain two residents, three opportunities and capped exact arithmetic.
The helper rejects malformed profile tables, booleans/floats as exact utilities,
invalid rule names and epsilon outside (0,1] or denominator beyond 32 bits. No
floating tie tolerance, covariance clipping or integer-limit override is added.

```
python -m empirical.v24.synchronous_labor_exit --output /tmp/sync.json
python -m unittest discover -s tests -p test_synchronous_labor_exit.py
```

Retained report: `validation/synchronous_labor_exit/stress_assessment.json`.
Independent tests enumerate unmerged synchronous-policy, lottery, nontrivial
labor and cumulative-fiscal paths, checking exact joint laws/means/raw moments.
An anti-coordination payoff table catches accidental sequential seeing of new
actions. Tests also cover ties, epsilon 1, normalized probabilities, malformed and
reduced-budget rejection, full old async parity, sufficient-capacity admission
parity, report reproduction and CLI protections. Sources are verified and
historical artifacts preserved. No new Lean or whole-society validity claim.

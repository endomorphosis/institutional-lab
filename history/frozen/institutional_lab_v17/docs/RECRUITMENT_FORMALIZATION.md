# Recruitment accounting: scope and executable bridge

`lean/RecruitmentAccounting.lean` proves a small collection of **conditional
accounting and local feasibility statements**. It does not prove the Python
transition kernel, population growth, causal treatment effects, unrestricted
ESS, or any claim about humans. Kernel compilation and the runtime fixtures
below are complementary checks, not a machine-checked refinement connection.

## Cohorts, competing death, and right censoring

Fix an observation horizon and one recruitment endpoint that requires observed
maturation. Every **observed newborn**, excluding left-truncated founders, is in
exactly one of five abstract categories:

- `preMaturityDeath`: died without observed maturation;
- `juvenileCensored`: alive without observed maturation at the horizon;
- `postMaturityDeath`: matured, then died without observing the endpoint;
- `recruited`: endpoint observed, whether still alive or subsequently dead;
- `adultCensored`: matured, alive, but endpoint unobserved at the horizon.

These are an analytical refinement of `CohortTracker.report()`'s endpoint tables,
not new fields emitted by the observer. With counts `D0,C0,D1,R,C1`, the proved
identities are:

```
births = D0 + C0 + D1 + R + C1
matured = D1 + R + C1
births = matured + D0 + C0
births = R + (D0+D1) + (C0+C1)
R <= matured; matured - R = D1+C1
```

The last two partitions project onto `endpoint_counts`'s `observed`,
`competing_death`, and `right_censored` entries. A death after the endpoint stays
`observed`; censoring is not failure or success. Death causes are *not* asserted
to be mutually exclusive: simultaneous starvation and maximum-age conditions
remain a joint cause in Python. No Kaplan–Meier estimate or independence of
censoring follows from these counts. `maturationDoesNotImplyRecruitment` gives an
explicit one-person counterexample.

Use `first_survived_adult_tick` for surviving at least one complete adult tick.
`first_work_capable_tick` is the actual labor gate, not just age/nutrition seen at
end of tick; it can be observed even if the person dies later in that tick.
`first_reproduction_tick` can coincide with maturation; it is not evidence of a
survived subsequent adult tick. For newborns under unchanged parameters, all
these endpoints require prior or same-tick maturation. The five-category
projection must be made separately for each chosen endpoint; it must not merge
labor eligibility, survival, and reproduction into a single fitness measure.

Runtime bridge: `tests/test_recruitment_audit.py` tests
`test_competing_death_late_censor_and_same_tick_reproduction` and
`test_transmitted_copies_are_one_per_locus_per_child`. The former is an explicit
observation-event fixture, not an ecological run. Passive-observer full-state
and RNG neutrality is checked separately by
`test_passive_observer_and_reserve_two_preserve_complete_state`.

## Timing and food

The unchanged `ReproductiveWorld.step` consumes a meal, updates hunger, increments
age, then tests death **before** its `elif age == maturity` maturation counter.
Thus the title phrase “maturation before starvation” means reaching maturity on
an *earlier tick*, never taking precedence over death on the same tick.

`unfedMatures m s a` is the local no-food trajectory predicate `0<m`, `m<s`,
`m<a`. Its interpretation assumes a newborn with age/hunger zero, every meal
incomplete, fixed parameters, and no earlier competing death. The threshold
lemma is about this declared predicate, not a formal execution of the loop.
Runtime fixture `test_unfed_maturation_not_recruitment` in
`tests/test_recruitment_ecology.py` verifies the unfed newborn matures at tick
three, dies at tick four, and never observes either labor or adult-survival
recruitment. The executable Lean witnesses check `(m,s,a)=(2,3,24)` succeeds, while `(3,3,24)`
and `(4,3,24)` do not. A hunger-two maturation does not imply labor eligibility:
the following tick's labor gate requires hunger less than two before feeding.

`coversMeals F t` means `2*t <= F`, and `juvenileFundingGap` proves that endowment
`E` plus transfers `T` fully fund `t` meals iff `2*t-E <= T`, with natural-number
subtraction. The witnesses show endowment four covers two meals but not four;
four additional units cover the four-meal budget. This is **full nutrition**,
not a survival equivalence: starvation latency permits some incomplete meals.
Runtime fixture `test_care_budget_and_endowment_distinct` separately checks
endowment and ongoing care at maturity two versus four. The budget theorem
also does not guarantee transfers are feasible. Actual care requires a living
local parent, budget remaining, a needy child, and parent food strictly above two
at each unit transfer; alternative allocations and competing dependents matter.

`transferAndBirthLedger` proves conservation for two parents and their child:

```
(a-each-ea-care) + (b-each-eb) + (child+ea+eb+care)
  = a+b+child - 2*each
```

Stocks must be feasible to interpret this integer identity physically. Birth
cost is `2*each`; Python validates an even reproduction cost. Endowment `ea+eb`
and ongoing `care` move food and are not additional aggregate sinks. Meals are
separate physical sinks. Runtime bridge:
`test_endowment_transfer_and_two_parent_credit_not_double_birth`.

## Bond reserve, birth affordability, and parent credits

For the **same pair at the same sequential decision state**, bond feasibility is
`reserve+cost <= foodA` and `reserve+cost <= foodB`. Lowering reserve expands that
local feasible set. Reserve is not paid or locked: the debit is only `cost` per
endpoint. Given a feasible bond, birth affordability after paying that cost is
exactly `cost+each+ea <= foodA` and `cost+each+eb <= foodB`. Reserve is absent from
this price, while its earlier gate can still prevent reaching the decision.

A free bond at food zero is feasible with reserve zero, but cannot fund a birth
costing two per parent. The Lean witnesses also retain the distinction between
low-investment parent requirement two and high-investment requirement four.
Runtime bridge: `test_free_bonds_do_not_waive_birth_funding` and
`test_only_bond_reserve_expression_is_changed`.

This is not monotonicity of the whole matching/reproduction algorithm. Changing
reserve can change funded pairs, later food, random-number consumption and future
states. Neither more locally feasible bonds nor more births proves more
recruitment, a larger population, or demographic rescue.

Finally, `biparentalCreditGuard` assumes exactly two distinct parents per actual
birth: total parental offspring credits are `2*births`, so dividing by two
recovers events. Summing parent credits directly double-counts births. This is
not allele-copy accounting: the implementation chooses one source parent per
locus, and inherited copies across parents sum to **one per child per locus**
before mutation. Runtime bridge: both credit fixtures listed above.

## Verification

Use pinned Lean 4.19.0:

```
PATH=/tmp/lean-4.19.0-linux/bin:$PATH bash lean/check.sh
python -m unittest discover -s tests -p 'test_recruitment*.py' -v
```

The aggregator includes the new source, named-theorem dependency audit, and
concrete regression witnesses. Existing theorem files are unchanged. The audit
allows only standard Lean dependencies (`propext`, `Classical.choice`,
`Quot.sound`) and rejects proof escape hatches. See
`validation/v12-lean-recruitment.log` for the aggregate proof run. Runtime fixture
results are recorded separately in
`validation/v12-recruitment-semantic-tests.log` (19 tests at this verification); a Lean proof alone does not validate observation
completeness or source parity.

# Independent population / food-allocation design audit

Scope: read-only review of sealed `institutional_lab_v13`, 2026-10-30. This note separates conservation correctness from behavioral and demographic assumptions. It does not infer a government winner or claim a recycling intervention guarantees survival. References below are relative to `institutional_lab_v13/institutional_lab/`.

## Correct accounting is not a viable demographic budget

The food ledger is internally explicit: harvested biomass becomes food, effort removes up to one unit; maintenance removes up to two units per living person; birth costs remove food, while newborn endowments and parental care are transfers, not new production. Death transfers remaining private food to a society bank. `multilevel.py:153–164` checks total inventory plus outflows against initial inventory plus growth. `reproductive_ecology.py:100–128,317–329,408–424` implements these flows. An audit finding that this identity holds does **not** validate the chosen rates, allocation mechanisms or replacement capacity.

### High-priority structural budget check

With no capital and enough accessible biomass, a working cooperator requests 4 units, pays one effort unit, and supplies 3 net units. A defector requests the default 2, pays one effort unit, and retains only 1 net unit, below its maintenance need of 2 (`reproductive_ecology.py:85–104`; defaults `multilevel.py:23,36–40`). Monitoring and other mechanisms consume additional food.

A continuously maintained single bond costs **one unit per parent per tick**, not one per pair (`reproductive_ecology.py:384–392`). A cooperative pair therefore produces net 6, consumes adult maintenance 4 and bond costs 2, leaving **zero sustainable surplus** for births (4 each), dependent maintenance (2 per child per tick), monitoring, capital, defense or exit. Initial stores, intermittent bond dissolution, public transfers, capital, or alternative behavior can change this; it is not a theorem that all configured worlds must die. But the baseline offers no reproductive surplus to even this simple productive household. Increasing recycling alone cannot fix that budget if capital is absent, unaffordable, or unrewarding.

Required control: derive and test stationary replacement budgets before any institutional competition, including all maintenance, effort, bond, reproductive, dependent and institution costs. Compare a known feasible resource/age schedule to a deliberately infeasible one; do not tune after observing which government wins.

## Hunger, maturity and productive recruitment are distinct

1. Every juvenile and adult has identical two-food maintenance need. A meal of one is counted as an entire underfed tick, just like a meal of zero; three consecutive underfed ticks kill, while a full meal resets hunger to zero (`reproductive_ecology.py:115–128`). This is a discrete threshold hypothesis, not a calibrated physiological model.
2. `multilevel.py:287–289` disallows work when hunger is already 2. Conflict adds displacement/exclusion (`conflict.py:505–511`). A person about to need rescue cannot harvest abundant biomass for their own third meal. This is **not unconditionally absorbing**: public/private transfers can provide a full meal and reset hunger. Without such a transfer it creates a terminal food-access trap even when biomass remains.
3. Newborns enter after the maintenance loop at age 0. The effective v13 full-stress configuration sets maturity=4: their next four maintenance ticks bring them to maturity. Surviving that fourth maintenance tick increments the maturity counter even if hunger=2 (for example, after adequate earlier meals followed by two deficient meals). On their first adult tick, such a recruit cannot work. Parental care also stops at age>=4. They can consequently be counted as matured but never contribute any labor (`reproductive_ecology.py:126–129,321,421`). The code truthfully counts survival through the age crossing, but this is not productive recruitment.
4. Age increments and maximum-age death occur before reproduction. There is no senescent productivity curve or age-specific fertility. The effective v13 full-stress maximum_age=24, maturity=4 schedule provides an abstract breeding window, not biological generations (`validation/v13_full_stress/design.json`, effective configs; `reproductive_ecology.py:121–129,403`). The inherited class defaults are 12 and 2 (`multilevel.py:38–40`), but those are not the full-stress settings.

Required controls: separately count maturity crossings, hunger at maturity, first actual work, first successful birth, and adult survival. Test a newborn with zero/two/four endowment units, no care versus affordable care; confirm expected crossing and productive-recruitment outcomes. Test hunger=2 with abundant biomass and no transfer versus the same case with a full rescue meal. A smooth productivity/nutrition alternative is a model comparison, not an automatic bug fix.

## Allocation and dependent support can strand edible stocks

`multilevel.py:197–220` allocates a society bank under six fixed policies: spend/reserve × universal/contributors/owners. These distribute by equal weights or shares, **not by maintenance deficits**. Universal allocation gives food to a person already stocked while someone else may be hungry. Owner-only policies can exclude children and nonowners. A reserve policy retains a third of the bank regardless of current unmet meals. Policies are evaluated with own nutrition, private surplus, offspring and a discounted ownership claim, not with a feasibility-first ration plan (`multilevel.py:222–270`). These are deliberate behavioral abstractions, but therefore aggregate food stocks are not equivalent to accessible nutrition.

Parental care is a transfer from food above the parent's two-unit meal floor, with per-parent budgets 1 or 3, split among the neediest same-society juvenile offspring (`reproductive_ecology.py:317–329`). It does not represent separate caregiver labor, care time, shared community care or assistance to incapacitated adult offspring. Adults may migrate alone after reproduction, breaking same-society care eligibility. This is a causal-model choice requiring explicit documentation and controls, not conservation failure.

A society with no surviving adult controller may fail to distribute existing bank food: `_choose_controller` returns if there are no adults and `_govern` returns if its controller is dead (`multilevel.py:182–186,223–226`). Orphan juveniles may therefore starve beside bank stocks without a guardian/default rationing procedure. A living controller who has migrated is another edge to test because the no-adults branch returns before the controller-membership check. No claim is made here about incidence in retained worlds.

Required controls: food-deficit-targeted neutral rationing, orphan/invalid-controller default access, and a deliberately exclusionary allocation control, each under identical physical resources. Instrument pre-meal stocks by person, bank and society; maintenance deficits; who is eligible for each pool; and starvation deaths alongside reachable and unreachable food. Do not label all unused food globally accessible.

## Birth funding is short-term, not a lifetime dependent budget

Bond maintenance runs **after this tick's meals**, requires each partner to retain at least two food units after its bond payment, and charges every funded pair even if cooldown, lack of capacity, fertility failure or later birth unaffordability prevents reproduction (`reproductive_ecology.py:384–411`). This is a recurring consumption burden for a social relationship, not gestation or childcare. Its scale must be justified or varied independently.

After paying bond costs, each parent needs only half of reproduction_cost plus their optional investment endowment. Successful birth can spend the entire residual balance; it does not preserve the next meal or reserve the child's future four-maintenance-tick path to maturity in v13 (`reproductive_ecology.py:408–421`). Low-investment parents can create a zero-endowment newborn. High investment increases birth unaffordability but transfers the endowment rather than destroying it. The parental care policy does not plan or reserve those future needs. Thus infertility counts are partly liquidity failures under a chosen expenditure order, not evidence that physical resources are exhausted.

Required controls: declare whether this is myopic reproduction or forward-budgeted household choice. For the latter, add an explicit feasible household food plan over the dependent period rather than merely granting free children or forcing births. Keep a myopic arm as a negative/control comparison. Test resource conservation and no hidden subsidies in both arms.

## Minimal instrumentation / inference requirements

- Record separate death triggers: hunger-only, age-only, simultaneous hunger+age, combat, and any other pathway. Do not classify simultaneous triggers arbitrarily.
- Record pre-meal distribution and budgets, not just extinct endpoint inventory: death transfers erase private inequality at extinction.
- Separate material exhaustion, biomass depletion, harvest-limited production, labor incapacity, food allocation failure, failure to replace adults, and age-only terminal deaths. They can overlap.
- Preserve exact report/RNG/state parity when adding read-only observational diagnostics to replays.
- Use frozen positive/negative controls for physical feasibility, nutrition rescue, orphan access and reproductive replacement; then vary resource and demographic assumptions before any governance interpretation.

## Status

No old-root source edits or new causal intervention runs were made for this review. Findings above are code-derived mechanisms and arithmetic; frequency and causal contribution in the 432 retained worlds require the accompanying replay/observational analysis. All numerical constants are model units, not empirically validated physical/biological units.

### Observational replay cross-check supplied by parent audit

The parent reports exact-parity replays of all 432 worlds with the following productive-recruitment diagnostics (these are observed associations, not counterfactual effects):

| Ecology | Born individuals matured | Ever passed work gate | Ever reproduced |
|---|---:|---:|---:|
| Scarce | 88 | 2 | 0 |
| Constrained | 780 | 560 | 0 |
| Abundant | 2,783 | 2,736 | 805 |

The scarce contrast is decisive for measurement: 88 age-maturity crossings do not mean 88 productive replacement adults. Passing a work gate itself is still not proof of positive harvest, net food surplus or successful lifetime replacement. See the parent replay artifacts for exact definitions, row provenance and verification.

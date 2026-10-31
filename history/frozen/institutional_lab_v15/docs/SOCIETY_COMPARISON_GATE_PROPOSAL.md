# Gate from coupled ecology to society comparison

**Status: proposal only, 2026-10-30. No new experiment run, no gate declared passed, no authorization to run comparisons.** Approval and a versioned freeze are required before the validation below; society experiments require a second explicit approval after review of that evidence. This does not authorize the previously mentioned 128-world factorial.

User's requested order: establish generally good population/resource dynamics, then return to simulated societies and test Yarvin's claims. Here “generally good” means robust within a declared synthetic operating envelope, not empirical human calibration or indefinite survival.

## 1. What is already established, and what is not

Read-only evidence used: v14 `docs/CIRCULAR_RESOURCE_MODEL.md`, `validation/v14_analysis/INDEPENDENT_ACTUAL_COUPLED_AUDIT.md`, `validation/v14_controls/COUPLED_RESULTS.md`, and `docs/YARVIN_STABILITY_CLAIMS.md`.

- Exact material and delivered-electricity accounting, paid finite equipment service, ordinary food and birth accounting, and real adult care/industry labor exclusion have bounded integration evidence. Three corrected seed0 arms ran 120 ticks with population72. Both energy2 arms (fertility1 and0.65) recorded360 ordinary births and360 age deaths, actual descendant harvesting and reproduction, and funded industrial turnover. Late combined food/biomass stocks did not net decline over the reported final24 ticks.
- These are one seed, favorable initial structure, short traces and ideal lossless recycling—not a stationary population, general robustness, or empirical calibration. Replays/corrections are not extra independent samples.
- Energy1 rejects every atomic plan and releases both care and industrial labor. Manual harvesting sustains population without equipment. This is a process-feasibility negative, **not** evidence that machinery is necessary for survival, nor a clean estimate of industry's demographic effect.
- Childcare coverage is incomplete (24/17 dependent child-ticks without an eligible parent); food allocation allows survival without mandatory care time. Reserved care does not prove sufficient biological care.
- Retained result/audit documents disclose an ancestry-ordering reporting failure. The current resource document describes an initial-population-boundary/topological reporting fix; the parent confirms the reporting override is implemented and awaiting independent three-trajectory/full-report review. That implementation is not yet independent verification: require report completion, ancestry interpretation, and unchanged dynamics/RNG evidence. It is report-only, not new viability evidence.

## 2. Gate A: freeze the ecology question before looking at new outcomes

Make an immutable manifest of source/config hashes, controller, initialization, seeds, all endpoints, cell matrix, raw-output schema and stopping rules. Keep seed0 as development evidence, not holdout evidence. Freeze before executing any new cell; retain every attempted cell, rejected plan, crash and extinction. After a bug fix, preserve the old attempt, re-freeze, and distinguish paired replays from new replicates. No regime labels, political ranking or winner-dependent parameter choice may enter this calibration.

**Boundary:** zero post-initial population, edible-food, ore, refined-stock, scrap, equipment or discretionary energy top-ups. Initial buffers count in the initial ledger. Declared ecological regrowth and fixed delivered renewable electricity remain named boundary inputs, not concealed emergency subsidies; report their totals and sensitivities. No forced births, population rescue, age reset, free repairs or automatic estate transfer. A starvation/low-stock outcome is retained, not repaired with an injection.

Resolve two specification decisions before execution:

1. **Care:** either expressly accept a food-sufficient synthetic child model and limit all later society conclusions to it, or implement a separately versioned indispensable child-care requirement with funded fallback/orphan care, finite capacity and declared uncovered-care consequences. For any claim about care-dependent human-like demography, the latter is blocking. New care rules need their own unit and coupling controls before this holdout. Report covered/required child-time, eligibility, food transfers and uncovered consequences separately.
2. **Resource question:** distinguish (a) physical operation feasibility, (b) demographic viability with a manual fallback, and (c) machinery-dependent viability. Current evidence can inform (a) and (b), not (c). A machinery-dependence regime is a separate declared technology experiment, never a retune intended to make energy1 die. Decouple care execution from industry rejection in a new controller if estimating an industrial causal effect; otherwise explicitly retain the confound and make no such estimate.

### Proposed bounded holdout (requires approval)

Population72, three sites with capacity24 each, horizon480 ticks (20 observed maximum-age windows of24); retain full per-tick stocks and individual birth/death/functional events. These sizes/horizons are practical proposals, not calibrated constants.

- **Core:** seeds1–32, fertility1 and0.65, baseline energy2/controller:64 worlds.
- **One-factor resource/initialization panels:** seeds1–8, both fertility values, six variants:96 worlds. Each changes only the named input relative to its paired core world: delivered energy1; delivered energy3; ecological growth rate80% of baseline; ecological growth rate120% of baseline; initial edible buffer75% of baseline with a frozen integer allocation rule; and material recycling yield95% with exact loss routing and no replenishment. Reject an infeasible initialization in preflight rather than invent an allocation after outcomes.
- Total160 worlds,76,800 world-ticks. This is a proposed distinct study, not approval to execute it. The loss case is intentionally a finite depletion exposure: do not demand indefinite industrial turnover with irreversible losses and finite material.
- Before execution, record the actual named recipe bottlenecks, numeric input values, initialized age/sex/kinship structure and buffer allocations. Do not present this small one-factor panel as joint worst-case coverage. A future combined-stressor or alternative-demography holdout needs its own freeze.

### Outcomes and decision rule

Check ledgers and full reports at every completed tick, with independently derived conservation totals at sampled checkpoints and at endpoint. Any unexplained imbalance, hidden injection, duplicate worker use, or ordinary-birth provenance failure blocks the gate irrespective of favorable demography.

For each world report:

- Population by site and age; ordinary births/deaths by cause; eligible pair counts, vacancies, kinship constraints and rejected births; extinction and first sustained decline time.
- **Actual replacement**, not just maturity: post-initial birth cohorts, their survival to productive adulthood, observed positive harvest, and actual subsequent ordinary parenthood. Identify complete-observation cohorts separately from right-censored late births. Report actual descendants of post-initial births, and whether founding individuals have aged out. Do not require every individual to reproduce in a capacity-limited population.
- Food, biomass, industrial material compartments, functioning equipment and usable service, energy, harvest, maintenance, birth/industry outflows and care coverage. Report total and site minima and rolling24-tick changes over the final120 ticks, not only a favorable pair of endpoints. Food accumulation must not conceal biomass collapse or finite material exhaustion.
- Replacement ratio and population trajectory over each of the final five24-tick windows, plus retained whole-run trajectory. Report failure fractions with exact binomial intervals across independent seeds; within-world ticks are not independent replicates.

**Proposed core operating-envelope pass:** all64 core worlds complete with exact invariants and no rescue; each has actual post-initial productive and reproductive cohorts; each maintains at least90% of initial population throughout the final120 ticks; births at least replace deaths over that final120-tick interval; and neither edible stock nor biomass has a negative fitted trend across final-window means accompanied by a lower final than initial final-window mean. Also require no loss of operational industrial capacity in core lossless conditions. Record site-specific failures rather than hiding them in totals. These are explicit conservative engineering acceptance criteria, not statistical proofs; parent may amend them only before execution.

The32-seed sample per core condition remains modest: even32/32 successes has a two-sided95% exact lower survival-probability bound only about0.89. Report that uncertainty, not “reliable indefinitely.” Sensitivities map the boundary; expected energy rejection or material loss does not fail accounting. A nearby ecological/buffer variation causing replacement failure means robustness is not established over that neighborhood: narrow the claimed envelope or propose a new mechanism/holdout, never discard the cell. A political comparison may use only a declared passed envelope, with remaining sensitivities and synthetic-care limits prominently carried forward.

**Stopping:** complete the frozen finite panel unless a correctness failure requires quarantine. No early stopping because outcomes favor an institution (none are being compared). Gate review must explicitly accept or reject the operating envelope. If failed, diagnose ecology before politics; do not proceed by calling it “good enough.”

## 3. Gate B: what the current governance model can actually test

The existing owner-franchise controller weights authorization by ownership and scores nutritional/reserve proxies. It is **not** an implemented maximizer of enforceable residual cash flow or capitalized asset value. Existing imitation by prior nutrition is not selection for owner returns. It can test its own allocation/authorization approximation after Gate A, with that name and limitation; it cannot test the full neocameralist incentive chain by relabeling its score.

First require a common valid physical controller, recipe capacities and access/authorization contract across all regimes. Circular-adapter resource plans are explicit external controller orders; old autonomous reserve/capital choices are replaced, not silently retained. The current orders are not endogenous regime-specific industrial planning. Any governance-to-plan policy must be implemented and validated explicitly before attributing its consequences to institutions.

Use adapter-aware analysis: the old `mineral_ledger` is replaced by a schema note plus per-site exact `circular_resources` ledgers. Do not blindly reuse old `_packed`/`validate_rows` analysis or substitute virgin-mineral counts for material conservation. Freeze new extractors and independently reconcile their fields against actual reports.

Minimum missing mechanism before a substantive Yarvin test:

- Reconciled net residual distributions, named owners and fractions, executive-private benefits, monitoring/removal costs and success, claim loss/inheritance/transfer, and explicit discounting. Every payment comes from a resource/cash balance; no double-counting treasury and owner funds.
- A declared currency/numeraire and exchange constraint if using money; otherwise clearly labeled in-kind residual claims. Do not treat food utility as market asset price.
- Continuation values derived from feasible physical transitions, or an explicitly approximate finite-horizon controller with terminal-value/horizon sensitivity. Never add capitalized sale value to the same full dividend stream twice.
- Feasible resident exit: information, movement costs, liquidity, dependants, portability, origin barriers, destination consent and finite vacancies. Log attempts and failures. Dead/departed equipment owners currently leave inaccessible assets; any estate/access change must be an explicit new transfer rule with conservation tests.
- Available extraction, service, investment, diversion and barrier actions; same feasible action set and information for matched competitors unless the institutional rule itself demonstrably changes them. Governance/monitoring/enforcement costs funded in actual resources; if decision time is idealized as zero, apply and disclose that idealization equally.

Unit controls must reproduce the conditional incentive boundary `g <= L + pC` for honesty versus deviation, including equality and reversal. Then verify that exit actually creates the continuation-value loss rather than injecting it as a regime bonus.

## 4. Minimum fair three-jurisdiction experiments (only after both approvals)

Use three simultaneous jurisdictions, common technology/ecology, matched initial resources, demography, kinship, capacity and information. Pair stochastic seeds; rotate institutional assignment over sites and initial people so geography and founder composition cannot select the winner. Apply the same passed ecological envelope, initial budgets and external shocks. No label-coded productivity, fertility, competence, honesty or guaranteed demand bonus.

### Required controls and comparison stages

1. **Actual status quo:** three copies of the frozen, passed ecology controller with its actual existing allocation/exit rules—not a deliberately inert or dysfunctional “neutral” straw man. Retain a same-controller, differently labeled triad: relabeling must leave trajectories unchanged under identical RNG ordering. Also compare duplicate institutions as neutral migrants/mutants to measure finite drift and site advantage.
2. **Governance comparison:** put the explicit residual-owner institution, resident-accountable institution and hereditary control in the three matched sites; separately run homogeneous triads and all site rotations. Hold action set and resource/information constraints fixed; vary the actual authorization, succession and objective mechanisms, not labels. Hereditary rule is distinct from the Yarvin proposal. Report ecological viability for each implemented policy as well as institutional metrics.
3. **Exit comparison:** paired open-exit and friction/capacity-limited cases with unchanged production. An open border without an admitting destination is not an effective outside option. Include realistic-in-model family movement costs and restricted vacancies; do not guarantee every mover a funded place. Separate voluntary exit barriers chosen by controllers from exogenously imposed barriers.
4. **Selection comparison, separately frozen:** choose one explicit institutional transmission rule before calculating “fitness.” A minimal synthetic copying assay: every24 ticks, an eligible jurisdiction may adopt a rival's rule with probability determined by a frozen function of that rival's trailing per-resident consumption minus measured adoption cost, with unchanged people/stocks. This tests selection under welfare-based imitation, **not** owner-profit selection. An alternative owner-return acquisition/fission law requires distinct funded rules and a separate panel. No free creation of jurisdictions, residents or capital. Report both rare introductions (one of three jurisdictions is a coarse1/3, not a rare limit) and reciprocal introductions; use larger jurisdiction-count families for genuine rarity claims.

### Mechanism success and failure cases must both be allowed

**Positive case:** long-lived credible residual claims, high information, funded effective removal, sufficient competing destination capacity and low moving costs. Test whether actual exploitation reduces demand/net residual value, whether an honest/service action wins the calculated private incentive comparison, and whether resident outcomes improve. The mechanism is permitted to work; do not handicap it by omitting its stated premises. A favorable result remains conditional on them.

**Checked failures:** short effective horizons or claim cancellation; poor detection/removal; costly family exit or closed/full destinations; profitable endogenous departure barriers; resource/monopoly rents that preserve owner returns despite resident harm; and coalition/cartel restrictions if implemented. Change one mechanism at a time against the favorable paired case. Verify the predicted incentive reversal in the implemented payoffs and transitions; a failure to reverse may reveal an alternative mechanism rather than justify hardcoded harm. Cartels are coalition challenges, not unilateral ESS tests.

Primary reporting must separate resident consumption/starvation, inequality, births/productive replacement, outsider/excluded-applicant welfare, migration attempts/successes, coercion, net owner distributions/value, executive diversion/removal, and adoption counts. No single composite “winner” unless its weights are preregistered and separately justified. Report unconditional extinct-world outcomes as well as explicitly labeled survival-conditioned outcomes.

## 5. Interpretation and blockers

Individual reproductive success, resident welfare, owner returns, executive utility and institutional transmission are different fitness/payoff levels. Improvement in one is not automatically improvement in another. A finite three-jurisdiction run can identify mechanisms and finite outcomes; it cannot establish an infinite-population ESS. For a declared larger-population family, invasion tests require a resident ecological background and an explicit transmission law. Finite drift/fixation and survival-conditioned distributions remain distinct from deterministic rare-mutant growth and ESS; indefinite closed-population stochastic extinction can coexist with useful finite-horizon comparison. No universal real-world proof or disproof follows from an uncalibrated ABM.

**Present blockers, with no bypass:** unrun holdout robustness gate; unresolved childcare scope; unverified report-only ancestry repair in the read evidence; missing explicit residual-value/exit/payoff mechanisms for the full Yarvin claim; unchosen validated institutional transmission law; and no authorization for new validation/comparison runs. A clear conditional mechanism result is a legitimate eventual deliverable. A universal verdict on Yarvin is not an identified estimand.

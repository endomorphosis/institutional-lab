# A testable stability claim for sovereign-corporation governance

Status: analytical specification, not a fitted model, completed simulation, or verdict on an ideology. Written 2026-10-30. Existing v12 source is unchanged.

## 1. Target and primary-source grounding

The target is **neocameralist sovereign-corporation governance**, not hereditary monarchy. In *Patchwork*, chapter 1 (13 November 2008), Yarvin/Moldbug proposes corporate jurisdictions whose shareholders control the coercive chain of command. His resident-protection mechanism is principally reputational and economic: mistreatment or preventing departure should destroy future demand and property value. Departure still requires an admitting destination. External security is initially assumed, rather than established. These are proposed mechanisms, not empirical findings. [Primary source](https://www.unqualified-reservations.org/2008/11/patchwork-positive-vision-part-1/), especially passages on property values, covenants, emigration, shareholder removal, and external security.

Chapter 2 (20 November 2008) specifies a Delegate replaceable by proprietors, shareholder control backed by cryptographic command, and a discounted-return objective. It expressly assumes competitive jurisdictions and easy relocation; it distinguishes financial from moral responsibility, and recognizes conflict between resident and nonresident shareholder interests. It does not establish that maximizing owner returns necessarily maximizes every resident's welfare. [Primary source](https://www.unqualified-reservations.org/2008/11/patchwork-2-profit-strategies-for-our/), especially the governance specification and principles of management.

**Steelman conditional hypothesis:** credible residual ownership and removal align the executive with long-run asset value; informed, feasible resident exit makes abusive policies reduce that value; competition then favors the resulting institutional package over specified alternatives. Each arrow is a separate empirical/theoretical claim. A failure of an omitted premise does not refute the conditional proposition, but does restrict its applicability. Conversely, assigning every favorable premise by construction cannot establish real-world superiority.

## 2. What the existing model actually supplies

Read set: v12 `docs/EMPIRICAL_REGIME_HYPOTHESES.md`, `docs/GOVERNANCE.md`, `docs/RECRUITMENT_RESULTS.md`, and governance/regime code (`governance.py`, `multilevel.py`, `strategic.py`).

- `governance.py` implements declared ballots and command/removal procedures. Perfect compliance with an approved replacement is a stated favorable assumption, not an observed security technology.
- `multilevel.StressWorld._govern` gives positive shareholdings franchise weights under `neo_monarchy`; policy scores combine current nutrition, family allocations and a discounted reserve/retention proxy. The code explicitly says this is not solved ROI. Owners can receive allocations, but capital valuation, enforceable residual claims and market pricing are not solved.
- Its executive diversion comparison uses a stipulated private loss formula; it does not derive loss from a priced claim on future net revenue.
- `_copy_institutions` copies higher prior nutrition at a cost; its docstring explicitly disclaims ESS selection. Institutional copying is not genetic inheritance or a capital-return replication process.
- `strategic.py` uses ownership-weighted authorization for `neo_monarchy`, a hereditary ruler for `hereditary`, and resident voting for the remaining rule. Supplied utility scores determine votes. The label itself is not a payoff.
- v12 recruitment ran 384 worlds for 120 ticks, not political invasions. Only four individual gate passes occurred and no condition passed more than one of eight replicates. This is not a validated persistent resident equilibrium.

Thus the existing full engine can stress its implemented **owner-franchise approximation**, not the complete neocameralist argument. Renaming a nutritional score as asset value would not close this gap.

## 3. Minimal explicit dynamic game

### Players, timing, and controls

Jurisdictions j have residents i, shareholders with recorded residual fractions, an executive, physical assets K_j, and a coercive organization. An institutional strategy is a rule mapping public history into policy choice, monitoring, removal, admissions and exit rules. It is not a human genotype.

At each tick:

1. Residents observe a noisy public signal and destinations' admission/capacity rules.
2. The authorized controller chooses service/investment a, extraction t, admission rules, and a possible departure barrier b. Security and monitoring consume actual resources.
3. Production, service and extraction determine residents' consumption and the jurisdiction's net distributable cash flow pi. The executive may divert resources.
4. Residents attempt feasible moves; destination acceptance, liquid resources, dependants, asset portability and capacity are checked. Failed attempts remain recorded.
5. Shareholders receive residual distributions. Signals trigger replacement attempts, with explicit success probability and cost. Assets, reputation and institutional strategies update.

Cash flow and resource transfers must reconcile: profit cannot be added to both shareholder wealth and the treasury without a corresponding liability/transfer. Welfare is separately measured for residents, emigrants, excluded applicants and affected outsiders.

### Values and exit

Owner value under strategy sigma is

`V_sigma(z) = E[sum_(t>=0) delta^t pi_t | z, sigma]`, with `0 <= delta < 1`,

or the corresponding Bellman value when bounded rewards make it well-defined. Expropriation, conquest and claim cancellation belong in transitions; they must not be silently omitted. Transferable sale value already capitalizes future flows: do not add it again to the same infinite dividend stream. A controller with fraction alpha of the residual claim has that exposure, not an assumed claim on all social benefits.

The [claim sale disclosure assay](CLAIM_SALE_DISCLOSURE.md) separates pricing
a future dividend from exposing the seller to the consequences of a hidden
action. An accurately priced pooled purchase does not necessarily discipline
the incumbent as if the asset were retained.

An informed resident i can move from j to k only if admission and capacity permit, portable resources cover the moving requirement, and departure is enforceably possible. Conditional on those constraints, a simple decision rule is

`U_i(k) - moving_cost_i(j,k) > U_i(j)`.

A nominal right is therefore insufficient. Barriers, destination exclusion and monopolized destinations can eliminate the relevant outside option. Treat barrier choice as endogenous where the sovereign can alter it; imposing permanent free exit tests only the free-exit subcase.

### Exact controller incentive condition

Compare service/honesty H with one deviation D at a fixed state. Let g be D's incremental immediate private benefit, L the expected discounted **private** continuation-value loss (including removal if applicable), and pC a separately counted expected immediate sanction. Then

`H is weakly optimal iff g <= L + pC`.

A useful special case is `L = delta * s * alpha * DeltaV`, where s is independent survival of the claim and DeltaV is the lost next-period residual value conditional on its survival. Avoid double-counting s if claim risk is already inside DeltaV. A hired nonowner's dismissal loss belongs in L even if alpha=0.

For a deliberately simplified reputational model with permanent loss ell per future period, observation/response probability eta, persistent claim survival probability s, and `delta*s < 1`,

`L = alpha * eta * ell * delta*s / (1-delta*s)`.

Hence a positive g is deterred precisely above the resulting threshold. This exact algebra is conditional on permanent loss, constant flows, specified response and no offsetting rents. It is not a parameter estimate or proof that exit creates ell.

**Failure cases within the game:** if pC=0 and alpha*eta*ell=0, every g>0 defeats this discipline mechanism; short effective horizons also shrink L. If blocking departure yields incremental current rent g_b greater than the discounted private value it destroys plus its enforceable cost, blocking is privately preferred. If monopoly/resource rents preserve profit despite resident harm, profit–welfare alignment fails even with impeccable shareholder control. Perfect control can eliminate executive theft without preventing owner-authorized exploitation.

**Success domain:** for every allowed unilateral deviation, private gain is strictly below total private continuation loss plus credible sanction; effective destination competition makes harmful extraction lower net private value after all costs; monitoring/removal remain feasible and funded. This establishes incentive compatibility of the specified policy profile, not yet evolutionary stability against institutional alternatives.

## 4. Institutional invasion and ESS: an additional layer

Choose and justify a transmission process first: institutional copying, jurisdiction fission, acquisition, or replacement. State which performance measure increases transmission, with an empirical observation model if making empirical claims. Owner profit, resident nutrition, biological descendants, and territorial conquest are different measures; none may be substituted silently.

For a restricted symmetric two-strategy, pairwise game let N be the precise neocameralist package, X an alternative and A(i,j) the **transmission payoff** when i meets j, derived from the specified dynamic game and transmission law. Against a population with X frequency epsilon,

`F_N(epsilon) = (1-epsilon) A(N,N) + epsilon A(N,X)`;
`F_X(epsilon) = (1-epsilon) A(X,N) + epsilon A(X,X)`.

N is ESS against X iff either:

1. `A(N,N) > A(X,N)`, or
2. equality holds and `A(N,X) > A(X,X)`.

This follows directly by subtracting the two expressions and inspecting all sufficiently small positive epsilon. If `A(X,N) > A(N,N)`, X invades. Equality in both comparisons is neutral, not strict ESS. An ESS claim requires checking the declared entire admissible mutant set, not just one convenient opponent. For non-pairwise ecological feedback use rare-mutant growth in the resident ecological state instead; do not apply this matrix criterion without that reduction.

Minimum challenge set: resident-accountable policy control with matched information/enforcement costs; hereditary succession as a separate comparison; opportunistic controller capture; an owner coalition raising exit barriers; lower-cost institutional imitation; cartelized jurisdictions; external predation. Multi-jurisdiction cartels are coalition deviations and require a stronger stability concept than standard unilateral ESS. A newcomer that cannot invade from rarity may still win at high frequency; reciprocal invasion panels are useful but do not prove global convergence.

No entries of A have been fabricated here. The present engine does not identify them as empirical payoffs.

## 5. Assumption ledger and falsification targets

| Assumption | Required implementation/observation | Conditional success / failure test |
|---|---|---|
| Controller follows owner objective | Explicit delegation and controller-private payoffs | Every deviation meets incentive inequality / profitable diversion exists |
| Residual claim is credible | Net distributions, claim survival, ownership transfers, asset valuation | Maintenance raises privately captured value / gains leak or claim disappears |
| Horizon is long | Separate discount, death, claim inheritance and sale | Capitalized losses dominate extraction / short horizon reverses inequality |
| Exit is effective | Costs, liquidity, information, dependants, capacity, admission, portability | Harm causes net revenue loss through feasible alternatives / residents remain captive |
| Barriers cannot profitably be captured | Explicit owner/controller barrier action and costs | Free exit survives deviations / restriction raises private value |
| Removal is credible | Detection, attempted removal, success, enforcement resources | Executive obeys or is replaced / retained coercive control defeats removal |
| Competition remains competitive | Entry, capacity, interjurisdiction ownership, cartel/conquest options | Rival offers constrain rents / collusion or predation dominates |
| Profit aligns with welfare | Separate resident and outsider outcome vector | Higher value improves declared outcomes / value rises while harm rises |
| Institutional selection favors value | Explicit copying/fission/replacement law | N's rare-mutant growth comparisons support it / X invades |
| Persistent ecological background exists | Recruitment, bounded capacity, extinction risk and viable resident state | Assay estimates selection in declared background / demographic collapse swamps selection |

The [interim escrow assay](INTERIM_ESCROW.md) isolates a related enforcement
measurement gap: identical final penalties can imply different private
incentives when early holds and financing affect the alternatives unequally.

None of these empirical assumptions is validated by a unit test or by an unfitted synthetic parameter sweep. All competing institutions receive the same resource constraints and available information unless a tested institutional mechanism explicitly changes them.

## 6. Minimal extension and finite full-engine stress test

1. Add an optional, separately versioned residual-value module: recorded net flows, ownership exposure, continuation-risk parameters, honest/deviation alternatives, and decomposed incentive margins. Start with the exact two-action model above; verify boundary/equality cases analytically and in tests. It is a mechanism model, not a simulation of whole societies.
2. For integration, derive continuation values from physical transitions or a transparently approximated planning horizon. Log approximation error and terminal-value sensitivity. Do not simply multiply existing nutrition scores by a new coefficient and declare ownership implemented.
3. Freeze all settings, seeds, comparisons, endpoint definitions and stopping rules before outcomes. Include favorable free-exit/credible-control conditions and matched adverse conditions. No parameter is a fitted human estimate unless supported by actual data.
4. Run the actual full-engine pipeline across the preregistered cells, reporting deaths, births, functional recruitment, failed exits, diverted resources, ownership cash flows, removal failures, coercion, welfare distributions and institutional copying separately. Keep all worlds, including extinct ones. A finite horizon is a computational endpoint, not proof of a limit.
5. Establish ecological viability separately. Only then seed rare institutional mutants, including neutral controls, across frequencies and population sizes. Report fixation/loss and survival-conditioned growth with denominator/censoring rules; survival conditioning selects histories and must be labeled. Freeze a separate follow-on design if the viability gate fails.
6. Distinguish finite exact drift/fixation analysis, deterministic large-population invasion analysis and quasi-stationary behavior. The simplified mechanism module can falsify its unconditional incentive claims; the full-engine approximation can falsify claims about that implementation. Neither settles every version of Yarvin's political theory.

## 7. Infinite time is not an arbitrarily long run

The companion `INFINITE_HORIZON_ANALYSIS.md` supplies the code-specific argument: under ideal conditionally fresh stochastic fertility draws, the 48 v12 closed recruitment configurations have bounded capacity and lifespan and uniformly positive probability of a sufficiently long no-birth interval. Consequently global extinction occurs almost surely. This uses a uniform block argument, not a claim that the entire program state space is finite, and is not a theorem about every deterministic pseudorandom seed.

That conclusion is a demographic property shared across these configurations, not an ESS ranking and not a disproof of neocameralism. It does not license claiming that every imaginable finite society must disappear. Taking population size to infinity first needs a specified model family; it is not addressed by fixed-capacity extinction. Quasi-stationary survival-conditioned comparisons and finite-time invasion tests remain distinct estimands.

**Current defensible conclusion:** the requested broad infinite-generation ESS verdict is not identified. The next rigorous deliverables are an exact conditional discipline test, explicit institutional transmission/invasion rules, an ecological-limit analysis, and an honestly bounded full-engine stress experiment. Success in one does not substitute for success in the others.

For the distinct hereditary comparator, see the
[historical succession-deposition benchmark](../empirical/succession/DEPOSITION_TARGET.md).
It constrains what a descriptive historical comparison would measure, not the
effectiveness of shareholder removal or resident exit in neocameralism.

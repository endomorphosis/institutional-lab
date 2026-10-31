# Integrated toy-society accounting review

Baseline inspected: `institutional_lab_monorepo` commit `6930819`; static source review only. No historical experiments rerun, no network/authentication, no engine changes. This is a design contract for a **new opt-in class**, not permission to remove legacy guards. Inherited behavioral traits are hypothetical toy mechanisms; arbitrary identity tags are not empirical ethnic genetics.

## Immediate conclusions

1. Physical accounting is substantially reusable; the institutional revenue, demographic-grant, admission and authority contracts are not general-purpose yet.
2. `InstitutionalMechanismWorld._initialize_mechanisms` explicitly excludes conflict/resistance/social genetics, variable cooperation, non-four-unit reproduction, endowments, bond expenses/reserves and multiple partners (institutional_mechanisms.py:78–93). Those exclusions protect real invariants. Preserve this class and disabled factories exactly.
3. `operating_budgets` are **signed physical-surplus allowances, not cash, corporate profit or bank ownership**. Current all-cooperative public harvest makes a narrow accounting interpretation possible. Private harvest, loot, private political spending and claims require distinguishing production, ownership, financing and transfers.
4. Authority is duplicated: resistance changes `societies[si]['controller']` and consults legacy `holdings`, whereas finance pays `executives[gi]` and uses `ClaimBook`. Sharing a Person table does not make these institutions integrated.
5. Inner birth hooks currently settle, migrate and reconcile before outer resistance finishes. Final personal-flow reconciliation and observations must cover every phase, not merely the reproductive kernel.

## Source map and assumptions to replace only in new path

| Source/hook | Existing contract | Required integrated treatment |
|---|---|---|
| institutional_mechanisms.py `_initialize_mechanisms`, `_govern` | One site per jurisdiction; fixed cooperation; legacy copying/exit/monitoring disabled; meal-shortfall transfers replace old governance | Retain one-site scope initially or explicitly map sites to jurisdictions everywhere. Select one governance/allocation pathway; do not execute legacy taxation/allocation and new allocation twice. |
| `_log_harvest_flows`, `_accrue_resource_surplus` (269–274,455–491) | Private receipt logger exists, but surplus rejects private harvest. Costs only meals, reproduction, industry, governance; asserts complete outflow coverage | Add owner-at-harvest, public/private amount, effort, payer, issuer and phase fields to canonical events. All sinks including conflict, monitoring, bond/reserve, resistance and movement must be classified. Do not infer ownership later from mutable `last_cooperated`. |
| `_allocate_birth_allowances`, `_after_births` (330–348,438–452) | Grants fill each parent to two; reconciliation always debits two per parent; unused grants remain private | Quote exact parent-specific birth charges and endowments. Shared parents need sequential reservation/commit, not independent pair grants against the same food. Record retained grants as transfers, never consumed birth costs. |
| claims_finance.py `FinanceMixin` | Four initial quarter slots/site; arbitrary exact fractions supported by ClaimBook; stipend/diversion/rebate precede full denominator-block payout; dormant food escrow separate | Preserve exact slot identities and escrow; decide what issuer income and costs authorize distribution under variable cooperation. Separate current officeholder authority from ownership. No dividends from merely private harvest or loot. |
| household_migration.py `admission_quote` (102 onward, especially 247–287) | Conditional continued cooperative harvest; four future machines; zero separate operate labor/food; public equipment; `4 * birth_slots`; one-tick horizon | New quote must use actual technology/controller and current feasible work set, exact demographic obligations, private/public revenue split and declared uncertainty. Old quote must retain unsupported-recipe rejections. A forecast is not present liquidity or guaranteed admission sustainability. |
| circular_recruitment.py `_quote_tick`, `_eligible`, `_allocate_service` | Whole adult shifts; aggregate all-site food/worker preflight; private payer retains two units; owner authorization; funded finite machine service | Reuse atomic preflight, extend shared labor reservations to conflict/security/organization if those activities take time. Distinguish private-source declaration from an explicit consent policy if endogenous choices are introduced. |
| conflict.py `_kill`, `_raid`, `step` | Conflict before production; raid participants/defenders displaced; victim food transfers; combat estate goes to bank | Add canonical personal and treasury entries for fees, loot, fines and combat estates. Dead/displaced workers cannot satisfy the opening plan. Combat death must reach every demographic/trait ledger exactly once. |
| resistance.py `_elites`, `_replacement`, `step` | Elites from legacy holdings; controller distinct; political phase after inherited step; private wages/concessions/fines; transition uses treasury/private funds | Adapt ownership to explicit claim/asset rights, unify or explicitly separate offices, and record all political postings. Existing resistance has no work displacement: retaining that is a declared zero-time assumption, not funded labor realism. |

### Important ordering hazards

The reproductive kernel increments the tick, plans resources, harvests, allocates meals, consumes/ages/dies, then reproduces. Conflict wraps it with pre-production contests; resistance wraps the completed inherited step with political transfers and replacement. Institutional `_after_births` presently performs surplus accrual, settlement, migration, observations and personal reconciliation **inside** that kernel. Under integration:

- Initialize the whole-tick ledger before combat; capture combat fees and estates, not just post-care deaths.
- Reconcile at explicit phase boundaries and again after the outermost political phase. An observation must state opening role, closing role and receipt phase, rather than treating a changed office as the old one all tick.
- State whether political transfers occur before or after settlement. Either can be a model choice, but costs cannot silently escape the dividend ceiling by happening later. If politics follows payout, it must use remaining actual assets and be charged to the appropriate next allowance or previously reserved obligation; not retroactively rewrite receipts.
- Every newborn gets all enabled state records before a later phase accesses identity, social/reproductive traits or political culture. Every death receives one event per ledger, including combat.
- Financed audit removal is actor-bound: a pending removal for A must not remove revolutionary successor B merely because its due tick arrived. Current `_apply_executive_transitions` treats any overdue entry as `due` independent of current incumbent identity. This is harmless only under the bounded old transition model.

## Exact invariants

### Units and cash

There is no independent money layer in these files: treasury `bank`, wages, dividends, taxes, fees and escrow are integer **food**. Use food-denominated terms. An allowance and a claim fraction are not assets. If a later model adds cash, use a separate integer/rational currency ledger: `sum(cash_close) = sum(cash_open) + explicit_issue - explicit_retirement`; every payment has equal debit/credit; debt issuance records both asset and liability; cash purchase never itself creates food. Do not introduce cash by relabeling food.

### Food and biomass

Let `F = sum(person food) + sum(treasury food) + sum(claim escrow) + any explicit food transit/reservation accounts`, counting each physical unit once. Dead personal balances must be zero after estate transfer. At each phase and full tick:

`F_close = F_open + gross_harvest + explicit_external_food_in - sum(real_food_sinks) - explicit_external_food_out`.

Gross harvest includes effort food before its consumption. Sinks include effort, meals, reproduction cost, bond maintenance, resource processing, governance, monitoring, conflict fees, political organization/repression/transition, migration and any newly declared loss. Theft, aid, fines, concessions, wages, dividends, grants, endowments, estates and escrow allocations/releases are transfers, **not sinks or production**.

`B_close = B_open + regrowth - gross_harvest` for biomass absent explicit destruction/import. Thus `(F+B)_close = (F+B)_open + regrowth + external_inputs - sinks - external_outputs`. Newborn endowment transfers cancel within F; reproduction consumption does not. Record payer/site at event time, not after migration.

For every person/account `balance_close = balance_open + sum(credits) - sum(debits)`; all physical food balances are nonnegative integers. Two views of one event (world event and personal-flow wrapper) must not count as two receipts. Every event has a unique ID and balanced account legs or an explicit source/sink.

### Distribution authorization and ownership

Maintain separately: (a) actual treasury liquidity, (b) restricted reserves/escrow, (c) signed resource-surplus diagnostic, and (d) chosen distributable issuer allowance. For the new path choose and name the revenue contract; a conservative default is issuer-owned realized production/tax receipts less explicit issuer charges, with opening capital, estates and internal transfers excluded from operating revenue. Private production is not issuer revenue without a recorded lawful/stipulated tax transfer. A private political fine received by an executive is not public operating profit.

If preserving the old net-physical-surplus cap as an additional conservative constraint, charge all scoped sinks to it and call it physical surplus, never profit. Avoid subtracting the same food sink once as a consumption charge and again as financing. Negative carry-forward remains signed; do not clamp it away to permit later payout.

For each payout commit: `paid + escrowed <= min(max(0, actual_unrestricted_bank - required_reserve), max(0, distributable_allowance))`. Bank debit equals paid plus escrowed plus other actual settlement transfers; allowance reduction equals the declared allocations exactly once. Rounding remainder stays uncommitted bank food and is not debt. Escrow release is not a second allowance withdrawal.

For each issuer: fixed slot IDs/fractions/founders; fractions sum exactly to one; `escrow_close = escrow_open + allocations - releases`. Beneficiary change does not multiply fractions or food. Shared heirs can hold several slots; slots do not merge. Rebellion/office change is not automatically claim confiscation. Residence change is not issuer change. Equipment access/ownership is distinct from residual claims and legacy holdings.

### Material, energy, equipment

At each site without explicit intersite material movement:

`virgin + extracted + refined + scrap + dispersed + inaccessible + sum(equipment.mass) = initial_mass`.

All quantities use exact Fractions; no float tolerance to hide leakage. If war destroys machines, move full mass to declared scrap/dispersed/inaccessible stocks; do not delete it. Looted equipment needs paired origin/destination postings and unique stable identity; if not implemented, conflict must not move it. Ownership change alone changes no mass. Expired equipment retains mass and delivers no service. Claims confer no implicit machine-operating authorization.

`initial_energy + cumulative_delivered = storage + available_energy + cumulative_used + cumulative_spill`; `heat_rejected = cumulative_used`. Added military/governance energy uses extend the same ledger or an explicitly separate bounded supply, not free energy. Today governance declares zero direct energy/material: that is a transparent toy recipe, not evidence of real zero costs.

### Labor, service, authority, demographic state

Each capable living adult owns at most one whole productive shift per tick. Industrial/care/governance/harvest assignments and any declared combat/security/organization shifts must be mutually exclusive. Fractions of recipe labor cannot create an extra reusable adult shift: reserve ceil labor and report unused capacity. Incapacity, death and displacement invalidate availability before commit. No future maturation, forecast worker or newborn provides current labor. Finite allocated machine service cannot exceed paid service or per-worker limits.

Each pair has distinct ordered parents, kin/consent/role eligibility and degree within each parent's limit. Birth transaction atomically checks current capacity, interval, exact food costs, endowment and relevant reservations. Population and each toy inherited-locus count reconcile from initial population plus births/mutations/interventions minus deaths; migration cancels globally, changes site attribution only. Ethnic/tag identity and learned ideology/culture remain separate variables from hypothetical inherited loci. Office authorization references `(office, actor, effective phase/term)`; replacing an actor does not transfer their previously announced diversion, consent or removal obligation.

## Adversarial cross-layer acceptance tests (new class only)

All tests should assert exact event/account equality and determinism, not just that `step()` finishes. Retain existing legacy-rejection and disabled-path equality tests.

1. **Theft + dividends.** Give one private harvester food and another person a quarter slot; force successful theft, failed theft with fine, and a nonzero theft fee in separate fixtures. Loot/fine must net zero globally, fee must be one sink, private harvest must not inflate issuer revenue, stolen assets must not become a second production receipt. Pay only an actually funded denominator block. Include dormant-slot escrow and subsequent heir release; copied personal-flow rows must not double objectives.
2. **War + admission.** Quote a destination that is feasible with exactly its available adults, then kill/displace one industrial or governance worker and drain private assets via raid. Old quote must not commit; revalidate against post-conflict state. No food/energy debit on failed admission. An admitted household may still face next-tick uncertain war: report the quote as conditional rather than guarantee. Include a combat-dead guardian, a newborn dependent, a successor claimant abroad and both sides raiding.
3. **Rebellion + claims/executive identity.** A announces diversion; audit schedules A's removal; rebellion installs B before execution. A's action cannot authorize B's diversion, pending removal cannot evict B, and stipends follow the specified effective office term. Claims and escrow remain conserved despite regime change. Test death of A, no living successor, later heir, shared heir across issuers, and failed/unfunded transition: failed replacement must leave authority and all balances unchanged.
4. **Birth cost + polygyny/endowment.** One parent participates in two eligible bonds with only enough assets for one birth; use nonzero bond maintenance and unequal investment endowments. Each actual charge posts once, shared-parent budget cannot be spent twice, child receives exactly sum of parent endowments, and only reproduction/bond consumption reduces global F. Force first success/second failure and reverse order; recheck intervals dynamically. Unused grant disposition is explicit; no phantom debit=2 or newborn receipt omission. Test non-four even costs; reject odd costs unless a documented exact payer split is implemented (legacy uses integer division).
5. **Migration + ethnic/ideological bias.** Two otherwise identical households differ only in arbitrary tag or learned ideology. With biases disabled and controlled randomness, physical feasibility/charges must match. With a declared bias enabled, only intended decision/expectation terms differ and event records show the reason; there is no productivity/genetic inference. Migrating owners retain issuer claims, cannot carry public machinery, and do not transfer executive authority. Competing households cannot consume the same admission capacity; frozen scores may be reused, physical resources must be rechecked after each commit. Unique dependent custody and no forced second-parent migration remain explicit.
6. **Resource exhaustion + institutional expenses.** Zero virgin input, nearly all material dispersed/inaccessible, no usable equipment, exhausted biomass, zero bank and low energy. Require industry, governance, guards and exit enforcement. Reject infeasible atomic plans without partial charges; no governance receipt, dividend settlement, claimed effective audit/barrier, fabricated service or anticipated-harvest borrowing. Then separately fund governance but not machines, and machines but not governance: test the policy's declared all-or-nothing versus decomposed plan semantics. Decompose fees, transfers and lost harvest opportunity; do not invent an opportunity-cost food sink.
7. **Phase-boundary reconciliation.** Force combat fee/death before harvest, birth/endowment, settlement/migration and political wage/fine after the kernel in one tick. Verify every person (including dead/newborn/migrant) and treasury reconciles at the final boundary; all trait ledgers match, event ticks/phases are correct, and observed consumption/stock change includes late politics exactly once.
8. **Rollback and replay.** Duplicate worker across care, defense and industry; stale dead authorizer; duplicate settlement; invalid action at the last site; two payouts against same escrow. Each must reject before any dependent mutation (including RNG where quote purity is promised). Replaying identical initial state/seed/actions gives identical exact receipts; enabling an unrelated read-only report consumes no draws.

## Completion gate

Do not call the new class integrated merely because all switches are accepted. Require the six requested cross-layer scenarios plus phase/rollback tests, exact final stock/flow checks, documented authority and revenue contracts, and unchanged legacy factory behavior. This review establishes design risks and required evidence; it does not certify new code or behavioral calibration.

# v0.6 strategic societies: exact mechanism specification

`institutional_lab.strategic` adds `StrategicConfig`, `StrategicWorld` and `run`
to the unchanged v0.5 `ConflictWorld`. This is a **bounded synthetic mechanism
model**, not a calibrated society simulator, optimal RL policy or equilibrium.
No Puffer training is needed for these explicit decision rules.

```python
from institutional_lab.strategic import StrategicConfig, run
result = run(7, StrategicConfig(environment='constrained', horizon=30, trace=True))
assert result['ledger']['balance'] == 0
```

## What is actually different

- Capable groups consider work versus a raid every tick, with foregone production,
  noisy outcome forecasts, casualty preferences and treaty obligations priced.
- Residents, owners or a hereditary controller actually vote on proposals. An
  institutional approval does **not** imply consent by all taxpayers or soldiers.
- Food-funded guards, finite bilateral agreements, collateral forfeiture and
  unsecured intertemporal food credit have explicit accounts and event records.
- Experience changes attack expectations and perceived threat; bounded cultural
  imitation copies one learned assessment from a better-fed group.
- Ideology has declared preference content, distinct from matching an identity.
  No ancestry, allele or institutional name grants combat/productivity bonuses.

These changes close particular missing mechanisms, not every realism gap. The
old fixed theft opportunity process, centralized reputation and ecological life
cycle remain. There is no market-clearing trade, geography, technology, conquest,
professional military, conscription or realistic kinship/legal organization.

## Compatibility and tick order

`strategic_enabled=False` or `conflict_enabled=False` executes the inherited hooks
without strategic draws or flows. Disabled runs retain exact v0.5 initial hashes,
people, identities, demography, alleles, resources, events and trajectories under
matching inherited settings. New report metadata is not a claim of byte-identical
whole JSON, but the inherited ledger remains exactly equal when disabled.

An enabled tick is:

1. Transfer deceased owners' shares using the inherited estate rule; return
   expired treaty deposits; repay/default old loans and consider new loans.
2. Consider bilateral treaty proposals; then consider and fund one-tick defense.
3. Run inherited interpersonal aid, signaling, verification and theft.
4. Consider group raids. Authorized, willing parties pay and resolve the contest;
   work displacement, loot and casualties follow the unchanged v0.5 engine.
5. Run inherited renewal, production, governance, meals, deaths, births,
   biological inheritance, cultural learning, migration and institutional copying.
6. Synchronize social identities and update strategic experience/threat/copying.

The inherited `raid_probability` and `raid_probability_by_society` are **inactive**
when strategic choice is enabled. They still operate in the legacy engine and the
disabled control. `raids_enabled=False`, `defense_investment=0`, interpersonal
flags and explicit harvest participation interventions retain their meanings.

## Work forecasting and incentives

`expected_work_components(person)` returns expected **private** and **public** net
harvest. It never reads the person's hidden allele. A neutral 0.5 allele prior and
observable cultural rule generate a cooperation forecast; known last-tick public
contribution is blended with that prior. Local anticipated demand is rationed
proportionally against current biomass plus the next regrowth. The one-unit
production effort and participation intervention are deducted. This approximation
is not the inherited random-order allocator's exact conditional expectation.

For a proposed party, `forecast_raid` reports:

- `work_cost`: opportunity weight × all expected forgone net output;
- `private_work_costs`: each soldier's expected private component;
- `public_work_cost`: the party's expected forgone public component.

**A cooperative worker is not treated as personally receiving the whole public
output.** Each soldier loses their own private production. Every resident,
including noncombatants, prices an equal share of the party's forgone public
production. Nonresident owners receive no automatic claim. This uniform shadow
claim is a declared forecasting approximation and can differ from the later
owner/contributor/universal institutional allocation; it is not an optimized
forecast or a new right to treasury funds.

Let `p` be perceived success probability, `L` perceived loot, `n` party size, `c`
the actual fee, `W` weighted forgone total production and `B` the aggressor's
active treaty deposit. Let `q` be casualty probability, `a` casualty aversion.
The reported perceived material margin is:

```
p * L - c - q * (1 - .75*p) * n * a - W - B
```

A subjective uncertainty penalty is subtracted and an experience-derived loot
prediction bias added to obtain `decision_net`. Casualty valuations are utility
costs, **not food outflows**. Neither this score nor observed positive loot is
net lifetime welfare.

For each voter, the utility adds:

- soldier-only expected equal loot share, less the actual sequential private fee
  share, their private production opportunity, and their share of perceived
  casualties/uncertainty/bias;
- resident-only negative uniform claim on forgone public output and forfeited
  bond;
- doctrine solidarity × `decision_net / resident_count`;
- doctrine raid value, less doctrine promise cost if attacking a pact partner.

Solidarity intentionally values group welfare separately from own food. Private
loot goes to soldiers, not owners or the treasury. Existing v0.5 raid fees are
paid from the party's surplus in party order, so fee incidence is not necessarily
equal. These explicit principal-agent differences affect authorization.

For each group, capable adults are ordered by lower foregone total production,
then greater food and ID; at most `raid_party_size` are considered. The target
with highest summed party utility is proposed. It must pass the institutional
vote **and every selected soldier must have positive utility**. Refusal selects
work; there is no conscription. This bounded search does not optimize over all
party subsets, target coalitions or future retaliation paths.

## Uncertainty and learning

Physical attack success remains inherited attacker count divided by attacker
plus defender/paid-guard strength. The planning signal perturbs that current
probability by uniform noise in `[-intelligence_noise,+intelligence_noise]` and
clips to `[0,1]`. Loot is independently multiplicatively perturbed and capped.
The information RNG is separate from the physical conflict RNG. Perfect and
noisy information consume the same number of information draws; outcome streams
can still diverge once decisions change. `forecast_raid(..., observe=False)` is
a pure deterministic diagnostic, not a draw of the future combat outcome.

If learning is enabled, group experience pools successes and failures across
opponents. Perceived success is a weighted blend of the current signal (weight 2)
and a Beta(1,1)-smoothed empirical proportion (weight observed combat count).
The uncertainty penalty is:

```
uncertainty_aversion * L * sqrt(p*(1-p)/(observed_count+2))
```

This is a subjective risk rule, not a confidence interval or deterministic error
bound. A bounded exponentially smoothed loot-prediction error modifies future
choice utility. It does not learn an unobserved work counterfactual or overwrite
alleles. Each group's perceived chance of being attacked starts at .25 and moves
by `policy_learning_rate` toward whether it was attacked this tick. This binary
threat measure does not estimate the number of attacks in a multi-attacker tick.

With probability `policy_cultural_learning`, an inhabited adult group copies
half the learned loot-error bias of a currently better-fed adult group. Scores
exclude age-zero newborns who have not had a first meal; all models come from a
pre-copy snapshot. This is limited cultural imitation, not genetic selection,
policy-gradient training, optimal strategy discovery or an ESS certificate.

## Institutions and funded defense

The same proposal scores and available actions are presented under every regime:

| Current procedure | Franchise and weight |
|---|---|
| `resident_vote` | One vote per living adult resident |
| `neo_monarchy` | Living adult holders of that society's shares, including emigrant owners; weight is shares |
| `hereditary` | The current living adult resident controller alone; inherited succession supplies replacements |

Positive utility is a yes; **strictly more than half total weight** is needed.
A tie or empty electorate rejects. `institutional_authorization=False` bypasses
this vote only, not funding constraints, physical costs or soldier consent.

A defense proposal buys `defense_investment` units per capable adult, or zero.
The benefit forecast is one tick's perceived threat times reduced loss probability
and the loot cap plus casualty loss difference. Guard services last one tick, so
`security_horizon` does **not** multiply their service. This deliberately limited
all-or-none budget menu is not optimized army procurement. More defense need not
be affordable or authorized, and default activation can be weak.

Funding is treasury first, then a rotating equal-unit levy on adult residents'
private surplus above a two-food meal reserve. The full plan is checked before
any debit. **This is a compulsory authorized levy, not unanimous donor consent.**
Residents without owner votes may pay; a hereditary ruler may tax dissenters.
Paid guards affect both group raid defense and personal theft defense. All
amounts leave actual food and enter the `conflict_defense` outflow.

Public treasuries and collateral are not raid loot. Only residents' private food
is plunderable, exactly as in v0.5. This storage-protection asymmetry is a serious
qualification for regime comparisons, not evidence of real public-store safety.

## Nonaggression agreements

`treaty_mode` is `none`, `cheap_talk` or `escrow`. Each society pair can have at
most one active pact. Both institutions evaluate a finite-duration proposal;
either can refuse. A proposal estimates protection using perceived threat,
`min(security_horizon, treaty_duration)`, a bounded heuristic for credibility,
and the partner's stated promise preferences plus bond size. It subtracts
aggressive option value, negotiation cost and lockup burden. This is a hypothesis
about perceived credibility, not proof the partner will comply.

In escrow mode each society posts `treaty_bond`; in cheap-talk mode the bond is
zero. Both pay `treaty_negotiation_cost` only if both approve and can afford the
entire plan. The fee is consumed food. Deposits remain physical inventory but are
unavailable for meals or military expenditure; `escrow_opportunity_cost` values
that temporary unavailability. Rejected proposals strand no deposit.

A pact signed on tick `t` covers ticks `t ... t+duration-1`. At tick `t+duration`
each deposit is returned to its society treasury exactly once. An authorized,
voluntary raid can instead **breach** the pact; there is no hard peace lock. The
aggressor's bond is forfeited to the victim treasury and the victim's own deposit
is refunded there. All collateral transfers are exact. Expiry/forfeiture returns
to treasuries, not necessarily to the individual taxpayers who funded deposits.

The credible enforcement mechanism is an **assumed trusted, incorruptible external
custodian** of the already-posted food. Its technology/politics are not explained.
Escrow prevents neither private theft nor conflict with a different society.
Cheap talk has normative promise preferences and negotiation costs, but no
collateral deterrent. No theorem says either form must be adopted or preserve
peace.

## Food credit, not wealth from same-good swapping

Adults with less than two food and no active loan can seek a loan from an adult
with food above `credit_reserve`. Loan size is bounded by `credit_amount`, the
borrower's missing meal and the lender's available surplus. A lender's declared
utility is expected repayment (shared reputation × amount), minus principal,
plus solidarity × four times nutrition relief. Only a positive offer is made;
borrower acceptance is **assumed** from the immediate meal and surplus-only
repayment rule, not negotiated through a separate bargaining policy.

Principal is transferred existing food. A debt claim is recorded but is **not**
added to inventory. Later ticks automatically repay from borrower food above
two, including partial repayment. At `credit_duration` or borrower death,
remaining claims are written off without removing food again. Full repayment
improves the shared reputation; default lowers it and temporarily blocks new
loans. Because repayment is automatic, this models an affordability/poverty-stigma
coupling, not inferred dishonesty or strategic default. A dead lender's repayments
go to its recorded lending-society treasury; there is no full inheritance market
for claims. Living lenders retain claims after migration.

Credit can smooth consumption, expose lenders to default and change later
production or survival. It creates no immediate physical wealth and need not
improve aggregate outcomes. Existing altruistic aid remains separate.

## Accounting, output and limits

Reports retain inherited conflict/demographic outputs and add `strategic_metrics`,
`strategic_events`, `conflict_policy`, `treaties`, `credits`, and active-only ledger
diagnostics. In active reports `legacy_v05_limits` preserves the old caveats
without presenting overridden v0.5 mechanisms as current rules.

The checker runs during every inherited and strategic tick. It requires:

```
initial biomass+food + actual renewable input
    = current biomass + private food + treasuries + escrow + all consumed outflows
posted collateral = outstanding escrow + returned collateral + forfeited collateral
credit principal issued = outstanding claims + repaid principal + default writeoffs
```

Per-loan principal identities, finite policy values, nonnegative stores,
demographic identities, allele events, capacity and inherited shares are also
checked. Debt is a financial claim, not an additional physical stock.

`forecast_work_cost` and `forecast_uncertainty_cost` sum selected proposals'
forecasts, including rejected proposals; they are **not** paid outflows or realized
welfare losses. `policy_updates` counts combat experience updates, not every
threat EMA. `policy_copies` can count copying a zero bias. No activation counter
alone proves a beneficial or important effect. See the frozen experiment protocol,
recorded results, independent validation and conditional formalization alongside
this specification.

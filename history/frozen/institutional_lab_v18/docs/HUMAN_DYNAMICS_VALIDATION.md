# Human dynamics: evidence and validation agenda (v0.6)

## What “closer” means here

The strategic extension replaces several restrictive decision assumptions with
explicit, inspectable mechanisms: opportunity costs, imperfect assessments,
institutional authorization, costly defense, bilateral commitments and adaptive
policies. That improves **mechanism coverage**, not demonstrated predictive
accuracy. The model has not been fitted to a human population or validated on
held-out historical events. Its numerical coefficients remain synthetic.

Keep four evidence levels separate:

1. **Implementation validity:** a rule executes as documented, balances its ledgers,
   and is reproducible. Unit tests can establish limited versions of this.
2. **Internal mechanism validity:** a controlled intervention changes an outcome
   through the intended pathway within this model. Ablations and event inspection
   can test this, including negative findings.
3. **Qualitative empirical concordance:** a declared pattern resembles a measured
   pattern in a specified population or experiment. This needs actual observations,
   a mapping to model outputs, and competing explanations. A literature-motivated
   mechanism is not already a reproduced stylized fact; a qualitative match alone
   does not validate political forecasts.
4. **Quantitative out-of-sample validity:** the model predicts relevant human
   behavior beyond data used to construct or calibrate it. Neither a passing test
   suite nor plausible trajectories establish this. Calibration and this stronger
   empirical test remain future work.

## Primary sources and falsifiable targets

The following are research motivations, **not fitted parameter values**. The
mechanism tests in the right column are our proposed design inferences. Some are
future empirical work, not claims that v0.6 reproduces the cited study.

| Research basis | Testable target and boundary |
|---|---|
| Grossman and Kim (1995) model competing productive, offensive and defensive uses of resources, with nonaggressive equilibria possible. [Original article](https://www.journals.uchicago.edu/doi/10.1086/601453). | Hold target stocks, combat strength and mortality risk fixed; raise the attack party's feasible peaceful return. The estimated raid margin should fall. Separately test whether paid defense reduces risk enough to justify its resource cost. Their equilibrium analysis does not make this simulator an equilibrium model. |
| Fearon (1995) analyzes costly fighting in the presence of potential bargains, private information with incentives to misrepresent, and commitment problems. [Original article](https://www.cambridge.org/core/journals/international-organization/article/abs/rationalist-explanations-for-war/E3B716A4034C11ECF8CE8732BC2F80DD). | Separate noisy assessments, bargaining availability, commitment enforcement and leadership incentives. A nonaggression offer must be rejectable and breachable. Mere measurement error is not strategic deception; a deposit contract is not a solution to every commitment problem or a territorial bargaining model. |
| Ostrom, Walker and Gardner (1992) experimentally distinguish communication, sanctioning and their combination in common-pool settings. [Original article](https://www.cambridge.org/core/journals/american-political-science-review/article/covenants-with-and-without-a-sword-selfgovernance-is-possible/2191864CCB589D4B3528090CB596C254). | Compare no agreement, costless commitments, funded deposits and enforcement, rather than treating all as “trust.” Test rejection, temptation to breach, third-party attacks and exhaustion of reserves. These laboratory common-pool results are not evidence that this particular interstate agreement rule is realistic. |
| Camerer and Ho (1999) develop experience-weighted attraction learning and evaluate predictions on held-out experimental observations. [Author-repository article](https://authors.library.caltech.edu/records/kgnbx-e2z22). | Compare frozen policies, reinforcement, imitation and exploration; retain policy histories, realized rewards and rejected choices. Evaluate unseen seeds and parameter cells after development. This motivates learning comparisons, not a claim that a simple food-based copying rule implements EWA, human cognition, Nash equilibrium or an ESS. |
| UN World Population Prospects 2024 explicitly estimates age-specific fertility, mortality and migration. [Official methodology](https://population.un.org/wpp/assets/Files/WPP2024_Methodology.pdf). | Before demographic calibration, choose a population, calendar period, age/time unit and observation model. Compare age structure, age-specific births/deaths and migration separately. Total population growth alone can hide compensating fertility and mortality errors. Current toy births and age cutoffs are not UN estimates. |
| UCDP distinguishes organized-violence categories, direct battle deaths and inclusion thresholds. [Official definitions](https://www.uu.se/en/department/peace-and-conflict-research/research/ucdp/ucdp-definitions) and [battle-deaths codebook, version 25.1](https://ucdp.uu.se/downloads/brd/ucdp-brd-codebook-251.pdf). | Do not compare every model raid with a recorded war. First define the unit (event, dyad, polity-year), actor categories, annual exposure and threshold. Model starvation and direct combat deaths require different observation mappings. No such calibration has been performed here. |

Sources were checked on 2026-10-29. The dated data references above are explicit
versions, not claims to be the latest release. No empirical dataset was imported
or fitted as part of this revision.

## Minimum internal audit before interpreting strategic outcomes

### Information and randomization

- Record the information used at decision time separately from the actual state
  used to resolve the action. An inaccurate estimate must not secretly change the
  physical success function or grant the chooser knowledge of the eventual draw.
- An “accurate information” treatment is an oracle control, not a claim that human
  actors normally observe all private food, willingness or capabilities.
  In v0.6, zero `intelligence_noise` makes the current signal exact, but learned
  beliefs can still disagree with it because pooled past outcomes are blended in.
  Thus noise-free signals alone are not a perfect-belief or full-information
  equilibrium treatment.
- Distinguish uncertainty about the world, random choice/exploration, and random
  battle resolution. Changing information accuracy should not change unrelated
  draw consumption before any behavior changes. If streams are not event-keyed,
  disclose that same seeds match initial conditions, not entire shock histories.
- Observation costs, clipped estimates and the accuracy of the assumed model can
  each affect outcomes. Zero-mean input noise does not guarantee unbiased choices
  after clipping and selective action. Do not impose “more noise means more war.”

### Decision rights, consent and distribution

- Audit who votes, whose votes carry weight, who pays, who fights, who receives
  loot, and who bears civilian losses. Owner voting is not resident consent;
  ruler authorization is not combatant consent. A perfectly executed order still
  assumes away refusal, desertion, coercive capacity and command failures.
- Separate expected private gain of the party/controller/franchise from expected
  public gain and resident welfare. Production sent to the bank is not necessarily
  private income. A party's low private opportunity cost may coexist with a large
  lost public contribution. State which quantity a heuristic values.
  v0.6 now separates foregone private and public harvest: each soldier loses its
  private component, while resident utilities share the public loss equally.
  That equal-resident shadow claim is a declared expectation, not knowledge of
  the allocator's eventual distribution or a claim of equal realized benefits.
- Public defense must debit actual public reserves. An approval with insufficient
  public and levy-accessible private resources cannot conjure defense. v0.6 also
  allows a compulsory adult-resident surplus levy after franchise approval; it
  does not require each taxpayer's consent. Compare saved private losses with
  public food spent and denied consumption, not only battle success rates.
- Test rights and payoff formulas under each institutional rule; do not encode a
  regime ranking or treat the procedure's name as explanatory evidence. Institutional
  imitation and migration can alter exposure after initial assignment.

### Agreements, deposits and accounting

- A bilateral agreement requires both acceptances and both affordable deposits.
  Failure must not leave a one-sided payment or a phantom agreement.
- Escrowed food is an existing stock held elsewhere, not a production increment,
  expenditure sink or extra asset to double-count. It cannot be consumed at home
  while pledged. Refunds, forfeitures and compensation are transfers.
- Test expiry, breach, repeated settlement, extinctions and empty treasuries.
  Funds must settle at most once. A bond is not unsecured debt or a credit market;
  do not label principal, collateral or enforcement as newly created wealth.
- Where a food-credit contract is enabled, principal must move from an existing
  lender stock to the borrower. Receivables and liabilities are financial claims,
  not extra food in the physical inventory. Repayment and interest transfer actual
  available food; an unpaid claim cannot destroy the lender's food a second time.
  Keep default, forgiveness, transaction costs and inheritance rules distinct.
- Current zero-interest credit is adult-only and uses assumed borrower acceptance
  and automatic surplus-only repayment. It is not negotiated
  adult contracting or a strategic repayment/moral-hazard model. Default for
  poverty, incapacity or death lowers the same public reputation used for aid:
  this is a stipulated financial-reliability-to-aid coupling that can stigmatize
  need, not evidence of dishonesty or a justified moral punishment.
- Test that a positive breach incentive can still result in an attack when an
  agreement exists. An agreement is not an invulnerability flag, automatic permanent
  trust update, or unconditional ban on all future conflicts.

### Learning and interpretation

- Report changes in action propensities, not just final outcomes. A propensity
  can change without an action, or actions can disappear because parties are poor,
  dead or deterred rather than because a policy learned peaceful behavior.
- Food-based success imitation can reward inherited wealth or recent luck instead
  of competence. Death and migration also select the observed sample. Keep these
  pathways separate from reinforcement and inherited behavioral alleles.
- Adaptation is not convergence. Apparent convergence is not uninvadability. An
  equilibrium claim would require an explicit game, information set, strategy space
  and deviation test; an ESS claim needs its own population/invasion conditions.

## Compact experiment and holdout plan

1. **Declare estimands before looking at new runs.** Primary outputs: realized
   nutrition shortfall per person-tick, direct combat deaths, private/public food,
   own production, and attack/defense costs. Secondary outputs: attempted raids,
   approvals/rejections, loot, agreement offers/acceptances/breaches/expiry, and
   policy changes. Report opportunity and eligibility denominators, not just counts.
2. **Use nested mechanism controls.** Begin with the inherited disabled-extension
   parity control. Then vary one mechanism at a time: opportunity-cost weight,
   information error, authorization, funded defense, deposits, and learning.
   Follow with selected interactions: noise × commitment, franchise × payoff
   distribution, defense × scarcity, adaptation × resource volatility. A bundled
   “realistic versus old” comparison cannot identify which component mattered.
3. **Vary institutions by initial assignment and rotate sites.** Average site
   rotations within each seed, then summarize independent seeds. Do not treat six
   groups in a shared world as six independent experiments, nor condition only on
   the regime that survives or is copied.
4. **Inspect failures and tails.** Include no-renewal/depletion, unaffordable
   actions, empty populations, high mortality, zero/high fees, and agreement breach.
   Report extinctions and zero-opportunity cells. No finite run must be discarded
   merely because its outcome contradicts the proposed mechanism.
5. **Separate development and evaluation.** Reserve unseen seed ranges and
   parameter combinations before tuning heuristics. Report mean/median, quantiles,
   paired differences and uncertainty with a declared resampling unit. Intervals
   across simulation seeds measure simulation variability, not uncertainty about
   historical causal effects or the model's missing mechanisms.
6. **Only then pursue empirical calibration.** Pick a narrow target first, such
   as a repeated-resource laboratory game rather than “all human society.” Freeze
   data/version/provenance, measurement mapping, calibration loss, fitted parameters,
   holdout split, and competing simple baselines. Check nonidentifiability: multiple
   parameter sets can match one aggregate. Evaluate several held-out observables,
   and publish discrepancies rather than tuning the holdout into the training set.

## Still outside a real-human interpretation

- **No calibrated generation time.** The inherited defaults mature at tick 2,
  impose age-limit death at tick 12, and give eligible pairs a 0.35 birth chance per
  tick. Three consecutive insufficient meals cause death; two cause work incapacity.
  These are algorithmic parameters. Multiplying a tick by an arbitrary
  number of years cannot simultaneously validate fertility, care, work and mortality.
  No sex-specific fertility, gestation, partnership formation, disease or empirical
  polygenic architecture is represented in this ecology.
- **One commodity and coarse time.** Biomass and food are one-for-one quantities;
  food also pays effort, military services and institutional costs. There are no
  prices, heterogeneous productive capital, exchange market, money, credit market,
  transportation network or empirically valued human life. A casualty-aversion
  coefficient is a stipulated utility weight, not a monetary value estimate.
- **Restricted people and organizations.** Synthetic ancestry labels are not real
  ethnicities, and ideology preference weights are not validated doctrines or
  psychological constructs. Organization membership is not a full organization
  with membership consent, command, assets and legal liabilities. Behavioral bits
  are not evidence about inherited differences among human groups.
- **Restricted institutions and warfare.** Public authorization is a procedural
  model, not complete administration or enforcement. Private plunder and protected
  treasuries constrain distributional conclusions. No territory, weapons industry,
  logistics, occupation, strategic misrepresentation or full bargaining process
  follows automatically from adding a nonaggression contract.
  Selected soldiers can each veto participation; this strong voluntary-army
  assumption excludes conscription even when taxpayers are coerced. Treaty
  collateral has a trusted incorruptible custodian, and returned deposits enter
  the treasury rather than being refunded to individual taxpayers.
- **Restricted scale and selection.** Small fixed sites, limited policy menus,
  short horizons and rule-copying do not establish general evolution of societies.
  More detailed rules can add unidentifiable assumptions as well as realism.

The appropriate result statement is therefore: **“This revision makes specified
human-relevant mechanisms testable in a conserved synthetic society model.”**
Predictive realism, historical causal rankings, and universal institutional
superiority remain unestablished.

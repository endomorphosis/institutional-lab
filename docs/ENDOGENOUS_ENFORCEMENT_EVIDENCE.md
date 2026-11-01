# Endogenous enforcement: evidence and modeling constraints

Status: research/design note, 2026-11-01. This document does not supply empirical calibration, a new simulation result, or a proof about actual societies. Sources below distinguish formal mechanisms, historical interpretation, observational evidence, and political proposals. The implementation status must be checked in the corresponding release documentation.

## 1. The missing bridge is not another nominal penalty

`BIASED_RULER_FORMAL_SCOPE.md` correctly treats `s` as a separately established credible expected sanction; its continuation lemmas explicitly do not establish a punishment equilibrium. The conditional accounting result is not invalidated by this limitation. What remains missing for a societal claim is the game that determines whether each sanction can and will be imposed, and whether authority can actually be transferred.

Enforcement is **not synonymous with physical violence**. Withdrawal of voluntary trade, funding, information, labor, legitimacy or political support can impose losses without force. Conversely, a legal confiscation or removal order may require coercive cooperation. Reputation requires an information channel and valuable future relationships; a boycott requires participants willing and able to maintain it. These mechanisms can succeed, fail, substitute for one another or interact. Do not set every sanction to zero merely because there is no external sovereign.

Suggested state separation:

- **De jure:** office, voting rights, claim registry, succession and removal rules.
- **De facto:** command relationships, independent resources, payroll access, information and coordination networks, control of relevant assets, outside support.
- **Economic discipline:** future relationships and income exposed to withdrawal, replacement counterparties, movable wealth and enforceable claims.
- **Beliefs:** what actors observe, what others are believed to observe, and expectations about other participants and successors.

An authorization changes the first state; it need not automatically change the others.

## 2. Primary sources and what they license

### Yarvin's strongest stated enforcement mechanism

Mencius Moldbug/Curtis Yarvin, *Patchwork*, chapter 2, “Profit Strategies for Our New Corporate Overlords,” 20 November 2008, proposes proprietors controlling root keys through secret sharing, with periodic executive reauthorization extending through the security hierarchy to weapon locks. This is an explicit technological hypothesis supporting owner control, not just a shareholder vote. [Primary text](https://www.unqualified-reservations.org/2008/11/patchwork-2-profit-strategies-for-our/).

**Model implication (our inference):** include a favorable ideal-control scenario alongside imperfect coverage/control scenarios. Cryptographic authorization is not operator obedience, logistics, truthful information or protection against capture of authorized controllers. Represent these as distinct assumptions, without assuming technological failure. Perfect owner enforcement would still establish accountability to owners, not identity of owner and resident objectives. The post is a proposal, not empirical validation of an all-weapons system.

### Coordinated constraints can be self-enforcing

Barry R. Weingast (1997), “The Political Foundations of Democracy and the Rule of Law,” *American Political Science Review* 91(2):245–263, DOI [10.2307/2952354](https://doi.org/10.2307/2952354), models rights protection as a citizen coordination problem. Shared limits can help coordinate withdrawal of support; divergent interests permit selective transgression. Institutions work when the relevant actors have incentives to sustain them, not simply because constitutional text exists.

**Model implication:** observe coordination, public signals, coalition participation and selective side-payments. Include successful coordination as well as divide-and-rule. This is a formal framework with historical applications, not a universal numerical probability of constitutional survival.

Avner Greif, Paul Milgrom and Barry R. Weingast (1994), “Coordination, Commitment, and Enforcement: The Case of the Merchant Guild,” *Journal of Political Economy* 102(4):745–776, DOI [10.1086/261953](https://doi.org/10.1086/261953); [author-hosted paper](https://web.stanford.edu/~avner/Greif_Papers/1994%20Greif%2C%20Milgrom%2C%20and%20Weingast%20JPE%201994.pdf), develops a repeated-game account of merchant organizations supporting rulers' commitments to merchant security. Collective withdrawal is more credible when an organization can coordinate merchants and maintain their compliance with a boycott.

**Model implication:** sanctions have second-order incentive constraints: a participant may prefer resumed private trade while others punish. Model forgone trade, alternative trading partners, organization costs and future rents. Medieval evidence supports a mechanism, not direct calibration of modern jurisdictions.

### Formal rights and actual power can diverge

Daron Acemoglu and James A. Robinson (2008), “Persistence of Power, Elites, and Institutions,” *American Economic Review* 98(1):267–293, DOI [10.1257/aer.98.1.267](https://www.aeaweb.org/articles?id=10.1257/aer.98.1.267), models investment in de facto political power that can offset changes in de jure institutions. Formal institutional change can coexist with persistent elite-favoring outcomes.

**Model implication:** changing office or franchise must not automatically reset influence, wealth, organization or coercive resources. Power accumulation and capture should be available, costly actions, not automatic outcomes. The result is conditional, not a claim that every reform fails.

Daron Acemoglu (2003), “Why Not a Political Coase Theorem? Social Conflict, Commitment, and Politics,” *Journal of Comparative Economics* 31(4):620–652, DOI [10.1016/j.jce.2003.09.003](https://doi.org/10.1016/j.jce.2003.09.003); [author-hosted paper](https://economics.mit.edu/sites/default/files/publications/why-not-political-coase-theorem.pdf), explains why political commitment problems can block otherwise mutually beneficial bargains. Political power can undermine promises about future transfers.

**Model implication:** successor promises, retirement compensation and protection of former rulers require enforcement or ongoing incentives; do not book a promised transfer as guaranteed utility. The argument does not rule out reputation, institutions or self-enforcing bargains.

### Insider enforcement and ruler survival are different objectives

Milan W. Svolik (2009), “Power Sharing and Leadership Dynamics in Authoritarian Regimes,” *American Journal of Political Science* 53(2):477–494, DOI [10.1111/j.1540-5907.2009.00382.x](https://onlinelibrary.wiley.com/doi/abs/10.1111/j.1540-5907.2009.00382.x), models a dictator accumulating power and a ruling coalition threatening a coup. Contested and established dictatorships can emerge.

**Model implication:** distinguish ruler tenure, coalition accountability, rule persistence and resident welfare. A long-lived ruler may be constrained or may have neutralized constraints. Security resources can protect the polity and increase incumbent entrenchment.

Roger B. Myerson (2008), “The Autocrat's Credibility Problem and Foundations of the Constitutional State,” *American Political Science Review* 102(1):125–139, DOI [10.1017/S0003055408080076](https://doi.org/10.1017/S0003055408080076); [author-hosted paper](https://home.uchicago.edu/~rmyerson/foundatn2008.pdf), models leaders' temptation to deny rewards owed to supporters. Organizing supporters able to constrain the leader can improve recruitment. Its stronger results depend on the specified equilibrium refinements and game.

**Model implication:** credible constraints can increase a ruler's productive capacity; they are not only costs or sources of instability. Test favorable recruitment/commitment effects as well as insider takeover risk. Do not promote this paper's model-specific equilibrium claims to universal impossibility theorems.

### Coup-proofing has distinct margins and empirical limitations

Erica De Bruin (2018), “Preventing Coups d'état: How Counterbalancing Works,” *Journal of Conflict Resolution* 62(7):1433–1458, [primary article](https://journals.sagepub.com/eprint/K2kJHpapP7MeZKzh78ez/full), studies 264 security forces in 65 randomly selected developing states, 1960–2010. Counterbalancing is associated with lower coup success, not a demonstrated reduction in attempts; creation of a new counterweight is associated with higher next-year coup risk. Case analysis emphasizes resistance by counterweights. The article considers selection/confounding and conducts robustness checks; it is not randomized identification.

**Model implication:** split attempt incidence, conditional success, resistance and post-attempt control. Independent command, deployment and organizational interests are measurable structures; a count of forces does not identify their relative strength or supply a universal contest-success function. Do not import a regression coefficient as an ABM probability without an observation model and validation.

## 3. No blanket inference against monarchy or wealthy elites

Victor Menaldo (2012), “The Middle East and North Africa's Resilient Monarchs,” *Journal of Politics* 74(3):707–722, DOI [10.1017/S0022381612000436](https://doi.org/10.1017/S0022381612000436); [author-hosted paper](https://faculty.washington.edu/vmenaldo/Articles%20in%20Journals/JOP%20Article.pdf), uses a MENA panel for 1950–2006 and reports greater monarchical stability and favorable institutional/economic associations. It argues political culture can support commitment and uses an instrumental-variable strategy. Causal interpretation depends on that strategy's assumptions; it is not experimental evidence or a universal comparison of constitutional designs.

Sean L. Yom and F. Gregory Gause III (2012), “Resilient Royals: How Arab Monarchies Hang On,” *Journal of Democracy* 23(4):74–88, [primary article page](https://www.journalofdemocracy.org/articles/resilient-royals-how-arab-monarchies-hang-on/), offers a competing comparative explanation emphasizing cross-cutting coalitions, hydrocarbon resources and foreign patronage rather than intrinsic royal superiority.

Together these motivate heterogeneous coalitions, resource bases, external protection and succession arrangements. Hereditary monarchy, constitutional monarchy, personal dictatorship and shareholder-sovereignty are not interchangeable treatments. Likewise, “plutocracy” should be operationalized through ownership/influence concentration, access and accountability rather than assigned a common failure coefficient. Regime survival is not by itself evidence of liberty, welfare or successful accountability. These historical studies do not establish the present status of any named country or empirically validate hypothetical Patchwork states.

## 4. Minimal enforcement-game contract

The following is a proposed modeling contract, not a theorem attributed to the papers:

1. At a history, specify resources, claims, command, information, legal authority and available economic withdrawal channels.
2. The controller chooses ordinary policy and any modeled investment in capture, loyalty or commitment. Costs must be funded.
3. A deviation is observed through a declared signal process. A removal or sanction may be proposed and authorized.
4. Relevant owners, residents, counterparties and enforcers choose participation, abstention or defection using their own payoffs, risks and continuation values.
5. Resolve feasible action and actual losses; then separately resolve successor acceptance, claim survival and subsequent control.
6. Record nominal authorization, funding, attempted execution, success and sustained outcome separately. Failure and non-attempt are different events.

The effective `s(h)` is a continuation-payoff difference generated by this game, not a penalty merely named “credible.” Economic loss and removal loss must not be double counted. Conditional event probabilities may form a chain, but independence must not be silently assumed. A perfect technology can instead remove an action from the feasible set; that is different from deterring an available action.

For each pivotal enforcer, test whether prescribed enforcement is at least as valuable as abstention or defection after the triggering history. For the controller, compare compliance with every included deviation. If actors have private information, sequential credibility also requires explicit beliefs and an appropriate Bayesian solution concept. A solved two-stage subgame is evidence about that subgame; unmodeled capture, coalition formation or successor bargains remain outside its guarantee.

## 5. What “stable” may and may not mean

- **Nash equilibrium:** no profitable unilateral strategy deviation holding others fixed. A finite list of tested deviations is not necessarily exhaustive; ordinary Nash does not exclude noncredible off-path threats or profitable coalition deviations.
- **Subgame-perfect equilibrium:** equilibrium behavior in every subgame of the specified extensive-form game. This checks continuation credibility where subgames exist; imperfect-information cases may require stronger belief-based concepts. It does not imply social welfare, robustness to omitted actions or rare-mutant resistance.
- **Coalition robustness:** specify coalitions, permitted transfers, coordination costs and whether proposed deviations must themselves be self-enforcing. This is an additional analysis, not automatic from Nash or SPE.
- **Population/polity resilience:** report defined quantities such as survival probability to horizon, recovery from shocks, welfare distributions, lawful succession and recurrence or escape from states. A simulation surviving a finite horizon is not a theorem of perpetual social stability.
- **ESS:** a specific invasion criterion for a specified population game and transmission payoff. It is not synonymous with Nash, SPE, ruler longevity, wealth growth or an ABM's stable-looking trajectory. Define who reproduces/copies/acquires, what the mutant is and how payoffs map to transmission. In a symmetric game, strict symmetric Nash implies ESS and ESS implies Nash; converses fail. [MIT game-theory notes](https://economics.mit.edu/sites/default/files/inline-files/Lectures%2013%20and%2014%20-%20Evolution%20and%20Learning%20in%20Games.pdf).

None of these concepts establishes a political system's desirability by definition. A brutal arrangement can be self-enforcing; a beneficial one can be fragile.

## 6. Measurement and testing priorities

**Potentially observable:** command independence, actual payroll and transfer access, legal and realized removals, attempts and outcomes, observed defections, distribution of ownership/influence, replacement of trading partners, revenue exposure, succession disputes, outside intervention, response lags and enforcement expenditure.

**Not identified by these sources:** general human utility weights, a universal loyalty/capture coefficient, hypothetical cryptographic-control reliability, the joint distribution of private preferences and enforcement resources, or a calibrated transition law for shareholder sovereigns. Treat these as sensitivity ranges or structurally uncertain assumptions, not measured facts.

Predeclare matched scenarios that allow (a) successful self-enforcement, (b) economic withdrawal without force, (c) nominal removal with failed execution, (d) successful replacement followed by successor capture, and (e) costly counterbalancing that reduces success but not attempts. Keep common resource and information constraints across regime labels. Report competing mechanisms and uncertainty rather than selecting parameters to produce an ideological winner.

A particularly important identification warning: **zero observed coups or removals is compatible both with effective deterrence and with powerless challengers**. The model needs compliance, attempted challenges, enforceability, distributional outcomes and responses to controlled deviations to distinguish these cases.

# Conflict ecology: research basis and interpretation boundary (v0.5)

This is a **mechanism laboratory**, not a calibrated model of human populations
or a verdict on political regimes. The sources below motivate separable hypotheses
and controls; none validates this simulator's numerical coefficients. This layer
must retain v0.4's distinction between biological descendants, cultural copying,
institutional persistence and welfare. Finite-run persistence is not an ESS proof.

## Primary evidence and the modeling decision it motivates

1. **Altruism and hostility are different traits.** Choi and Bowles (2007),
   [*The Coevolution of Parochial Altruism and War*](https://sites.santafe.edu/~bowles/2007ScienceParochialAltruismWar.pdf),
   analyzes circumstances in which costly within-group help and costly out-group
   hostility reinforce one another through intergroup conflict. Their
   [published algorithm](https://sites.santafe.edu/~bowles/AlgorithmStructureInstructions.pdf)
   explicitly specifies fighter deaths, civilian losses and replacement from the
   winning population. **Design inference:** do not hard-code helpful people as
   aggressive, nor count every conflict winner as having reproduced. Independently
   vary helping, predation, group defense and transmission. The original model's
   assumptions and prehistoric interpretation are not evidence that contemporary
   identity categories have inherited behavioral essences.

2. **Defense and predation have resource opportunity costs.** Grossman and Kim
   (1995), [*Swords or Plowshares? A Theory of the Security of Claims to Property*](https://www.journals.uchicago.edu/doi/10.1086/601453),
   models allocation among production, offense and fortification, including
   conditions admitting a nonaggressive equilibrium. **Design inference:** defense
   must be funded, theft must appropriate an existing stock, and choosing offense
   must compete with production. A defender retaining its own resources is not
   receiving loot; defense and offense should not be the same payoff rule under
   different names.

3. **Costly war does not make peaceful bargaining disappear.** Fearon (1995),
   [*Rationalist Explanations for War*](https://web.stanford.edu/group/fearon-research/cgi-bin/wordpress/wp-content/uploads/2013/10/Rationalist-Explanations-for-War.pdf),
   highlights the puzzle of fighting when less costly mutually preferred bargains
   exist, and analyzes private information/incentives to misrepresent and
   commitment problems. **Design inference:** an affordable raid is not necessarily
   desirable. Include abstention, expected costs, deterrence and depletion; label a
   heuristic decision rule honestly. An opt-out rule is not a solved bargaining
   model. Trade, diplomacy, enforceable treaties and endogenous commitment failure
   must not be claimed unless actually represented.

4. **Cross-cutting identity effects are conditional.** Marcus-Newhall, Miller,
   Holtz and Brewer (1993),
   [*Cross-cutting category membership with role assignment*](https://bpspsychub.onlinelibrary.wiley.com/doi/abs/10.1111/j.2044-8309.1993.tb00991.x),
   found reduced reward-allocation bias with cross-cutting team roles in one
   experiment, but not when negative task attitudes and reduced personalization
   were introduced in the second. **Design inference:** ethnic-like marker,
   ideology and organization should be distinct dimensions whose alignment and
   salience can be manipulated. Cross-cutting affiliations are a hypothesis to
   test, not a guaranteed harmony bonus.

5. **A green beard is more than an arbitrary visible label.** Gruenheit et al.
   (2017), [*A polychromatic 'greenbeard' locus determines patterns of cooperation
   in a social amoeba*](https://www.nature.com/articles/ncomms14171),
   studies partner-specific recognition and cooperation at a polymorphic locus.
   Its discussion identifies falsebeards: signal bearers that do not cooperate.
   Katoh-Kurasawa, Lehmann and Shaulsky (2024),
   [*The greenbeard gene tgrB1 regulates altruism and cheating in Dictyostelium
   discoideum*](https://www.nature.com/articles/s41467-024-48380-4.pdf),
   experimentally connects receptor manipulation to altruistic and cheating
   outcomes. **Design inference:** distinguish signal, recognition and behavior,
   and test whether their coupling survives imitation/spoofing. A cultural badge
   simulation is a green-beard-inspired signaling model, not evidence for a human
   green-beard gene, and not proof that identity signals reveal cooperativeness.

6. **Reputation is information, not omniscient morality.** Morsky, Plotkin and
   Akcay (2024), [*Indirect reciprocity with Bayesian reasoning and biases*](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011979),
   models action/assessment errors, private or public reputations and alternative
   norms. Incorrect assessments can penalize cooperators and reward defectors;
   reasoning does not uniformly improve cooperation. **Design inference:** expose
   false-accusation and missed-detection rates, observation costs, initial beliefs
   and update conventions. Public shared reputation is a strong information
   assumption; it is not equivalent to private observations, gossip or a solved
   adjudication process.

7. **Between-group success can oppose within-group incentives.** Traulsen and
   Nowak (2006), [*Evolution of cooperation by multilevel selection*](https://doi.org/10.1073/pnas.0602530103),
   derives conditions for cooperation in a specific group-splitting model.
   Its threshold is conditional on that model's population structure and
   selection/transmission rules. **Design inference:** separately report
   individual gains, group losses and the mechanism that changes trait frequencies.
   Successful raiding, migration, institutional imitation and reproductive
   replacement are not interchangeable measures of group selection. Do not import
   the paper's threshold into a simulator without its assumptions.

## Identity and behavioral contracts

- Use anonymous synthetic identifiers, not named ethnic populations. An
  ethnic-like marker is a recognition cue, not an allele or a claim about ancestry.
  Keep ideology, organization, jurisdiction and physical location conceptually
  distinct even where a scenario correlates them.
- Independently initialize identity and behavioral traits. An explicit aligned
  identity scenario may correlate *identity dimensions with one another*; it must
  not silently correlate identity with competence, aggression or cooperation.
- Record help and harm separately. Refusing a donation, retaining one's own
  harvest, theft, protective defense and lethal aggression are different actions.
  Scarcity-induced inability to contribute is not deliberate defection.
- Signal spoofing should have possible benefits and costs, not automatically fail.
  Verification must not create food or reveal truth without a stated observation
  model. Track both true detections and false accusations.
- Distinguish policy preferences from realized choices. A nominally aggressive
  group may not attack if it cannot finance the action or expected costs dominate.

## Predator-prey language: a feedback analogy, not a population taxonomy

Here “predation” means appropriative behavior toward other modeled actors. It is
not a permanent biological type or a characterization of any real population.
One group can produce, raid, defend, suffer raids and change strategies.

A meaningful depletion feedback requires all of the following causal links:

1. Producers generate a finite harvest from renewable biomass.
2. Appropriators can obtain only resources actually held by their targets.
3. Appropriation, destruction and casualties can lower subsequent production,
   maintenance or reproductive capacity.
4. When targets become poorer or disappear, predatory returns decline; predatory
   actors still face costs and maintenance, and may switch behavior or die.
5. Resources and population may recover only through declared ecological and
   demographic mechanisms, not an automatic replacement of every victim.

These are **design hypotheses**, not a claim that Lotka-Volterra equations govern
human groups. Fixed growth, finite sites, strategic switching, defense and discrete
events generally invalidate that direct mathematical identification. A fluctuating
time series alone is not evidence of a predator-prey cycle. Report lagged stocks,
production, appropriation, costs, casualties and strategy changes; compare against
no-predation controls before attributing a feedback loop.

## Accounting and validation obligations

Use one physical ledger: initial inventory plus explicitly counted renewable
inputs equals current biomass/food plus cumulative physical outflows. Gifts,
loot, taxes, fines, reparations and inheritance are transfers, not net production
or net destruction. Debited attack, defense, monitoring and spoilage costs are
outflows. Casualty counts alone do not remove food: estate transfer and physical
destruction need separate entries. Cap every debit by available resources.

Before attributing outcomes to a mechanism, test:

| Intervention | What it can distinguish |
|---|---|
| No theft/war vs enabled, matched initial world | Conflict costs versus baseline ecological/demographic failure |
| Zero identity salience; one dimension at a time | Identity effects versus geography, wealth and behavior |
| Aligned vs cross-cutting identities | Category overlap, not a regime productivity bonus |
| Helping independent of aggression/defense | In-group favoritism versus out-group harm |
| Spoofers absent/present; free/costly signals | Signal reliability versus label favoritism |
| Noisy vs accurate verification, including false positives | Information value versus collateral exclusion |
| Free/costly and weak/strong defense | Deterrence versus defense-induced resource exhaustion |
| Renewable supply, target depletion and peaceful abstention | Predatory dependence versus forced combat |
| Fixed traits vs cultural switching; reproduction off/on | Payoff effects versus transmission/demographic effects |

Initial-state matching is not identical random histories: endogenous event counts
can consume random draws differently. Label paired-seed summaries accordingly.
Retain per-seed runs and denominators, not only winner averages. Report deaths,
starvation, civilian exposure, concentration of gains, food security and out-group
help as well as attacker success. Conditioning only on surviving groups introduces
survivorship bias.

## Claims this research basis does not support

- That any real ethnicity, ideology or organization has an intrinsic strategy.
- That group conflict is necessary for cooperation, or identity diversity always
  causes conflict (or always prevents it).
- That a visible signal reliably identifies altruism in humans.
- That richer, more numerous or longer-lasting groups are formally evolutionarily
  stable, or that imitation counts demonstrate biological group reproduction.
- That synthetic rankings establish superiority or historical failure of monarchy,
  democracy or any other regime.

See [the v0.4 model](MULTILEVEL_STRESS.md) and
[the earlier tag-model boundary](TAG_BASELINE.md). Implementation documentation and
recorded validation, not this research rationale, determine which mechanisms and
controls actually run in the current revision.

# Current packaging note

The active software is the root monorepo (0.18.1). Generated Institutional Lab release archives from this project have been inventoried; the earlier original-chat source recovery limitation below remains distinct. This document retains the original research requirements and attribution, not a claim that all proposed dynamics are jointly validated.

# Institutional falsification laboratory: requirements and provenance

## Authority and reconstruction

Current request: “Try implementing this chat” with shared conversation https://chatgpt.com/share/6ae1320c-b658-83e8-a17d-16fe3c891ddb . The accessible original is [Research Yarvin Monarchism](https://chatgpt.com/c/6ae1268d-f3c4-83ea-a415-2dab95e44084). The original was read through all backward pagination to its beginning on October 28, 2026.

This implementation reconstructs requirements from that conversation. Searches did not recover the original generated archives. Do not imply that the old source files were recovered or that prior-session tests validate this implementation.

## Explicit user requirements

The following quotations preserve the user's wording, including voice-transcription disfluencies.

1. **Faithful target, not a straw man.** “No, no, you should make the monarchy uh, theory as fleshed out as possible so that we're not attacking a straw man” ([source](https://chatgpt.com/c/6ae1268d-f3c4-83ea-a415-2dab95e44084?messageId=c73960a9-d966-4577-b66f-2f1a51611674)).
2. **Credit assignment and succession.** “Yes, but I want you to actually first address the issue of credit assignment, so what are like the internal incentives of individuals within such a society and how do they get credited for what uh, they put into the system as like a sort of inclusive fitness of being as a part of the system versus the individual fitness of getting credit” The same turn asks to “address the individual fitness and the group fitness and the inclusive fitness as a synergistic whole” and asks, if a monarch dies, “what are the game theoretic strategies about succession and who replaces the monarch” ([source](https://chatgpt.com/c/6ae1268d-f3c4-83ea-a415-2dab95e44084?messageId=f37b15cf-2e71-4991-9beb-582cb40ea427)).
3. **Multilevel agent-based evolutionary computation.** “Well, we need to both look at, uh, the individual, economic, and also genetic fitness. And stop sort of trying to treat this as a sociologically um, ideal world and also think of it in terms of evolutionary strategies with regards to the individual, with regards to the society, with regards to the uh, king himself and the monarchy, because I think all of this needs to have like a very solid agent based computational method of seeing which strategies are able to be evolutionary, evolutionary, stable throughout the stratas” ([source](https://chatgpt.com/c/6ae1268d-f3c4-83ea-a415-2dab95e44084?messageId=870cb7c0-6466-4855-adbd-31756169b42f)).
4. **Multiple societies.** “we also need to, we So then we also need to make sure that we're not just simulating one single society, but we're also simulating a variety of different societies with a variety of different strategies, some of which might be monarchistic, some of them might be democratic ,some of them might not be monarchic or democratic but be technocratic or anarchic” ([source](https://chatgpt.com/c/6ae1268d-f3c4-83ea-a415-2dab95e44084?messageId=f10e0c41-d9b3-4f0c-acb5-15a47ee72f77)).
5. **Individual and institutional inheritance.** “Well, we need to have institutional genetics as well as individual genetics as a part of those societies” ([source](https://chatgpt.com/c/6ae1268d-f3c4-83ea-a415-2dab95e44084?messageId=ac5b8d1c-a1c4-4194-aaba-5a67a336af3d)).
6. **PufferLib and real resource constraints.** “Yeah, but we should try to use Puffer Lib, which is a reinforcement learning library. I think that is probably the best library to start off with with regards to prerequisites. And then with regards to otherwise, we need to figure out how we're going to model the natural resources, some of which are going to be fixed such as minerals and some of them are going to be renewable resources such as biology, and how resources are going to be extracted and or utilized. And we don't necessarily have to like model literally every type of resource in the world, but we just need to have some way of having units that represent resources that are needed for reproduction and construction of society” ([source](https://chatgpt.com/c/6ae1268d-f3c4-83ea-a415-2dab95e44084?messageId=6ab0bee5-0cd8-43c2-9f29-8238e2bd6f32)).
7. **Formal and empirical falsification.** “The goal is to disprove Curtis Yarvins thesis both empirically but we should also see if we can formalize his theory and disprove it using lean4” ([source](https://chatgpt.com/c/6ae1268d-f3c4-83ea-a415-2dab95e44084?messageId=0fabba7b-afaa-4196-aa0a-bf1b19aedefd)).

The falsification aim does not license predetermined outcomes: report failures to falsify, restrictive assumptions and favorable cases too. Mathematical counterexamples refute only their formal interpretations; simulated results do not constitute historical empirical validation.

## Assistant-proposed architecture, not additional explicit user constraints

The prior assistant proposed the following engineering design. It is a useful scope baseline, not evidence that the user prescribed every implementation detail.

- One environment is a shared world of interacting societies; parallel environments are independent worlds.
- One physical engine and resource rules apply to all institutional regimes. Institutions determine decision and allocation mechanisms, not productivity bonuses.
- Individuals have IDs, age, health, parents/pedigree, genotype, cultural strategies, resources/assets, coalitions and contracts. Biological inheritance, cultural learning and institutional transmission remain distinct. Do not make ethnic labels proxies for inherited competence or political preference.
- Institutional genomes compose authority, succession, ownership, reward allocation, enforcement, migration and defense rules; hybrids are possible.
- Contribution records, ownership/control, contractual entitlement and realized allocation are separate. Recording contributions is not causal marginal-credit estimation.
- Succession distinguishes legal selection, coalition recognition and effective command. Include perfectly effective shareholder control as a favorable assumption, rather than always permitting an executive coup.
- Economic returns, descendant outcomes, dynastic persistence and institutional replication are different outcome measures. Do not blend them into a universal fitness scalar.
- Seeded matched comparisons, parameter sweeps and rare-mutant invasion experiments provide model evidence. Finite-run persistence is not a proof of ESS.
- The final assistant proposal prioritizes small decisive institutional experiments before a large civilization simulator. Earlier proposed world sizes (20,000 or 100,000 agents; later 1,024), population counts and centuries-long horizons were suggestions, not fixed requirements.
- Native PufferLib interface/version claims in the old chat need current verification. A reference Python kernel or adapter stub is not a completed native backend or trained PPO model.

## Reconstructed resource reference

The earlier assistant offered diagnostic, uncalibrated recipes and an accounting kernel:

| Stock/flow | Meaning |
| --- | --- |
| B | Standing renewable biomass |
| F | Stored food / biological fuel |
| R | Finite unextracted mineral content |
| M | Usable construction material |
| S, W | Recoverable scrap and dispersed mineral waste |
| C | Tools, housing, generators with embodied mineral content |
| E | Per-tick usable energy, initially no batteries |
| L | Finite activity time shared by production, care, governance and enforcement |

Recipes: harvest 1 B to 0.9 F plus 0.1 biological outflow, consuming 0.25 time; mine 1 R to 0.8 M plus 0.2 W, consuming 1 energy and 1 time; recycle 1 S to 0.75 M plus 0.25 W, consuming 0.5 energy and 0.5 time; construct housing with 5 M, 4 energy and 4 unassisted time; construct a generator with 3 M, 4 energy and 3 unassisted time. Tools may reduce specified time costs, never eliminate material/energy requirements.

Required checks for this proposed kernel:

1. Global minerals equal deposits + usable materials + scrap + dispersed waste + embodied infrastructure + transit. Trade and succession do not create resources.
2. Biomass + stored food + cumulative biological outflows equal initial biological stock + cumulative growth. This is an open biological subsystem, not full planetary mass accounting.
3. Generated usable energy equals used plus curtailed energy per tick.
4. Shared time is not overspent. Administrative, care, enforcement and military work are not free.
5. Logistic biomass growth is an explicit assumption; zero stock needs separately modeled reseeding/dispersal to recover.
6. Depreciation redistributes embodied minerals to scrap/waste.
7. Production reserves inputs simultaneously from a shared snapshot. Reject an infeasible batch atomically. Newly mined material cannot be used for construction in the same batch. Newly harvested food may be consumed in the subsequent consumption phase.
8. Demographic extensions require gestation, childhood, care, survival and maturation; do not claim a fixed food-for-child exchange implements reproductive dynamics.

## Narrow formal experiments proposed in the last answer

1. **Shareholder disagreement:** policy P gives A=10, B=10; Q gives A=12, B=4. Alice owns A6/B3, Bob A4/B0. Alice's portfolio falls 90 to 84; Bob's rises 40 to 48. This challenges a broad total-portfolio alignment inference, not the true ceteris-paribus same-share return claim or all sovereign-corporation proposals.
2. **Exit:** y-r >= o-c constrains feasible extraction but does not imply resident-welfare maximization. Stronger experiments must preserve low-cost exit, entry and competition favorable to the proposed mechanism.
3. **Commitment:** honor utility V versus repudiate V+G-D-S yields the condition G <= D+S. The algebra alone does not explain how institutions generate G,D,S.
4. **Invasion:** mutant payoff against residents above resident self-play violates a Nash prerequisite, not a full multilevel ESS theorem.
5. **Certificates:** identify source claim, interpretation, model version, admissible state, actions, accounting and violated conclusion. Rational Lean abstractions do not automatically verify floating-point simulation transitions.

## Original artifacts and validation boundary

Historical names were evolutionary_resources_v0_1.zip (including SPECIFICATION.md, resource definitions, implementation and tests) and institutional_falsification_v0_1.zip (including InstitutionalFalsification.lean, source ledger and protocol). They were not recovered in this task.

The old assistant reported 22 resource tests including a seeded 2,000-tick run, 12 draft Lean theorem statements and 10 Python checks. It explicitly said Lean was uncompiled/unverified, and no PufferLib training, complete evolutionary experiment or historical regression had run. These are historical claims only. Current implementation must report its own actual test commands, results and remaining gaps.

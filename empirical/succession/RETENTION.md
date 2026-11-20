# Who stays when succession is announced?

The [paired vacancy run](VACANCY_POLICY.md) chooses person 6 under rotation and person 23 under oldest-eligible-child priority if the named mortality vacancy occurs and the candidates are unchanged. An ex ante choice assay takes that *conditional* selection as input. Person 23 chooses between a home payoff plus an expected office increment if nominated, or an outside payoff with no eligibility. The vacancy belief, outside offer, and value of office are stipulated; the report does not move people or predict later physical states. A tie stays.

Using a one-in-four vacancy belief, a home payoff of 2, an outside payoff of 3, and an office increment of 6, the rotation payoff from staying is 2 while the child-priority payoff is 3.5. The same person exits under rotation and stays under priority. With an outside payoff of 4, neither retains them; if office is a burden, nomination can make a person leave who would otherwise have stayed. These are scenario choices, not exit elasticity, population-level stability, or observed behavior.

For a positive denominator `d`, probability numerator `p`, and office payoff increment `o`, Lean verifies that an exit-to-stay switch between non-nomination and conditional nomination occurs exactly when `d*home < d*outside ≤ d*home + p*o` under the stated decision rule. Zero expected office increment causes no switch. A nonnegative expected increment cannot push someone who would otherwise stay into leaving. These are arithmetic results about the specified preferences, not a proof that real agents expect or value office this way. No general equilibrium, credible commitment, residence change, or comparable historical estimate is claimed.

Reproduce with `python3 -m validation.succession_retention.assay` ([report](../../validation/succession_retention/report.json)) and `python3 -m validation.succession_retention.independent_review`. The latter enumerates elementary vacancy outcomes instead of using the closed-form expected payoff.

## From intended exit to actual residence

A separate [six-arm engine assay](../../validation/succession_residence/report.json) applies the one-person choice to a real household application between the tick-one closing and tick-two opening. The incumbent is already dead at that checkpoint; the stipulated decision uses the same one-in-four belief in each pair and does not observe that latent state. This tests turnover at the opening, not behavior before the incumbent's death. The no-move forecast comes from the earlier paired engine run. It is a conditional forecast, not a guaranteed family entitlement or an equilibrium prediction.

| Outside payoff, net of anticipated friction | Rotation | Child priority |
| --- | --- | --- |
| 3, normal moving fee | Person 23 requests and moves; 6 takes office | Person 23 does not request and takes office |
| 4, normal moving fee | Person 23 requests and moves; 6 takes office | Person 23 requests and moves; sibling 22 takes office |
| 4, unexpected unaffordable fee at application | Person 23 requests but cannot move; 6 takes office | Person 23 requests but cannot move and takes office |

Within each pair the physical rules and opening shock are identical. The test submits one specified household to one destination and substitutes the stated choice for the engine's usual trailing-observation advantage rule. Household membership, the funded governance gate, liquidity, actual transport debit, and physical admission still run unchanged. Successful movement costs one physical food unit, changes residence before selection, and does not transfer public resources or consume RNG. The common last-minute fee increase from one to twelve is a stress fixture, not a price elasticity or an estimate of a real fee. Rejection costs no food and changes no residence. A person still local after a rejected application must not be counted as voluntarily retained.

Run `python3 -m validation.succession_residence.assay` to reproduce the receipt and `python3 -m validation.succession_residence.independent_review` to recheck its accounting and selection independently of the runner. This is one selected household, one conditional opening and one feasible route. It says nothing about population retention, institutional welfare, or whether rulers can credibly commit to succession.


## What a partial application log can identify

Even the recorded opening (incumbent, candidates, and successor) can be identical when the heir declines to apply and when an application fails. The independent receipt review compares those exact public projections in the two child-priority branches. It intentionally omits outside offers, fees, and attempt records; seeing these additional data can distinguish those branches.

Lean's `SuccessionRequestAudit` covers a fixed window with one decision per household, complete departure recording, and no departures without a request. Among those who stayed, audit records distinguish verified nonapplication, verified unfulfilled requests, and unknown request status. If `D` departed, `B` unfulfilled requests were verified, and `U` residents have unknown histories, there are exactly `B` through `B+U` possible unfulfilled requests and `D+B` through `D+B+U` possible total requests. Each integer is attainable without assumptions on the missing records; a complete audit collapses the intervals. For example, seven departures, three verified unfulfilled requests, and five unknown histories give 3–8 unfulfilled requests and 10–15 total requests. These are identification bounds, not probability intervals.

A household that wanted to move but anticipated rejection may never file a request. It is not counted as a blocked request here; this audit does not identify private intent, migration pressure, or welfare. The data conditions also exclude repeated applications and unresolved pending decisions, which need their own status or a different observation window.

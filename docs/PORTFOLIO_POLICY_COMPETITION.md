# Does exit discipline survive overlapping financial claims?

[The bilateral policy game](BILATERAL_POLICY_COMPETITION.md) gives each
controller exposure only to their own jurisdiction's receipts. This
extension tests whether the same movement opportunity still disciplines a
controller who also benefits from the destination's receipts. Changing
these financial claims does not change residents' decisions conditional on
the policy profile, the available routes, quotas, or moving cost.

## Who earns what, and who decides?

Use institutional_lab.portfolio_policy_competition.compute with the original
bilateral continuation. Controller i still chooses only the policy of i.
Its payoff is its local share of local enterprise receipts plus its rival
share of rival enterprise receipts plus its unshared private policy payoff.
Enterprise receipts are the original future net value of settled residents
plus any immediate extraction increment. Hold local shares fixed when
varying rival shares. The funding counterpart is a lower residual share
for passive claimholders, not a new subsidy or duplicated revenue. For
each jurisdiction the local controller, rival controller and passive shares
sum to one. The report reconciles their allocations even for signed receipts
and decomposes each policy deviation into local, rival and private changes.
Votes and control are stipulated and are **not** inferred from share size.

The reused exact [Nash-set solver](POLICY_MIXED_EQUILIBRIA.md) includes all
pure and independently mixed policy equilibria with no selection. There is
no bargaining, coordination, endogenous portfolio acquisition, strategic
application, or dynamic pricing. The two controllers need not collude.

## Synthetic exercise

One resident starts in each jurisdiction, with utility 4 under restraint
and 0 under extraction. Each has cost and liquidity 1, can leave and be
admitted, and has home net future value 4. Each controller holds half the
local claim. The reported examples are exact model results, not estimates.

**Valuable arrivals.** When a receiving enterprise values the arriving
resident at 4 and extraction pays 3 immediately, extracting rather than
restraining costs the local enterprise 1 and benefits the rival by 4,
against either rival policy. At rival share s, the controller's private
margin is −1/2 + 4s. For equal rival stakes below **1/8**, RR is the unique
equilibrium; above **1/8**, XX is the unique equilibrium. At exactly 1/8
every pair of independent policy mixtures is an equilibrium. With only
controller 0 above threshold, XR is unique. Resident mobility is still
legally and financially feasible throughout; it is willingness, given
the realized policies, that changes.

**Costly arrivals.** If the receiving value is −4 and extraction pays 5,
the independent-ownership game has unique XX. Against a restrained rival,
extraction benefits the local enterprise by 1 but costs the rival 4.
At rival shares of 1/4, RR and XX are both strict equilibria and there is
an interior mixed equilibrium; cross-exposure made restraint viable,
not inevitable. This sign reversal is why the model doesn't impose that
overlapping claims always weaken discipline.

**Lean 4:** PortfolioPolicyCompetition proves receipt conservation, the
strict unilateral deviation threshold after a loss on the local claim,
and opposite comparative statics depending on the sign of the rival
receipt change. These are exact identities and inequalities on integer
scales. They do not certify the resident movement implementation, Nash
solver, or how often any condition occurs.

**Empirical boundary:** No portfolio holdings, resident utility, destination
cash flow, or effective control rights were estimated. These examples test
a premise of competitive owner control; they don't estimate neomonarchy's
performance or change the integrated simulator. An empirical application
would need *joint* observations of cross-jurisdiction cash-flow claims,
effective control and how a departure changes net receipts, not a pooled
migration rate or an ownership count alone.

Reproduce from the checkout root:

    python3 -m validation.portfolio_policy_competition.assay


The [receipt-coupling extension](PORTFOLIO_RECEIPT_COUPLING.md) varies
the overlap of state-contingent rival claims and receiving values.

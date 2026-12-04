# When losing office can increase the value of a retained claim

The [retained-ownership assay](RETAINED_OWNERSHIP.md) separated office
from title but held the polity's receipts fixed when reallocating them
between outgoing and incoming holders. This extension asks a different
question: if actual replacement changes the underlying dividend,
can making replacement more likely change the former executive's
incentive in either direction? It treats office and financial claims
separately without assuming that removal is feasible, that a successor
is better, or that being able to remove someone is equivalent to doing so.
The [endogenous enforcement model](ENDOGENOUS_EXECUTIVE_ENFORCEMENT.md)
addresses the separate question of when an executor would act.

For each action (restraint or diversion), stipulate a realized replacement
probability. A risk-neutral executive values the two branches as follows:

- **Stays:** office return plus the executive's share of the dividend under
  continued incumbency.
- **Replaced:** no office return. The same person gets their retained share
  of the dividend under the successor, not the successor's salary or title.
- **Diversion:** one immediate private gain under either branch; the model
  does not also claw back any of that gain.

The stay and retained shares follow the same rule after both actions.
Continuation values use one common payoff unit and horizon; no claim sale
price is added to the same future receipts. Compare diversion minus
restraint. A negative gap strictly favors restraint. Holding everything
else, including replacement after restraint, fixed, one more unit of
replacement probability after diversion shifts the gap by the difference
between the replaced and stay payoffs **on the diverted branch**. Replacement is privately attractive
on this branch precisely when the former executive's retained dividend
exceeds the sum of the dividend they would get by staying and the lost
office return.
When removal after restraint also changes, its own payoff difference
enters with the opposite sign.

## Exact synthetic results

The immediate gain is 3; continued office is worth 4. The total dividends
if the executive stays are 12 under restraint and 8 after diversion.
Replacement yields 12 under restraint and, in a deliberately favorable
successor case, 16 after diversion. Cross the actual replacement
probabilities identically against each title rule. The table assumes
zero replacement after restraint.

| Incumbent claim rule | Gap at no replacement after diversion | Gap at certain replacement after diversion | Break-even probability |
| --- | ---: | ---: | ---: |
| No claim before or after | +3 | −1 | 3/4 |
| Full claim survives | −1 | +3 | 1/4 |
| Full claim only while in office | −1 | −13 | None in [0,1] |

Under full retention, the successor pays the former executive 16 instead
of the 12 they would get by staying (4 office return + 8 dividend).
The reason the private choice can reverse is not retention by itself:
if the successor only restores the restrained dividend of 12, the
diverted branch pays the same either way and the gap stays at −1.
With a stipulated one-in-eight chance of replacement even after restraint,
the no-claim and full-retention ties move to 7/8 and 1/8 respectively.
The forfeiture case now ties at 1/12 instead of restraining at every
replacement probability. These changes reflect the restraint branch's
own lost returns, not measured error or justified removals.

## What this does and does not establish

**Formal:** Lean 4 proves the finite-difference identities with integer
weights, the sign condition for raising realized replacement after
diversion, and an endpoint guarantee with no replacement after restraint.
It does not establish the source of either probability or dividend.

**Model:** Exact rational branch arithmetic produces the table. The same
payoff and enforcement logic applies to every arrangement. None of the
three claim rules is identified with monarchy, democracy, or any other
regime. The replacement premium of 16 is an explicit stress case, not
a claim that harm improves the economy; it can represent a successor who
operates differently. There is no guarantee that the change is jointly
feasible in any real institution. The model does not solve appointment,
settlement, voluntary resignation, endogenous succession quality, capture,
renewal, repeated behavior, or resident welfare. No society configurations
or defaults changed.

**Empirical:** No rates or receipts were estimated. A calibration target
would need actual controls and departure dates for fixed executives,
action and enforcement records for both branches, tenure-linked office
returns, and identity-linked ownership and collected dividends before
and after replacement. Estimating counterfactual cash paths also requires
a design that separates successor effects from selection and common
fiscal shocks. A legal right to remove, a claimed share, and a realized
post-removal payment are three different observations.

```sh
python3 -m institutional_lab.removal_retained_claim
python3 -m unittest discover -s tests -p test_removal_retained_claim.py
```

[Retained exact report](../validation/removal_retained_claim/report.json)

The [PayPal disclosure audit](PAYPAL_CEO_EXIT_DISCLOSURE.md) supplies a
corporate example of a dated office transfer and separate claims and
accounting measures. It does not supply realized payoff estimates for
this model.

The [removal and dividend coupling assay](REMOVAL_DIVIDEND_COUPLING.md)
keeps the replacement rate and marginal potential successor dividends fixed
and varies which dividend states coincide with actual replacement.

# How much pre-action recall information changes the incentive?

The [paired-ballot assay](PAIRED_BALLOT_OPTION.md) compares a blind
incumbent with one who knows the recall result under both actions.
This diagnostic uses the **same three retained synthetic fixtures**
and tests an intermediate case: the incumbent learns only whether
removal would occur under one of the two actions. One bit is not
necessarily a little less information about both actions. The choice
of which bit to show matters.

Keep the existing common roster, hypothetical votes under compliance and
diversion, quorum, and any tie in the election retaining the incumbent.
The private gain from diversion is 1, and removal loses continuation
value 3. The unconditional probability of removal remains 503/1512 under
each action in every fixture. The incumbent is risk neutral and chooses
before the modeled recall but after receiving the stipulated signal.
The signal changes neither the roster nor either potential outcome.
These are intentionally strong hypothetical effect-specific signals, not
actual vote disclosures or estimates of what an incumbent can learn.

Let a signal bin have probability m and probability-weighted diversion
advantage x over always complying. The incumbent diverts if x is positive,
complies if negative, and is indifferent at zero. The bin adds max(0,x) to
expected private advantage. Sum bin probabilities only where x is positive
to get the strictly preferred diversion rate. A finer partition weakly
improves private value because max(0,x+y) ≤ max(0,x)+max(0,y);
it need not raise or lower the diversion rate monotonically.

| Paired support fixture | Blind advantage | Compliance bit | Diversion bit | Both bits |
| --- | ---: | ---: | ---: | ---: |
| Persistent | 1 | 1 | 1 | 1 |
| Mixed | 1 | 1 | 1891/1512 | 25/18 |
| Switching | 1 | 503/378 | 1259/756 | 1259/756 |

In the mixed fixture, the diversion bit makes an incumbent strictly
prefer diversion on 1009/1512 of rosters, versus 1 when blind and 29/36
with both bits. The compliance bit alone does not change the decision.
In the switching fixture, the diversion bit gives the **same optimal
private value as both bits**: a removal under diversion never coincides
with a removal under compliance, so it identifies exactly the sole case
where full information would reject diversion. The compliance bit alone
yields a strictly preferred diversion rate of 503/1512; adding the other
bit raises it to 1009/1512. The unconditional recall margins alone
would not distinguish those responses.

**Lean 4** [proves the weighted coarsening inequalities](../lean/BallotPartialInformation.lean)
after common scaling and checks the mixed-fixture payoff arithmetic.
The Python receipt groups the pinned joint distribution. This proves
nothing about whether real signals reveal counterfactual voter decisions,
how elections are administered, social welfare, or which regime performs
better. No new simulator worlds or defaults, and no empirical inference.

Reproduce: `python3 -m validation.paired_ballot_partial_information.assay`.
[Exact report](../validation/paired_ballot_partial_information/report.json).

# Accountability: a one-deviation incentive model

## Scope

This optional, standalone module asks whether a stipulated risk-neutral officeholder
has a private incentive to deviate from a promise not to divert resources. It is **not**
a model of institutional survival, hereditary genetics, regime replacement, or an
empirical comparison of monarchy and republics. It does not update the resource
kernel or the demographic simulation. It supplies a small explicit incentive
mechanism for future integration rather than treating political labels as payoffs.

The mathematical quantities are hypothetical payoffs in one common unit. Neither
linked ethnocentrism paper estimates these parameters or demonstrates this model.

## Assumptions and exact calculation

Let:

- `r >= 0` be the immediate **net private gain** from diversion before detection
  consequences. Concealment costs already included in `r` must not be charged again.
- `0 <= q <= 1` be the probability of an effective detection/enforcement event.
  Merely observing misconduct without an enforceable consequence is insufficient.
- `L >= 0` be the penalty upon that event. Include any clawback in `L`; the model
  does not independently subtract the diverted gain a second time.
- `0 <= delta <= 1` discount future payoffs.
- `V >= 0` be the continuation payoff lost upon that event.

Compliance has zero incremental payoff. The difference between diversion and
compliance is:

`advantage = r - q * (L + delta * V)`.

A positive difference favors diversion; a negative difference favors compliance.
Zero means **indifference**, not strict compliance. This comparison assumes both
penalty and continuation loss occur upon the same effective event. It ignores risk
aversion, erroneous accusations, strategic concealment, variable detection,
coalitions, transition costs, and endogenous continuation values. Such mechanisms
would require further parameters and decisions, not reinterpretation of this
formula.

When `L + delta*V > 0`, the minimum `q` for weak deterrence is
`r / (L + delta*V)`. A threshold exceeding one is explicitly reported as
unattainable, not clipped. If the denominator is zero and `r > 0`, no detection
probability deters diversion. If both are zero, every probability yields a tie.

Python evaluates all quantities with `fractions.Fraction`. Input accepts integers,
Fractions, or rational/decimal strings. Booleans, floats, nonfinite values, negative
parameters, and probabilities outside `[0,1]` are rejected. JSON represents exact
rational quantities as strings; `null` is used for a nonexistent finite threshold.

## Transfer accounting is not deadweight loss

`diversion_ledger` illustrates a distinction that an institution-level model must
preserve. A transfer of 10 units from residents to an officeholder creates changes
of -10 and +10, summing to zero under unweighted accounting. It can still be
unfair, harmful to residents, or politically destabilizing, but it is not itself
an aggregate destruction of 10 units.

If concealment consumes 2 units and production damage destroys another 3, the
changes become +8 for the officeholder and -13 for residents: aggregate loss is
5, not 15. Those two costs are explicitly stipulated real losses here. These are
value-unit accounting examples, not physical transactions in the resource kernel.
Distributional welfare weights would be a further, declared normative choice.
Detection penalties are excluded from this illustrative pre-detection ledger;
penalty transfers and actual enforcement resource costs must likewise be separated
in any extension.

## Deterministic sensitivity results

`examples/accountability_sensitivity.json` enumerates all 75 combinations of:

- private gain: `0, 1, 3, 5, 10`;
- effective detection: `0, 1/4, 1/2, 3/4, 1`;
- penalty: `0, 2, 5`;
- fixed discount `9/10` and continuation value `5`.

Results: **37** favor diversion, **35** favor compliance, **3** are indifferent.
These are counts in an arbitrary parameter grid, not probabilities of misconduct,
frequencies of actual political systems, estimated causal effects, or evidence that
one institutional family is more stable.

The six label controls apply the exact same parameters to “hereditary executive”
and “elected executive.” For each, with `r=3, L=2, delta=9/10, V=5`:

| Effective detection q | Diversion advantage | Decision |
|---|---:|---|
| 0 | 3 | divert |
| 1/2 | -1/4 | comply |
| 1 | -7/2 | comply |

The labels never enter the calculation. Thus an accountable hereditary executive
can prefer compliance, while an unaccountable elected executive can prefer
diversion. The model does **not** assume that succession rules have no real effects;
it simply does not yet supply a mechanism connecting those rules to `q`, `V`, or
other parameters. Such a connection needs explicit modeling and independent
support.

## Reproduction and tests

From the project root:

```sh
python3 examples/accountability_generate.py
python3 -m unittest discover -s tests -p test_accountability.py -v
```

The generator performs exact deterministic enumeration and needs no seed or
third-party packages. It is not a Monte Carlo population simulation. Tests cover
replay, matched-label controls, threshold equality, zero-consequence and impossible
threshold cases, monotonicity in detection, transfer conservation, real losses,
parameter validation, immutable inputs, and JSON reproducibility.

## What a future institution-level experiment must add

A profitable deviation can falsify a specified incentive-compatibility claim. It
cannot establish that an institution will collapse. The latter requires mechanisms
for detecting grievances, organizing replacements, bargaining, resistance,
coercion, succession, and exit. A regime can retain power despite low resident
welfare. Conversely, effective accountability can exist under different succession
rules. These mechanisms must be measured separately from welfare and demographic
fitness rather than hidden in a single “regime reward.”

The [ballot voice discipline exercise](BALLOT_VOICE_DISCIPLINE.md) models
removal as a strict-majority decision conditional on which votes count.
It isolates the removal-probability difference between diversion and
compliance rather than treating all removal risk as a sanction.


The [shared-collection fixture](SHARED_COLLECTION_STOCK.md) asks when
two enforcement notices compete for the same collectible balance.

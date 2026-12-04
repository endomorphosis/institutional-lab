# No pure replacement equilibrium does not mean no mixed one

The [v26 continuation model](COALITION_ENFORCEMENT.md) leaves a round
unplayed when its equilibrium search finds no pure action profile.
That is an explicit limitation of the runtime, not evidence that the
incumbent is safe under every solution concept. This read-only assay
answers a narrower question: what does independent mixed Nash predict
for that one already-archived payoff table?

## Frozen decision, not a rerun

The pinned [v26 record](../validation/v26_coalition/integrated_trajectories.json)
has three due-signal, unplayed rounds at the start of its `no_pure` case.
The replay extracts the decision inputs and checks that the three rounds
have the same two-actor payoff and outcome table, even though their
accounts change. It uses the model's existing action labels: stand
down (S), support the lawful nominee (L), and support the alternative
captor (C). These are abstract model states and payoffs, not advice
about replacing a government. A due signal is also not independent
verification of wrongdoing. All three archived rounds have no chosen
profile and zero recorded operation debit. Tick 4 has a different
affordability set, and the archive records a selected pure lawful
installation there. It is not the mixed family's next step.

## Exact conditional result

For the row actor, S beats L by 7, 3, and 5 payoff units against the
three column actions. L thus has zero mass at equilibrium. If `p` is
the row probability of S, the column actor's payoff advantage of L
over either S or C is `5p−3`. If `q` is the column probability of L,
the row actor's payoff advantage of S over C is `3−4q`.

If `p<3/5`, the column actor would give L zero weight, which would make
S strictly best for the row actor, a contradiction. If `p>3/5`, the
column actor would play L with certainty, which would make C strictly
best for the row actor, also a contradiction. Thus `p=3/5`; the row
actor mixes both remaining actions and so `q=3/4`. The complete
independent mixed Nash family for this table, in S/L/C order, is

- row: `(3/5, 0, 2/5)`;
- column: `(1/4−z, 3/4, z)` with `0≤z≤1/4`.

Column S and C tie in payoff on the relevant rows, but they are not
equivalent for who takes office. Using independent product weights:

| Terminal outcome or debit | Exact conditional value |
| --- | ---: |
| Lawful installation | 9/20 throughout |
| Capture | `z`, from 0 to 1/4 |
| Incumbent remains | `11/20−z`, from 3/10 to 11/20 |
| Expected operation debit | `69/20+3z`, from 69/20 to 21/5 |

The replay checks payoffs, unilateral deviations, outcomes, and debits
at both endpoints and the midpoint. The symbolic family matters: a
unique lawful-installation probability does not imply a unique risk of
capture or burden on accounts. No selector or prior over `z` is supplied.

## Proof, model, and evidence

**Formal proof.** Lean 4 checks strict dominance in the fixed table,
the scaled integer best-response conditions and their exact solution,
and the constant lawful product mass. Integer masses on a common
positive scale cover rational mixtures; the affine payoff derivation
also gives the interval for real `z`. Lean does not prove the archive
or Python adaptor correct.

**Model result.** This is a mixed continuation-equilibrium calculation,
not a selected outcome, an equilibrium of the entire society, or a
rerun of the three archived rounds. Multiplying or chaining these
probabilities would ignore that different outcomes and debits can
alter the next round's state. It does not change the pure-only runtime,
relabel an unresolved round, or assert that correlated play has the
same implications.

**Empirical evidence added: none.** A future comparison should
distinguish lack of pure coordination, the range of outcomes permitted
by richer models, and verified changes in custody or actual authority.
The archive cannot identify how a real oversight institution selects
an outcome or whether any regime is more stable.

## Reproduce

```sh
python3 -m institutional_lab.coalition_mixed_witness | diff -u validation/coalition_mixed_witness/report.json -
python3 -m unittest discover -s tests -p test_coalition_mixed_witness.py -v
```

# How long until a strategy boundary is first reached?

The stationary institutional-revision report does not describe how rapidly a
particular initial state first reaches another. This separate opt-in diagnostic
calculates exact expected first-passage **strategy update counts** for all twelve
existing empirical labor/exit endpoint stress environments. Existing reports,
source data, defaults and Moran functions are unchanged.

## Conditional model and units

States 0..4 count honor-service strategy owners in a constant-N revision toy.
They are not 1,000 resident-equivalents, CPS labor states, or SHED respondents.
All adapter L/B/S/g/loss values are stipulated decision-date PV per
adult-equivalent. A revision step is **not a calendar month**. Repeated fixed
payoffs are a strategy-update assumption, not a cash-flow ledger that repeatedly
charges the same twelve-month loss. No additional discount or currency conversion
is applied. The offset 20 and baseline 10 alter selection and are substantive,
not harmless numerical shifts. All preceding fiscal, transport, common-priority,
divisible-mass and unknown-association limitations remain.

`first_passage(rows)` accepts exact birth–death rows `(down,stay,up)` and returns
a matrix `expected_updates[start][target]`. `expected_hitting_updates(rows,
start=i,target=j)` selects one entry. Diagonal times are zero: the target has
already been hit. Self-loops count as updates. Every adjacent edge must have
positive probability, making the finite chain irreducible. Positive mutation is
retained, unlike the earlier zero-mutation fixation calculation.

## Exact algorithm

Let U_i be the expected time from i to i+1, D_i from i to i−1. First-step
conditioning and the requirement to cross adjacent states give

- U_0=1/u_0; U_i=(1+d_i U_{i−1})/u_i.
- D_N=1/d_N; D_i=(1+u_i D_{i+1})/d_i.

Passage times between nonadjacent states are sums of the intervening expected
edge-passage times, by the strong Markov property. This is not an approximation
or a finite-horizon truncation. The report also gives endpoint commute time and
mean uninterrupted boundary holding durations, including the departing update.
These durations are 1/mutation=100 updates in every retained scenario.

The exact renewal check is
`pi_N = holding_N/(holding_N + E_{N−1}[tau_N])`, and analogously at zero.
The runner verifies this against the existing exact stationary law. First hitting
all-H is **not permanent**: mutation continues afterward. Expected hitting times
are not mixing times, finite-horizon success probabilities, or empirically
calibrated time forecasts. Different endpoint losses are stress scenarios, not
bounds on first-passage uncertainty.

For example, fitted-core ample-slot upper-loss stress gives mean H fraction
about .815, but expected all-D→all-H passage is about 264.91 updates and the
reverse about 1,247.51. Identity-core counterpart gives about 250.63 and 1,600.53.
These differences follow stipulated revision dynamics, not causal regime evidence.

## Validation and reproduction

Rows must be lists/tuples of exact integers or Fractions (no bool/float/string),
with 3..5 states, exact row sums 1, nonnegative entries and valid boundary zeros.
Input fractions are capped at 4096 bits; recurrence and output results at 12000
bits, before serialization. The small fixed state bound limits intermediate
work. Excessive arithmetic raises rather than rounds; no global integer-string
conversion limit is disabled. Start/target indices are strict bounded integers.

```
python -m empirical.v24.institutional_first_passage --output /tmp/passage.json
python -m unittest discover -s tests -p test_institutional_first_passage.py
```

The runner verifies existing CPS/SHED source hashes, retains all twelve cases,
links exact revision and attainable endpoint witnesses by hashes, refuses
existing outputs and output paths inside the empirical input tree. Retained result:
`validation/institutional_first_passage/stress_assessment.json`.

Tests independently solve rational linear equations for every target, check
Poisson identities, symmetry in the neutral model, mutation near both boundaries,
renewal identities, a hand-solvable chain, immutable inputs, malformed inputs,
report reproduction and output/source-path protection. No new empirical source,
observed behavioral rate, default change or Lean theorem is introduced.

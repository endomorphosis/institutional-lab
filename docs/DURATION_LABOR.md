# Opt-in duration-dependent labor-state propagation

`duration_labor` propagates exact joint mass over E/U/N and consecutive periods
in the current state. Same-state steps increment age; any state change resets
age to one. The initial state has age one explicitly, rather than silently
assuming the unknown elapsed-duration mix of survey respondents. Inputs supply
one matrix for each age 1..12, with horizons 0..12. The endpoint may have age13,
but no transition out of that age is needed within the supported horizon.

Every step retains state shares, state-age masses and uninterrupted initial-
state survival. Expected occupancy counts indices0..h-1. Homogeneous repeated
matrices exactly recover the preceding Markov spell diagnostic. Inputs use
128-bit normalized fractions and propagated masses have a 12,000-bit guard;
no simulation draws, population-sized loops or default model changes occur.

```
python -m empirical.v24.duration_labor --output /tmp/duration.json
python -m unittest discover -s tests -p test_duration_labor.py -v
```

The retained sensitivity uses the pooled 24-month source matrix for age one.
At ages>=2, each state's exit odds are multiplied by 1/2, 1 or 2, preserving
relative destinations conditional on exit. Absorbing/zero-stay states stay
well-defined. These multipliers are illustrative assumptions, not confidence
limits. Aggregate source rows are not age-one estimates: even the first-step
bridge is unvalidated. Later aggregate transitions need not match source rows.

For initial U, results after 12 transitions are:

| Later exit odds | Endpoint U | Uninterrupted U | U periods, indices0..11 |
| --- | ---: | ---: | ---: |
| Half | 1.824616% | 0.335053% | 2.409653 |
| Unchanged | 2.319268% | 0.011214% | 2.075293 |
| Double | 3.657015% | 0.000103% | 1.986011 |

All three share the same first-step state distribution. Higher exit odds reduce
uninterrupted U survival here, yet raise endpoint U membership because all
states' later hazards and return paths change. This illustrates why endpoint
shares, spell survival and accumulated occupancy are distinct outputs, not a
validated unemployment-duration response to policy.

Independent path enumeration checks age resets, survival and occupancy. Tests
also verify homogeneous reduction, absorbing/deterministic boundaries, guards,
first-step equality, report reproduction and CLI protection. No individual spell
data, elapsed-duration sampling correction, frailty, open-population mechanisms,
Lean theorem, causal institutional comparison or society validation is claimed.
The existing aggregate empirical fit and unfavorable forecast benchmarks remain
unchanged; this is a separate opt-in sensitivity mechanism.

## Prevalent initial spells

`prevalent_duration_labor(initial_state, initial_age_weights, age_matrices,
horizon)` is a separate opt-in generalization. The weight at zero-based index k is the
initial mass at consecutive age k+1 within the same E, U or N state. Supply up
to 12 weights, normalized and nonnegative, and up to 23 age-indexed transition
matrices, with at least `max_positive_initial_age + horizon - 1` matrices for a
positive horizon. At horizon zero no matrices are needed. Each state-age mass
is advanced exactly; the returned no-first-exit mass follows each starting age
separately, so a later return does not count as uninterrupted survival. The
existing age-one API and default models are unchanged.

For a small constructed example, let E be absorbing, U have a one-half chance
of remaining U at ages one and two, and a three-quarter chance at age three.
Starting at U age one versus age two gives identical first-step state shares,
but the two-step U shares are 1/4 and 3/8 respectively. These are model results
under stipulated matrices and ages, not empirical estimates. The model does
not infer the initial age mix, correct length-biased sampling, estimate hazards
from CPS aggregates, establish causal effects, or validate a whole society.
An independent path enumeration and the age-one reduction test check the new
implementation; no formal proof is claimed.

```
python -m unittest tests.test_prevalent_duration_labor -v
```

The prevalent model also reports `first_exit_history`: for each transition,
E/U/N destination masses for the **first** departure from the initial spell,
their cumulative totals, and the remaining uninterrupted mass. These partition
the stipulated initial mass exactly at each step. The initial-state destination
entry is always zero; later returns and repeat departures cannot be counted as
first exits. At horizon zero the first-exit history is empty. Destination masses
are unconditional probabilities under the supplied age mix and matrices, not
observed frequencies or causal estimates. No new formal proof or empirical spell
validation is asserted.

Each first-exit entry also gives `at_risk_mass` before that transition and
`conditional_destination_hazards`: the step's first-exit destination masses
divided by that pre-transition uninterrupted mass, in E/U/N order. The risk
set excludes those who exited and later returned. If no mass remains at risk,
the entire hazard vector is null (undefined), not zero. When mass is at risk,
zero means no transition to that destination. Hazard sums are the probability
of any first exit conditional on survival to the beginning of the step. A
changing survivor age mix can change these hazards even with fixed age-specific
matrices. These are exact model probabilities under stipulated inputs, not
empirically estimated hazards, confidence bounds, or formal proofs.

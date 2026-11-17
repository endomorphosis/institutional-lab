# Formal count inequalities for uncertain roster membership

`lean/RosterEnvelope.lean` proves five natural-number statements in Lean 4.19.0
with Std only. They establish the denominator-cleared algebra behind the
[roster-completion bounds](RESIDENTIAL_MOBILITY_ROSTER_BOUNDS.md), also used
for [count-pooled wave bounds](RESIDENTIAL_MOBILITY_WAVE_BOUNDS.md).

## Counts and assumptions

- n: known eligible population; u: optional population.
- l,h: lower and upper event-count bounds in the known cohort.
- x: a completed known-cohort event count, with l ≤ x ≤ h ≤ n.
- m: included optional members, with m ≤ u.
- y: their event cases, with y ≤ m.

All variables are natural numbers, so nonnegativity is part of their types.
For a nonempty completion, the event share is `(x+y)/(n+m)`. The envelope is
`l/(n+u)` through `(h+u)/(n+u)`.

## Proved statements

1. `maximum_denominator_positive`: m ≤ u and n+m > 0 imply n+u > 0.
2. `lower_envelope`: l ≤ x and m ≤ u imply
   `l*(n+m) ≤ (x+y)*(n+u)`.
3. `upper_endpoint_monotone`: h ≤ n and m ≤ u imply
   `(h+m)*(n+u) ≤ (h+u)*(n+m)`.
4. `upper_envelope`: x ≤ h ≤ n and y ≤ m ≤ u imply
   `(x+y)*(n+u) ≤ (h+u)*(n+m)`.
5. `completion_envelope`: combines the lower and upper inequalities under all
   stated count constraints.

No Lean statement performs division. **n+m > 0 is needed for their ratio
interpretation**, after which statement 1 supplies the other positive
denominator. At an empty completion the cross-products can both be zero;
this does not make 0/0 a defined share. The Python diagnostic marks shares
conditional on a nonempty completion, and emits null bounds if no nonempty
completion is possible.

The h ≤ n premise is essential. A compiled regression gives h=2,n=1,m=0,u=1,
where the upper-endpoint inequality fails. Other regressions cover optional
membership/nonmembership and zero-count algebra without assigning a ratio.

## Reproduce and scope

```sh
bash lean/check.sh
python3 -m unittest empirical.tests.test_roster_envelope_formal_bridge -v
```

The module is included in the default Lean build, named-theorem axiom audit
and regression gate. Executable bridge tests enumerate small count completions,
compare rational shares with the Python `expand_interval` outputs, and exercise
200 large-integer cases, invalid premises and empty-denominator behavior.
These checks are **not a formal refinement proof of Python**.

Lean does not verify how snapshots produce n/u/l/h, geography consistency,
birth dates, conditional cohort membership, the multi-wave summation code or
an entire modeled observation pipeline. It establishes finite-count inequality
validity under the explicit assumptions, not sharpness under every shared
person/dwelling constraint. Optional completion independence is not assumed
as a stochastic fact; the envelope relaxes possible cross-record constraints.
No survey-uncertainty claim, empirical calibration, causal institutional result
or simulator-default change follows. Existing empirical reports are unchanged.

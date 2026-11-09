# Jointly feasible aggregate labor-state change bounds

The prior stock-flow diagnostic gives sharp individual cell bounds, but summing
six off-diagonal cell maxima need not be feasible. With both margins uniform,
that sum is 2 despite total mass being 1. `identify_turnover(p, q)` instead
bounds the aggregate mass whose E/U/N label differs between endpoints:

- Minimum: `1 - sum_i min(p[i],q[i])`, equal to total variation of the margins.
- Maximum: `1 - sum_i max(0,p[i]+q[i]-1)`.

Each bound has a single jointly feasible exact rational transport witness.
The construction fixes diagonal mass at its maximum or minimum, respectively,
then uses shortest augmenting paths in a fixed eight-node off-diagonal network.
The row and column sums are checked after completion. At most one diagonal
minimum can be positive. The off-diagonal completion is feasible: single-row
capacity constraints are satisfied by these diagonal choices, and any two
rows have all three destinations as neighbors. This is an analytical argument
and Python implementation, not a Lean-checked proof.

This counts endpoint label differences, not within-month transitions and
returns, job/employer turnover, institutional exits or migration. Zero rows
remain valid. Inputs are exact normalized shares with 128-bit fraction bounds;
there is no population-sized iteration or numerical optimizer.

```
python -m empirical.v24.turnover_identification --output /tmp/turnover.json
python -m unittest discover -s tests -p test_turnover_identification.py -v
```

The retained illustration uses all 24 one-month stock-margin pairs. For
December 2022 to January 2023, possible endpoint state-change mass ranges from
approximately 0.112404% to 79.664370% under the hypothetical closed-population
assumption. These are feasibility bounds, not measured turnover or confidence
intervals. They show why stock fit alone cannot calibrate aggregate mobility.
Actual CPS gross flows contain additional information and are not replaced
with these witnesses.

Real CPS populations are open, with changing totals and external-universe
flows. Separately normalizing stocks does not remove those mechanisms or survey
adjustment discrepancies. The same inspected revised-vintage data and source
hash checks are used; no external authentication, new holdout or causal regime
evidence is established. Existing forecasts/defaults are unchanged and society
validation remains false.

Tests enumerate all four-person nine-cell joint tables, compare observed
aggregate extrema for every margin pair, and check both witnesses, boundary
cases, input guards, report reproduction and protected CLI outputs.

# Stock fit does not identify individual transitions

`identify_stock_flows(p, q)` accepts exact three-state probability margins.
Conditional on a closed fixed population, a joint transition mass x[i,j] obeys
`max(0, p[i]+q[j]-1) <= x[i,j] <= min(p[i], q[j])`.
The bounds follow from nonnegativity and row/column conservation. Each endpoint
is attainable: the implementation fixes that cell, exhausts its remaining row
and column, then fills the remaining rectangle. Returned rational witnesses
have exactly the supplied margins. These are sharp **individual cell** bounds;
all lower or upper endpoints need not be jointly attainable in one table.

Dividing a cell's bounds and witness row by positive p[i] gives conditional
transition probabilities. A zero-mass origin row is undefined and returned as
null, rather than fabricated zero probabilities. Input fractions are bounded
at 128 bits; the fixed nine-cell computation has no population-sized loop.

This directly exposes a calibration gap: matching initial and final state
shares does not establish the individual gross flows between them. Even equal
margins can support both retention and substantial turnover. For a simple
p=q=(1/2,1/4,1/4), the E-to-E mass can range from zero to one half.

```
python -m empirical.v24.stock_flow_identification --output /tmp/stock-bounds.json
python -m unittest discover -s tests -p test_stock_flow_identification.py -v
```

The retained illustration covers all 24 available one-month forecast endpoints,
using separately normalized observed stock margins, not predicted margins.
For December 2022 to January 2023, the conditional U-to-E probability spans
0 to 1; U-to-U spans 0 to approximately 0.993902. These broad possibilities
are not estimates, statistical uncertainty intervals, or actual measured flows.
The retained CPS core gross-flow observations contain information beyond these
stocks and must not be discarded in favor of arbitrary witnesses.

The real source universe is open and changing: entry/exit, survey adjustments
and changing totals mean these closed normalized couplings are hypothetical.
Normalization does not identify missing people or eliminate those mechanisms.
Source hashes are verified, not externally authenticated; the sample is the
same inspected revised-vintage development data, not a holdout. No model
forecast, default society mechanism or calibration flag changes. Mathematical
feasibility and Python tests are not a Lean-checked theorem, empirical support
for an institutional regime, or society-model validation.

Tests enumerate every integer nine-cell transport allocation for three people,
group by margins, compare independently observed cell minima/maxima, and audit
every witness and conditional row. Additional tests cover nonidentification,
zero rows, invalid exact inputs, CLI protection and report reproduction.

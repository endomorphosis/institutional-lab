# Common-uniform survivor labor shocks

The existing cohort simulator draws every survivor's next E/U/N state
independently. `institutional_lab.common_shock_cohort` supplies an explicit
alternative, leaving all old APIs, default output and independent seed paths
unchanged. This new scenario preserves each resident's conditional transition
row exactly while changing cross-resident dependence.

## Exact bounded quantile construction

`common_uniform_intervals(matrix)` unions 0, 1 and the two internal cumulative
breakpoints from each E/U/N origin row. At most seven positive-width intervals
result. Within an interval every origin row maps to one fixed destination
category. Sample one interval with probability equal to its exact rational
width, then apply its mapping to every survivor's **pre-transition** state.
No floating-point quantile or per-person correlated draw is used, and no
combinatorial state enumeration is needed.

Rows retain the 32-bit exact probability guard. Interval and joint integer
sampling denominators must fit 128 bits, checked before simulation. Exact
marginal identities are verified by summing interval widths for every origin
and destination. Two-row marginals match the earlier tiny common-uniform
transport law. The category order E/U/N is nominal and arbitrary: this is not
an identified positive correlation measure or an extremal uncertainty bound.

A fresh shock is drawn each opportunity, after policy revision and actual
priority admission. It is shared only among that opportunity's survivors;
departed residents never transition. It is not reused for policy or admission
and is not a persistent latent resident type. Labor remains policy-invariant,
and one source month per opportunity remains an imposed clock bridge.

Empty rosters consume no labor draw. With a single survivor or only deterministic
survivor rows, the original per-survivor draw convention is used because the
labor law already coincides. This preserves identity/single-survivor seedwise
paths; deterministic draws may consume RNG despite carrying no uncertainty.
Otherwise one interval draw replaces many independent draws, changing later
random-number consumption. Common seeds do not imply matched causal paths.

## API and scope

`simulate_common_shock_cohort` has the existing trajectory signature and limits
(100 residents, 12 opportunities and the person-opportunity work cap), and uses
priority admission, asynchronous revision, rolling values and static resident
eligibility. `common_shock_ensemble` retains the same fixed-configuration,
distinct-seed, run-level moment/MCSE guards. Unique schemas and coupling metadata
prevent the old opportunity auditor from falsely accepting this new replay law;
that auditor intentionally rejects the new schema.

All fiscal timing and immutable baseline traits are unchanged. Expected PV
beliefs still use the same marginal matrix: adding dependence does not change
an individual risk-neutral expected continuation value. It can change joint
labor outcomes and their downstream consequences. These covariances are not
measured by CPS transition marginals and are not a calibrated joint forecast.

## Source-linked comparison

```
python -m empirical.v24.common_shock_cohort --output /tmp/common-shock.json
python -m unittest discover -s tests -p test_common_shock_cohort.py -q
```

The runner uses the same source-margin n=100 cohort, balanced and E-first
assortative ownership, eight declared seeds 0..7, six opportunities, capacity
25, priority admission and existing fiscal/noise assumptions. Every independent
case exactly reproduces the previous source-margin report. Both couplings fill
25 slots in these sample paths, with identical sample owner departure means
9.375/15.625, but sample fiscal totals differ. Balanced aggregate mean is about
14589.75 under independent labor and 15431.34 under the common shock. These
are conditional sample diagnostics, not a population equality/inequality,
causal comparison, fairness ranking or welfare judgment.

CPS supplies marginal rows only; ownership, priority, fiscal rewards, policy
cadence and cross-person dependence remain assumptions. Earlier marginal-core
forecasts lost to persistence. Conditional MCSE does not capture uncertainty in
these inputs, and no whole-society validation follows from exact marginals.

Tests independently enumerate rational quantile tickets, compare all two-row
marginals with the tiny transport, replay 12-resident histories/fiscal flows,
check simultaneous state mapping, default/identity/single-survivor parity,
local RNG and immutable inputs, prefix/order reproduction, denominator/input
guards, old report equality and safe CLI output. Logs are saved in the sibling
`institutional-common-shock-deliverable` directory.

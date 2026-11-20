# Swedish wealth-tax repeal: an annual registered outflow target

Actual policy-responsive border crossings are a more direct empirical
constraint than descriptive residential move counts. This contract pins one
working-paper result from [Jakobsen, Kleven, Kolsrud, Landais,
and Muñoz, *Taxing Top Wealth*](https://www.nber.org/system/files/working_papers/w32153/w32153.pdf),
NBER Working Paper 32153 ([DOI](https://doi.org/10.3386/w32153)), **January
2026 revision**. The coefficient is transcribed, not re-estimated from the
restricted administrative data. Other revisions, the journal version,
and the paper's other estimates are not substituted for this target.

| Dimension | Contract |
|---|---|
| Population | Swedish linked administrative wealth and migration study population; individuals grouped by predicted household net wealth |
| Contrast | Predicted top 2% versus the band between top 20% and top 10% (percentiles 80–90); the prediction approach uses pre-reform information to address changes in post-repeal reporting |
| Boundary and denominator | Sweden at the beginning of a calendar year to outside Sweden at its end, among group-year individuals at risk of leaving, not a share conditional on being a mover |
| Outcome and horizon | Annual registered **gross out-migration** flow probability; one calendar year per observation, 2001–2013 estimation window |
| Policy variation | 2007 Swedish wealth-tax repeal. The statutory marginal rate above the exemption fell from 1.5% to zero; the top-2% effective average rate on all household net wealth fell about 0.5 percentage points |
| Regressor and design | Equation 4: log(1 − group effective average wealth-tax rate), instrumented by treated-group × post-repeal, with group and post indicators in group-year 2SLS |
| Target | **−0.168** in annual probability-fraction units per log net-of-tax-rate unit; **0.053** printed standard error |

The linked datasets, groups, and flow outcome are documented in Sections
3.1 and 5.1–5.2. The exact printed point and parenthetical standard error
are the **predicted wealth** row in Figure 3B (manuscript p.44, PDF p.45);
the observed-wealth row is a separate estimate with a shorter window.
Figure 4A plots Equation 4's 95% intervals; numerical endpoints are not
transcribed. Figure 3B's shaded bands refer to the Equation 3 event-study
coefficients, not the Equation 4 slope. We do not claim to reconstruct
the exact microdata cell counts, weighting, or finite-sample inference.

The negative sign is with respect to the **net-of-tax** regressor:
an increase in log(1 − tax) is associated with lower outflow. Near the
rates studied, the paper interprets its rounded slope as about **+0.17
percentage points** of annual outflow per **+1 percentage point** of
effective wealth tax. This is a local scaling interpretation, not an
exact log transformation, an extrapolation to arbitrary tax rates, or a
0.17% universal probability of exit. The flow indicator can miss
departures that reverse within the year. It is distinct from net migration,
a steady-state taxpayer stock change, or the total number of crossing events.

## What the comparison requires

A causal reading of the authors' estimate rests on a credible
counterfactual trend for the treated group, no contaminating control-group
response or differential coincident shocks, stable enough risk and
measurement definitions, and a relevant first stage. Interpreting the
2SLS slope as an effective-tax response also requires excluding other
differential paths through the reform instrument. The authors report
pre-trend checks and discuss other tax reforms and wealth measurement;
these support, rather than prove, the necessary assumptions. The episode
is not a randomized reform, and the contract does not grant external
validity for other populations, borders, or jurisdictions.

The typed check asks for explicit population and treatment/control groups,
border direction, at-risk denominator, outcome, units, calendar horizon,
window, reform, regressor and estimator. It requires callers to declare
whether their candidate is a study comparison or a simulation. A simulation
must additionally supply explicit mappings/justifications for population,
border and clock, policy/exposure, risk set/estimator, and comparability/
identification before a numerical difference can be returned. The checker
tests declarations, not their truth. Even on success the label is
`conditional_comparison_only`, not external validation or calibration.

The runnable toy example uses a hypothetical change of +.005 in the log
net-of-tax-rate regressor with flat control outflow. Two distinct treated
before/after levels each give the same Wald slope of −.168. That exact
arithmetic is not the study's 2SLS replication. It shows why the slope
alone cannot identify either flow level. Nor do gross registered
departures reveal every resident's feasible outside options, or supply
net fiscal revenue, replacement, avoided costs, discounting, or the
owner's incentive comparison. The [synthetic identification witness](../../docs/EXIT_HISTORY_WITNESS.md)
shows how that latter inference can fail even with full realized histories.
The study's separately estimated fiscal or economic outcomes are not
equated with either departures or owner loss here.

## Reproduction

Download the pinned PDF from the link above and run
`python3 -m empirical.policy_exit.wealth_tax_target /path/to/w32153.pdf`.
The command verifies exact bytes and emits the typed signature, source-reported
estimate and uncertainty, scope refusals, and toy arithmetic. Only aggregate
metadata is tracked, not the source PDF or administrative microdata.
`python3 -m unittest empirical.tests.test_wealth_tax_target -v` tests
the exact arithmetic, scope guards, compatibility and receipt.

[The synthetic design check](WEALTH_TAX_DESIGN.md) reconstructs annual
group-year risk sets and exact residualized 2SLS without claiming a
replication of the restricted study data.

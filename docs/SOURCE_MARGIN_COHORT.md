# Source-margin cohorts with synthetic ownership associations

This increment replaces the illustrative half-U/half-E population with a
bounded integer approximation to retained December 2023 **stock** margins.
It does not identify the joint distribution of ownership and employment.

`institutional_lab.source_margin_cohort.construct_cohorts(stock_counts, n=100)`
accepts three exact nonnegative E/U/N stock masses and an even cohort size
2..100. `hamilton(shares, n)` is a separate exact largest-remainder helper.
Stocks are normalized to rational shares, multiplied by n, floored, and
remaining units awarded by largest fractional remainder. Ties follow E/U/N
order. Counts sum to n, and each count differs from its quota by less than one
unless it is exact. No random rounding, optimization or future outcome enters.

## Source and integer margins

The runner reads the unique December 2023 row's E/U/N columns, validates bounded
plain decimal tokens before Fraction conversion, and retains the raw stock row
and hash. The full retained CSV schema/calendar is checked. Published stocks
are 161058 / 6329 / 100603 thousand people. They yield 60 E, 2 U and 38 N at
n=100. These are seasonally adjusted published rounded stocks; no additional
seasonal adjustment is applied. Stock shares are not conditional flow shares.
A cohort of 100 is neither the CPS sample nor 100 observed survey respondents.

The transition matrix is separately pooled from January 2022–December 2023
core flow masses using the existing exact pre-origin fit. Revised-vintage
source data are already inspected development material, not a new holdout.
Changing valid 2024 observations leaves the entire assessment unchanged.
Source verification/hash metadata for the whole file can of course detect
such changes; it does not feed model construction or fitting.

## Same stock margins, different ownership

Both scenarios use identical resident IDs, initial labor states, baseline
eligibility and priority ranks. Priorities are assigned **before ownership**
by round-robin traversal E/U/N, skipping exhausted states. This is a synthetic
state-dependent order, not an independent random priority distribution.

* **Balanced:** Hamilton-apportion each integer state count into owner 0's n/2
  slots; owner 1 gets the remainder. Within each state, even-index IDs go to
  owner 0 first. States split as evenly as integers permit, but remainder ties
  can favor owner 0 and assignment still associates with priority. No perfect
  independence is claimed. Here each owner has 30 E, 1 U and 19 N.
* **Assortative:** owner 0 fills n/2 slots in the declared E/U/N state order;
  owner 1 receives everyone else. Here the tables are 50/0/0 versus 10/2/38.
  This is an E-first label/order scenario, not an economic ranking of U and N,
  observed sorting or an optimized institutional arrangement.

Every scenario has exactly 50 residents per owner at the default size and the
same aggregate 60/2/38 margins. All baseline residents remain affordable and
D-only demand. Neither those flags nor ownership/priority associations are
inferred from CPS; SHED is not used.

## Coupled simulation comparison

```
python -m empirical.v24.source_margin_cohort --output /tmp/source-cohort.json
python -m unittest discover -s tests -p test_source_margin_cohort.py -q
```

Eight declared seeds 0..7, six opportunities, 25 persistent shared slots,
rewards 6/1/2, gain 40 per current resident, discount 19/20, rolling horizon 12,
noise 1/10 and initial HH remain fixed. Both priority and uniform-lottery
admission use the unchanged cohort simulators and compact run-level estimator.
Each ensemble has 4,800 person-opportunities, within its work cap.

All displayed runs fill 25 slots. Mean owner departure counts are 9.375/15.625
in every displayed case, while fiscal totals differ: balanced priority has
approximately 7544.53/7045.22, versus assortative priority 8295.91/6681.64.
These are conditional sample outcomes, not exact equality of departure laws
or evidence that source margins identify an institution's effects. Fiscal
rewards, clock coupling and decision rules remain stipulated. Shared seeds
are not matched causal paths; conditional MCSE is not empirical uncertainty.
The source core previously lost to persistence in inspected development
forecasts, so this population integration does not establish validation.

Tests cover exact Hamilton ties/quota conservation and bounds, balanced and
assortative ownership margins (including absent states), fixed priorities,
repeatability, future-data invariance, bounded source-token rejection, exact
report reproduction and protected CLI output. No prior model or report changes.

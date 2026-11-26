# The lagged local-rate feedback after an exit shock

[Regional levy apportionment](REGIONAL_LEVY_APPORTIONMENT.md) uses the
preceding local rate to determine the distribution levy. Computing the
current rate closes the loop. In the ordinary simplified case under
[Minnesota Statutes §473F.08 subds. 3–4](https://www.revisor.mn.gov/statutes/2026/cite/473F.08),
if L is the certified levy, D the distribution capacity, and B the positive
retained taxable capacity, then the current local rate is
`r[t] = (L - D × r[t−1]) / B`.

## Behavior with fixed inputs

When L, D and B are fixed, the only steady rate is `r* = L / (B + D)`.
Above that rate, the prior rate allocates more to the region and leaves
less to collect locally; the next rate then falls below the steady rate.
Lean verifies the exact centered equation `B × error[t] = −D × error[t−1]`
in scaled integer units and the conditions on the sign and magnitude:

- D = 0: no carryover.
- 0 < D < B: deviations reverse sign and shrink at each step.
- D = B: nonzero deviations reverse with unchanged magnitude.
- D > B: nonzero deviations grow in the unconstrained equation. In the
  synthetic example with D/B = 1.5, a negative rate appears at step five.
  The replay flags that boundary and stops; it does not clip the rate or
  imply that an actual auditor may set it.

[House Research's hypothetical Pleasantville, steps 7 and 10](https://www.house.mn.gov/hrd/pubs/fiscaldis.pdf#page=12)
starts at 35%, with $8 million certified levy, $20 million retained taxable
capacity, and $3.6 million distribution capacity. It reproduces the published
33.7% next rate. Holding the inputs fixed for a second step gives 33.934%,
on the other side of the roughly 33.898% steady rate.

A matched path reduces distribution capacity to $3 million for **one year**
and then restores it, preserving the levy and retained capacity. The shock
path is 34.75% in the first year and 33.745% in the second. Relative to the
unshocked path, that is first **+1.05 percentage points**, then **−0.189
points**. A one-period test sees the surcharge but misses the subsequent
reversal; the reversal follows here from the carryover rate, not a second
relocation. This is an input perturbation, not a model of which properties
relocate or which rates an authority can choose.

## What the observed inputs check

[Maple Plain's municipal Truth in Taxation packet, PDF page 4](https://mccmeetings.blob.core.usgovcloudapi.net/mplplainmn-pubu/MEET-Packet-1284ac9a02f94003825d6ea37c945ca7.pdf#page=4)
reports the gross base and contribution capacity separately from the
levy and distribution levy. Dividing the residual levy by the retained
base reproduces its printed city rates: 45.322%, 53.480%, and 56.695%
for payable 2024–26; the packet marks 2026 as preliminary. These
rows check the static accounting with changing inputs. They do not
calibrate the recurrence: the listed distribution levy is not the
distribution capacity, and levies and bases varied by year.

The model treats each period's inputs as given. It does not include rounding
and administrative adjustments within each step, changing budgets or bases,
other taxing layers, or actual collections. A study of exit discipline
should separately report this lagged tax-rate response, any change in fiscal
resources, and any strategic response by leaders or taxpayers.

Replay: `python -m empirical.regional_tax_base.lagged_local_rate`.

For what happens when a modeled rate ceiling prevents the target levy
from being sustained, see [levy ceiling and exit](LEVY_CEILING_EXIT.md).

[The capped lagged-rate model](CAPPED_LAGGED_LEVY.md) combines this feedback
with a recurring ceiling and characterizes which first-period gaps persist.

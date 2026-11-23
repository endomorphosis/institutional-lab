# Renters who looked without moving report more financial obstacles

The [2025 National Renter Survey, pp. 7–8](https://nlihc.org/sites/default/files/2025_National_Renter_Survey.pdf#page=7)
separates adults who moved at least once in the prior two years
(38.3%), adults who considered or took steps but did not move
(22.7%), and the remaining non-movers (39.0%). The
[questionnaire](https://nlihc.org/sites/default/files/National_Renter_Survey_Methodology.pdf#page=45)
defines the non-mover screen ME1 in terms of actively searching or
taking steps. It is not a general elicitation of willingness.
About 37.2% of the union of movers and almost-movers are in the
second group. That is not an attempt-failure rate: the instrument
does not ask the same search question of movers, and a move might
have been involuntary.

Among almost-movers, 62.1% cited inability to afford a move when
asked why they did not move (ME4, multiple choices). That differs
from difficulty finding an affordable rental while searching (ME3).
In Figure 2-1 the two selected ME3 items are:

| Weighted difficulty margin | Moved | Almost moved |
|---|---:|---:|
| Finding rent they could afford | 40.4% | 70.0% |
| Paying deposits, application fees, or move-in fees | 19.1% | 39.0% |

Those selections may overlap. Counting respondents who cited **at
least one** of the two difficulties, the sharp feasible intervals
are **[40.35%, 59.60%]** for movers and **[69.95%, 100%]** for
almost-movers. The share for almost-movers therefore exceeds the
share for movers by at least **10.35 percentage points**, for any
overlap consistent with those published margins and their rounding.
Counting respondents who cited **both**, instead, gives
[0%, 19.15%] and [8.90%, 39.05%]. The ordering for both is not
identified. Adding the two items as if disjoint or assuming
independence would assign unobserved joint information to the data.

## Measurement and scope

These are weighted published point estimates for adults currently
renting or living in a home they do not own, not records of
jurisdiction crossing or of applications screened by the model.
The [methodology](https://nlihc.org/sites/default/files/National_Renter_Survey_Methodology.pdf)
reports a dual address/phone sampling design with 3,734 completed
interviews. It excludes people experiencing homelessness or in
group housing. The ranges account **only** for half a unit of the
published 0.1-point rounding and the unreported overlap, conditional
on the figure's same-cohort item denominators. They do not account
for sampling, nonresponse, reporting errors, or predetermine a
causal effect of one barrier.

The [report](../empirical/renter_exit_obstacles/report.json) retains
feasible joint-table witnesses. If two margins are a and b on a
cohort of size T, their overlap ranges from max(0,a+b−T) to
min(a,b). Both endpoint tables have nonnegative counts, and the
union is a+b minus the overlap. This is the same accounting as
the Lean [overlap feasibility theorem](../lean/OpenEndpoints.lean),
not a proof that survey measures are valid.

For model comparison, keep demographics and routing fixed and
measure non-completing searches separately from completed moves.
Do not pool these answers with the [FHFA willingness/ability
benchmark](NSMO_EXIT_READINESS.md) or [CPS move reasons](CPS_MOVE_REASON_MICRODATA.md):
the instruments and populations differ. No parameters were fitted
and no simulator behavior changed.

Replay: `python -m empirical.renter_exit_obstacles.assay`.

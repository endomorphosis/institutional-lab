# Same initial-claims surge, different modeled backlog

The [weekly claims benchmark](UI_CLAIM_WEEK_COUPLING.md) measured fresh
arrivals above an illustrative weekly cap. It did not carry unserved
work forward. This extension asks what changes when each week's
remaining work enters the next week's queue.

## Observation versus model

The only observed input is the existing pinned Oregon and Washington
projection of [Department of Labor ETA 539](https://oui.doleta.gov/unemploy/DataDownloads.asp)
regular initial claims for the 52 matched reporting weeks in each of
2019 and 2020. Initial claims are not determinations, payments,
distinct residents, or measured backlogs. See the
[data map](https://oui.doleta.gov/dmstree/handbooks/402/402_4/4024c6/4024c6.pdf#page=41)
and the original benchmark's coverage note.

Each illustrative queue starts the year empty. New work can use slots
in the same week. A slot completes one unit of work, unused slots
expire, and unserved work carries forward without abandonment or
rework. End-of-week pending is `max(0, opening pending + arrivals − slots)`.

Compare 60,000 weekly slots pooled across both queues with the same
total ring-fenced at 30,000 per state. The pooled case assumes perfect
substitution across jurisdictions, with no transfer costs or priority
delays. Neither scenario fixes the order of individual claims.

## Historical arrivals through the hypothetical queues

| 2020 modeled outcome | Fully pooled | Ring-fenced equally |
| --- | ---: | ---: |
| Peak backlog, week ending May 23 | 1,054,797 | 1,054,797 |
| Weeks ending with backlog | 41 | 41 |
| Sum of end-of-week backlogs | 27,400,621 | 34,039,198 |
| Backlog at the final reporting week | 202,963 | 730,682 |

Only **10** weeks had fresh combined arrivals above 60,000. With
carryover, both queues stayed positive from March 21 through the last
week. The week ending **July 18** was the first time pooling reduced
total pending work: Oregon's separate queue cleared that week, and
some otherwise idle Oregon capacity could be used for Washington in
the pooled scenario. The 2019 comparison yields no backlog under either
60,000-slot arrangement.

The minimum constant pooled cap to finish 2020 empty in hindsight was
**64,951 slots/week**. The minimum sum of *freely chosen* fixed state
caps was also **64,951**, split **17,129 Oregon / 47,822 Washington**.
Those thresholds use later arrivals, not a deployable forecast. Both
states and the pool have the same binding 41-week suffix starting
March 21. Equal-split performance is therefore not a bound on all
local allocations. Finishing empty is also not a peak-backlog or
waiting-time guarantee.

## What is verified and what is not

[Lean 4](../lean/ClaimCarryoverQueue.lean) proves the step inequality:
given that pooled pending work is no greater than the sum of the local
queues, the ordering persists after one more week at the same total
capacity. Empty starts give the weekly aggregate bound by induction.
Lean also checks the step for updating maximum suffix excess; terminal
emptiness requires the cap to cover every suffix mean. The replay
checks the integer minimum and that one fewer slot leaves work pending.

The queue sum is a measure of modeled exposure to backlog, not
individual delay. A real capacity comparison needs data on staff,
case mix, eligibility decisions, processing dates and cross-system
coordination. This work adds a demand stress path and distinguishes
placement from total capacity, not an estimated benefit of pooling
or evidence for a regime. No society worlds or fitted parameters
changed.

```sh
python3 -m empirical.ui_claim_week_coupling.carryover
python3 -m unittest discover -s empirical/tests -p test_ui_claim_carryover.py -v
```

[Exact weekly receipt](../empirical/ui_claim_week_coupling/carryover_report.json)

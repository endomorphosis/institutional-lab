# Change the successor without changing why the incumbent left

The [historical role audit](KIN_ROLES.md) showed why the successor's identity must not substitute for the removal actor. This opt-in controlled simulation instead varies only how a previously eligible successor is chosen. If the incumbent has died and has at least one already-eligible, living, locally resident adult child, prefer the oldest child (lower ID breaks an age tie). If not, keep the neutral rotation. Eligibility and pending-removal exclusion are the inherited engine's; the policy cannot add an ineligible child. Political removal of a living incumbent does not activate the death-vacancy preference. The default world still uses the same rotation.

The assay sets common initial genealogies and an incumbent age that triggers the ordinary mortality step, or funds a diversion with auditing so the same first-step engine issues a removal receipt. The paired traces are identical through that first step, before any changed choice. At the next opening:

| Common opening case | Neutral choice | Child priority | Recorded end of original incumbent |
|---|---:|---:|---|
| Death, two eligible children | Person 6 | Person 23, the older child | Death in both arms |
| Death, no eligible children | Person 6 | Person 6 | Death in both arms |
| Named funded removal, two eligible children | Person 6 | Person 6 | Funded removal in both arms |

This tests selection conditional on a realized vacancy, not anticipatory deterrence, legitimacy, a regency, rivalry, or primogeniture as a historical package. It does not estimate how often any vacancy would occur, establish a welfare effect, or attribute a personal actor to automated auditing. The policy models direct children rather than the historical close-family category. No new formal theorem is claimed.

Reproduce: `python3 -m validation.succession_vacancy_policy.assay` yields the [paired receipt report](../../validation/succession_vacancy_policy/report.json). `python3 -m validation.succession_vacancy_policy.independent_review` separately computes each expected outcome from the unmodified world's candidate roster and checks raw transitions.

The [retention assay](RETENTION.md) feeds these conditional choices into an
explicit pre-vacancy decision on whether to stay. It does not alter the core run.

## Separate mortality evidence from family transfer

The optional `ObservedHandoverWorld` records incumbents alive immediately before the inherited meal/mortality loop who were dead immediately after it. At a subsequent realized opening, its receipt joins the former executive, successor, eligible children, direct-child relationship, and the preceding death evidence, if any. Age and hunger threshold flags are separate; simultaneous triggers are not assigned a unique cause. A found-dead incumbent without a matched phase receipt gets no threshold classification. A death between openings is not itself a completed succession. An empty successor is unknown for the direct-child field, not a nonchild appointment.

The [paired receipt](../../validation/succession_handover/report.json) shows a direct-child handover at an age-only ending with two eligible children, no direct-child handover at an age-only ending without children, and no meal-death receipt for funded removal despite eligible children. The original report and RNG state remain identical to the otherwise identical child-priority world at each of the two checked ticks. This does not change the selector or make starvation ineligible for child priority. A simulated maximum-age ending is not equivalent to the historical panel's [natural-death class](NATURAL_ENDS.md), and direct child is narrower than the historical close-family code. No historical calibration result is supplied by these three constructed cases.

Run `python3 -m validation.succession_handover.assay` and `python3 -m validation.succession_handover.independent_review`.

## Ordinary-demography paired panel

An eight-seed panel (seeds 0–7, 24 ticks, the common physical fixture at fertility setting 1/2) compares rotation to child priority without rearranging family trees or forcing an incumbent's death. Exit is off and the action schedule is neutral. Both arms share the initial population and RNG state; full reports and RNG states match until the first changed executive in each pair, at tick 19 or 20. Each subsequent arm runs its own realized history; later event-level comparisons are not matched vacancies.

| Realized outcome in the fixed window | Rotation | Child priority |
| --- | ---: | ---: |
| Effective office ends | 43 | 26 |
| With at least one eligible child | 35 | 22 |
| Direct-child replacements | 1 | 22 |
| Mean opening age of replacement | 19.0 | 15.7 |

All observed ends in this panel follow the meal loop's maximum-age trigger alone. Each seed has fewer recorded ends under child priority and the same final headcount as its paired rotation. Younger appointments with a fixed maximum age leave more room for a long term; this is consistent with the turnover difference here, not an isolated mediation estimate. Later appointments and the number of opportunities both change, so do not treat the pooled handovers as independent or infer a cross-arm probability using them as fixed denominators. There is no migration, political disruption, or historically calibrated mortality hazard in this experiment. Equal headcount is not equal welfare, and fewer ends are not proof of stability in Yarvin's sense.

Reproduce with `python3 -m validation.succession_seed_panel.assay` ([report](../../validation/succession_seed_panel/report.json)). Run `python3 -m validation.succession_seed_panel.independent_review` to check the totals and replay seed zero through the original uninstrumented classes.

### Same-age nonchild comparison

A third arm starts from the same eight setups. At a death vacancy, when an
eligible nonchild has exactly the opening age of the oldest eligible child,
this arm appoints the lowest-ID such nonchild. At all other openings it keeps
rotation. Here *nonchild* means not a direct child of the former executive,
not necessarily unrelated. The policy uses the child's age to define the
target, so it is not a policy that ignores genealogy.

At the first tick where any selector appoints a different executive, the
recorded candidate rosters and ages agree across all three arms. Child priority
changes nine appointments relative to rotation at those common openings.
Only two of the nine have an eligible same-age nonchild. The test therefore
cannot compare age-matched appointments for most of the first changed choices.

| Realized outcome in the same fixed window | Rotation | Child priority | Same-age nonchild with rotation fallback |
| --- | ---: | ---: | ---: |
| Effective office ends | 43 | 26 | 38 |
| Direct-child replacements | 1 | 22 | 0 |
| Mean opening age of replacement | 19.0 | 15.7 | 17.8 |

The third arm makes nine matched appointments and uses rotation at the other
29 openings. Of those 29, 21 have an eligible child but no exact match and eight
have no eligible child. Relative to rotation, this mixed rule yields five fewer
ends without appointing a direct child in this panel. That is a trajectory
contrast, not the share of the child-priority effect attributable to age:
unmatched openings use rotation, and subsequent risk sets differ. Outcomes
remain specific to a 24-tick window with the fixed age cap as the only
observed ending trigger. No new Lean theorem or historical inference is claimed.

Reproduce with `python3 -m validation.succession_age_match.assay`
([report](../../validation/succession_age_match/report.json)). Run
`python3 -m validation.succession_age_match.independent_review` to recompute
choices from the shared rosters, compare both original arms, and independently
replay seed zero through the raw engine.

### Dependence on the observation cutoff

The [48-tick extension](../../validation/succession_horizon/report.json)
reproduces all 24 original arm prefixes (three selectors across eight seeds).
It uses the same configured founders, including the common fixture's startup
parent links, and ordinary births and deaths thereafter. No new family links
or deaths are injected halfway through the run.

| Cumulative effective office ends through tick | Rotation | Child priority | Same-age nonchild with rotation fallback |
| --- | ---: | ---: | ---: |
| 20 | 17 | 17 | 17 |
| 24 | 43 | 26 | 38 |
| 30 | 62 | 43 | 54 |
| 36 | 70 | 56 | 68 |
| 42 | 88 | 74 | 82 |
| 48 | 110 | 86 | 98 |

The pooled ordering persists at the listed cutoffs after tick 20, but the
all-seed advantage does not. Seed 1 has one **more** office end under child
priority than rotation at tick 42 (and one fewer at tick 48). Seed 6 ties at
tick 48. These cutoffs are repeated readings of the same trajectories, not
independent replications.

All 294 observed ends through tick 48 follow maximum age alone. A replacement
appointed at opening tick `t` at age `a` below cap `A` reaches the cap in the
meal phase of tick `t + A - a - 1`, if nothing ends the spell first. The office
end is recorded at opening `t + A - a`. All 222 observed ends of those
replacements occur at the predicted opening; the other 72 appointments
(24 per arm) are not observed to end by the last opening. A death in the last
meal phase is not counted early; the final report separately shows two such
pending deaths under child priority and one under each of the other rules.

This checks an age-cap clock, not a general theory of tenure. It does not
identify how much of the pooled difference is attributable to age rather
than changing candidate rosters, nor test other mortality or migration
settings. It adds no historical estimate or new Lean theorem.

Reproduce with `python3 -m validation.succession_horizon.assay` and check
the cutoffs against raw engine transitions using
`python3 -m validation.succession_horizon.independent_review`.

The separate [historical mortality benchmark](MORTALITY_BENCHMARK.md) tests
the hard-cap shape against two population life tables without assigning
years to these simulation ticks or treating those tables as ruler hazards.

### Synthetic age-risk stress test in the engine

The [synthetic replay](../../validation/succession_synthetic_hazard/report.json)
replaces the fixed age-24 death rule only in the validation classes. It uses
the same population fixture, eight seeds, fertility setting, selectors, and
48-step horizon as before. A separate hash draw keyed by seed, tick, and
person ID avoids shifting the engine's other RNG streams merely by making a
mortality draw. At the post-aging meal phase the added rule uses probabilities
0 below age 4, 1/64 at ages 4–11, 4/64 at 12–19, 16/64 at 20–27, and 32/64 at
28–31, with a terminal age of 32. Starvation at that phase takes precedence
and does not count as a threshold draw. These are **synthetic scenario
values**, not transformed or fitted historical probabilities.

| Cumulative realized office ends | Rotation | Child priority |
| --- | ---: | ---: |
| Tick 24 | 48 | 45 |
| Tick 36 | 85 | 79 |
| Tick 48 | 117 | 115 |

Child priority had fewer observed ends at tick 48 in three seed pairs,
more in three, and the same number in two. The pooled difference fell from
24 fewer under the fixed age cap to two fewer under this scenario. Across
both synthetic arms, 205 recorded ends followed the synthetic age draw and
27 followed starvation; none used the terminal age-32 rule. These figures
count office ends at the next opening, not physical deaths at the last
meal. Paired final headcounts agree within each seed, but total headcount
is 130 across the eight seeds in each synthetic arm versus 553 under the
fixed cap, and seed 3 goes extinct in both synthetic arms. Thus this is a
stress test that changes the population substantially, not a comparison
holding demographic exposure and welfare fixed.

The reports and unrelated RNG states agree within each seed until the
first changed executive. Later openings are distinct realized paths, not
fixed matched risk sets. The demography-sensitive result is not a test of
whether historical rulers were healthier, nor evidence of either regime's
welfare superiority. The default world retains its original mortality
rule. No Lean theorem is added for this scenario.

Reproduce with `python3 -m validation.succession_synthetic_hazard.assay`.
Run `python3 -m validation.succession_synthetic_hazard.independent_review`
for a raw seed-zero replay and trigger cross-check.

### Local softening of the age-24 cap

The broad stress test combines a change in the ages at death with a large
loss of population. The [near-cap replay](../../validation/succession_near_cap/report.json)
instead perturbs age 24 locally: no added risk through post-aging age 22,
then death probabilities 1/4, 1/2, 3/4, and 1 at ages 23–26, conditional on
surviving to that age without starvation taking precedence. The draw
scheme, fixture, eight seeds, selectors, and horizon are unchanged. The
default engine still uses the fixed cap.

Before reading turnover, the comparison required every seed to finish
with a living population and each softened arm to retain at least 80% of
both final headcount and cumulative living-person snapshots of its own
fixed-cap arm. The screen is an operational guard against the collapse in
the broad stress test, not a calibration criterion. Snapshots are counted
after each of the 48 steps, excluding initialization. A living-office
snapshot counts a slot only if its recorded incumbent is alive then; it
is a descriptive exposure measure, not an exact at-risk denominator for
opening events.

| 48-step result, pooled over eight seeds | Fixed rotation | Fixed child priority | Near-cap rotation | Near-cap child priority |
| --- | ---: | ---: | ---: | ---: |
| Realized office ends by tick 24 | 43 | 26 | 39 | 26 |
| Realized office ends by tick 36 | 70 | 56 | 65 | 53 |
| Realized office ends by tick 48 | 110 | 86 | 93 | 86 |
| Final living people | 553 | 553 | 548 | 548 |
| Living-person snapshots | 26,642 | 26,642 | 26,676 | 26,676 |
| Living-office snapshots | 1,041 | 1,064 | 1,055 | 1,062 |

Both near-cap arms pass all three checks (zero extinctions). The gap at
48 steps drops from 24 fewer ends under child priority to seven fewer.
Here the change comes entirely from fewer realized rotation ends. Under
the near-cap rule, child priority has fewer ends in five pairs, more in
two, and the same number in one. Of its two arms' 179 combined ends, 162
followed a nonterminal age draw and 17 the age-26 limit; none followed
starvation. The pooled population measures stay close to those at the
fixed cap, so a population collapse is not necessary for sensitivity
to the age rule. But the screen does not match age structure, candidate
availability, or individual tenure exposure; these are the same eight
seeds, not an independent replication. Neither mortality scenario is a
historical calibration; fewer office ends are not a welfare result.

Reproduce with `python3 -m validation.succession_near_cap.assay`, and
check both selectors under both age rules against raw engine transitions
and living counts with `python3 -m validation.succession_near_cap.independent_review`.

### Sixteen-seed holdout of the mortality interaction

A [fixed protocol](../../validation/succession_mortality_holdout/protocol.md)
locked seeds 100–115 before running them. It repeats both selectors and
both mortality rules at 48 steps without changing the fixture or tuning
rates. The full [receipt](../../validation/succession_mortality_holdout/report.json)
shows every seed, measured in realized office ends.

| Seed panel | Fixed-cap rotation / child | Near-cap rotation / child | Fixed-cap gap | Near-cap gap |
| --- | ---: | ---: | ---: | ---: |
| Original eight | 110 / 86 | 93 / 86 | 24 | 7 |
| Held-out sixteen | 209 / 168 | 199 / 167 | 41 | 32 |

The direction of attenuation repeats, but its magnitude does not: the
gap falls 9/41 (22%) rather than 17/24 (71%). Under the near-cap law,
child priority has fewer office ends in 14 of 16 held-out pairs and ties
in two. The gap shrank in nine pairs, widened in five, and stayed the
same in two. Dropping any one seed leaves the pooled attenuation positive
(the gap shrinks by 5 to 13 ends). Both near-cap arms pass the original population screen:
no extinction, 1,116 final living people vs. 1,107 under the cap, and
53,378 living-person snapshots vs. 53,334 (rotation) or 53,350 (priority).

This is replication across model starting seeds, not independent
historical evidence. The reported leave-one-out range measures
concentration, not statistical uncertainty. No conclusion about welfare,
a historical annual mortality rule, or succession with exit follows.

Reproduce with `python3 -m validation.succession_mortality_holdout.assay`.
`python3 -m validation.succession_mortality_holdout.independent_review`
checks every reported aggregate and replays all four cells at four
evenly spaced holdout seeds using raw engine records.

### Allowing ordinary exit reverses the observed ordering in this fixture

The [three-jurisdiction protocol](../../validation/succession_exit_mortality/protocol.md)
repeats the original eight seeds and crosses the two age laws and two
replacement rules with the engine's ordinary household migration off
versus on. The ceiling, fee (one food per adult), zero-rebate policy, and
48-step horizon are held fixed. No household or incumbent is made to move.
The closed cells reproduce each original seed's turnover and living
exposure.

| 48-step outcomes, over eight paired seeds | Rotation ends | Child-priority ends | Rotation minus priority | Living-incumbent departures, rotation / priority | Committed household moves, rotation / priority |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fixed cap, closed | 110 | 86 | 24 | 0 / 0 | 0 / 0 |
| Fixed cap, open | 94 | 108 | −14 | 26 / 26 | 194 / 168 |
| Near cap, closed | 93 | 86 | 7 | 0 / 0 | 0 / 0 |
| Near cap, open | 105 | 110 | −5 | 29 / 27 | 189 / 193 |

Child priority has more office ends in six of eight open pairs under each
age law, and fewer in two. All 108 recorded living-incumbent departures
match a committed migration out of that jurisdiction in the preceding
phase. There are no death-coded ends with a matched prior-phase move.
The reversal is **not** explained by more priority incumbents leaving
office through exit: departure counts tie under the fixed cap and are
two fewer under priority for the near cap. Instead, the death-coded
office-end count is higher under priority in both open cells (82 vs. 68
and 83 vs. 76). This accounting does not identify which post-move changes
in selection, candidate composition, or incumbency exposure drive that
difference. The 744 household moves include any moves in the last step,
after the final measured opening; repeat movers are counted each time.

This is an interaction in the original synthetic seed panel, not a
holdout or a finding about real-world regime stability or welfare. The
policies are held fixed, so the comparison does not test adaptive rulers
competing to retain residents. The next check is whether the open-cell
ordering replicates on disjoint simulation seeds.

[Per-seed receipt](../../validation/succession_exit_mortality/report.json).
Reproduce with `python3 -m validation.succession_exit_mortality.assay`;
`python3 -m validation.succession_exit_mortality.independent_review`
checks all closed controls and replays the eight cells for two seeds
without the succession observers.

### Open-exit reversal on sixteen held-out seeds

The [locked holdout](../../validation/succession_exit_holdout/protocol.md)
runs the same 48-step fixture and eight cells for seeds 100–115. These
are new observations for open exit, not for the previously measured
closed controls, which reproduce exactly seed by seed.

| Age rule | Closed ends, rotation / priority | Open ends, rotation / priority | Closed gap | Open gap | Open minus closed |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fixed cap | 209 / 168 | 198 / 205 | +41 | −7 | −48 |
| Near cap | 199 / 167 | 202 / 216 | +32 | −14 | −46 |

The pooled reversal repeats under both age rules, but is not universal
across seeds. With exit open, priority has more ends in 8/16 fixed-cap
pairs (fewer in six, tied in two), and 7/16 near-cap pairs (fewer in five,
tied in four). Opening exit shifts the gap against priority in 14/16
fixed-cap pairs and 11/16 near-cap pairs. These are different statements:
the open gap can shrink without changing sign.

The accounting mechanism differs from the first panel. In the fixed-cap
holdout, priority has ten more living departures (51 vs. 41) and three
fewer death ends (154 vs. 157); in the near-cap holdout it has four more
departures (54 vs. 50) and ten more deaths (162 vs. 152). Thus the initial
panel's death-coded explanation cannot be generalized to this choice
of mortality and mobility settings alone. The four open arms have
331–373 committed household moves each, and headcount at tick 48 remains
within 14 of its comparison arm's closed total. None of this establishes
why any death difference emerged, or a causal effect in historical data.

[All pairs and counts](../../validation/succession_exit_holdout/report.json).
Reproduce with `python3 -m validation.succession_exit_holdout.assay`;
`python3 -m validation.succession_exit_holdout.independent_review`
checks all closed controls against the earlier receipt and replays the
four open cells for four spaced seeds without the observers.

### Exact age-risk exposure in the open holdout

The [office exposure replay](../../validation/succession_office_exposure/report.json)
tags the actual incumbent-age evaluations after hunger and aging, before
births and household movement. A starvation death bypasses the age
check and is counted separately. Meals 1–47 can produce an office death
recorded at openings 2–48; meal 48 is outside that window. All recorded
deaths join an observed age trigger or the prior meal's hunger threshold.

| Open arm, 16 seeds | Incumbent meal slots | Sum of conditional age probabilities | Realized age-rule deaths | Starvation deaths |
| --- | ---: | ---: | ---: | ---: |
| Fixed rotation | 2,256 | 157 | 157 | 0 |
| Fixed priority | 2,256 | 154 | 154 | 0 |
| Near-cap rotation | 2,256 | 126 | 152 | 0 |
| Near-cap priority | 2,256 | 149.25 | 162 | 0 |

Exposure volume is identical and all sites start each measured meal
with an incumbent. Under the near-cap rule, the realized age profile
puts 23.25 more deaths' worth of probability on priority incumbents,
but the difference in realized counts is ten. The residual contrast is
−13.25, so it offsets part of the age-profile contrast. Under the fixed
cap the three fewer age deaths under priority exactly match three
fewer threshold exposures. There is no starvation contribution.

The weighting applies each arm's unchanged mortality probabilities to
its realized sequence of ages; these are endogenous risk sets. It is
an accounting identity, not an estimate of causation from age, not a
validation of the hash draws against nature, and not a test of whether
migration made incoming officeholders younger or changed time spent in
office within age bands. No uncertainty intervals or independence
claims are made for the weighted differences.

Reproduce with `python3 -m validation.succession_office_exposure.assay`.
The separate `independent_review` module verifies every seed's death and
departure outcomes against the prior holdout, and reconstructs the exact
age counts after meals for all four open arms at seeds 100 and 115.

### Age at appointment versus time already in office

In the open near-cap holdout, the [tenure exposure replay](../../validation/succession_tenure_exposure/report.json)
recovers the prior age histogram exactly when age at appointment and
elapsed incumbent meals are added. Across all 16 seeds, the first
appointment where the selectors differ has the same eligible roster,
same dead predecessor and identical state and random streams through
the preceding step. Child priority selects the older candidate in 13
of those 16 matched first appointments, and selects the younger
candidate in three. There are no age ties among these first changes.
This is a comparison conditional on the selectors disagreeing, not a
statement about all appointments or whether children are older in general.

To describe the 23.25 difference in total age-risk weight, let `n` be the
risk slots at a given elapsed tenure and `h` their mean age-rule
probability. The exact priority-minus-rotation difference in `nh` is
the slot-count change times the two-arm mean of `h`, plus the probability
change times the two-arm mean of `n`. Within any one elapsed tenure,
varying age is exactly varying age at appointment. All 21 observed
elapsed tenures have support in both arms. Summed across them, the
within-tenure age-at-appointment mix contributes **+32.12** deaths'
worth of probability and the different distribution across elapsed
tenures contributes **−8.87** (rounding shown). Together they yield
+23.25, before the separately reported draw residual of −13.25.

The two components use each arm's realized age and survival to date, so
neither is a causal mediation estimate. The matched first changes do
exhibit an immediate appointment-age difference before the simulation
paths diverge. They do not establish how much that initial difference
ultimately changes tenure or turnover. A direct next control would
compare a same-age non-child alternative when one is eligible.

Reproduce with `python3 -m validation.succession_tenure_exposure.assay`.
The independent replay reconstructs each incumbent's age from the
post-meal state and verifies both selectors at seeds 100 and 115.

### Exact-age alternatives at the first changed open appointment

An [audit of all 16 first divergences](../../validation/succession_open_age_match/report.json)
finds only two rosters with an eligible non-child of the exact age of
the child selected by priority. Non-child means not a direct child of
the predecessor; it does not establish lack of any other kinship.
The tested rosters are the same across priority and rotation, with
matching reports and RNG states before the changed opening. No
unmatched opening is substituted or averaged into a matched effect.

For each supported opening, a fresh branch replays the same prefix
and substitutes the lowest-ID eligible same-age non-child only at that
opening and site. Everything after that uses the original death-only
child-priority policy. The isolated change does not force either
incumbent to stay or to experience identical age draws, which are
person-keyed. Follow-up stops at opening +8.

| Seed | Opening | Chosen age in both arms | Child branch | Non-child branch |
| --- | ---: | ---: | --- | --- |
| 106 | 18 | 14 | No end through +8 | No end through +8 |
| 107 | 26 | 15 | No end through +8 | No end through +8 |

The four spells are right-censored. The age-14 pair does not reach the
first nonzero age-risk band during observed follow-up; the age-15 pair
gets at most one such meal. Neither the lack of events nor the 14
unsupported rosters identifies an age-controlled effect or explains
the population-wide turnover reversal. This closes the first
common-support check, not the causal question. A longer predeclared
sensitivity window could observe more hazard exposure in the same
two cases, but it would not add common-support cases.

Reproduce with `python3 -m validation.succession_open_age_match.assay`.
The independent review replays all 16 exact rosters and both branches
at the two supported openings without the vacancy observer.

### What the unsupported age matches leave unknown

The [binary completion audit](../../validation/succession_match_bounds/report.json)
keeps the same 16 openings and the same eight-opening endpoint. It
follows every selected child under ordinary priority, not just those
with an exact-age non-child option. Five of the 16 appointed children
lose office by opening +8 (four deaths and one living departure).
Neither of the two supported pairs has an end in either branch.
All five factual ends occur in unsupported rosters.

There is no actual exact-age non-child decision in those 14 rosters.
For a sensitivity calculation only, suppose a different, unspecified
design supplied one binary alternative outcome for each of them.
If their total number of ends were `k`, the full-panel mean
priority-minus-alternative contrast would be `(5-k)/16`.
Unrestricted binary completion gives the sharp grid from **−9/16
to +5/16** in increments of 1/16, including zero. This is not a
confidence interval, not a bound on the ordinary rotation effect,
and not evidence that those unsupported nominations can be made.

`SuccessionMatchBounds.contrast_iff` in Lean verifies both directions:
for fixed factual and observed-alternative counts, any missing row
contributes at most one end, and every integer between the bounds
is realized by a list with the appropriate number of true entries.
A regression example checks the actual counts. The independent
review enumerates all 16,384 hypothetical binary assignments, checks
the observed age-matched cases, and independently replays the factual
endpoints with the engine opening observer. This proves a missing-data
statement, not a result about real succession.

Reproduce with `python3 -m validation.succession_match_bounds.assay`
and check with `python3 -m validation.succession_match_bounds.independent_review`.

### Keeping officeholder households out of the migration channel

The [pre-specified ablation](../../validation/succession_incumbent_mobility/protocol.md)
leaves ordinary households eligible to apply for exit but screens any
application from a household containing a current incumbent. It is
validation-only and does not split households. All other applicants
keep the same queueing rule, fee and advantage/admission checks.
The 16 held-out seeds, both selectors and both age laws are unchanged.

| Age rule | Closed gap | Ordinary-open gap | Officeholder-household filter: rotation / priority ends | Filtered gap | Filtered household moves, rotation / priority |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fixed cap | +41 | −7 | 196 / 167 | +29 | 291 / 272 |
| Near cap | +32 | −14 | 189 / 173 | +16 | 312 / 301 |

The gap is rotation minus priority. The aggregate open-exit reversal
disappears in both filtered arms even though other households continue
to move. No living incumbent departs under the filter. The resulting
fewer ends under child priority are not universal: rotation has more
ends in 12/16 fixed-cap pairs and 9/16 near-cap pairs, with 2 and 3 ties.
There is no extinction and pooled final headcounts stay near the prior
arms.

This is not equivalent to just removing departure rows. In the
fixed-cap open runs the death-only gap was +3, compared with +29
in the filtered runs. In the near-cap open runs it was −10, compared
with +16 after filtering. Thus both death gaps shift by 26 as realized
paths change. This accounting does not pinpoint which household,
population, or appointment spillovers produced that shift. Screened
route attempts include routes that could have failed the ordinary
checks and must not be read as foregone successful moves.

This is a simulation channel diagnostic, not a recommendation to
restrict mobility or an estimated effect on welfare. See the [receipt](../../validation/succession_incumbent_mobility/report.json)
for each seed and the closed and open controls. Reproduce with
`python3 -m validation.succession_incumbent_mobility.assay`; the separate
independent review verifies the aggregation and eight raw replay worlds.

### Delaying the first officeholder-household move for one phase

The [paired audit](../../validation/succession_one_move/report.json)
uses the original eight near-cap open seeds. For each selector and
seed it targets the first successful incumbent-household move that
is recorded as an office departure at the next opening. The two
selectors have the same target within each seed. The control follows
the usual rule. The comparison branch rejects only that household's
routes at that one phase. All later phases use the original rule.
Reports and RNG states match at the previous step boundary; the
first screened application also matches in household, proposed
destination, population, incumbents, inventory, events, and RNG.

The focal incumbent stays through the next opening in all 16
comparisons. Over that opening and the next eight, however, total
office ends fall by **9**, not 16. Allowed paths have 54 ends and
veto paths have 45. In the focal sites, ends fall from 28 to 16;
at the other sites, they rise from 26 to 29. System-wide live
departures fall from 38 to 32 and deaths in office from 16 to 13.
These are pooled accounting counts over separate paired simulation
paths, not independent samples or a decomposition of the previous
persistent-filter comparison. In particular the same household can
move later, and retained residents can change follow-on appointments
and other households' admission opportunities.

Reproduce with `python3 -m validation.succession_one_move.assay`.
The independent review checks all target links and reconstructs
the opening outcomes for both selectors and branches in seeds 0 and 7.

# Food-shortfall bounds for one adult living with children

The earlier [adjacency audit](CPS_FSS_ADJACENCY.md) and
[longest-run audit](CPS_FSS_LONGEST_RUN.md) used adults living alone.
Under the public roster rule, a household can have one adult and children.
This audit asks how far the same observation rule extends, and why
it stops short of assigning shortfall days to particular adults in
larger households.

## What the survey can identify

Use the same pinned [December 2023](https://www.census.gov/data/datasets/2023/demo/cps/cps-food-security.html)
and [December 2024](https://www.census.gov/data/datasets/2024/demo/cps/cps-food-security.html)
CPS supplement archives. Reconstruct the full roster using the joint
HRHHID and HRHHID2 key; check the household size and take the items and
HHSUPWGT once from the interviewed reference record. Exclude
group quarters from the expanded household analysis. The singleton
control retains the original age, civilian household-type and interview
filters.

The questionnaire routes the one-adult case to singular wording for
the whole-day item even if children are present. Its internal age and
relationship rule is not a threshold on the public-use relationship
field. Reconstruct the published child universe using PRTAGE under 18
and PERRP outside 40–47; the complementary adult definition includes
reference persons and their spouses or partners even if under 18.
Public PERRP 46–47 are partner codes, not grounds for applying the
questionnaire's literal PURRP cut. See the [2023 technical description,
PDF p. 287](https://www2.census.gov/programs-surveys/cps/techdocs/cpsdec23.pdf#page=287)
and the [2024 recode dictionary, p. 34](https://www2.census.gov/programs-surveys/cps/techdocs/cpsdec24.pdf#page=34),
[questionnaire, pp. 174 and 178–179](https://www2.census.gov/programs-surveys/cps/techdocs/cpsdec24.pdf#page=174),
and [public child-universe description, p. 270](https://www2.census.gov/programs-surveys/cps/techdocs/cpsdec24.pdf#page=270).
This reconstructs a subgroup from the published roster, not a retained
record of the wording shown or the interview respondent's identity.
An age-only rule would change who qualifies for the one-adult-with-
children subgroup for 15 and 16 interviewed households respectively.

## Empirical bounds among recorded affirmative reports

Interpret the whole-day food-money shortfall count as distinct days
among the last 30 days. A person-level calendar assumes the same sole
relevant adult throughout the lookback; the roster is measured at
interview, not on each of those days. A missing count after yes permits 1–30, while
screened or nonaffirmative households do not enter the bounds. Two
separate days need not be adjacent. The two-day streak is forced at
16 days, and a 15–21 bin can include 15 alternating days. This follows
the original day bins, including the 2024 field dictionary's 6–7
range for code 7.

| December | Roster | Eligible | Affirmative | Guaranteed ≥2 days anywhere | At least one adjacent pair |
| --- | --- | ---: | ---: | ---: | ---: |
| 2023 | Adult living alone | 9,586 | 147 | 85.94% | 8.00–93.61% |
| 2024 | Adult living alone | 10,005 | 155 | 79.06% | 9.45–83.19% |
| 2023 | One adult with children | 1,118 | 23 | 97.40% | 4.98–97.40% |
| 2024 | One adult with children | 1,235 | 42 | 81.87% | 9.02–84.06% |

The counts in the middle columns are unweighted. The last two columns use
household supplement weights over the affirmative group. The new
subgroup adds only 23 and 42 affirmative households respectively.
For these households, the weighted mean longest run could be
1.10–10.83 days in 2023 and 1.18–8.70 days in 2024. Both
releases permit zero five-day streaks.
These are identification bounds conditional on the response and
observation rule, not confidence intervals, design-based estimates of
sampling variance, or evidence that year or household composition
caused an outcome. The two releases are cross-sections. The adult
question does not estimate deprivation among children in the household.

## Why the same inference does not work for multiple adults

The multi-adult follow-up asks for a number of occurrences. It does
not identify the adult or say whether overlapping occurrences were
counted as a single day. As a **hypothetical distinct-day union**,
even 30 positive days can alternate between two adults so neither
has a consecutive pair. Giving all days to one adult instead allows
a 30-day streak. Even without adjacency, a union of `k` distinct days
across `a` adults means at least one adult has at least `ceil(k/a)`
affected days somewhere. That lower bound can be attained by a
balanced allocation of the days. This argument assumes a fixed
adult roster and does not validate the multi-adult observation rule.

[Lean 4](../lean/AdultRosterCalendar.lean) checks the alternating
witness, its union, and a count capacity inequality conditional on
the union count being at most the sum of individual counts. The proof
does not check Census routing or the microdata parser.

**Use in the model:** The subgroup widens the empirical check on a
future adult-day measurement layer. It does not calibrate the
simulator's zero-intake meal streak or prove that deprivation causes
deaths. No new simulation, parameter fit, or real-world comparison
of political regimes is provided.

[Exact aggregate report](../empirical/cps_fss_adult_roster/report.json)

```sh
python3 -m empirical.cps_fss_adult_roster.assay \
  --release-2023 dec23pub.zip --release-2024 dec24pub.zip
```

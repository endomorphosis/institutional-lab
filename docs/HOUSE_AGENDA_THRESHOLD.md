# A successor can change agenda access without changing final votes

Run515 adds a measured U.S. House case to the succession and institutional
authority work. It complements the [Commons division audit](COMMONS_DIVISION_ENVELOPE.md),
which found no direct pivot at any of its five observed divisions. Here a
replacement makes a difference at a procedural threshold even though her
recorded floor ballot is not decisive in either of two exact comparisons.

## Official observations

- Arizona CD7 voted on **September 23, 2025**. Its [certified canvass](https://azsos.gov/news/987)
  is dated **October 14**. The [House record](https://www.govinfo.gov/content/pkg/CREC-2025-11-12/html/CREC-2025-11-12-pt1-PgD1134-3.htm)
  records Adelita S. Grijalva's oath on **November 12**, 50 calendar days
  after the poll and 29 after certification. The Speaker recorded a
  seated whole number of 433 after the oath.
- The [Clerk ledger](https://clerk.house.gov/dischargepetition/2025090209)
  for petition 119-9 has 218 distinct signed entries. James R. Walkinshaw
  is #217 on September 10 and Grijalva is #218 on November 12, its only
  signature dated November 12. The [printed motion](https://www.govinfo.gov/content/pkg/CREC-2025-11-12/pdf/CREC-2025-11-12-pt1-PgH4665-4.pdf)
  cross-checks the numbered sequence and final names. There is no
  within-day signature timestamp in the ledger; the hidden date field's
  midnight is not a recorded signing time.
- The [House Discharge Calendar](https://www.govinfo.gov/content/pkg/CCAL-119hcal-2025-11-18/html/CCAL-119hcal-2025-11-18-pt6.htm)
  records actual entry on **November 12** as Calendar No. 2. The motion
  was to discharge the Rules Committee from H.Res.581, a proposed
  special order for considering H.R.185. This entry did not discharge
  the committee or itself pass any bill. Rule XV clause 2 separately
  specifies a normal seven-legislative-day calendar period and further
  notice/scheduling conditions. Calendar days in this audit are not
  substitutes for that clock.
- The House instead passed **H.R.4405 under suspension** on November 18,
  [roll 289](https://clerk.house.gov/Votes/2025289), 427–1. Its
  [final procedural history](https://www.govinfo.gov/content/pkg/CCAL-119hcal-S1/html/CCAL-119hcal-S1-pt12.htm)
  records that H.Res.581 was laid on the table on **November 19** under
  H.Res.879. Keep the two legislative vehicles, the recorded rule, and
  disposition separate. The audit does not infer a vote on discharge or
  treat the two texts as identical.
- The same-day control is [roll 285](https://clerk.house.gov/Votes/2025285):
  222–209 on concurrence in the Senate amendment to H.R.5371. The
  Clerk's individual XML roll calls identify Grijalva as Nay on 285
  and Aye on 289. The November 12 Daily Digest is used for the oath,
  not its inconsistent printed roll number for the concurrence.

## Fixed-other comparisons, not political counterfactuals

[House Practice, ch. 19 §§2,4](https://www.govinfo.gov/content/pkg/GPO-HPRACTICE-118/pdf/GPO-HPRACTICE-118-20.pdf)
states the threshold is **218** even when seats are vacant. With the
217 other recorded signatures fixed, remove Grijalva's signature and
the threshold is not met; include it and it is. Taking a majority of
the seated 433 instead would incorrectly use 217, erase the pivot,
and mix two institutional counters.

For each floor tally remove her recorded contribution, then let that
one slot be absent, affirmative, or negative, holding all other
ballots and quorum fixed. The thresholds apply to affirmative and
negative votes cast, not the roster's 433 records. A removed ballot
changes the relevant denominator.

| Vote and rule | Observed | Her slot absent | Her slot flipped | Outcome changes? |
| --- | ---: | ---: | ---: | --- |
| 285, strict majority | 222–209 | 222–208 | 223–208 | No |
| 289, at least two thirds | 427–1 | 426–1 | 426–2 | No |

The suspension tally needed 286 affirmative votes when 428 voted and
285 when her affirmative was removed. A synthetic 2–1 suspension
vote passes exactly at two thirds and fails if an affirmative vote is
removed or flipped (quorum still held fixed). The absence of a pivot
in these recorded votes is not a built-in property of the method.

**Model use:** represent certification, usable authority, agenda signatures,
actual calendar entry, distinct passage routes and disposition as separate
stages. The arithmetic identifies a one-person contribution to this
observed threshold, not the political response to a different oath date.
It cannot measure what other signers would have done, whether the signature
induced the suspension vote, how long the bill would have waited, how
prevalent such pivots are, or whether a regime performs better. This is
one selected case, not an estimate of vacancies or of agenda influence in
general. Do not equate exact floor arithmetic with power or lack of power.

## Reproduction and proof boundary

- `python -m empirical.house_agenda_threshold.replay` checks the tracked
  observation and exact report offline. The [public source pins](../empirical/house_agenda_threshold/sources.json)
  specify bytes, SHA-256, URLs and scope. With all nine originals and
  Poppler installed, `python -m empirical.house_agenda_threshold.replay --sources DIR`
  reparses the sources. The replay reconciles 218 ledger IDs/dates and
  218 printed ordinals (cross-checks the last two names), plus 433 unique
  named votes on each roll. No original PDFs or full name lists are
  needed in the tracked derived fixture.
- `HOUSE_AGENDA_THRESHOLD_SOURCE_DIR=DIR python -m unittest discover -s empirical/tests -p test_house_agenda_threshold.py -v`
  enables the source and pin-mutation test. The tests also exercise
  small-grid exact fraction comparisons and impossible observations.
- [Lean](../lean/HouseAgendaThreshold.lean) checks eight local claims
  about fixed signature thresholds, the voting rules and the worked
  examples. It does not interpret law, validate source files, prove the
  Python parser, or settle Yarvin's thesis.

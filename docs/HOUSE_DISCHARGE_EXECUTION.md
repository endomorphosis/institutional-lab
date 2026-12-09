# House discharge execution: agenda access, votes and completion

The [agenda-threshold audit](HOUSE_AGENDA_THRESHOLD.md) recorded an
actual calendar referral followed by passage through a different route.
Here the House **used** the discharge path. Petition 119-6 concerned
**H.Res. 432**, a special order for considering **H.R. 2550**. Discharging
the Rules Committee, adopting the resolution, and passing the bill were
three different recorded decisions.

## Observed and cross-checked

| Stage | House record |
| --- | --- |
| Petition filed and calendar entry | Filed June 4, 2025. The 216 earlier signers were joined November 17 by Nick LaLota (listed #217) and Michael Lawler (#218); motion #6 became Discharge Calendar #3. November 17 is a date, not a timestamp. |
| Notice and call-up | Signer Jared Golden gave notice December 9. The House adjourned that day and convened again December 10, when the Chair recognized the call-up. This was the first subsequent legislative day. |
| Discharge, December 10 | The Chair initially said the noes appeared to prevail. After Golden demanded the yeas and nays, the recorded vote on discharge passed **222–200** (roll 321). |
| Special order, December 10–11 | Consideration began immediately after discharge. The Chair initially indicated the ayes on the separate resolution. The yeas and nays were ordered, further proceedings postponed under Rule XX, and the recorded adoption was **232–194** on December 11 (roll 331). |
| House bill passage, December 11 | The House passed H.R. 2550 **231–195** (roll 332). This is not a record of Senate adoption, enactment or implementation. |

The [December 9 calendar](https://www.govinfo.gov/content/pkg/CCAL-119hcal-2025-12-09/html/CCAL-119hcal-2025-12-09-pt6.htm)
contains Rule XV clause 2 and the actual calendar entry. The ordinary
rule distinguishes a minimum maturity of seven **legislative** days
from the Speaker's designated slot within two legislative days after
notice from a signer. The 22 civil days between entry and notice do not
measure that maturity clock. We use recognition under the rule as an
ordinary-path eligibility witness; the exact legislative days elapsed
before notice and the designation timestamp are not independently
reconstructed. Notice, call-up and House passage were 22, 23 and 24
civil days after entry.

The Clerk's [petition ledger](https://clerk.house.gov/DischargePetition/2025060406)
and [printed motion](https://www.govinfo.gov/content/pkg/CREC-2025-11-17/pdf/CREC-2025-11-17-pt1-PgH4702-4.pdf)
agree on the last two names and their ordinals. The replay reconciles
all 218 ordinal positions and joins named roll entries by BioGuide ID
rather than abbreviated name, party or district. Both Clerk link
formats are parsed. Missing from the XML is not coded as “Not Voting.”

| Roll | Petition signers: Yea / Nay / Not Voting / not in roll | Other listed members: Yea / Nay / Not Voting | Yeas needed at the observed denominator |
| --- | ---: | ---: | ---: |
| 321 | 213 / 0 / 4 / 1 | 9 / 200 / 7 | 212 of 422 |
| 331 | 214 / 0 / 3 / 1 | 18 / 194 / 4 | 214 of 426 |
| 332 | 215 / 0 / 2 / 1 | 16 / 195 / 5 | 214 of 426 |

Each roll contains 433 distinct entries, zero marked Present. The
first-to-second Yea bloc added 11 people and lost one; the second-to-third
added three and lost four. Net gains are not individual transition
counts. Nine joined the first bloc by final passage and no first-roll
Yea was missing from the final Yea set. Grijalva was not on **this**
petition but voted Yea on all three rolls. The Clerk classified the
Speaker's own ballot as Nay on all three. The latter is evidence that
the chair's recognition of this route is a distinct event from the
Speaker's vote, not evidence about the Speaker's motives or discretion
in unobserved cases.

## Model replay and proof boundary

- With the other 217 signatures fixed, remove either of the two last
  signers and this recorded signature set falls short at 217. Removing
  a single Yea or switching it to Nay in each **already held** vote
  leaves passage intact. This is not a counterfactual in which the vote
  necessarily would still be held, or someone else would not sign.
- At each vote's fixed observed Yea-plus-Nay denominator, the signers'
  recorded Yeas meet that vote's mathematical threshold without any
  non-signer Yeas. This arithmetic does not prescribe abstention, show
  how voters would respond, or reconstruct quorum.
- The narrow [Python model](../institutional_lab/house_discharge_execution.py)
  distinguishes missing calendar entry, maturity, notice, designated
  slot and the three majority outcomes. Held-input controls leave the
  favorable votes in place but separately block earlier steps, including
  a late designated slot. They isolate distinguishable failure modes,
  not treatment effects or independent probabilities.
- [Lean 4](../lean/HouseDischargeExecution.lean) checks eight local claims
  about the stipulated gates, the 217/218 boundary, ties, and robust
  recorded majorities; twelve additional regression examples exercise
  the boundaries. It does not interpret House practice, prove the
  parser, or establish that 218 signatures generally lead to a vote.

For regime comparisons, record the path from an expressed coalition to
an exercisable agenda right separately from execution and policy
outcomes. This case is a demonstrated route despite a Nay from the
Speaker, with elapsed time and several separate decisions. The prior
case is a reached threshold with an alternate route. Neither selected
case estimates frequency, time-to-passage under alternative governance,
policy quality, counterfactual replacement, or a verdict on Yarvin's
thesis. No synthetic society defaults are changed.

## Reproduce

Run `python -m empirical.house_discharge_execution.replay` offline.
The [manifest](../empirical/house_discharge_execution/sources.json)
pins eleven official records by bytes and SHA-256. With those files and
Poppler installed, add `--sources DIR` to re-extract and compare both
tracked outputs. The original snapshots are not bundled. Run
`HOUSE_DISCHARGE_EXECUTION_SOURCE_DIR=DIR python -m unittest empirical.tests.test_house_discharge_execution -v`
for mutation tests and all-original replay. The full local gate is
`make check`.

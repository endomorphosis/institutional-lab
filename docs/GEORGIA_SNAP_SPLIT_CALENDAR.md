# First and full benefit availability can move differently

Counting the first payment as restored service can overstate the amount
available after a disruption. A one-time Georgia SNAP schedule separates
first and full scheduled availability while holding the monthly total fixed.

## Administrative evidence

In its [February 20, 2019 notice](https://dfcs.georgia.gov/press-releases/2019-02-20/ga-dfcs-issues-food-stamp-benefits-staggered-schedule-march-2019),
Georgia DFCS described a March-only schedule for ongoing recipients: half
the March allotment on or about March 2, and the rest on the recipient's
usual issuance date. The notice uses ten client-ID suffix bands for the
second release, on March 5, 7, 9, 11, 13, 15, 17, 19, 21 or 23.
These are assignment bands, not equally sized groups or household counts.

For the preceding disruption, the notice describes early February benefits
in January, and gives January 14 and January 23 as examples of last issuance.
The release says 46 and 37 days, respectively, to the March 2 first
installment. Those values equal the number of strictly intervening
calendar dates; elapsed date subtraction gives 47 and 38 days. The replay
keeps both, without claiming which convention the agency intended or
linking either example to a client-ID band.

The [September 2019 GAO decision B-331094](https://www.gao.gov/assets/b-331094-d20753.pdf)
concerned the early **February** benefits, not the March split. GAO found
that the cited continuing resolution did not authorize the obligation for
the February advance and separately discussed possible other authority.
This fiscal context does not establish an account-level payment date or
adjudicate March's schedule.

## Conditional calendar replay

Using March 2 as the first scheduled date, compare the split to paying the
whole allotment on each band's regular March date. For all ten bands:

- The first scheduled access is 3 to 21 days earlier; full scheduled
  availability does not advance.
- Before the regular March date, a threshold of up to half the allotment
  can be met from the March allotment alone on the earlier date; a
  threshold above half cannot.
- The increase in the sum of daily cumulative scheduled fractions is
  1.5 to 10.5 normalized allotment-days. This counts the additional
  one-half on March 2 through the day before the regular date. It does
  not count food, cash balances, or consumption.

The regular-date benchmark is a constructed comparator, not an observed
untreated group. “On or about” does not warrant exact realized timestamps.
There are no account-level deposits, prior balances, redemption, recipient
weights, utility, or hardship outcomes in this fixture.

[Lean 4](../lean/SplitBenefitSchedule.lean) proves the pointwise amount
comparison and the different cutoff rules for low and high thresholds
in the abstract schedule. This is not a proof that the schedule was
implemented, that spending continued, or that the Python parser is correct.
The benchmark gives an observable to distinguish partial from full service
in a future calibration, without treating an advance as a larger benefit.
No integrated society worlds, empirical regime ranking, or estimates of
household effects were added.

## Reproduce

```sh
python3 -m empirical.georgia_snap_split.replay
python3 -m empirical.georgia_snap_split.replay --source-dir ../source
python3 -m unittest discover -s empirical/tests -p test_georgia_snap_split.py -v
```

See [source metadata](../empirical/georgia_snap_split/source.json) for
the pinned public versions, filenames and dates. The optional source check
verifies both byte identities and re-extracts the Georgia calendar and
examples. A later, changed version is not substituted for the pinned page.

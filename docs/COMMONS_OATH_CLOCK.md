# The Commons poll and the first formal authority are different clocks

A successor can be chosen before they can exercise a particular office
power. Conversely, a long calendar gap need not contain any opportunity
to use that power. A fair comparison of succession mechanisms should
record both dates and count opportunities with the relevant calendar,
rather than treating a selection date as instant authority or a recess as
a series of missed decisions.

## Observed: all three UK Commons by-elections held on July 20, 2023

The [Commons Library election results](https://commonslibrary.parliament.uk/research-briefings/CBP-9225/)
give the common polling date. The vacancy markers are [the
Selby stewardship appointment](https://www.gov.uk/government/news/manor-of-northstead--13),
[the Uxbridge appointment](https://www.gov.uk/government/news/three-hundreds-of-chiltern--16)
and [the Somerton appointment](https://www.thegazette.co.uk/notice/4383158).
The latter notice was published June 21 but records a June 19
appointment. The appointment is the relevant act of
[vacating the seat](https://erskinemay.parliament.uk/section/5412/chiltern-hundreds-and-manor-of-north);
an earlier public statement of intent need not do that.
Hansard records the Commons motions for new writs on
[June 14](https://hansard.parliament.uk/commons/2023-06-14/debates/87D04F9A-42B9-4895-A915-043C826BEE80/Prayers)
and [June 19](https://hansard.parliament.uk/commons/2023-06-19/debates/434186A4-770B-47AB-B834-39885309907B/Prayers).
These are motion dates, not dates of receipt by returning officers.
The [September 4 Votes and Proceedings, item 2](https://commonsbusiness.parliament.uk/Document/81730/Pdf?subType=LargePrint#page=1)
records two oaths and one affirmation on the first day back.

| Constituency | Vacancy | Writ motion | Poll | Sworn or affirmed | Calendar days vacancy → poll → oath |
|---|---|---|---|---|---:|
| Selby and Ainsty | June 12 | June 14 | July 20 | September 4 | 38 + 46 = 84 |
| Somerton and Frome | June 19 | June 19 | July 20 | September 4 | 31 + 46 = 77 |
| Uxbridge and South Ruislip | June 12 | June 14 | July 20 | September 4 | 38 + 46 = 84 |

The polling date identifies electoral selection at day resolution,
not the time a result was declared or a writ returned. Parliament
[distinguishes swearing in](https://www.parliament.uk/about/how/elections-and-voting/swearingin/)
from election: MPs cannot take their seat, vote or speak in debates
before taking an oath or making the affirmation. This audit concerns
that Chamber gate, not whether casework was possible or undertaken,
when staff or pay started, or each MP's first vote.

## The same 46 days, zero intervening Chamber sitting dates

The [2022–23 Sessional Returns, Commons Chamber sitting table](https://publications.parliament.uk/pa/cm5804/csession/1/1.html)
lists July 20 and then September 4 consecutively, consistent with the
[recess announcement](https://www.parliament.uk/business/news/2023/july-2023/the-house-of-commons-rises-for-summer-recess/).
There were **zero** Chamber sitting dates strictly between polling and
swearing in. The strict interval excludes both endpoint days: dates are
not times of day. Before the poll, there were 22 such dates strictly
between formal vacancy and poll in the two June 12 cases, versus 18
for the June 19 case. Neither figure counts actual missing votes,
changes to expected voting, Westminster Hall meetings, committee
opportunities, or loss of local representation services.
Three by-elections are three constituency histories, not three
independent observations of the same recess calendar.

At an inclusive **42-calendar-day** cutoff measured from each
vacancy, the election is recorded in 3/3 cases but none has reached
the Chamber oath gate. At an **83-day** cutoff, using the motion as time
zero says all three cleared the gate; starting at vacancy says only
one did. These are inspection horizons, not statutory deadlines or a
check of the working-day election rules.

## Conditional result and synthetic contrast

Lean checks the ordered calendar decomposition and the precise
interval on which poll and oath gates disagree. On supplied sitting
dates after poll day, the two gates agree if and only if there are no
interior sitting dates. In a separate synthetic stress, hold both
real endpoints fixed but add an August 14 sitting: the calendar gap
is still 46 days and the opportunity count becomes one. No such
sitting is asserted in the real record. The exercise neither claims
a missed vote nor models what a recalled House or its members would
have done. It does not show that delay had no consequences.

This small matched calendar is not a forecast of by-election
timing, an estimate of the effect of replacing an incumbent, or
evidence that monarchy or democracy fills vacancies faster. Its
use in a succession simulation is to keep selection, legal
activation and actual occasions to exercise authority separate.
No society-model parameters were estimated or retuned.

## Reproduce

From the repository root:

```sh
python3 -m empirical.commons_oath_clock.replay > /tmp/commons-oath.json
cmp /tmp/commons-oath.json empirical/commons_oath_clock/report.json
python3 -m unittest empirical.tests.test_commons_oath_clock
```

The two hash-pinned projections are manual from public primary
records. The original appointment notice snapshots were separately
byte-pinned; place the three HTML originals using filenames in
`sources.json` and set `COMMONS_OATH_SOURCE_DIR` to repeat their
optional raw checks. The remaining calendar, motion, return and poll
records were checked in official indexed content, not downloaded as
byte-pinned originals.

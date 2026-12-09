# Formal authority, recorded participation, and a pivotal ballot are distinct

The [oath-clock audit](COMMONS_OATH_CLOCK.md) finds a 46-day gap
between poll and the oath or affirmation for three Commons successors
elected July 20, 2023, with no intervening Chamber sitting dates.
It does not tell us whether the three used their authority after taking
their seats. This replay checks all recorded divisions on their first
Chamber sitting day and asks a separate, deliberately limited question:
could reassigning just those ballots change the sign of a count margin?

## Observed: five recorded divisions on September 4, 2023

The day's [Votes and Proceedings](https://commonsbusiness.parliament.uk/Document/81730/Pdf?subType=LargePrint#page=1)
records swearing or affirmation first, followed later by the five
recorded divisions [numbered 310–314](https://commonsbusiness.parliament.uk/Document/81730/Pdf?subType=LargePrint#page=5)
on the Economic Crime and Corporate Transparency Bill. Results from
the [Commons Votes API](https://commonsvotes-api.parliament.uk/swagger/docs/v1)
are tied to the same three member IDs and constituencies on each
ordinary vote list: Keir Mather (Selby and Ainsty) and Sarah Dyke
(Somerton and Frome) are listed as No, Steve Tuckwell (Uxbridge and South
Ruislip) as Aye on all five. The five lists contain all **15** of this
cohort's possible ordinary ballot entries that day. None of the 15
is in a teller list or marked as a proxy vote. This does not independently
verify physical attendance, policy preferences, or later behavior.

| Division | Official Ayes/Noes | Ordinary named Ayes/Noes | Official Aye margin |
|---|---:|---:|---:|
| [310](https://votes.parliament.uk/votes/commons/division/1618) | 295/205 | 295/204 | 90 |
| [311](https://votes.parliament.uk/votes/commons/division/1619) | 297/209 | 295/208 | 88 |
| [312](https://votes.parliament.uk/votes/commons/division/1620) | 294/206 | 292/205 | 88 |
| [313](https://votes.parliament.uk/votes/commons/division/1621) | 291/209 | 288/208 | 82 |
| [314](https://votes.parliament.uk/votes/commons/division/1622) | 292/206 | 290/206 | 86 |

The official tally and the named lists answer different questions.
The division pages themselves flag possible discrepancies. We use the
former for count margins and the latter for cohort membership; we
do not repair discrepancies, assign any unlisted entry to a person,
or simply add the separately listed tellers to the totals. That
is why, for example, division 313 has an official margin of 82 rather
than the margin of 80 obtained by counting ordinary names.

## Conditional result: removal or reassignment holding others fixed

Stipulate that the observed ordinary votes are contributions to
the official count. Subtract their recorded net contribution
(one Aye minus two Noes, or −1). The fixed remainder margins are
`91, 89, 89, 83, 87`. Reassign each of the three slots to Aye,
No or no ballot, keeping every other count and the agenda fixed.
The exact signed margin ranges are `[88,94]`, `[86,92]`,
`[86,92]`, `[80,86]` and `[84,90]`. All are strictly positive.
Even the less specific bound, a change of at most six when three
ordinary votes switch sides, cannot change the sign of an official
margin of 82 or more in this fixture.

Lean bounds deletion by the cohort size and replacement by twice
the size, verifies the large-margin sufficient condition, and
checks the supplied margin values. A synthetic counterexample
uses three existing Ayes against a small chamber margin:
switching all three can turn a margin of six into a tie, or a
margin of five into a negative one. A mathematical tie is not
a prediction about a casting vote or legal disposition.

This is count arithmetic, not a reconstruction of what Parliament
would have done without these MPs. It rules out a narrow direct
ballot pivot in this slice **holding other votes and decisions
fixed**. It does not rule out influence on agenda, bargaining,
mobilization, future votes, committee work or constituent service.
The five related divisions on a single bill are not independent
draws or evidence that representative turnover matters less in one
regime. For a succession simulation, record exercised authority
and the ability to change a decided outcome separately. No default
regime-level parameter was fitted.

## Reproduce

From the repository root:

```sh
python3 -m empirical.commons_division_envelope.replay > /tmp/commons-divisions.json
cmp /tmp/commons-divisions.json empirical/commons_division_envelope/report.json
python3 -m unittest empirical.tests.test_commons_division_envelope
```

The projection and five original API responses are hash-pinned in
`sources.json`. To verify the original captures, place the
documents at `1618.json` through `1622.json` and pass
`--raw-dir DIR` to the replay or set `COMMONS_DIVISION_SOURCE_DIR`
for the tests. The original snapshots were checked during this run,
but are not bundled. Later corrections may change the live response
bytes and require an explicitly versioned projection, not a silent
pin update.

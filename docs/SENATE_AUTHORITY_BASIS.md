# Senate authority basis and occupant identity are different clocks

**Documentary audit plus finite calendar accounting.** The December 9,
2024 U.S. Senate oath ceremony offers a same-day comparison: two people
changed the occupant of their seats without changing the source of the
current authority (appointment), while one already-serving occupant
changed the source of his authority without changing who held the seat.
This extends the [Commons oath-clock](COMMONS_OATH_CLOCK.md) and
[division-envelope](COMMONS_DIVISION_ENVELOPE.md) audits. It is not a
sample of all Senate vacancies, a regime comparison, or a mortality,
turnover, or appointment-effect calibration.

## What the public records establish

The [December 9 Congressional Record, pp. S6867–S6868](https://www.govinfo.gov/content/pkg/CREC-2024-12-09/pdf/CREC-2024-12-09-senate.pdf)
lists three certificates and oaths, in the oath order Kim, Ricketts,
Schiff. Use the operative certificate text rather than the common
ceremony label. The [Senate Historical Office list of appointments](https://www.senate.gov/senators/AppointedSenators.htm)
identifies the three previous appointees. It expressly excludes later
appointments of people who already won the seats; use the two original
certificates, not absence from this index, to classify Schiff and Kim.

| Seat | Previous holder | Person sworn Dec 9 | Current basis established by the certificate | Certificate date |
| --- | --- | --- | --- | --- |
| California | Laphonza Butler | Adam Schiff | Temporary appointment to the unexpired seat | Dec 8 |
| New Jersey | George Helmy | Andy Kim | Temporary appointment to the unexpired seat | Dec 8 |
| Nebraska | Pete Ricketts | Pete Ricketts | Elected to the unexpired term after the Nov 5 special election | Dec 2 |

Schiff also won the California unexpired-term election on November 5. The
[election certificate](https://www.govinfo.gov/content/pkg/CREC-2024-12-19/html/CREC-2024-12-19-pt1-PgS7216.htm)
was dated December 17 and put before the Senate on December 19;
[the separate oath record](https://www.govinfo.gov/content/pkg/CREC-2024-12-19/html/CREC-2024-12-19-pt1-PgS7216-2.htm)
shows Schiff taking the oath again that day. Although the Congressional
Record's section heading says appointment, the chair, certificate subtype
and operative text describe election for the unexpired term. The
[Senate new-senators footnotes](https://www.senate.gov/senators/NewSenators.htm)
separately place both Schiff's and Kim's full-term oaths on January 3,
2025. Ricketts was already sworn as an appointee in January 2023; the
elected unexpired term documented on December 9 runs to January 3,
2027, not the end of our comparison window.

The [official roll-call index](https://www.senate.gov/legislative/LIS/roll_call_lists/vote_menu_118_2.htm)
lists one recorded floor roll call that day, [317 at 5:22 p.m.](https://www.senate.gov/legislative/LIS/roll_call_votes/vote1182/vote_118_2_00317.htm).
All three are individually recorded: Schiff and Kim Yea, Ricketts Nay.
The official totals are 48 Yea, 44 Nay and 8 Not Voting. This checks a
named instance of exercised floor voting under both bases, not all
decisions, attendance, influence, or effects of the route into office.

## What date-slot accounting adds

Use a fixed **half-open window [Dec 9, Jan 3)** and classify each calendar
date by the basis after the documented qualification that day. December
19 is assigned to the newly sworn basis. The cut is a calendar convention,
not a claim about a person's authority at midnight or the number of
sitting days. Terms, certificates, oaths and rolls remain distinct.

| Seat | Classified occupied date slots | Appointed | Elected for unexpired term | Within-window holder changes | Within-window basis changes |
| --- | ---: | ---: | ---: | ---: | ---: |
| California | 25 | 10 | 15 | 0 | 1 |
| New Jersey | 25 | 25 | 0 | 0 | 0 |
| Nebraska | 25 | 0 | 25 | 0 | 0 |

All three have 25 classified slots and one occupant inside the window.
An observer who only scores those two features loses the basis
differences. In a **synthetic matched control**, keep Schiff and all
25 slots but move the basis switch outside the window. The model
then records 25 appointed and zero elected slots. This is a measurement
control, not a reconstruction of what California would legally or
politically have done without either event.

## Use in the institutional model

A centralized interim appointment and a subsequent electoral authorization
can be parts of one sequence for the same person. Counting them as
mutually exclusive regime labels would discard a real mixed mechanism.
Conversely, an oath can change neither the person nor the number of
occupied slots while changing the basis of authority. The model should
score replacement timing, person continuity, legal selection basis and
observed acts separately, on the same measurement window for competing
regimes. This improves the observations used to test a succession
mechanism; it does not set a simulation prior, identify the effect of
appointments, or settle Yarvin's thesis.

## Replay and proof scope

Run `python3 -m empirical.senate_authority_basis.replay` for the
[report](../empirical/senate_authority_basis/report.json). Supply
`--raw-dir DIR` with the seven named [public snapshots](../empirical/senate_authority_basis/sources.json)
to reproduce the source projection from pinned bytes. Poppler's
`pdftotext` is used only for the optional original-PDF replay. The
focused tests check the source projection, exact outcome, calendar
boundaries, gaps, non-overlap and a direct date enumeration.

The [Lean module](../lean/SenateAuthorityBasis.lean) checks clipped
phase partition, moving a switch without changing occupation, and
nonidentification of basis from person observations. The eight statements
and seven boundary regressions are about supplied finite clocks. They do
not validate the PDF parser, enact a legal rule, or prove that a
particular method of succession has better outcomes.

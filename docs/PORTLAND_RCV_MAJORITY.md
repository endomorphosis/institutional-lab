# A continuing-ballot majority is not a majority of opening ballots

A model of electoral accountability should preserve the votes that remain
eligible to advance a candidate, the number of ballots no longer active,
and the denominator of its decision rule. Otherwise the model could read
an increase in a candidate's vote share as evidence of increased support
alone, or apply a fixed electorate quorum to a procedure that does not
use one. This benchmark complements the synthetic
[ballot voice discipline model](BALLOT_VOICE_DISCIPLINE.md). It measures
a selection procedure, not an official's response to the threat of removal.

## Certified round-by-round observations

The [county final report](https://mcdcselectionsrcvprdst.z5.web.core.windows.net/a18a5db1-04a2-4123-8ccb-de12b485f135_City%20of%20Portland%20Mayor/2024-12-02_15-05-02_report_official.html)
and [City of Portland certified abstract](https://www.portland.gov/sites/default/files/2024/Portland-Mayor-Certified-Abstract-Nov-2024.pdf)
give the November 2024 mayoral count, certified on December 2, for
Portland's parts of Multnomah, Washington, and Clackamas counties.
The replay pins the county HTML and checks its 20 rounds. Votes across
candidate rows define the continuing count. For each transition, the
defeated row's prior votes must equal gains to survivors plus the
increment to the published inactive stock. The zero-vote first
elimination is retained instead of skipped.

| Round | Continuing | Inactive stock | Wilson votes | Majority needed | Votes minus threshold |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 309,963 | 0 | 104,389 | 154,982 | −50,593 |
| 19 | 289,847 | 20,116 | 127,508 | 144,924 | −17,416 |
| 20 | 259,953 | 50,010 | 153,522 | 129,977 | +23,545 |

Wilson led the opening tally with **33.68%** and was certified the
winner with **59.06%** of the final continuing ballots. His final
tally is **49.53%** of the opening continuing count, or **1,460**
short of a majority under that fixed denominator. This comparison
holds the observed tally fixed. It does not predict the winner or
describe the stopping procedure under a different electoral rule.
The observed opening plurality is not an estimate of how people would
vote under a separate plurality election.

In the last transition, Gonzalez's 70,163 votes were accounted for by
**26,014** to Wilson, **14,255** to Rubio, and **29,894** newly
inactive. The last group is 42.61% of that defeated row, not 42.61%
of all ballots. Wilson's signed gap improved by **40,961**:
26,014 from the added votes and 14,947 from the lower threshold.
Over the whole tabulation those contributions were 49,133 and 25,005,
respectively. The decomposition is exact arithmetic, not an estimate
of how individual preferences changed.

The published inactive stock here starts from the tabulation cohort.
It is not an undervote count and says nothing by itself about why
a ballot is no longer active. The separate county
[ballot data report, Tables 1.A–1.F](https://multco.us/file/2024-11_rcv_ballot-data-report.pdf/download#page=5)
reports 467,917 registered city voters, 332,969 returned city ballots,
309,963 valid mayoral markings, and 21,166 mayoral undervotes under its
tabulated definition. Do not label the whole 23,006 difference between
returned city ballots and valid mayoral markings as reported undervotes.
Nor should the round-20 share be described as a share of registered
voters, of all ballots, or of actual underlying preferences.

## Proof, executable diagnostic, and limits

**Formal result.** Lean 4 proves that `floor(active/2)+1` implements a
strict majority, that a smaller continuing count cannot increase the
threshold, and that the signed gap change separates new votes from
threshold movement. It also characterizes when a held vote tally
passes the continuing denominator but fails the opening one. Lean
does not prove the source is correct or formalize a complete RCV system.

**Diagnostic.** The replay holds the official sequence fixed to test
denominator-sensitive measurement. A future regime comparison should
score active support, absolute support, and attrition separately, and
distinguish ballot tabulation from whether an incumbent cares about
the office or whether a challenger can take office. No model parameters
or simulation worlds changed.

**Evidence.** The source records aggregate administrative tabulation
in one election. It does not identify complete ballot rankings from
round totals, behavior under other rules, the causes of inactivity,
constituent welfare, or a regime advantage.

## Reproduce

Download the source listed in the [manifest](../empirical/portland_rcv/sources.json).
The replay checks its bytes and reconstructs the [retained report](../empirical/portland_rcv/report.json).

```sh
python3 -m empirical.portland_rcv.benchmark /path/to/mayor.html
python3 -m unittest discover -s empirical/tests -p test_portland_rcv.py
```

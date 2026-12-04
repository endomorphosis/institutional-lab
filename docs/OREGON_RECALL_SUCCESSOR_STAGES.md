# A recall filing, a removal vote and a successor are different events

The [California benchmark](CALIFORNIA_RECALL_GATES.md) records a petition
that qualified for a ballot but did not remove the governor. Two Oregon
records show different stopping points: a 2026 statewide filing that never
received circulation approval, and a Gervais recall with four Yes majorities
followed by a separate process for filling vacancies.

## Oregon statewide: filed, but never approved for circulation

The Secretary of State's [R-2026-01 entry](https://sos.oregon.gov/elections/pages/initiatives-referendums-referrals.aspx)
records a prospective petition on January 14, 2026, a filing deadline of
April 14, and closure on April 16. It says the petition was not approved
for circulation. The announced threshold was **292,933 valid signatures**.
There is no verified-signature count in this record. Do not turn the lack
of a recorded count into a zero or a measured shortfall; the recall vote
did not take place.

The [Secretary of State's rule summary](https://sos.oregon.gov/elections/get-involved/pages/recall.aspx)
uses 15% of the prior gubernatorial vote in the relevant district,
including miscellaneous write-ins. The [2022 governor contest abstract,
page 4](https://records.sos.state.or.us/ORSOSCMSearch/Search/DocumentStream.ashx?uri=13735454#page=4)
has six totals that sum to **1,952,883**. Rounding 15% up gives the posted
292,933. A separate [Blue Book introduction](https://sos.oregon.gov/blue-book/government/pages/history-introduction.aspx)
prints 1,952,833, which would give 292,925. The audit records the 50-vote
difference and the resulting eight-signature difference without assuming
why the two sources differ. Neither is the turnout count for all contests.

## Gervais: removal and later replacement were separate observations

The county's [official June 18 recall results](https://www.co.marion.or.us/CO/elections/Results/Documents/20240618/Official%20Cumulative%20Results-7-15-2024%2008-54-10%20AM.pdf)
give four Yes majorities on a shared frame of 446 returned ballots. These
are separate questions, not 1,784 independent ballots.

| Office on the recall ballot | Yes | No | Returned but not Yes/No | Yes margin if all remaining returned ballots counted No |
| --- | ---: | ---: | ---: | ---: |
| Mayor | 272 | 169 | 5 | +98 |
| Council, Harvey | 279 | 166 | 1 | +112 |
| Council, Gregory | 271 | 171 | 4 | +96 |
| Council, Ladd | 280 | 164 | 2 | +114 |

The last column is a mechanical sensitivity check, not the applicable
ballot rule. No nonvoters are assigned votes, and no voter-level linkage
across the questions is assumed.

The [city vacancy notice](https://www.gervaisoregon.org/media/956) describes
an application and appointment procedure, quoting the charter on majority
approval by remaining council members. The notice is evidence of a process,
not proof that an appointment occurred. Later [official November 5
election results, page 17](https://www.co.marion.or.us/CO/elections/Results/Documents/20241105/Cumulative%20Results-12-2-2024%2007-23-18%20PM.pdf#page=17)
record 417 of 805 valid mayoral votes for Brian Wagner. The city's
[April 3, 2025 minutes, page 1](https://www.gervaisoregon.org/media/1731#page=1)
record Mayor Wagner present and acting in that role. That establishes
observed officeholding by the meeting, not the exact oath or start date,
nor whether anyone held the office on an interim basis. The November
election is not evidence that the advertised appointment process produced
a mayor.

## Formal, model and empirical scope

**Lean 4** proves the rounding formula, the necessary and sufficient
condition for the all-returned-ballot sensitivity, and a simple bound on
time to installation when an observed tenure follows a recorded selection.
The proof does not verify election records, legal requirements, or an
unobserved date.

**Empirical:** These are individual documented sequences at different
levels of government, not a sample for estimating a common transition
rate. They do not establish which institutional arrangements remove
officials more often, how recall affects behavior, or what interim
governance provided. For a model, approval, a vote, removal, the method
of selecting a successor, and observed exercise of office should be
distinct observations. No simulation worlds or defaults changed.

```sh
python3 -m empirical.oregon_recall_stages.benchmark
python3 -m unittest discover -s empirical/tests -p test_oregon_recall_stages.py -v
```

To replay the three source vote tables, download the PDFs named in the
[source manifest](../empirical/oregon_recall_stages/sources.json) and run
the benchmark with `--verify-source-dir /path/to/pdfs`. The remaining
official observations are attributed manual transcriptions, not raw
document replays.

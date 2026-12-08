# A successful recall does not tell you who takes the seat

The [House of Commons Library recall briefing](https://commonslibrary.parliament.uk/research-briefings/sn05089/)
lists six House of Commons petitions as of March 2026: four passed
the threshold, one failed, and one ended when the incumbent resigned.
The [2017–19](https://www.parliament.uk/about/how/elections-and-voting/by-elections/by-elections-2017/)
and [2019–24](https://www.parliament.uk/about/how/elections-and-voting/by-elections/by-elections-2019/)
Parliamentary by-election lists let us check immediate selection after
a vacancy. The [earlier signing benchmark](UK_RECALL_SIGNING.md) audited
the threshold and signing channels, not the identity or party of the
next winner. This audit retains both the party that previously won
the seat at a general election and the incumbent's final recorded
affiliation, which need not agree.

| Seat | Petition outcome | Prior winning party | Outgoing MP's final recorded affiliation | Immediate by-election winner | Same incumbent ran? | Days from recorded career end to poll |
|---|---|---|---|---|---|---:|
| North Antrim | Threshold failed | Not scored | Not scored | No by-election in this sequence | Not applicable | — |
| Peterborough | Threshold passed | Labour | Independent | Lisa Forbes (Labour) | No | 36 |
| Brecon and Radnorshire | Threshold passed | Conservative | Conservative | Jane Dodds (Liberal Democrats) | Yes; lost | 41 |
| Rutherglen and Hamilton West | Threshold passed | SNP | Independent | Michael Shanks (Labour) | No | 65 |
| Wellingborough | Threshold passed | Conservative | Independent | Gen Kitchen (Labour) | No | 58 |
| Blackpool South | Resigned during petition | Conservative | Independent | Chris Webb (Labour) | No | 38 |

All **four** threshold successes had a different person win the next
by-election. Only Chris Davies recontested, losing to Jane Dodds by
[1,425 votes](https://commonslibrary.parliament.uk/research-briefings/cbp-8280/). Three cases changed the party that last won the seat at a
general election, while all four changed the outgoing MP's final recorded
affiliation. Peterborough explains the difference: its recalled MP, Fiona
Onasanya, [was elected for Labour](https://members.parliament.uk/constituency/3678/election-history)
and [ended her term as an independent](https://members.parliament.uk/member/4629/career),
then Labour won the by-election. That is personal turnover, a change from
the final affiliation, and a hold on the prior winning-party baseline.
The affiliation column is not an assertion about later loyalty or
legislative votes. Neither the number not recontesting nor the one defeat
shows a bar on seeking office or permanent exclusion.

## A resignation is not a recorded threshold win

The [July 2024 Library summary](https://commonslibrary.parliament.uk/research-briefings/cbp-11180/)
groups Blackpool South with by-elections following successful petitions.
The [Electoral Commission's account](https://www.electoralcommission.org.uk/research-reports-and-data/our-reports-and-data-past-elections-and-referendums/report-2023-recall-petitions-rutherglen-and-hamilton-west-and-wellingborough)
and the [Parliamentary by-election list](https://www.parliament.uk/about/how/elections-and-voting/by-elections/by-elections-2019/)
instead record that the incumbent resigned during the petition. The
petition's hypothetical completed outcome is unobserved, not a threshold
failure. Treating the resignation as a threshold success would turn four
successes in six episodes into five, and the old-winning-party change
count among those labelled successes from **3 of 4** into **4 of 5**.
This is a coding sensitivity, not the effect of resigning.

The recorded career-end-to-poll interval is 36–65 calendar days in the four
completed-success cases. Taking the published petition closing date
instead gives 36–66 days: Brecon and Rutherglen each differ by one day.
These are differences between recorded dates, not the precise legal
instant a seat became vacant or when the new MP took an oath or exercised
office. No post-election performance is inferred.

**Evidence boundary.** The attributed fixture transcribes official public
facts, separately reread for review. It is not a raw-source extraction.
The case count is not a probability that recall deters misconduct,
changes policy, permanently removes a person, or works better in one
regime. Lean checks the bookkeeping and shows that person and party
identity are logically distinct; it does not certify the records or law.
No simulator defaults or worlds changed.

```sh
python3 -m empirical.uk_recall_replacement.replay | diff -u empirical/uk_recall_replacement/report.json -
python3 empirical/uk_recall_replacement/independent.py | diff -u empirical/uk_recall_replacement/INDEPENDENT.txt -
python3 -m unittest discover -s empirical/tests -p test_uk_recall_replacement.py -v
bash lean/check.sh
```

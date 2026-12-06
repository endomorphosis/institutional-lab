# Qualifying a recall for the ballot is not removing an executive

An accountability model needs at least two separate observations:
whether an eligible challenge reached a decision, and what decision
voters made. The 2021 California gubernatorial recall cleared its
petition requirements but did not remove the incumbent. The benchmark
reconciles all 58 county rows across four official records instead of
using the petition tally as a proxy for the recall vote.

## Certified stages and denominators

The California Secretary of State's [2021 recall FAQ](https://www.sos.ca.gov/elections/prior-elections/statewide-election-results/2021-ca-gov-recall/newsom-recall-faqs)
states that qualifying required signatures equal to at least 12% of
the prior gubernatorial vote statewide, and at least 1% of the prior
gubernatorial vote in each of at least five counties. This is the
historical rule used here, not current legal guidance. The
[2018 statement of vote](https://elections.cdn.sos.ca.gov/sov/2018-general/sov/2018-complete-sov.pdf#page=23)
gives 12,464,235 gubernatorial votes statewide and separate county
denominators. Rounding each required count up to the next integer
where necessary gives a statewide threshold of 1,495,709.

| Stage | Count or result |
| --- | ---: |
| Petition entries received and verified | 2,161,349 |
| Verified entries reported invalid | 441,406 |
| Valid before withdrawal | 1,719,943 |
| Withdrawn across 18 counties | 43 |
| Valid after withdrawal | 1,719,900 |
| Counties meeting their own signature threshold | 58 of 58 |
| Election votes to remove | 4,894,473 |
| Election votes not to remove | 7,944,092 |

The [final verification report](https://elections.cdn.sos.ca.gov/recalls/cumulative-final.pdf)
and [post-withdrawal report](https://elections.cdn.sos.ca.gov/recalls/recall-final-withdrawn-signatures.pdf)
agree on the underlying received, verified, invalid, and valid counts.
The statewide margin above the petition threshold moved from
224,234 to **224,191**. The [July 1 certification](https://www.sos.ca.gov/administration/news-releases-and-advisories/2021-news-releases-and-advisories/sw21032-sos-certifies-gubernatorial-recall-petition)
allowed the September 14 election to move forward. The later
[certified removal question](https://elections.cdn.sos.ca.gov/sov/2021-recall/sov/16-question.pdf)
had **38.12% Yes** statewide and a Yes majority in 29 counties.
The county majority count did not decide the election. With the valid
Yes/No total held fixed, Yes fell **1,524,810** votes short of a
strict majority. No successor was installed by this election.
The petition and vote records are county aggregates with no
signer-to-ballot linkage.

## Sensitivity of the two petition conditions

A bounded accounting stress test starts from the **post-withdrawal** counts
and only subtracts further valid petition entries. It holds every prior
vote denominator and requirement fixed. It does not model any change in
preferences, procedure, or observed withdrawals.

- **Statewide count:** subtract exactly 224,191 and the condition still
  passes at equality; **224,192** additional deletions first make it fail.
- **County condition alone:** at least 54 of 58 currently qualifying
  counties must fall below their own thresholds to leave at most four.
  The least costly way in this count-only exercise is to add the 54
  smallest county costs, each `valid − local threshold + 1`. This totals
  **847,483** additional deletions. This is not a claim that the statewide
  threshold would still pass at that point.

These are sharp arithmetic thresholds within the fixed-count sensitivity,
not a forecast or a confidence interval. The scenario does not
estimate why any petition entry was invalid or withdrawn, why voters
supported either side, how many signers voted, or how campaigns would
respond to changes in the rules.

## Formal, model, and empirical scope

**Formal proof.** Lean 4 verifies integer threshold rounding, the
inclusive-to-failing one-count boundary, and the exchange inequality
behind the least-cost county sum: after shared counties cancel, swapping
a selected low-cost term for a higher one cannot lower the sum.
It does not certify the source or establish an election law.

**Diagnostic.** The executable audit pins and joins the official
reports by county. It keeps acceptance, certification, and electoral
removal distinct. A simulation comparison can then measure whether
recourse actually gets to a decision and whether a decision changes
office separately, rather than treating the right to petition as
proof that officials are always replaceable. No worlds or settings changed.

**Empirical evidence.** This records what happened in one completed
case. It does not identify a removal hazard, the effect of recall
threat on misconduct, or a governance advantage for any regime.

## Reproduce

Download the four originals named in the
[source manifest](../empirical/ca_recall_gates/sources.json). The
benchmark checks their bytes and uses Poppler `pdftotext` to replay the
[retained county report](../empirical/ca_recall_gates/report.json).

```sh
python3 -m empirical.ca_recall_gates.benchmark /path/to/source-directory
python3 -m unittest discover -s empirical/tests -p test_ca_recall_gates.py
```

The [Oregon follow-up](OREGON_RECALL_SUCCESSOR_STAGES.md) adds a filing
that did not reach circulation and a municipal removal with separate
evidence of successor selection and service.

The [2003 California overlap diagnostic](CALIFORNIA_2003_RECALL_OVERLAP.md)
adds a successful recall and distinguishes votes for removal and votes
for the successor from evidence that the same ballots supported both.

# Same-card validation: San Francisco's 2021 recall

The [2003 county-envelope audit](CALIFORNIA_2003_RECALL_OVERLAP.md) bounded
how often removal and successor votes could overlap without observing
the two choices together. Here the [San Francisco final report](https://sfelections.org/results/20210914w/detail.html)
provides the observed joint choices for a different election where the
incumbent was retained. The [state ballot instructions](https://www.sos.ca.gov/elections/prior-elections/statewide-election-results/2021-ca-gov-recall/newsom-recall-faqs)
explicitly allowed a ballot to vote No and still name a replacement.
The two answers have different meanings.

## Observed in the certified export

The [city certification](https://www.sfelections.org/results/20210914/data/20211005/CertificationLetterSep142021.pdf#page=7)
publishes the SHA-512 values verified here for the 16 MB ZIP and the final summary PDF. It contains 341,055
unique counted CVR sessions, each with both contests on the same first
card. Use the one state flagged IsCurrent per session: 329,443 Original
and 11,612 Modified. The choice of state matters; an independent
Original-only check found 88,530 No-plus-valid pairs rather than 80,755,
and it fails the certified margins.

A valid vote has one counted active mark and neither an overvote nor
undervote flag. Count the two explicit invalid statuses separately,
rather than treating every visible mark as a vote. All 53 named totals
and both sets of invalid counts reconcile to the
[city's final summary](https://www.sfelections.org/results/20210914/data/20211005/summary.pdf).
The summary's 86 aggregate write-ins are the sum of the seven qualified
named rows, not an extra candidate. The same 53 margins were also checked
independently against the [state supplement](https://elections.cdn.sos.ca.gov/sov/2021-recall/ssov/recall-candidate-summary-by-county.pdf).

| Recall status | Valid replacement | Replacement undervote | Replacement overvote | Total |
| --- | ---: | ---: | ---: | ---: |
| Yes | 43,953 | 3,001 | 239 | 47,193 |
| No | 80,755 | 211,385 | 604 | 292,744 |
| Undervote | 726 | 318 | 49 | 1,093 |
| Overvote | 4 | 18 | 3 | 25 |
| Total | 125,438 | 214,722 | 895 | 341,055 |

**64.38% of valid replacement ballots also voted No.** That's not the same
as the share of No ballots with a valid replacement: 27.59%, compared
with 93.13% for Yes ballots. The two most-selected candidates were
nearly tied overall (Kevin Paffrath 26,434, Larry Elder 26,285), but their
No overlap was very different: 24,702 (93.45%) versus 567 (2.16%).
Restricting to Yes instead gives 1,679 and 25,486. Those subsets describe
the same recorded election, not a rule change or a new tally.

## What survives when the links are hidden

Masking the same-card choices to published margins gives:

| Intersection with No | Sharp margin-only range | Observed |
| --- | ---: | ---: |
| Any valid replacement | 77,127–125,438 | 80,755 |
| Paffrath | 0–26,434 | 24,702 |
| Elder | 0–26,285 | 567 |

The margins alone prove a strict majority of replacement votes came from
the No group (at least 61.49%), but they do not prove positive overlap
for either individual candidate. The interval is an integer feasibility
bound, not a confidence interval. When the lower bound is positive, the
excess above it equals the neither cell. In this example that is 3,628
ballots with neither a valid No nor a valid replacement.

## Formal, modeled, and empirical claims

Lean checks the integer identity, the majority condition, the bounds'
arithmetic for the supplied numbers, and the reported contrasts. It
does not authenticate the ZIP, verify the parser or certify elections.
The result is a city-specific **measurement check** for a future model:
observing a contingency choice isn't equivalent to observing support for
removal, and matching pooled marginals needn't match their dependence.
It is not a measure of voter motives, a causal substitution experiment,
a comparison with the 2003 electorate, or evidence for/against a regime.
No simulation was run or changed, and there is no new calibrated parameter.

## Reproduce

Download the two [pinned originals](../empirical/sf2021_recall_cvr/sources.json)
using a browser if shell access to the city archive is denied. Use the
manifest names. The parser needs Python and Poppler's `pdftotext` and
writes only citywide aggregates; do not commit the raw CVR, individual
records, identifiers or geography-specific joint results.

```sh
python3 -m empirical.sf2021_recall_cvr.benchmark --source-dir /path/to/official/files > /tmp/sf2021-recall.json
cmp /tmp/sf2021-recall.json empirical/sf2021_recall_cvr/report.json
python3 -m unittest discover -s empirical/tests -p test_sf2021_recall_cvr.py
```

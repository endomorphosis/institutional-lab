# Comparison workload is not the number of sampled units

Colorado's [2026 Audit Center](https://www.sos.state.co.us/pubs/elections/auditCenter.html)
publishes two round-specific comparison exports, the public random seed, and
other audit artifacts. [Colorado's Rule 25](https://www.sos.state.co.us/pubs/rule_making/CurrentRules/8CCR1505-1/Rule25.pdf)
describes how a comparison audit uses selected cards and reports choices by
contest. Those are different units: a single card can generate many rows.

This descriptive audit compares the Secretary of State's
[Round 1](https://www.sos.state.co.us/pubs/elections/RLA/2026/general/files/round1/contestComparison.csv)
and [Round 2](https://www.sos.state.co.us/pubs/elections/RLA/2026/general/files/round2/contestComparison.csv)
comparison reports. It counts rows keyed by county, printed card identifier and
displayed contest name. It verifies uniqueness at that level and checks that
the rows for each county/card key have one CVR identifier within each export.
Neither cast-vote selections nor card identifiers are republished.

| Export | Card-contest rows | Distinct county/card keys | Extra rows beyond one per card |
| --- | ---: | ---: | ---: |
| Round 1 | 190,781 | 5,538 | 185,243 |
| Round 2 | 191,363 | 5,553 | 185,810 |
| Increment | 582 | 15 | 567 |

The Round 2 file contains every Round 1 record unchanged across all fields.
All 582 new comparison rows are on 15 newly observed card keys. Treating
the whole second file as a fresh draw would double count 190,781 rows and
5,538 keys. Within the second snapshot the count of rows is about 34.46 times
the count of keys, not a 34.46-fold increase in the number of distinct cards.
The full multiplicity histogram is in `report.json`. This is a real workload
and reporting-unit example for the lab, separate from the
[fixed-outcome verification replay](../verification_coverage/README.md).

Lean verifies the generic decomposition of grouped row counts into one
per group plus excess rows, and checks the exact numerical reconciliation.
Python checks export structure and nesting against the full records. These
checks do not prove a design or a conduct assumption about the actual audit.
Distinct card keys are not a count of voters, ballots, random draws, or
independent statistical observations. The reports may reflect targeted
and opportunistic contests and a stopping rule. We do not compute the risk
limit, validate an election outcome, estimate discrepancy rates, or treat
rows or keys as exchangeable between contests, counties or audits. A reusable
institutional audit should track selection unit, comparison workload and
cumulative export identifiers separately.

Download the two exports separately and run:

```sh
python -m empirical.colorado_audit_exports.audit round1.csv round2.csv
```

The input hashes are pinned in code and report. The command refuses later
versions with different bytes rather than treating revisions as the same data.

A [fixed-budget workload experiment](../../docs/AUDIT_WORKLOAD_BUDGET.md)
uses the retained histogram with explicitly synthetic costs and sampling.

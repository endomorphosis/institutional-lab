# FedRAMP reuse records: active flags, expiration dates, and group keys

**Descriptive administrative audit.** The pinned
[December 7, 2026 FedRAMP Marketplace export](https://github.com/FedRAMP/marketplace-fedramp-gov-data/commit/e95253330104f45446be1be1e6c8536ac5661b77)
has 6,120 ATO records with distinct record IDs. Exactly 2,900 records
for 326 offering IDs have both the literal active and reuse flags set.
An active flag and a stored expiration date are distinct fields.
Neither proves that a provider or agency has permission to use a
particular system today.

| Stored expiration, scoped records | Exact as-of time (05:02:54.506 UTC) | UTC calendar date only |
| --- | ---: | ---: |
| Earlier | 331 | 330 |
| At or after | 886 | 887 |
| Blank | 1,683 | 1,683 |

The date-only rule classifies one earlier same-day timestamp differently.
This is a clock sensitivity, not a finding of compliance, overdue
renewal or invalid authorization. Blanks are not silently coded as
failed or active, and no separate authorization evidence is inferred
from a date or flag.

## From administrative rows to offering–agency keys

Counting raw rows as distinct agencies or uses would conflate the
units. The 2,900 scoped rows collapse to 2,690 distinct literal
offering/agency keys, including one blank-agency key. Two scoped
rows cannot join the agency mapping, including the blank. Among mapped
rows there are 2,039 offering/parent-agency keys. Those views are not
the same measure of reuse.

| Grouping view | Distinct keys | Keys with a recorded timestamp at or after export | Upper count if every unobserved date can qualify |
| --- | ---: | ---: | ---: |
| Literal agency key, including blank | 2,690 | 821 | 2,393 |
| Nonblank literal agency key | 2,689 | 821 | 2,392 |
| Mapped parent-agency key | 2,039 | 695 | 1,869 |

In the literal view, 297 keys have only earlier recorded timestamps.
The remaining 1,572 without an at-or-after witness have one or more
blanks, possibly alongside earlier dates. The range is for a narrow
question: how many grouped keys could have at least one timestamp
passing the comparison if every blank could independently be filled
either way? This does not identify legal expiration, operative
authority or actual deployment. A filled blank is a hypothetical
date, not a change to the record.

## What this supports

The [FedRAMP agency-use guide](https://www.fedramp.gov/2026/agencies/use/)
distinguishes reusable provider certification evidence from an agency's
authorization of its own system and context. This export supports a
benchmark for keeping evidence scope, time and local authorization
separate. It does not show adoption, deployment, saved review work,
or the timing of a new agency decision. We do not splice older data
or infer first-use lag from certification history.

[Lean](../lean/FedrampReuse.lean) checks that the partial-information
completion range is sharp *given the grouping and blank rule*. It does
not verify the dataset, the Python replay, or any administrative or
legal finding. This audit introduces no parameter or engine change.
The [design](../empirical/fedramp_reuse/DESIGN.md) and
[source pins](../empirical/fedramp_reuse/sources.json) are separate
from the [aggregate report](../empirical/fedramp_reuse/report.json).
No raw records, provider or agency names, or specific exceptions are
published in the assay.

    python3 -m empirical.fedramp_reuse.report --ato /path/fedramp-atos.json --agency /path/fedramp-agencies.json --output /tmp/fedramp-reuse.json
    cmp /tmp/fedramp-reuse.json empirical/fedramp_reuse/report.json
    python3 empirical/fedramp_reuse/independent.py --ato /path/fedramp-atos.json --agency /path/fedramp-agencies.json --report empirical/fedramp_reuse/report.json

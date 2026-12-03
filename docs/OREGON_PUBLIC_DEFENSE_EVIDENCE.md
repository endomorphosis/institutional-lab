# Leaving the unrepresented list is not evidence of effective counsel

The Lab's [court appointment observer](KOREA_APPOINTMENT_OBSERVER.md)
separates a ruling from its implementation. This Oregon benchmark
applies the same principle to public-defense case records: an agency
placeholder, a case leaving a list, a new filing, an actual attorney
appointment, and effective representation are different observations.

## What the administrative records show

The Oregon Public Defense Commission (OPDC) says a court may list it
as a placeholder if no attorney is available, so that the case and
person appear on the dashboard. The agency's tables distinguish
Roberts dismissals from exits for other reasons, which can include
finding counsel or a different kind of dismissal. The reports count
**cases**, not unique people. See [OPDC's dashboard and definitions](https://www.oregon.gov/opdc/general/pages/unrepresented.aspx).

The [July report, PDF p. 2](https://www.oregon.gov/opdc/SiteAssets/Lists/Unrepresented%20Monthly%20Report/NewForm/OPDC%20Unrepresented%20Report%20July%202026.pdf#page=2)
and [August tables in the September packet, PDF p. 4](https://www.oregon.gov/opdc/commission/SiteAssets/Lists/Commission%20Meeting%20Accordion/AllItems/OPDC%20September%2016%2C%202026%20Commission%20Meeting%20Agenda%20and%20Materials%20-%20Version%202.1.pdf#page=4)
report exits since February 1 and refilings as of the respective
cutoffs. The [standalone August report, p. 2](https://www.oregon.gov/opdc/SiteAssets/Lists/Unrepresented%20Monthly%20Report/NewForm/OPDC%20Unrepresented%20Report%20August%202026.pdf#page=2)
also displays those August cells. These are fixed study vintages,
not a claim about the latest OPDC counts. The last two columns use the reported refilings as their
denominator, not all exits or all dismissals.

| Cutoff | Exits | Published Roberts dismissals | Refilings | Refilings on closing list | Refilings absent from closing list |
| --- | ---: | ---: | ---: | ---: | ---: |
| July 31 | 9,979 | 2,165 | 451 | 66 | 385 |
| August 31 | 11,259 | 2,296 | 529 | 83 | 446 |

In August, 20.39% of listed exits were reported as Roberts dismissals;
23.04% of those dismissals had a recorded refiling at the cutoff;
15.69% of the refilings were on the closing unrepresented list.
These ratios have three different denominators. Absence from the
list does not report why the case is absent, whether an attorney
was appointed, when representation began, or whether it was
effective. The 446 cases are a complement at one cutoff, not a
service delivery count.

The [December 2 Secretary of State audit](https://sos.oregon.gov/audits/Pages/audit-2026-32-OPDC.aspx)
found that the agency lacked clear goals, measures, and an oversight
framework to ensure competent and effective defense. This gives
independent evidence of the measurement gap ([audit PDF, p. 13](https://sos.oregon.gov/audits/Documents/2026-32.pdf#page=13)), not a finding that
0 or 446 of the refilings received effective counsel.

## The monthly columns and published cumulative figures disagree

| Publication cutoff | Sum of printed monthly dismissal bins | Printed cumulative dismissals | Sum minus cumulative |
| --- | ---: | ---: | ---: |
| July 31 | 2,172 | 2,165 | +7 |
| August 31 | 2,312 | 2,296 | +16 |

All columns reconcile vertically. The horizontal mismatch appears
in Multnomah (+6 in July, +14 in August) and Jackson (+1, +2). June and July's printed statewide bins also rise by one
and four respectively in the later vintage, both in Multnomah.
The net increase in the printed cumulative figure is **131**, not
the August bin of **135**: the latest bin plus five in revisions to
earlier bins minus nine in increased sum-minus-total discrepancy.
The arithmetic does not explain why the source cells differ. The
report preserves both sets of source cells. It does not treat this
difference, the 78 added refilings across reports, or the change in
closing-list presence as linked case transitions.

## What Lean checks and what the simulation should observe

[Lean 4](../lean/CaseListEvidence.lean) checks the reconciliation
identity and a sharp bookkeeping bound on the unobserved subset.
For the 446 absent refilings, absent further linked evidence,
a completion could mark any number from 0 to 446 as actually
represented, and any number up to that as effectively represented.
The witness holds the list complement fixed and changes the
unobserved classes. Extending that bound to all 529 refilings
would require assuming that effective representation excludes
closing-list presence at the same cutoff. The list flags do not
validate that assumption. Neither range measures defense quality.

**Model use:** Retain separate event time and source version for
observations; do not equate administrative exit with completion
of a public service. Individual transitions require case linkage
and observed appointments; effectiveness needs independent
quality evidence. This benchmark does not estimate a causal effect
of Roberts, calibrate a simulator parameter, or compare regimes.
No society simulation was run.

[Exact report](../empirical/oregon_public_defense/report.json)

Reproduce the aggregate report, or add `--verify-source-dir` with the
pinned `july.pdf`, `august.pdf`, and `audit.pdf` to verify original
bytes and replay the table extraction with Poppler:

```sh
python3 -m empirical.oregon_public_defense.assay
python3 -m empirical.oregon_public_defense.assay --verify-source-dir /path/to/sources
```

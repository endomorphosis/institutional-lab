# Historical NHS transfer funnel: request, room, acceptance

Run470 follows the [queue fallback comparison](NHS_TRANSFER_FALLBACK.md)
with public stage counts from a separate NHS comparator. The counts
support measuring the stages separately, not calibrating the society
model or assuming a resident's expression of interest disciplines an
origin government as strongly as a completed exit.

## Observed administrative aggregates

The Nottingham and Nottinghamshire ICB report to the 14 May 2024 Health
Scrutiny Committee, section 5 (printed and PDF page 25), describes 277
clinically validated requests meeting the criteria, capacity identified
for 97 patients and 70 of those patients accepting the alternative care
offer. The [pinned source manifest](../empirical/nhs_transfer_funnel/sources.json)
gives the official agenda PDF and page.

| Quantity | Count | Numerator / actual denominator |
|---|---:|---|
| Capacity identified | 97 | 97/277 validated requests |
| Alternative care accepted | 70 | 70/97 with identified capacity; 70/277 requests |
| Capacity not identified in reported funnel | 180 | 180/277 requests |
| Capacity identified but no acceptance counted | 27 | 27/97 with identified capacity |

Of the 207 requests without a reported acceptance, 180 lacked reported
identified capacity. The 27 remaining cases are **not** known refusals:
the report does not enumerate how many or when offers were issued, any
pending decisions, whether transfer occurred, or clinical outcomes.
The 277 are not all eligible or contacted patients.

A separate [UHNM FOI response, Q1–Q3](https://www.uhnm.nhs.uk/media/x2ej15ui/20231207-foi-response-letter-pidmas-final-ref-584-2324.pdf#page=1)
covers two sites (Royal Stoke University Hospital and County Hospital,
Stafford). It reports 12,742 waiting at least 40 weeks on 31 October 2023,
4,597 contacted by 1 December, and zero referrals through PIDMAS by
1 December. This makes an early invited-without-referred snapshot
observable, not a conversion rate for Nottinghamshire or evidence that
none were later referred. The two sources do not share a cohort or clock.

## Mechanical scenario, not an estimated intervention

Freeze the 277 requests, the original 70 acceptances, and all prior
matches. In a deliberately favorable willingness/offer-resolution
scenario, any number from 0 through 27 already matched cases can become
acceptances. The mechanical ceiling is 97, not 277.

If capacity is identified for up to k additional unmatched requestors
and any number of them may accept, the sharp acceptance range is
[70, 70+k]. If both interventions operate on these disjoint sets the
range is [70, 97+k]. Zero extra acceptance is admissible throughout.
All integer points are attainable in this mechanical model; the
arithmetic does not assert that a hospital can supply a requested slot
or that opening such slots would leave earlier offers and decisions intact.

| New capacity budget | Capacity only | Both stages |
|---:|---:|---:|
| 25 | 70–95 | 70–122 |
| 50 | 70–120 | 70–147 |
| 100 | 70–170 | 70–197 |

A hypothetical half-request target of 139 becomes possible at 69
new matches with capacity alone, or 42 with both stages. Neither
guarantees 139, even at the full unmatched budget of 180. Using 70/97
to fill unmatched cases would assume selection away: the records
never observe those cases' acceptance behavior given a real offer.
These stages should be tracked explicitly in tests of competitive exit,
without claiming that improving any one is a sufficient policy.

## Replay and limits

From the checkout root, with the two exact upstream PDFs in
`../source`, Python 3.10+ and Poppler:

```sh
python3 empirical/nhs_transfer_funnel/report.py --sources ../source --output /tmp/nhs-funnel.json
cmp /tmp/nhs-funnel.json empirical/nhs_transfer_funnel/report.json
python3 empirical/nhs_transfer_funnel/independent.py --source-dir ../source | diff -u empirical/nhs_transfer_funnel/INDEPENDENT.txt -
python3 -m unittest discover -s empirical/tests -p test_nhs_transfer_funnel.py -v
bash lean/check.sh
```

The independent script re-extracts both PDF passages and enumerates
reachable counts for all 181 budgets. Lean proves nested-count gaps,
sharp abstract integer ranges and threshold conditions, not source
accuracy, hospital capacity physics or treatment outcomes. No new
society worlds ran; model defaults, historical archives and package
versions are unchanged.

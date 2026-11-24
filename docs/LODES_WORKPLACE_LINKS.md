# Oregon–Washington workplace links are not residential exits

This is a reproducible 2024 benchmark for the model's separation of
residential jurisdiction from workplace jurisdiction. It follows the
[licensure case](LICENSURE_PORTABILITY.md) but measures a broad workforce,
not nurses or the effect of a licensing policy. The two measures cannot be
joined as if they described the same workers.

## Source and measure

Use [2024 LODES 8.5](https://www.census.gov/programs-surveys/ces/news-and-updates/updates/11052026.html),
JT01 primary jobs, for Oregon and Washington **workplaces**. The
[Census file guide](https://lehd.ces.census.gov/data/lodes/LODES8/LODESTechDoc8.5.pdf)
defines main and auxiliary OD files: for each workplace state, the main
file has homes within the state and the auxiliary file has homes outside
it. Use work then home block codes, preserve leading zeroes, and sum
the published S000 counts, not rows. Do not add the demographic or industry
columns to S000. The dataset describes covered primary jobs with
one dominant earnings job per worker in the reference period. Its public
home geography is partially synthetic. Coverage does not include
self-employment, informal employment or uniformed military.
[Census FAQ](https://lehd.ces.census.gov/applications/help/onthemap/faqs.html).

| Workplace | All covered primary jobs | Same-state home | Other state's home in this pair | Home outside both states |
| --- | ---: | ---: | ---: | ---: |
| Oregon | 1,845,536 | 1,724,137 | 93,872 Washington | 27,527 |
| Washington | 3,277,733 | 3,177,495 | 41,715 Oregon | 58,523 |

There are 135,587 bilateral links, with 52,157 more in the Washington-home,
Oregon-work direction. For the workplace denominator, these are 5.09% of
Oregon jobs versus 1.27% of Washington jobs. Neither is a rate among all
residents of the home state. Out-of-state includes jobs tied to homes in
other states, so the bilateral count is not the total amount of cross-border
work linked to either state.

## The asymmetry depends on the denominator

Use an explicit four-county contrast, not the entire Portland metro: Clark
County in Washington (53011) and Clackamas, Multnomah and Washington
counties in Oregon (41005, 41051, 41067). Only pairs with both ends in
these specified opposite-side counties count as corridor links.

| Home → workplace | Corridor links | From the statewide bilateral direction | From all jobs at those corridor workplaces |
| --- | ---: | ---: | ---: |
| Clark County → Oregon three counties | 57,859 | 61.64% | 6.02% of 960,680 |
| Oregon three counties → Clark County | 15,434 | 37.00% | 9.04% of 170,713 |

The direction with fewer links is more exposed as a share of its specified
workplaces in this corridor. A common undirected border weight misses
both the statewide asymmetry and that local denominator reversal. For
validation, compare directional counts and workplace shares on the same
geography and coverage. Keep the missing workplace states outside the
denominator, unless separately observed.

A job is assigned to an establishment location. These data cannot tell
whether someone traveled to it, worked remotely, relocated, changed jobs,
or paid taxes in either jurisdiction. No person-level panels, physical
trips, individual exit hazards, fiscal incidence or owner incentives are
estimated. Treat this as a descriptive point-in-time benchmark, not a
source of transition probabilities, a counterfactual compact effect or
regime evidence. No simulator setting changes.

## Reproduction

Download the four JT01 2024 main/aux files from the
[Oregon OD directory](https://lehd.ces.census.gov/data/lodes/LODES8/or/od/)
and [Washington OD directory](https://lehd.ces.census.gov/data/lodes/LODES8/wa/od/).
The executable checks the original decompressed bytes against the
Census-published checksum sidecars, enforces the two file parts, and
retains exact rational shares. The raw files are not vendored.

```sh
python -m empirical.lodes_work_links.oregon_washington /path/to/downloads
python -m unittest discover -s empirical/tests -p test_lodes_or_wa.py
```

[Retained output](../empirical/lodes_work_links/or_wa_2024_report.json).
An independent gzip/awk pass confirmed all four source counts and
corridor totals. Unit tests use small synthetic files to check weighting,
direction, deliberate denominator choice and rejection of mismatched or
unverified input. This is not a new Lean result.

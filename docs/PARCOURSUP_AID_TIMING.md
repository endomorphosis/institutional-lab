# Parcoursup 2025: do the published margins identify who got their offer earlier?

Exit can discipline a jurisdiction only to the extent that alternatives are
usable in time. An aggregate timetable can hide differences in who has early
access. This is a measurement check using school choices, not a measure of
political exit, or a result about any regime. It does not change model defaults.

## Source and target

The [Ministry's 2025 export and its data dictionary](
https://data.enseignementsup-recherche.gouv.fr/explore/dataset/fr-esr-parcoursup/)
are exactly the same files pinned by the
[offer-clock study](PARCOURSUP_OFFER_CLOCK.md). The dictionary identifies
`acc_brs` as reported aid recipients among newly qualified baccalaureate holders
who accepted and `acc_neobac` as all such accepters. See the [official field
dictionary, pp. 8–9](
https://data.enseignementsup-recherche.gouv.fr/api/datasets/1.0/fr-esr-parcoursup/attachments/methodologie_opendata_2025pdf/#page=8).
We use `acc_tot` for all eventual accepters, and `acc_debutpp`, `acc_datebac`
and `acc_finpp` for the published origin cutoffs of the offers they ultimately
accepted. These counters do not record acceptance date, first-ever offer
time, or offers to people who did not ultimately accept the formation.

All 14,252 formation rows pass the source checks (118 columns, 2025 only,
no duplicate formation IDs or missing cells among the selected counts).
The groups are 99,070 newly qualified accepters reported as aid recipients
(B), 386,180 other newly qualified accepters (N), and 175,502 remaining
accepters (O). These are formation-candidate acceptances, not a new person
registry. Reported aid is not a continuous income measure. The separate
terminal-year applicant and offer-recipient columns are not needed and are
not presumed to define the same group as the eventual new holders.

## What the actual margins permit

Each gap is the percentage-point difference in the share of B and N whose
eventually accepted offer is counted by the marker. Denominators are the
national totals of each group; the formation calculation uses all the
published formation margins, not an average of formation-specific rates.

| Offer origin by | Accepted offers counted by marker | Sharp gap with formation constraints | Gap with only pooled margins |
|---|---:|---:|---:|
| Main-phase opening | 255,337 | [−54.925, +61.781] pp | [−66.119, +100.000] pp |
| Bac marker | 470,805 | [−79.342, +43.881] pp | [−100.000, +49.186] pp |
| Main-phase close | 590,061 | [−50.063, +17.461] pp | [−71.355, +18.305] pp |

The added constraints rule out a large set of allocations but do **not**
identify the sign, even late in the campaign. For example, by main-phase
close, one feasible allocation counts 49,177 B and 385,027 N early, plus
155,857 O. Another counts 99,051 B and 318,675 N, plus 172,335 O. Both give
the same 590,061 published timing count, and both satisfy every formation's
timing count. They imply opposite directions for the gap.

Of 12,280 formations with both groups, at opening 773 have an exactly zero
gap forced by the margins (everyone or no one counted); the other 11,507
permit both directions. At the bac marker the counts are 821 and 11,459,
and at main-phase close 2,732 and 9,548. Neither presence of a zero in an
envelope nor exact zero in degenerate rows implies equal opportunities.
The other 1,972 formations lack one or both comparison groups, so no
within-formation risk difference is defined there.

## Why these are sharp, and what Lean verifies

In each formation, order final accepters into three capacity blocks.
Filling the published early prefix in order N, O, B simultaneously uses
as few B and as many N as any allocation can. Ordering B, O, N does the
reverse. The same order is reused as the prefix grows, so the three lower
endpoints are compatible with one joint allocation, and likewise for the
three upper endpoints. This does not claim that arbitrary choices of
endpoints across markers can be mixed. It also does not claim every real
number between endpoints is attainable with integer counts.

The [Lean statements](../lean/ParcoursupAidTiming.lean) check integer
capacity bounds, feasibility and nesting of each ordered prefix, monotonicity
of the cross-multiplied contrast, and the general fact that when both groups
are present and the timing margin lies strictly between zero and total,
opposite signs are possible. This final fact holds regardless of 2025's
observed counts; the measured formation margins quantify how wide the
resulting envelopes actually are. Lean does not validate the data, certify
the Python implementation, or infer a behavioral gap.

## Replay and limits

Download the CSV, dictionary and calendar using the exact [source
manifest](../empirical/parcoursup_offer_clock/sources.json), using its
specified file names, then run from the project root:

```sh
python -m empirical.parcoursup_aid_timing.benchmark --sources /path/to/raw \
  --output /tmp/aid-timing.json
cmp /tmp/aid-timing.json empirical/parcoursup_aid_timing/report.json
python -m unittest empirical.tests.test_parcoursup_aid_timing
```

[Exact report](../empirical/parcoursup_aid_timing/report.json) and
[locked design](../empirical/parcoursup_aid_timing/design.md). A separate
SQLite reconstruction checked all fields against the same pinned export.
Small exhaustive tests check extremality and nesting without source files.
The envelopes are deterministic identification bounds conditional on the
recorded counts, not confidence intervals. Estimating timing differences
would need a linked status-by-offer-origin table; estimating *usable*
exit would additionally need the live alternative sets, dates, deadlines
and actual outcomes, including those who never accepted. This study does
not estimate discrimination, a causal effect of aid, displacement,
registration, population mobility, or a regime contrast.

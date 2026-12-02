# Airline operating labels and common ownership

[Stable exit portfolio](STABLE_EXIT_PORTFOLIO.md) keeps the destination
where a move occurs separate from the owner who receives its proceeds.
This measurement benchmark tests a narrower prerequisite: an unchanged
set of destinations or operators need not imply unchanged exposure to
independent owners. No airline quantities enter society defaults.

## Empirical replay

Alaska Air Group closed the acquisition of Hawaiian Holdings on
September 18, 2024, but the Alaska and Hawaiian operations came under
one FAA operating certificate on October 29, 2025. Horizon was also an
Air Group airline during this period. Sources: [acquisition
8-K](https://www.sec.gov/Archives/edgar/data/766421/000076642124000062/alk-20240918.htm)
and [annual 10-K](https://www.sec.gov/Archives/edgar/data/766421/000076642126000010/alk-20251231.htm).

Use the [BTS 28DS release ending September 2025](https://www.bts.gov/sites/bts.dot.gov/files/docs/airline-data/domestic-segments/DB28SEG.DD.WAC.202410.202509.REL01.03DEC2025.zip),
covering the 12 complete months between those dates.
Following the [DB28 Segment layout](https://www.bts.gov/sites/bts.dot.gov/files/docs/explore-topics-and-geography/topics/airlines-and-airports/230176/reference-file-db28-segment-data-product.pdf),
retain service class F (scheduled passenger/cargo); use the reported
airport alpha codes and operating carrier alpha code (field 11), not
carrier entity code (field 12, which can subdivide a carrier). Use
fields 22 and 23 of the new layout for reported available seats and
transported passengers. Do not infer passengers from scheduled
departures or recode reported passenger counts to fit seat counts.

Within each directional airport pair and calendar month, aggregate
over aircraft and entity records. Of 447,702 source records, 353,723
are class F, spanning 107,130 directional route-months, 99,698
with positive passenger volume. Keep the 238 cells (45 directional
pairs) where **both** AS and HA report positive passenger traffic.
Retain all class F carriers in the denominator of those same cells.
The 21 F records with reported passengers above seats are flagged, not
altered. Seats are analyzed over the passenger-selected panel, not
a separately selected panel.

| Quantity weighted by carrier share within each cell | Separate operators | AS + HA grouped only | AS + HA + QX grouped only |
| --- | ---: | ---: | ---: |
| Transported passengers: mean HHI | 4,624.30 | 6,676.25 | 6,682.25 |
| Available seats: mean HHI | 4,568.74 | 6,652.47 | 6,658.13 |

Means give each retained route-month equal weight. Across these cells
there are 7,374,876 transported passengers and 8,932,863 available seats;
both totals stay fixed under reclassification. Adding Horizon (QX)
raises the index beyond the two-carrier calculation in only one of the
238 cells. Example: Maui (OGG) to San Diego (SAN) in November 2024 has
4,277 AS and 4,291 HA transported passengers and no other class F
passenger counts. Its passenger index is 5,000.01 by operator and
10,000 after grouping the two operators. These are the same flights.

## Formal result and limits

Holding other carrier counts fixed and keeping a common positive
denominator, Lean 4 proves the sum-of-squares numerator increment
for merging counts a and b is 2ab. Including c adds a further
2(a+b)c. It proves the mass identity and positive two-count increment,
not the source data, owner map, or equilibrium behavior. The Python
replay computes the index from exact fractions and rounds displayed
means only after computing them. The retained report records source
and input-vector digests, frame counts, and exact example fractions.

This is a **partial common-ownership reclassification**, not a
comprehensive index across airline holding companies. Other carriers
are unchanged, and neither contract operations nor code-share selling
and revenue allocation are assigned to a beneficial owner. Do not
interpret the crosswalk as a causal merger effect or the directional
pair as a defined antitrust market. Segment counts are not unique
travelers, round trips, itineraries, personal switching, or political
exit. Neither receipts, capital stakes in other groups, actual
competition nor regime performance can be inferred. No new simulated
worlds or regime scores are produced.

## Reproduce

Download the exact linked BTS ZIP and run:

```sh
python3 -m empirical.airline_ownership.replay /path/to/bts.zip
python3 -m unittest discover -s empirical/tests -p test_airline_ownership.py
```

Expected output: [retained report](../empirical/airline_ownership/report.json).

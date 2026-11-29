# What the mover-status flag means in the frozen 2025 SIPP cohort

The [repeat-tail audit](PANEL_TAIL_2025.md) noted that every contributing
pair or triple involved a mover code with imputed or mixed inputs. The
important comparison is how common those codes are in the rest of the
same cohort. This check retains the 7,650 complete adults, calendar 2024
February–December mover flags, and December primary weights. It neither
reselects the cohort nor changes the counts that entered the frozen models.

## Definitions

TMOVER=1 is an unflagged month and 2–7 is a flagged month. AMOVER is the
status flag for this edited variable. The [2025 Census guide, Table 3-2](https://www2.census.gov/programs-surveys/sipp/tech-documentation/methodology/2025_SIPP_Users_Guide.pdf#page=33)
identifies code 7 as a combination of reported and imputed inputs; this
does not quantify how much of a given recode was imputed.

For each person, compare the current month's ERESIDENCEID only with
the previous calendar month's ID for that person. January is used only
as an address endpoint for February. The [2025 dictionary](https://www2.census.gov/programs-surveys/sipp/tech-documentation/data-dictionaries/2025/2025_SIPP_Data_Dictionary.pdf#page=1237)
scopes IDs to sample units, gives the range 100001–400999, and identifies
ARESIDENCEID as the companion status. Missing/NIU values or status 0
make the comparison unknown when either endpoint is unusable; malformed
non-sentinel values fail closed. An intentionally stricter check requires
both address statuses to be 1; it leaves other endpoints unknown rather
than counting them as stable. It is not a full reported-only mover measure.

The [Census guide's residence section](https://www2.census.gov/programs-surveys/sipp/tech-documentation/methodology/2025_SIPP_Users_Guide.pdf#page=63)
explains that residence IDs help construct the mover flag and documents
cases where the releases can retain ID changes without mover flags.
Agreement is internal consistency between linked edited variables,
not independent evidence of physical moves.

## Results

All **84,150** eligible transitions were AMOVER=7: **597 flagged** and
**83,553 unflagged**. So the status-7 label supplies no evidence that the
repeat-tail histories were more imputed than the other histories in this
cohort. It is an attribute of the observed recode here, not a marker of
unusual or erroneous cases.

| Endpoint rule | Flag | Same ID | Changed ID | Unknown |
|---|---|---:|---:|---:|
| In-universe ID statuses | Unflagged | 83,553 | 0 | 0 |
| In-universe ID statuses | Flagged | 0 | 597 | 0 |
| Both ID statuses must be 1 | Unflagged | 74,033 | 0 | 9,520 |
| Both ID statuses must be 1 | Flagged | 0 | 502 | 95 |

The broad endpoint comparison agrees for every transition, including
all 12 flagged months of the four adults with three flags. Each of
those four adults has exactly three ID changes in the same months and
zero other changes. The strict comparison has no disagreements among
the endpoints retained, but puts 9,615 transitions (11.43%) in unknown.
The exact aggregate receipt also reports the December-weighted masses
and rates. These weights are repeated once per eligible opportunity,
not interpreted as numbers of people or national move counts.

The [Lean proof](../../lean/MobilityAgreement.lean) bounds agreement when
some match labels are unknown: known matches through known matches plus
the unknown count. The endpoints are attainable for arbitrary binary
labels, not necessarily for linked missing addresses obeying residence
sequence constraints. These are bookkeeping bounds, not survey intervals
or empirical proofs.

The prior result is still sparse and introduces no independent measure,
new holdout, new model fit, national result, or evidence about political
exit, entry or ruler discipline. Simulator defaults remain unchanged.

## Reproduction

Use the same two hash-pinned 2025 primary Census files as
[PANEL_TRANSPORT_2025.md](PANEL_TRANSPORT_2025.md). Run
`python3 -m empirical.sipp_mobility.panel_residence_2025 INPUT_DIR`.
The [aggregate receipt](../../validation/sipp_panel_residence_2025/report.json)
checks all eleven weighted mover marginals, the December weight total,
and the raw and weighted move-count distributions against prior receipts.
No respondent IDs, residence IDs, or histories are serialized.

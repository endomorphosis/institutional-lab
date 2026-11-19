# Pinned 2023 release: wave-one unweighted diagnostic

The official [release page](https://www.census.gov/programs-surveys/sipp/data/datasets/2023-data/2023.html)
links the primary pipe-delimited ZIP, schema and dictionary. `manifest.json`
pins their downloaded bytes with SHA-256 and length; local integrity is not a
Census signature. Files were retrieved November 19, 2026. The ZIP contains all
panels, not a dedicated wave-one file. This calculation selects `SWAVE=1`, checks
`SPANEL=2023`, and uses reference months January–December **2022**.

## Dictionary decisions

The [dictionary](https://www2.census.gov/programs-surveys/sipp/tech-documentation/data-dictionaries/2023/2023_SIPP_Data_Dictionary.pdf)
identifies `ERESIDENCEID` (not `TRESIDENCEID`), scoped within `SSUID`, with
`ARESIDENCEID`; person keys use `SSUID` and `PNUM`. `TAGE_EHC` supplies monthly
age, unlike person-level `TAGE`. `RIN_UNIV=1` indicates the survey frame.
`TMOVER` applies to domestic current/previous-month residences, with `AMOVER`
its status flag. Status 0 means NIU; 1 reported; 3 logical imputation; 7 combines
reported and imputed components. These details come from dictionary pages 8,
796–797, 1284, 1290, 1293 and 3302. The actual ZIP uses blank mover values,
not numeric zero. A zero supplied by another input is conservatively unknown,
never a nonmove. Unknown numeric codes fail rather than silently becoming zero.

The parser accepts blank, dot, `.N` and `N` as missing, preserving their separate
raw histograms. Residence/flag status missing or 0 suppresses the value. Other
status categories remain edited data; **this is not a reported-only analysis**.
In the full wave-one subset all non-NIU mover flags have status 7, and residence
statuses are 1 or 3. No unsupported claim of unallocated moves is possible.

## Fixed analytic cohort and missingness

The analyst-defined cohort requires a January row, age at least 18, frame 1,
household status 1–4, and a domestic state code. Later rows outside that
observation universe are retained as present rows with unknown measurements.
Thus presence of twelve rows does not establish twelve valid observations.
Mover flags additionally require a domestic prior-month state; January is
always ignored, even if a flag is supplied. This matches the eleven-opportunity
fixture window, not an all-calendar-year event count.

Exclusions are first-failure counts, in the order no January, not in frame/status,
not domestic, missing age, under 18. Inner observer child/entrant counts are zero
because selection occurred before that call; use the outer exclusion counts.
All measures are unweighted and conditional on this public-file selection.
Missing public rows are not an estimate of survey nonresponse or attrition:
people absent from the release cannot be recovered. There is no sampling-based
uncertainty interval, national estimate, causal inference, calibration or holdout.

## Retained aggregate-only result

The pinned primary file has 476,744 rows. Wave one contains 153,674 rows for
12,857 people. Exclusions are 94 without January, 93 outside January frame/status,
and 2,610 below age 18, leaving 10,060 baseline adults. Their 120,720 rows have
zero missing months, but 28 rows are outside the analytic observation universe.

| Diagnostic | Count |
|---|---:|
| Comparable adjacent residence-ID pairs | 110,625 |
| Residence-ID changes | 951 |
| Observed mover-flag months | 110,628 |
| Flagged move months | 950 |
| Jointly observed disagreements | 4 |
| Complete residence histories / flag histories | 10,053 / 10,053 |
| People with at least two ID changes / flagged months | 75 / 71 |
| Complete coded endpoint returns | 18 |

The complete-history repeat shares are exactly 75/10053 and 71/10053 (the
JSON reduces rational fractions). They are selected-sample descriptors, not
population mobility rates. IDs and flags are intentionally not reconciled into
one allegedly true event sequence. Month resolution, finite recorded residence
histories, editing and public-file selection remain relevant. No barrier,
admission availability or institutional exit is identified.

## Reproduce without tracking respondent records

Download the three exact URLs in `manifest.json` into an external directory,
using filenames `pu2023_csv.zip`, `schema.json`, `dictionary.pdf`. Run:

```
python3 -m empirical.sipp_mobility.ingest /path/outside/repository
```

The program verifies hashes, the ZIP member, complete header/schema identity,
row widths, keys and codes, then streams only required fields into local memory.
It emits aggregates and source receipts only. It does not extract the 3.7 GB
member to disk, write respondent rows, or transmit data. Do not put the ZIP,
normalized person rows or raw identifiers in git. The tracked report is
`validation/sipp_wave1/report.json`. Ordinary tests use synthetic records and
report identities, so CI does not download or process respondent data. The full
real-file replay was run separately; independent review reconstructs from the
same pinned ZIP. Defaults and prior frozen outputs are unchanged.

# NYC AHS: move-in deadline with incomplete dates

NYC DSS's [June 2026 study, page 7](https://www.nyc.gov/assets/hra/downloads/pdf/about/DSS-Resource-Corner/NYCDSS-OER-Affordable-Housing-Services-Study.pdf#page=7)
describes 620 households placed from January 2023 through December 2025.
[Table 4, page 16](https://www.nyc.gov/assets/hra/downloads/pdf/about/DSS-Resource-Corner/NYCDSS-OER-Affordable-Housing-Services-Study.pdf#page=16)
reports inspection-to-move-in times for 460 with both dates.

| Reported complete cases | Households | Median days | Mean days |
| --- | ---: | ---: | ---: |
| Acquisition | 244 | 23.0 | 38.9 |
| Master lease | 216 | 57.0 | 75.8 |
| Pooled | 460 | 39.5 | 56.2 |

The deadline here is **within 30 days of inspection**, inclusive. This is
not the time from application, time in shelter, or success among all
applicants. A separate March 2026 stock and a retention cohort do not enter
the calculation.

## What the published medians constrain

Assuming nonnegative durations, the conventional median for even samples,
and rounding to the nearest tenth, at least 122 acquisition complete cases
are within 30 days, at most 108 master-lease cases are, and there are at most
230 in total. If master lease had 108, acquisition would have exactly 122.
The 230th pooled duration would then be at most 30. The 231st would be no
greater than the 123rd acquisition duration: at least 123 acquisition and
108 master-lease durations are at or below it. The acquisition central
sum is at most 46.1 days and its lower middle is nonnegative, so the two
pooled central durations would sum to at most 76.1 days. The reported pooled
median needs at least 78.9. Thus master lease can have at most 107.
The complete-case acquisition rate exceeds master lease by at least
**1/216**, or about 0.46 percentage points, under these assumptions.
The bound is attained by a synthetic histogram that matches all three
medians and all three rounded means. These are not published deadline counts.

## What the 160 other placements leave unresolved

Fix those same synthetic complete cases and hypothetically assign 80 of
the omitted placements to each route. Alter only whether the missing cases
are short (15 days) or long (90 days):

| Compatible completion | Acquisition within 30 days | Master lease within 30 days |
| --- | ---: | ---: |
| Missing acquisition long; missing master lease short | 122/324 (37.65%) | 187/296 (63.18%) |
| Missing acquisition short; missing master lease long | 202/324 (62.35%) | 107/296 (36.15%) |

Both strict rankings are possible at every one of the 161 allocations of
the omitted cases between the two types, conditional on this same synthetic
complete-case histogram. The 80/80 split is not observed. These conditional
extremes are not global bounds over all histograms consistent with Table 4.

For an exit-deadline model, a faster measured inspection-to-move-in route
does not identify which route is likelier to complete within 30 days across
all placements. This is neither a causal comparison nor a nonplacement
analysis. Table 4 cannot calibrate time-to-exit among all potential movers;
the missing cases' contract type and deadline status, earlier process
clocks, and unsuccessful attempts would be different data. No simulation
defaults or regime results changed.

## Reproduce

The [empirical package](../empirical/nyc_ahs_deadline) contains only a small
source transcription, synthetic histograms, exact report and independent
enumeration. The official PDF is hash-pinned and not committed. Lean
checks the central-order inequality given its premises, the rate arithmetic,
and the two reversal witnesses separately from the input extraction and Python.

```sh
python -m empirical.nyc_ahs_deadline.report --source ../source/nyc-ahs-2026.pdf --output /tmp/ahs-deadline.json
cmp /tmp/ahs-deadline.json empirical/nyc_ahs_deadline/report.json
python empirical/nyc_ahs_deadline/independent.py --source ../source/nyc-ahs-2026.pdf | diff -u empirical/nyc_ahs_deadline/INDEPENDENT.txt -
python -m unittest discover -s empirical/tests -p test_nyc_ahs_deadline.py -v
```

With the PDF supplied, both raw verifications use Poppler's `pdftotext`.

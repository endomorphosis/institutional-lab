# A recorded fee can outlive the clock it belonged to

To compare institutions on delay, the clock has to start when the
institution can act, not whenever a payment appears in the log. This
historical regression tests that distinction; it is not legal advice,
a patent-program average, or a test of a particular governing regime.

## Historical label and date controls

The [August 2010 USPTO final agency decision](https://www.uspto.gov/sites/default/files/ip/boards/foia_rr/resources/patents/7335765.pdf)
for US 7,335,765 records a corrected 2005 allowance and a June 27, 2005
fee receipt; original and corrected withdrawal mailings in June and
August 2006; a fresh allowance on July 26, 2007; and an issue-fee
transmittal on September 27, 2007 requesting reuse of the earlier
payment. The agency found that the latter transmittal, in response to
the new allowance, satisfied the remaining requirements and started
the four-month clock. Issuance was on February 26, 2008. The agency
affirmed 30 days for this component and 225 days in total. The two
withdrawal dates are retained rather than resolved; neither creates
issuance readiness.

| Trigger and interpretation | Computed cutoff | Days to issuance after cutoff |
| --- | --- | ---: |
| Qualifying transmittal, four calendar months (adjudicated) | 2008-01-27 | 30 |
| First fee receipt alone, four calendar months (invalid shortcut here) | 2005-10-27 | 852 |
| Fresh notice alone, four calendar months (invalid shortcut here) | 2007-11-26 | 92 |
| Qualifying transmittal, 120 fixed days (different arithmetic) | 2008-01-25 | 32 |

The petitioners' argument is **reported as 872 days** on page 1. That is
neither the recomputed counterfactual (852) nor the adjudicated 30.
Page 3 separately gives the proposed increment of 842 days to the
225-day total, reaching 1,067. We preserve those as reported numbers,
without explaining away the discrepancy or changing the disposition.
For the 872 glyphs the check uses page-image OCR: the PDF's native
text layer is garbled at that location. See pages 2–3 and 5–7 for the
timeline and adjudicated trigger.

## Evidence guard and negative controls

The retrospective checker preserves a payment receipt as an observed
identifier, while a withdrawal clears the currently bindable notice
and its trigger. A valid reply must be linked to the active notice
cycle, an already observed fee receipt, and evidence that other
requirements are satisfied. Missing that binding causes abstention
rather than a zero-day result. This narrow rule encodes the evidence
supplied in this case, not a reconstruction of what every party knew
in 2005 or a universal procedure for present-day filings.

Across 128 synthetic evidence variants changing payment visibility,
notice, reply lineage, receipt link, confirmed requirements, a later
withdrawal, and the observation cutoff, exactly one qualifies.
The other 127 abstentions are not 127 ineligible applications: these
are combinations of supplied and withheld fixture evidence. They
are not independently sampled errors or rates. No measured latency,
actual clearing timestamp, attachment completion, or amount of money
is inferred. A real calibration would require several independently
labeled histories, coverage for still-open or censored cases, and
evidence that the observable event fields identify comparable clocks.
No simulated worlds, parameter defaults, or regime comparisons changed.

## Reproduce

See [source pin](../empirical/patent_reopen_clock/sources.json),
[design](../empirical/patent_reopen_clock/DESIGN.md),
[report](../empirical/patent_reopen_clock/report.json), and
[independent audit](../empirical/patent_reopen_clock/INDEPENDENT.txt).
With the exact PDF, use Python 3, Poppler and Tesseract for raw replay:

```sh
python empirical/patent_reopen_clock/report.py --source-dir ../source --output /tmp/patent-clock.json
cmp /tmp/patent-clock.json empirical/patent_reopen_clock/report.json
python empirical/patent_reopen_clock/independent.py --source-dir ../source
python -m unittest discover -s empirical/tests -p test_patent_reopen_clock.py -v
bash lean/check.sh
```

[Lean](../lean/PatentReopenClock.lean) checks seven conditional statements
about binding, resetting, abstention and subtracting supplied date
ordinals. It does not interpret law, validate the PDF, implement the
civil calendar, or prove that the Python extraction refines a theorem.
An independent Gregorian replay checks the calendar conversions.

# Development lock: the 14-day clock in the Smartcards employment program

Use the author-hosted February 2016 manuscript (PDF SHA-256
02a331c0c9e5556b09d081a2d17b36e4a0bb22e42f8620206c65596147992d38),
Table 2 PDF p33/printed p32, columns 5–8, and sec. 4.1 on the
14-day comparison. Preserve both point estimates, SEs and estimation
counts for each timing measure; the tests must not use them to
reconstruct a treatment-arm law. The pre-analysis scope follows
inspection of the source and precedes generation of the report.
Figure 4(b) concerns smoothed quantiles of residualized outcomes,
not raw payment-day counts for this calibration.

Use the displayed control means 34 days of lag and 12 days of
absolute deviation from the week-specific mandal-level median lag
as exact **illustrative targets**, without reading 12 as SD, a
median absolute deviation, or a deviation about a pooled mean.
Hold the inclusive deadline at 14 days. The source endpoints are
individual-week average lag/deviation, with the start at the end of
the respective study week (appendix variable definitions, PDF p63).
They are not individual invoice dates or all potential recipients; these synthetic laws are over the
analogue of that timing observation, not an observed payment file.

First require a common reference/median equal to the displayed
mean, 34, as an extra assumption. Then E[(34−X)_+] = 6 and
20 P(X≤14) ≤ 6. Exhibit valid finite histograms at zero and at
the sharp bound 3/10, with a unique within-week reference median.
The two can mix in separate weeks while preserving these
illustrative moments and the common reference. Do not assert the
reference was 34 in the source.

Next allow week-specific reference medians as the table describes.
Use a parametric two-week witness: 8(n−1) observations at 14 in
week one; with weights 3, 2, 3 in week two at 14+4n, 14+20n,
14+36n days for integer n≥2. Each within-week median is unique;
conditional means and absolute deviations aggregate to 34 and 12.
Fix n=4 as a transparent worked witness, and use n=2 and n=20
as prespecified check points. The rates approach one if no ceiling
on synthetic lag/support is imposed, but one is impossible with
mean 34. This is not a bound for the actual finite sample or its
data collection window. A verified support ceiling or raw cutoff
counts/censoring would be separate inputs, not assumed here.

Fail closed on mismatched clocks/units, invalid counts, negative
durations or non-unique medians in the fixtures. Cite primary
source, retain exact fractions and witnesses, independently review
literal source and arithmetic, and scope Lean to bounds/histogram
arithmetic. No new causal estimate, prior for a regime, actual
deadline frequency, treatment rate ordering, or simulator change.

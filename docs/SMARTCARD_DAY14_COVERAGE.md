# Smartcards: what would identify reported receipt by day 14?

A jurisdiction can issue a payment before a resident needs it without
the resident collecting it in time. For an exit option that expires,
the share of obligations met by that date can matter more than average
delay. This audit traces potential inputs for such a benchmark; it
does **not** estimate the share or calibrate the model.

## What the sources establish

The [authors' paper and appendix][paper] define the NREGS endline
study period as May 28–July 15, 2012 (PDF p. 14, printed p. 13). Table
B.1 (PDF p. 63) describes matching each week's beneficiary-reported
collection date to the study-week end. Appendix E.4 (PDF p. 60) says
respondents were also asked whether the work had been paid yet. The
average follow-up was about ten weeks; that is not a minimum for every
record. The study did not collect analogous SSP pension dates. Figure
4(b) (PDF p. 41) uses smoothed, weighted regression residuals, not raw
counts of all owed weeks crossing day 14.

The [AEA release][aea] links to [OpenICPSR V1][icpsr]. That catalog
lists the endline survey sections and the authors' Table 2 script;
the browser verification did not clear during this check, so the
original file contents and processing code were not verified. The
publisher's older ZIP link redirects to that deposit. A **separate**
[3ie replication deposit, Harvard Dataverse V1.0][replication], exposes
public variable dictionaries. The audit read those metadata only,
not respondent rows or the posted scripts. Harvard's versioned
replication is not assumed byte-identical to the AEA release.

| Public dictionary | Verified names and what they do not establish |
| --- | --- |
| [Section C1][c1] | For suffixes `w2`–`w8`, `c6` is reported days worked, `c10` is paid-yet status, `c12` is a reported date (character), and `c13` is reported amount. Derived `c12_paymentDelay` fields also exist. These labels do not establish the numeric status coding, linkage, or completeness. `c12_w1` exists but `c10_w1` is absent; the week-1 start/end fields `c4_w1`/`c5_w1` do not establish the fixed-week crosswalk for the other suffixes. The `c3` label mentions May 23–July 3 or a floating week, unlike the May 28–July 15 dates the paper gives for the 2012 endline. That label is not a verified calendar. |
| [Section C2][c2] | `c35_1` is the most recent payment date, not the receipt date for a particular study week. It cannot fill a missing C1 week. |
| [General section][general] | `v1_dd/mm/yy` and `v2_dd/mm/yy` (three fields each) describe first and last visit. Neither label tells which visit recorded a given C1 answer. Do not select the later one to turn an early unpaid answer into a known negative. |
| [Jobcard muster file][muster] | This candidate in the replication is a 14-variable jobcard summary, with an anonymous jobcard field and aggregated spells, but no week/date field. It is not an individual-week roster. This does not rule out a better table in either archive. |

The date example in Table B.1 prints a 22-day lag from June 24 to July
17. Ordinary civil-date subtraction yields **23**. This audit defines
its own clock (June 24 = day 0; July 8 = day 14 in that calendar
example). It neither corrects the authors nor claims to reproduce their
coding. An original-code/calendar check is needed before treating a
published derived delay as the same clock.

## What the diagnostic and Lean establish

`audit_coverage` accepts normalized observations and an independently
verified roster of owed individual-weeks. It never certifies that a
supplied roster is complete. A date-only report of collection on day 14
can establish timely receipt; a date-only **unpaid** interview on day 14
cannot exclude collection later that day. Unpaid on day 15 or later
can rule out timely collection for an event whose reported paid status, once true, stays true. Missing dates,
unmatched owed rows and inconsistent records remain unknown. This
requires one aligned collection event and a status with the same
meaning. A reversal, split payment with unresolved order, administrative
posting, or uncertain full amount is not evidence that the whole
obligation was received.

The synthetic check has 8 owed weeks: 1 known timely, 2 known not
timely, and 5 unresolved, including one unlinked and one same-day unpaid
interview. All integer timely counts 1–6 are attainable if unresolved
cases may vary freely, so the exact count-share bounds are **1/8–3/4**.
Dropping all but the two observed paid reports would hide the missing
weeks: with the same roster the bounds widen to **1/8–7/8**; without
any verified roster no rate is returned. Lean checks the normalized
boundary and the conditional completion-count interval. It does not
verify the input linkage, the survey's answers, or a treatment effect.

## Before extracting an empirical result

Use an authorized extract, with no identifiable rows in the repository.
Verify original code and date conventions, C1's week/status mappings and
actual interview date for each record, unique person-week keys, and an
independent complete owed-work roster for a named cohort. Keep failed
joins and unresolved dates in the denominator after verifying roster
membership. Cross-tab coverage and bounds by randomized assignment only
after those checks. Count bounds are not confidence intervals. Estimating
a causal effect among people selected by post-assignment work/payment
status would need a separate design. This audit changes no model run,
defaults, fit, policy ranking, or claim about Yarvin's thesis.

To replay the public metadata audit, save the four linked DDI XML
responses as `atanda-c1-ddi.xml`, `atanda-c2-ddi.xml`,
`atanda-general-ddi.xml`, and `atanda-muster-ddi.xml`, with the pinned
`smartcards.pdf` in the same local directory. Run
`python3 validation/smartcard_day14_coverage/metadata_replay.py DIRECTORY`.
A changed byte digest needs a new review. The script's checks use file
and variable metadata, not DDI frequency tables or participant files. The Python regressions exercise
only synthetic input.

[paper]: https://econweb.ucsd.edu/~kamuralidharan/papers/Published%20Articles/Building%20State%20Capacity.pdf
[aea]: https://doi.org/10.1257/aer.20141346
[icpsr]: https://doi.org/10.3886/E113012V1
[replication]: https://doi.org/10.7910/DVN/JQWCZH
[c1]: https://dataverse.harvard.edu/api/access/datafile/3454626/metadata/ddi
[c2]: https://dataverse.harvard.edu/api/access/datafile/3454540/metadata/ddi
[general]: https://dataverse.harvard.edu/api/access/datafile/3454531/metadata/ddi
[muster]: https://dataverse.harvard.edu/api/access/datafile/3454635/metadata/ddi

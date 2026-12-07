# FedRAMP administrative reuse flags and expiration in a pinned export

This is a fixed-snapshot descriptive audit, following an earlier
source triage rather than a blind test of the headline counts. Use ATO
and agency exports at one public repository commit. Verify exact source
bytes, metadata row counts, ATO UUID uniqueness, agency ID uniqueness,
and raw boolean fields. Do not repair or reinterpret labels. Base scope
is literal is_active=true and is_reuse=true. Retain blank expiration
separately. Compare aware timestamps (including the export's fractional
seconds), then compare UTC calendar days as a distinct sensitivity.

Describe row classes, logical offering–literal agency ID key counts
(including the unknown sentinel if blank), nonblank literal keys
separately, and matched offering–parent IDs under this export's agency
mapping. Exclude unmapped rows only from the parent view, count them
without naming any organization or offering. Tabulate the nonempty sets
of timestamp classes seen in each grouped key. A pair with any
at-or-after witness definitely qualifies for the timestamp predicate;
unknown blanks may or may not, earlier records cannot. Compute lower
and upper totals for group keys under unconstrained blank completion,
separately for literal, nonblank literal, and matched parent views.
A recorded at-or-after witness is not verified active authorization.
A recorded earlier timestamp is not a finding of noncompliance. Blank
does not establish an extension or invalidity.

Do not infer effective local time, actual use, speed, savings, a time
trend, or acts on named entities. Do not replace agency approval with
provider certification. Do not link the legacy November register or
certification changelog here; those sources do not identify sequence
without a separate scope and history audit. Publish aggregate only,
no named entities, individual rows, dates or contact details. Lean only
proves conditional classification/completion accounting. Do not change
regime, engine, or calibrations.

# Run 466 design: post-inspection move-in timing with incomplete dates

Primary source: June 2026 NYC DSS Affordable Housing Services study, PDF
pages 7 (620 placed households in 2023–25) and 16 (Table 4, 460 records
with both dates). Preserve the acquisition/master-lease/pooled denominators,
means and medians as displayed. Do not use the report's March 2026 stock,
earlier retention cohort, or peer-program clocks as denominators. Lock an
inclusive 30-day deadline (inspection to move-in, not application to exit)
and use the two published contract types for the missing-data scenario.

First derive a lower bound for the complete-case difference from group and
pooled medians, conditional on nonnegative durations and the conventional
even-sample median. Respect rounding to the nearest tenth by allowing each
printed median an inclusive plus/minus 0.05 days. Link counts to central
order statistics, and use the pooled upper middle order statistic to rule
out equal 50% success rates. Construct and verify the integer-day
histograms from the research handoff as illustrative data consistent with
all three medians and all three rounded means, not actual household records.
Check if this witness attains the complete-case lower bound.

Hold these same 460 synthetic durations fixed. Of the 160 other placements,
assign an arbitrary integer count m in 0..160 to acquisition and the rest to
master lease. For each fixed allocation, enumerate the attainable endpoint
contrast and check whether it can reverse strictly. Short and long fill
values are 15 and 90 days. The two main witness completions hold the
hypothetical allocation at 80/80, then vary only timing in missing records.
No missing-at-random assumption, no claim of actual group shares, no
treating missing dates as failures. Bounds with simulated complete cases
fixed are not global bounds on the published summaries alone.

Retrieve and hash primary PDF, store a small transcription only. Replay all
three table summaries and the missing-case envelopes independently using
weighted order statistics and exact cross-products. Lean checks the
central-order inequality conditional on the links, the arithmetic rate
bound, and constructive reversals, not the PDF source or Python code.
No observed causal contract-type effect, nonplacement, fiscal effects, or
simulator changes; term "fast" refers only to the 30-day timing convention.

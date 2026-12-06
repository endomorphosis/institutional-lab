# Frozen design: Parcoursup 2025 offer-origin clock

Use the official 2025 non-apprenticeship public CSV and its field dictionary.
A row is the published formation observation, not a random student. Use
`prop_tot` for formation–candidate offer recipients, `acc_tot` for eventual
acceptances, `acc_debutpp`, `acc_datebac` and `acc_finpp` for nested
offer-origin cutoffs conditional on eventual acceptance, and `acc_pc`
and `acc_pp` for published phase classifications. Nested columns describe
issue dates of eventual acceptances, not acceptance by those dates.
Review any nonnested, noninteger, incomplete and inconsistent phase rows;
do not repair or estimate suppressed fields. Stop on logical contradictions
in the declared required margins. Report blank select_form as its own group
and report key presence and multiplicity, not automatic deduplication.

At each cutoff, report the observed origin-time share among eventual
acceptances and the sharp margin-only interval for that cutoff among all
formation–candidate offers. The early accepted count is fixed and the
nonaccepted mass can come before or after; the same unknown mass cannot
maximize all disjoint bins simultaneously. Report all four disjoint
origination-bin counts and their joint simplex description. For the last
cutoff bound overlap between PC acceptances and early-origin offers, and
between PP acceptances and late-origin offers. Sum sharp per-formation
bounds and compare with pooling first. Retain the two observations even
if the lower bound is zero, all rows show perfect alignment, or the
published PP/PC categories do not exhaust the accepted population.
Include all formation rows, totals by published select_form, zeros and
comparability controls. No simulation recalibration.

The envelopes are sharp for these published margins with unrestricted
unlisted allocation within formations; administrative rules or linked
records can narrow them. Potential repeats across formations, exact
deadline, simultaneous availability, holds, release/reoffer chains,
overbooking, college registration and displacement are not observed.
Do not infer unique national people by summing formation offer counts,
or claim candidates accepted an offer by a date merely because it was
issued by then. No causal inference or regime midpoint fit.

# Run460: 2025 SHED emergency payment, savings, and reported help
Use official 2025 SHED public CSV and questionnaire/codebook. Unit an
adult response; use single-wave sample weights exactly as decimals,
without normalizing across routing groups. Do not retain respondent
rows, IDs, or external linkage. Full released data and sensitivity
excluding rows with any imputation flag on used items (including
route items) are separate. Fail closed on noncanonical answer
codes, routing contradictions, wrong snapshots or a missing split.
No standard errors or causal estimates.

EF3 cash-equivalent-only means at least one of a (next-statement card)
or c (cash/checking/savings) and none of b,d,e,f,g,h. EF3_e is a
hypothetical friend/family loan selection; record combinations, not
assume exclusive boxes. EF7/EF7A supplies a separate reported
savings-only ability range. Combine below $100, $100–499, and at least
$500 across split; $400 is inside the middle band and must remain
unresolved. Capacity bounds assign any middle-band respondent to
either side conditional on the specified group. They describe the
band report, not a balance sheet.

EF8_g applies only to those routed by EF5C=0 or EF5D=1. Use strata:
not paid in full / paid in full with difficulty / outside EF8.
EF8_g describes received/borrowed money (not loan-only) for prior-month
bill trouble. Preserve structural skip distinct from recorded "no."
Within EF8, compare same respondent EF3_e and EF8_g and report joint
table, conditional coverage, and the sharp margin-only interval for
overlap. Within reported help groups give savings band bounds and
cash-equivalent-only shares, and contrast with the whole sample using
its own population denominator. Do not call either question truth for
the other. No evidence of actual emergency settlement, donor liquidity,
linked households, guarantee delivery, relocation, or incidence of
the Run459 bridge. No change to model defaults or rates.

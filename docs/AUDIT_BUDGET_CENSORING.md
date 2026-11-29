# A matched audit budget can bias what gets verified

The [previous workload assay](AUDIT_WORKLOAD_BUDGET.md) asked whether an
entire planned sample fits. This experiment asks which cases are actually
observed when it does not. It replays the same 4,096 ordered uniform samples
of 100 distinct case keys from the [published workload histogram](../empirical/colorado_audit_exports/README.md).
The observer completes the longest affordable prefix and stops before the
first unaffordable case. It does not skip it, substitute a different case, or
count a partial review. Budget resets for every draw. The uncapped control
sees all 100 cases from precisely the same draw.

The two synthetic profiles have identical case order, workload and budget.
A's flag is present exactly in cases with at least 30 comparison rows. B's
expected flag probability is 81% at every workload. The flag does not decide
review order or cost. These values are chosen to exhibit a possible reversal,
not fitted or pre-registered. No flags are randomly realized for B: the
reported rates are conditional expectations given the completed cases,
pooled across draws (not averages of per-draw rates).

| Synthetic cap | Mean completed out of 100 | A expected flag rate among completed cases | B expected flag rate |
| ---: | ---: | ---: | ---: |
| No cap | 100.00 | 81.80% | 81.00% |
| 250 | 5.16 | 80.10% | 81.00% |
| 1,000 | 22.02 | 81.51% | 81.00% |
| 4,400 | 98.00 | 81.73% | 81.00% |
| 4,450 | 98.70 | 81.75% | 81.00% |
| 4,700 | 99.98 | 81.79% | 81.00% |

At the tight cap, the ranking of the two synthetic flag rates reverses,
despite a common work cap and randomly ordered shared cases. At the other
caps tested it does not. The ratio of counts for the full roster is 4,543
heavy cases out of 5,553 (81.81%). The independently seeded NumPy replay used
50,000 new draws, did not import the assay, and reproduced the reversal:
79.93% at cap 250 versus 81.80% uncapped. Exhaustive small-state tests also
compare the prefix implementation against a direct remaining-budget oracle.

**Lean 4:** Pair an order containing a cheap and a costly case with the
order that swaps only those cases. The late one has the same cumulative
work in both orders, while the cheap one can afford the early slot at least
as often. Lean proves this paired comparison for arbitrary nonnegative
integer costs and budgets and checks a strict witness. For uniform ordered
sampling without replacement, samples containing both cases pair by
swapping them; samples containing just one pair by replacing its identity
in the same slot; samples containing neither contribute zero to both
inclusion counts. Thus the model favors cheaper verification at the
individual inclusion-probability level, but the direction of any resulting
outcome bias depends on the association between workload and that outcome.
The sampling argument and numerical replay are not Lean proofs.

**Empirical input:** The histogram counts 191,363 comparison rows across
5,553 county/card keys in a public Colorado export. No flags, dispositions,
time measurements, staffing data or audit policy enter this assay. The
assumed ten units of setup work, per-row unit charge, caps, stops and profile
outcomes are synthetic. This is neither an election-risk calculation nor
evidence for or against any regime. It is a check on the measurement layer:
future comparisons of governance mechanisms should keep the workload
budget and review protocol matched, report which cases go unreviewed, and
compare to full simulated ground truth before interpreting a detected-rate
difference as an institutional effect. The [partial-identification replay](AUDIT_BUDGET_PARTIAL_IDENTIFICATION.md) compares what can be learned with and without stable case linkage.

Replay with CPython 3.12:
`python -m validation.audit_budget_censoring.assay`.
Independent check (NumPy):
`python -m validation.audit_budget_censoring.independent_review`.

The [reserved quota experiment](AUDIT_BUDGET_RESERVED_QUOTA.md) changes the sampling design to remove within-draw selection bias under known work costs.

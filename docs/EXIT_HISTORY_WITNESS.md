# Full realized move histories do not identify exit discipline

[Endpoint bounds](ENDPOINT_EVENT_IDENTIFICATION.md) show that two residence
endpoints need not identify intervening moves. Here we **grant every realized
monthly residence and move flag**, plus the realized policy, and still cannot
identify a specific feasible incremental departure under an unobserved policy
or the sign of the owner's extraction incentive. This is a synthetic
counterexample for a specified model and observation map, not a fitted claim
or a claim about what any real owner would do.

## The two worlds

Both worlds have one origin and one destination jurisdiction, with one
named dwelling in each. Think of jurisdictions as synthetic counties in the
same state, so a crossing gets synthetic mover code 3. Both adults begin
at the origin. A routine resident crosses to the destination in February
and returns in July in both policy branches; these moves are not caused
by extraction. The candidate remains at the origin in the realized
history. Code 1 denotes an unchanged dwelling, and January flags are
not supplied because there is no observed December-to-January transition.
All 24 rows are observed and coincide exactly. These are full monthly
observations for this example, not surveillance of every within-month event.

The observed policy is **externally assigned restraint** in both worlds,
not an owner's optimizing choice. In December a hypothetical marginal
extraction policy would give the candidate a reason to leave. Preferences,
permission to depart, transportation, and the candidate's willingness to
leave under extraction are identical; the candidate leaves in that branch
if admitted. The sole hidden difference is a binary receiving slot for that
candidate **in December under extraction**. This slot is a primitive branch
condition, not inferred from routine occupancy or assumed constant through
the year. It does not govern the routine resident's February admission or
July return. If the slot is closed, the candidate cannot make the incremental
departure; if open, the candidate crosses in December. No other row changes
in this counterfactual branch. There is one candidate and no joint admission
or strategic rationing problem.

## Owner accounting

We use the one-resident case of [SignedExitLoss](SIGNED_EXIT_LOSS.md):
extraction return is baseline plus direct gain minus signed incremental
loss after replacement, avoided costs, and offsets. These are given exact
present-value units, not an inferred equity price or measured cash flows.
The common baseline is 10, the flow combination defining the extraction
gain is fixed at 3, and the net present loss conditional on this incremental
departure is 5. The routine resident contributes no *incremental* departure
loss because their history is unchanged between policies.

| December extraction slot | Incremental exit | Owner loss | Extraction return | Extraction minus restraint |
|---|---:|---:|---:|---:|
| Closed | 0 | 0 | 13 | +3 |
| Open | 1 | 5 | 8 | −2 |

Only the slot changes. With positive gain g and contribution c, closing
the slot yields incentive g. Opening yields g−c: restraint is strict for
c>g, tied for c=g, and not preferred for c<g. Negative signed losses
strengthen the extraction incentive. Tests vary baseline, positive gain,
and signed contribution through these regimes. The concrete witness
disagrees strictly, so it applies to both weak and strict restraint
classification. Baseline, gain and the *conditional* contribution can even
be supplied as identical extra inputs to the observer without separating
these two worlds.

## Verification and interpretation

The Lean model calculates month rows from branch, person and month,
anchors returns in `SignedExitLoss.extractReturn`, and proves:
identical full observed history, different feasible counterfactual
departure, opposite strict returns for 0<g<c, and impossibility of a
deterministic Boolean identifier for either counterfactual departure or
weak restraint from the observed policy and rows on this two-world class.
The impossibility follows from requiring the same input to yield two
different labels. Numeric and route regressions accompany the proofs.
The Lean and Python implementations are parallel specifications, not a
formal refinement theorem between languages.

The Python report retains the full common observation, its canonical hash,
both counterfactual December rows and payoff tables. It processes both
realized logs through the existing [synthetic monthly observer](../empirical/sipp_mobility/README.md),
which agrees row-for-row on input and yields two changes, two flags, and
one return. Its output is a parity check only: equality is established on
the richer input before aggregation. The Python fixture deliberately does
not use public-use microdata. No institutional feasibility or owner loss
is estimated from SIPP, ACS, or an actual historical experiment.

The conclusion is limited to the declared observation map. Information on
counterfactual admission, an observed policy intervention under suitable
assumptions, or an identified policy-selection/payoff model could change what
is learnable. In particular, assuming every real observed policy is freely
chosen to maximize this exact owner objective imposes a new restriction that
would conflict with one of these worlds; it is not inferred from the
history. Neither the existence nor prevalence of real exit discipline is
established or refuted by the construction.

Run `python3 -m empirical.sipp_mobility.exit_history_witness` to reproduce
`validation/exit_history_witness/report.json`, and
`python3 -m unittest empirical.tests.test_exit_history_witness -v` for the
replay, threshold, and observer tests. The standard Lean check builds the
theorem, audits proof dependencies, and runs the regressions.

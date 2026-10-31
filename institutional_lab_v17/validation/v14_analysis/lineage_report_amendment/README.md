# Reporting-only ancestry amendment (2026-10-30)

Parent-authorized extension confined to the new circular adapter. The inherited
report assumed parents precede children in dictionary order and treated every
related initial person as recursively descended from earlier initial founders.
The new report anchors shares at all initially present IDs (`initial_genomes`),
validates the entire pedigree DAG, and propagates shares only for post-initial
births using topological order. Historical parent links remain unchanged for kin
behavior. Report metadata and MODEL documentation state this boundary explicitly.

Preserved before editing:
- `circular_recruitment.before.py.txt`, `CIRCULAR_RESOURCE_MODEL.before.md.txt`;
- `before.sha256` and the prior fourteen integration-test result (`before_tests.log`);
- `prior_control_outputs.sha256` hashes the retained same-three guard-era outputs.

Changed execution is confined to `_lineage_success` and reporting metadata. No
birth, material, energy, care, controller, parameter or old-engine logic changed.
New tests validate ordinary-founder exact old-output parity, arbitrary order,
related initial roots without double-counting, complete reporting without state/RNG
mutation, and explicit malformed-pedigree failures. Sixty circular/bridge/audit
checks pass in normal and optimized Python (`after_tests.log`,
`after_optimized_tests.log`). `after.sha256` records the amended frozen source,
new test file and model-document hashes.

Independent review and the three unchanged-configuration replay comparison are
separate requirements, delegated to the auditor and controls agent. Their results
are not assumed from these tests. Only complete `final_report` is expected to change;
physical rows, cohorts, plans and summaries must remain identical. This reporting
extension supplies no new evidence of sustainable population dynamics.

## Verification closure

Controls re-ran the same three cases into the versioned
`validation/v14_controls/coupled_results_lineage_report/` destination. All fields
except `final_report` match exactly; all three complete reports now succeed. See
`COUPLED_LINEAGE_PARITY_CHECK.json` and `COUPLED_LINEAGE_PRERUN_FREEZE.txt`.
The independent auditor separately replayed all three 120-tick cases, verified no
world/RNG change from reporting and matched all 72 initial-root descendant shares
against an independent exact-Fraction ancestry oracle.

The first full suite exposed one stale test requiring the former `report_error`;
that failed result is preserved in `full_suite.log`. The controls owner preserved
and updated that expectation to require the complete report and ancestry metadata.
The rerun passes **770 tests** (`full_suite_after_test_amendment.log`, 60.596 seconds).
The eight new lineage tests and all 60 focused circular/bridge/audit tests also pass
under optimized Python; the three updated coupled tests pass normally and optimized.
This closes the reporting blocker only, without changing population evidence.

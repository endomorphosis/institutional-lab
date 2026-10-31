# Empty-care input-validation amendment (2026-10-30)

Parent-authorized narrow change: `_quote_tick` rejects a `CareAssignment` with no
children using reason `empty_care`, before reserving any workers or committing any
site order. No standby-care mode was declared. Valid nonempty assignments and all
recipe coefficients, physical equations and legacy engines are unchanged.

The previous adapter and integration test source are preserved as
`circular_recruitment.before.py.txt` and `test_circular_recruitment.before.py.txt`;
`before.sha256` records their hashes. The previous 13 integration tests were rerun
before mutation and passed (`before_tests.log`). Earlier audit artifacts elsewhere
in the directory are retained rather than overwritten.

The new regression includes an otherwise valid mining order and proves empty care
rejects the entire plan without industrial mutation or idle-worker reservation;
both named adults remain available to normal harvest. `after.sha256` records the
amended source hashes. All 52 circular physical, adapter, formal-bridge and
independent-audit tests pass normally and under optimized Python
(`after_tests.log`, `after_optimized_tests.log`).

This guard changes only previously invalid empty-care inputs. Controls agent owns
versioned replay comparison of the same three corrected-controller trajectories;
that comparison is separate evidence, not presumed from these tests. No main
128-world experiment or parameter retuning was launched for this amendment.

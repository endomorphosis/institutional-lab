# v0.14 final release-documentation verification

Scope: documentation and verification in `institutional_lab_v14` only. No scientific
source changes, archive packaging, uploads or edits to the frozen v15 tree.
Before-edit documentation and hashes are retained in `docs_before/` and
`docs_before.sha256`. The formal-bridge manifest's documentation hash alone was
refreshed; its prior copy is retained and all manifest entries verify.

Commands:

```
PYTHONDONTWRITEBYTECODE=1 make test
PYTHONDONTWRITEBYTECODE=1 python -O -m unittest discover -s tests -v
PATH=/tmp/lean-4.19.0-linux/bin:$PATH PYTHONDONTWRITEBYTECODE=1 make test
```

The first make attempt passed all Python/native checks but found no `lean` on
PATH (`make_test_initial_path_attempt.log`). The existing pinned local Lean4.19.0
installation was identified; no installation or source adjustment was necessary.
The last command reruns the complete make target with its bin directory on PATH.
The successful optimized-core run is retained in `optimized_core.log`.

Final results are recorded in `verification_results.json` after all commands finish.
Historical validation claims are retained under explicit historical headings in
release documentation. The resolved ancestry-reporting blocker is distinguished
from remaining childcare, causal-identification and stationarity limitations.

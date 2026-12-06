# Check an artifact directory before fiscal-exit activation

The [execution contract](FISCAL_CHANNEL_EXIT_EXECUTION.md) requires
verified persistent storage before any planned arm can run. A mount
being listed or a directory accepting writes is not evidence that it
will retain the claim and partial journal across executor replacement.
This separate POSIX preflight needs no model import, activation commit,
or experiment metadata beyond the frozen design pin. It does not make
the directory durable or activate the experiment.

1. From the reviewed checkout, select a pre-existing candidate directory,
   outside the checkout and temporary storage, administered so that
   execution workers see the same storage. Do not use per-job scratch.
2. Prepare **once** and retain the returned probe ID and SHA-256 in a
   separately durable operator record, not in the directory being tested.
   The tool exclusively creates a uniquely named hidden probe under the
   selected directory, writes a random witness bound to the path and
   design, and syncs both file and directory before issuing the receipt.
3. After a genuinely separate attach or restart, use the saved values to
   check the **same** directory. This step never creates or repairs the
   probe. Do not copy the probe into a replacement volume. A missing,
   partial, non-regular, symlinked or byte-mismatched probe is a
   failed check. Keep any remaining evidence and do not activate.

```sh
python3 -m validation.fiscal_channel_exit_prospective.storage_probe prepare /candidate/absolute/dir
# After a separate attach, use the original out-of-band receipt:
python3 -m validation.fiscal_channel_exit_prospective.storage_probe \
  check /candidate/absolute/dir PROBE_ID EXPECTED_SHA256
```

A match only shows that the exact probe was readable at that path in
the later environment. The operator must establish that the attach
really was independent and that all possible executors use the same
atomic claim domain. The probe does not authenticate the operator,
prove atomic directory creation across machines, prevent snapshot
rollback, or prove future durability. A byte-identical replacement is indistinguishable.
The exclusive experiment claim,
reviewed activation and external run log are still required. Never
replace a prior claim, and do not use a green probe as a permit to
rerun a partial panel.

Only synthetic temporary-directory fixtures were used to verify the
probe here. No deployment has passed a cross-attach storage check in
this update, no activation was added, and no planned worlds ran.

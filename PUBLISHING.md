# Publishing the current monorepo

Target: the existing **private** `endomorphosis/institutional-lab` repository.
The current delivery is directly browsable source, not a new collection of release ZIPs.

## Before pushing

1. Run `make check` with Python, the C toolchain and Lean 4.19.0 available.
2. Verify the historical byte graphs, current capability catalog and source inventory. Run the offline empirical checks and standalone assessment commands documented in README with fresh output paths outside empirical inputs. Do not refresh frozen source snapshots or treat old component-only test logs as a full-checkout pass.
3. Inspect the diff: no credentials, generated build products, massive raw traces or unintended executing workflows.
4. Check the actual remote head. Preserve unrelated user changes; never force-push.

Use an already authenticated Git environment or command-scoped GitHub CLI credential helper. Never put tokens in URLs, source, shell history or repository files. No credentials are included in these instructions.

The consolidation preserves Git history and frozen reference workspaces. The current software version is 0.23.0; historical scientific claims remain version-specific. The separate demographic/migration/household/income and CPS labor components are not integrated society calibration. CPS is not joined to ACS households or demographic age states; causal whole-society validity remains false. Keep all unfavorable benchmarks and source-integrity limitations visible. Do not rewrite old results or claim that a packaging change reran a scientific assay.

## CI and data

`make check` is the current local verification entry point. No executing GitHub Actions workflow is introduced here. Enabling CI or expanding credential permissions is a separate explicit action.

Large historical data artifacts remain separately indexed. The earlier archive-upload process was partial and is superseded as the primary delivery by this source consolidation. Existing remote artifacts are not deleted. `tools/publish_release_assets.py` remains a historical data helper, not a step required to install or develop the current monorepo. Do not launch additional large-data uploads merely to publish this code change.

After a successful push, verify the remote commit and tree against the checked local snapshot before claiming upload completion.

When applying emailed patches that contain retained source snapshots, use `git am --keep-cr` and rerun the source hash verifiers. Default mail parsing can strip carriage returns even though `.gitattributes` disables Git text conversion. Never normalize the snapshots or change their expected hashes to conceal a transport mismatch.

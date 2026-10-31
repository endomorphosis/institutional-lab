# Publishing the current monorepo

Target: the existing **private** `endomorphosis/institutional-lab` repository.
The current delivery is directly browsable source, not a new collection of release ZIPs.

## Before pushing

1. Run `make check` with Python, the C toolchain and Lean 4.19.0 available.
2. Verify the historical byte graphs, current capability catalog and source inventory.
3. Inspect the diff: no credentials, generated build products, massive raw traces or unintended executing workflows.
4. Check the actual remote head. Preserve unrelated user changes; never force-push.

Use an already authenticated Git environment or command-scoped GitHub CLI credential helper. Never put tokens in URLs, source, shell history or repository files. No credentials are included in these instructions.

The consolidation preserves Git history and frozen reference workspaces. The current software version is 0.20.0; historical scientific claims remain version-specific. The separate empirical demographic component is not integrated society calibration. Do not rewrite old results or claim that a packaging change reran a scientific assay.

## CI and data

`make check` is the current local verification entry point. No executing GitHub Actions workflow is introduced here. Enabling CI or expanding credential permissions is a separate explicit action.

Large historical data artifacts remain separately indexed. The earlier archive-upload process was partial and is superseded as the primary delivery by this source consolidation. Existing remote artifacts are not deleted. `tools/publish_release_assets.py` remains a historical data helper, not a step required to install or develop the current monorepo. Do not launch additional large-data uploads merely to publish this code change.

After a successful push, verify the remote commit and tree against the checked local snapshot before claiming upload completion.

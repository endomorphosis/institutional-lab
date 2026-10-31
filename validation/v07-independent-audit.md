# Independent v0.7 implementation and inference audit

## Verified findings

- **26 independent tests pass in normal Python and `python -O`.** Logs:
  `v07-independent-audit-tests.log`, `v07-independent-audit-optimized.log`.
- **150 varied worlds / 3,132 ticks pass** exact physical accounting, demographic
  accounting and independently reconstructed per-locus inheritance/mutation/death
  counts. Script: `v07_audit_fuzz.py`; full configurations and results:
  `v07-audit-fuzz.json`.
- Audited final engine SHA-256:
  `d099068da1a90afb4b074bbaf2191fb699e5c7cbe3da1562d5dcba27feb27248`.

Disabled coevolution matches v0.6's physical, demographic, cultural, conflict,
strategic, credit and escrow history over all three ecologies and three seeds.
Neutral genetic interventions at zero expression and same-allele origin-marker
introductions leave material/behavioral trajectories unchanged.

Controlled tests establish actual action pathways: help favoritism withholds
outsider aid; verification pays screening costs and can reject a claim; hostility
can trigger negative-material-return theft without altering combat probability.
The raid-hostility premium is zero for identity-identical targets and scales with
target dissimilarity. Help favoritism no longer silently creates generic
solidarity. Changing a recipient's hidden genome leaves an actor's aid/theft
assessment and local treaty scores unchanged; an explicitly visible signal is
distinguished from the recipient's hidden helping receptor.

Cultural intervention and learning alter attitudes without rewriting inherited
loci or the legacy cooperation bit. Birth-event parental sources, inherited
values, mutation flips and death counts reconstruct correctly. Tight versus
recombining source association is tested separately from human-biological claims.

Exact `Fraction` reconstruction independently matches selection, within-group,
between-group and transmission terms. Migration alone changes no world selection
term. Death-only change is viability, not births or transmission. Extinction has
undefined frequencies and decomposition, not an imputed zero result.

## Interpretation checks

One introduced founder is 1/36 globally but 1/6 locally. The protocol does not
establish a well-mixed rare-invasion limit or compare dispersed versus clustered
introductions. Genetic origin-marker mass equals the introduced allele count
only under the tested mutation-free resident background; recurrent mutation can
break that correspondence. Cultural influence mass is fractional, not a count of
converts or an immutable ideology lineage.

The inference document explicitly separates verification from fairness, biological
inheritance from learning, demographic composition from causal selection,
same-locus origins from pedigree ancestry, and conditional model evidence from
human-genetic or governmental superiority claims. The empirical protocol keeps
its real-data predictive benchmark separate from simulation calibration and
genetic/regime identification. The formalization is conditional mathematics,
not a proof that Python implements an empirically correct society.

The bounded help-bias mechanism cannot encode explicit outgroup favoritism when
need, reputation and signals are held fixed. This is an identified coverage
limit, not evidence against observed reversed preferences. It is documented
rather than silently changed after the outcome design was frozen.

## Independent outcome-panel verification

`v07_coevolution_verify.py` imports no experiment aggregation functions. It
reconstructs final physical stocks from biomass, treasuries, escrow and private-
food histograms; checks credit/escrow, demography and all allele ledgers; verifies
matched initial states and independent seed blocks; recomputes paired/regime
means, sample deviations and intervals; and reconstructs introduction paths,
per-group denominators and fate classification. It also verifies every frozen
source hash. Final execution results belong in
`v07-independent-experiment-audit.json`.

**All three final panels passed:** 1,656 worlds, 552 condition-by-seed blocks,
8,166 paired treatment contrasts and 1,794 initial-regime contrasts. These are
eight independent seeds per contrast, not 552 independent replicates. All seven
artifact-manifest hashes passed as well.

The checked competition reference already shows a conditional sign reversal:
hereditary-minus-owner-voting population-time per founder is positive in abundant
ecology and negative in constrained ecology. This rules out a fixed winner in
those model outputs, not a real-world political ranking.

All 18 prespecified final-origin-mass contrasts include zero in their model-seed
intervals. Ten intervals are the degenerate endpoint `[0,0]` (six scarce arms and
four constrained genetic arms); this is loss/extinction saturation, not precise
evidence of neutrality. The other eight intervals are broad. Cumulative paths,
separate extinction flags and local/global fates are necessary to interpret them.

## Scope

This audit owns `tests/test_coevolution_audit.py` and
`docs/COEVOLUTION_INFERENCE_LIMITS.md`, with the validation records above. It
independently reviewed and retested the implementer's corrections to target-
specific raid hostility, generic solidarity bundling and falsy override
validation. It is not a substitute for the aggregate project suite, the Lean
check, experiment provenance verification or the separate empirical data audit.
No publication, deployment or empirical parameter import was performed.

# Independent v0.4 model/design audit

Reviewed 2026-10-28 after final ecological parameters and randomized founder
ownership were installed. This is a code/model audit, not empirical validation.

## Verified final code

- `multilevel.py` SHA-256:
  `3c8a8389443b8c519c9b0de7569c2df3ca71b5c626710450ad82e4ff10e61cb7`
- `stress_experiments.py` SHA-256:
  `373b8a879b2e41e409f5386d52ddaeb2944d03d755f0363b6c8405fbcb53da5e`
- Independent execution: 22 engine tests and 14 runner/analysis tests passed.
- `validation/v04_audit_fuzz.py`: 120 worlds, 3,600 ticks, three ecologies,
  expression 0/1, mutation 0/1, varying accountability, paid exit, and institutional
  copying. All food/biomass, share, membership, population-capacity and allele-event
  invariants held. Newborns have no fictitious fed status.
- Every important expenditure channel activated in the audit: maintenance 92,112,
  effort 42,630, monitoring 8,854, reproduction 13,184, migration 3,386,
  institutional adoption 872. There were 2,802 diversion attempts, 601 detections,
  and 5,416 biomass-limited actions. These are audit-fixture totals, not the
  factorial experiment's scientific estimates.

## Issues identified and corrected before final sweeps

1. Monitoring and diversion initially depended on residual treasury funds that
   spending could exhaust. Monitoring now uses current production; diversion is
   evaluated before allocation, with opportunity/attempt counters.
2. Institutional copying pays its actual cost before allocation and uses previous
   feeding information. A positive-cost fixture establishes activation.
3. Newborns no longer count as already fed; current feeding comparisons exclude
   those not yet exposed to maintenance.
4. Institutional lineages are snapshotted consistently with copied rules; empty
   societies cannot imitate institutions without actors.
5. Conditional contribution histories distinguish incapable adults from capable
   noncontributors. Estates retain their food in the explicit ledger.
6. Founder ownership is randomized independently of the fixed cultural sequence;
   first owners are not automatically the cooperative/fair founders. The delegate
   starts distinct from owners where the population permits.
7. Allele challenges now report focal-group outcomes, not only global occupancy.
   With exit disabled and within-group mating, mutant alleles cannot spread into
   other groups; global fixation can be caused by extinction elsewhere.
8. Ecological settings were demand-calibrated and extraction shortfalls are
   reported; environment labels alone are not evidence of realized scarcity.

## Interpretation constraints that remain

- The model has actual resource-funded births, deaths, inheritance, mutation and
  cultural copying. Its allele is an abstract behavioral bit, not human genetics
  or a biological classification of ethnic groups. Genetic expression and cultural
  strategy are separate; genotype-neutral controls and allele event accounting
  are implemented.
- Groups do not reproduce as organisms. Institutions spread by an explicitly
  stipulated cultural imitation rule. Persistence, institutional copying,
  productivity, and finite-frequency challenges do not establish group/society ESS.
- Three-site institutional challenges introduce a challenger at frequency 1/3,
  not asymptotically rare invasion. Rule dominance can also arise through rivals'
  extinction. Both occupancy and copying events must be inspected.
- Neo-monarchy is an owner-voting/removable-executive approximation. It does not
  solve a capital market or discounted owner-wealth objective, model complete
  sovereign security, or test all aspects of Yarvin's proposal. Patchwork chapter2
  describes a hired delegate, discounted returns and resident exit; the present
  utility and migration mechanisms are deliberately limited proxies:
  https://www.unqualified-reservations.org/2008/11/patchwork-2-profit-strategies-for-our/
- F uses aggregate prior group contribution, not the partner-specific reputation
  mechanism of v0.3. E uses same-tag group majority, not pairwise same-tag aid.
- D privately forages and may benefit from redistribution. It is not a pure
  zero-effort parasite. High private returns can sustain all-D populations; the
  model has no indispensable defense or infrastructure public good.
- Migration is adult-only and paid. It does not jointly move families or model all
  legal, financial and informational barriers to exit.
- Matched initial states and cyclic assignments do not guarantee matched later
  RNG histories. Regime contrasts are seed-blocked, intent-to-treat contrasts;
  adopted regimes and migrant composition must not be silently relabeled.
- Gross harvest/maintenance ratios include effort and other costs. Feeding
  adequacy is a separate observable. Missing allele frequencies after extinction
  are not zero; extinctions remain in population/survival outcomes.

No blocking accounting or execution issue remained in the reviewed final engine.
All scientific result files must be generated again after the final ownership
change; earlier partial outputs must not be reported as final results. This audit
alone does not certify the provenance of an independently modified result file.

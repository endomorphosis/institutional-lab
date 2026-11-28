# Does household exit change the regime comparison?

The integrated engine's usual order starts neo-monarchy, resident voting and
hereditary rule at sites 0, 1 and 2, respectively. That placement alone cannot
separate a regime comparison from founder draws, fixed site ordering, or the
identity of neighboring regimes. This [development assay][report] runs every
permutation, crossed with household exit off/on in **all** jurisdictions. It uses
untouched engine steps and makes no change to model defaults or mechanisms.

## Design and estimand

The [design][design] fixes four seeds, two ecologies, ten founders per site, and
eight ticks. Each of the eight environment-by-seed blocks has 12 cells. Each
rule occurs twice at each site for each exit setting. Founder identities,
resources, claim books, office, political state and named RNG openings are
checked for equality within each block, ignoring assigned rule and exit fields.
RNG streams are continuous. After divergence, matching opening RNG state does
not imply common shocks attached to the same people or events.

For a focal site, hold the hereditary site fixed and exchange the two other
regime assignments. Measure the focal site's neo-monarchy minus resident-vote
outcome under each exit setting, then subtract the exit-off gap from the
exit-on gap. Both sites change roles; the contrast describes that **joint
swap**, not a one-site regime substitution that holds neighbors constant.
Each cell provides two focal-site observations across the three swaps within
a block. The 48 oriented site contrasts are not independent trials: two share
each swap, and seeds are reused across ecologies.

The fixed founder cohort follows original identities after moves. Founder meal
units sum observed consumption over eight ticks; a person who dies contributes
nothing in later ticks, and births never enter the founder denominator.
Founder survival counts the same group at tick 8 regardless of residence.
Resident population instead counts everyone actually at the site at tick 8.
Household crossings may include repeated moves by the same person. Disabling
household exit does not turn off conflict or labor displacement. The design leaves
reproduction and paid governance active, disables institutional copying and
resistance-driven replacement to keep regime assignments fixed, and does not
disable individual turnover in office.

## Synthetic result

Equal-weight exact means over the 48 oriented focal-site swaps:

| Focal-site neo-monarchy minus resident voting | Exit off | Exit on | Exit-on minus exit-off gap |
| --- | ---: | ---: | ---: |
| Founder meal units (10 founders over 8 ticks) | −133/24 | +197/48 | +463/48 |
| Surviving founders (of 10) | −25/48 | +11/48 | +3/4 |
| Residents at tick 8 (all persons) | −5/3 | −65/48 | +5/16 |

The founder-meal gap flips sign under both ecologies in these averages,
not in every swap. The meal interaction is positive in 30, negative in 17,
and zero in one, ranging from −15 to +50 units. Residents remain lower in
the pooled comparison even with exit. An increase in founder meals is
therefore not the same result as an increase in local population. The report
retains all cells, both ecology summaries, contrary placements, the selected
policy counts and movement first stages. All 48 exit-enabled cells have
committed moves: 1,043 household moves and 1,285 person crossings across
those cells. No exit-disabled cell has native household moves. That first stage
does not turn the paired design into a sample from real societies.

## What is checked

- **Formal:** Lean checks site balance of the six listed permutations and the
  integer difference-in-differences identity and sign convention. It does
  not verify correspondence to Python, predict any sign or rule out spillovers.
- **Simulation:** The assay checks the declared opening snapshot, fixed rule
  labels, observed opening rosters, and native movement charges. A separate
  reviewer reconstructs outcomes from the per-tick rosters and meals, and
  uses a SQLite join to reconstruct swap contrasts and their summaries.
- **Empirical:** No external observations enter this assay. It does not
  calibrate exit costs, preferences, the timing of shocks, or national
  institutions. Household exit is a system-wide switch in a closed
  three-jurisdiction panel, not an identified causal treatment for humans.
  Shareholder voting is a bounded mechanism, not a complete model of
  transferable sovereign equity or the full neomonarchy thesis.

```sh
python -m validation.regime_placement_exit.assay
set -o pipefail
python -m validation.regime_placement_exit.assay --with-trace \
  | python -m validation.regime_placement_exit.independent_review
```

[design]: ../validation/regime_placement_exit/design.json
[report]: ../validation/regime_placement_exit/report.json

## Paired treatment levels

The [role and whole-world levels](REGIME_EXIT_LEVELS.md) pair each ordered
placement with itself across exit off/on. The relative founder-meal reversal
is driven mostly by a decline for the resident-vote origin cohort. Pooled
founder meals fall across all three cohorts combined; the role-specific
changes differ by ecology.

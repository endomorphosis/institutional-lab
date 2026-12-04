# Prospective test: does the exit comparison depend on shared capacity?

**Frozen design only. No new worlds have run.** The prior
[capacity-only intervention](MIGRATION_CAPACITY_INTERVENTION.md) varied
available seats for one migration phase while continuing the baseline
world unchanged. Its [readiness factorial](MIGRATION_READINESS_FACTORIAL.md)
showed that a phase-level result can depend on public and private
resources. Neither asks what happens if the integrated model keeps a
different shared population cap for every tick.

## Match the four policy arms

Use the prior [placement assay](REGIME_PLACEMENT_EXIT.md) settings except
for the predeclared two capacity levels and exit toggle, and turn conflict
off in **every** arm. Cross shared `group_capacity` 32 or 36 with household
exit off or on in all jurisdictions. Run eight ticks. Keep reproduction,
governance, and fiscal mechanisms as inherited. The cap also constrains
demography and recruitment, not just migration admission, and it is not
the natural resource carrying-capacity setting. This tests the integrated
population-cap bundle, not the isolated effect of giving destinations
four migration seats or injecting resources.

Use four seed values derived by reading the first four bytes of SHA-256
as an unsigned big-endian integer for each ASCII string
`institutional-lab/shared-capacity-exit/v1:` followed by index 0 through 3.
The values are 2016796655, 3989543499, 917851552 and 2608293601. This rule
was fixed before examining any outcome. The preflight checks that they
are distinct and absent from the named prior seed panels. Cross both
ecologies and all six placements of neo-monarchy, resident vote and
hereditary rule. That is eight ecology–seed blocks, 24 worlds per block,
and 192 future worlds, not 192 independent draws.

A future runner must derive the common opening digest using the
placement assay's projection and sorted-key JSON digest, omitting only
the assigned `group_capacity` and `exit_enabled` configuration fields
and the site regime labels already omitted there. Check the full agreed
opening projection and founder identities across all 24 arms before
accepting each block. Common openings do not synchronize person-level
shocks after worlds diverge. Missing, duplicated, or inconsistent cells
are failures, not reasons to reroll a seed or switch the primary outcome.

## Primary and secondary outcomes

Follow the same ten original founders per opening origin in every arm,
even if they move or die; births never enter the denominator. The
primary outcome is summed meal units from the existing final observation
over eight ticks, per opening founder. A founder dead before a later
tick adds no meal units for that tick. This endpoint is cumulative
consumption, not a survivor-only nutrition rate.

For each origin and endpoint, form
`(wide on − wide off) − (tight on − tight off)`. Compare this
contrast for neo-monarchy against resident vote and against hereditary
rule separately. Positive means expanding the cap raised the
exit-on-minus-off change more for the neo-monarchy origin; negative
means the reverse; zero is an exact tie. Keep both comparisons and show
within-arm levels. A positive relative contrast need not mean that
founder meals rose in the neo-monarchy arm or that the cap is beneficial.
No signed result or regime ranking is stipulated in advance.

Pool equally sized cells, retaining 480 opening founders per origin
for each of the four arms. Report separate ecology and seed-block
results as descriptive contrasts. Secondary outcomes are founder
survival at closure and distinct opening founders ever recorded in a
native committed household move. Count distinct founders once even if
they cross repeatedly; keep native world household commits, person
crossings and transport units as separate audit totals. Also retain the
count of native requests rejected with the exact reason
`admission:capacity`. That tests whether the admission gate was reached
and rejected a request, not the number of would-be movers under another
policy. Exit-off must show no such commits or capacity rejections, not
necessarily no change in residence through other engine mechanisms.

## Replay contract and boundaries

```sh
python3 -m validation.regime_capacity_exit_prospective.protocol preflight
python3 -m validation.regime_capacity_exit_prospective.protocol score /path/to/future-cells.json
python3 -m unittest discover -s empirical/tests -p test_regime_capacity_exit_prospective.py -v
```

The preflight checks source hashes, seeds and exact design coverage;
it does not instantiate the world. The scorer accepts a complete
future cell receipt, not parameter overrides. The frozen design and
contract distinguish matched opening rosters, three site summaries, and
native-trace and closing RNG digests. Digests and count bounds alone do
not authenticate simulator outputs. A separately implemented and
independently reviewed execution must reconstruct the measures from
retained observations, run integrity checks, and verify the paired
opening projection and the native journals. No outcome-informed tuning
or new seed selection is permitted.

**Lean 4** checks the contrast identities and cancellation of common
additive arm changes in the comparison. It does not verify the engine,
source trace, or any sign. **Empirical evidence:** this design adds
none. The caps are model settings, not estimates of housing supply or
capacity elasticity. This could test a mechanism inside the configured
model; it cannot by itself validate migration or rank institutions.

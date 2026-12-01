# Why does the five-year Archigos return forecast reverse?

The [return-clock benchmark](ARCHIGOS_RETURN_CLOCK.md) found that a
return split beat the entry-only forecast at five years using the archive
counter, but lost using the prior completed spell rule. That comparison
changed two things at once: which training spells determine each
probability vector, and which vector each evaluation spell receives.
This audit crosses those two choices on the same already-frozen archive
cohorts. It does not tune a new specification or treat the crossed
forecasts as proposals for deployment.

Use [Archigos 4.1](https://rochester.edu/college/faculty/hgoemans/data.htm),
the same 652 regular- or irregular-entry starts in 1950–74 for training,
and the same effective-control labels and inclusive fifth anniversaries.
The dated rule uses a prior completed spell of the same leader in the same
state; the counter rule uses the archive's positive prior-spell field.
Each fit uses the same unsmoothed frequencies and entry-only fallback
for an empty cell. Neither label is taken to be ground truth about
previous office.

## Fit and routing both matter in the older holdout

Brier gain is entry-only minus the split forecast's five-coordinate loss;
positive favors the split. No fit changes at evaluation time.

| Definition used to fit | Dated routing | Counter routing |
| --- | ---: | ---: |
| Dated | −0.000426 | +0.000209 |
| Counter | +0.000259 | +0.000822 |

Only four training flags change and six of the 944 scored 1980–2009
flags change. In this holdout, switching either step alone from the dated
rule already crosses zero. The full counter-minus-dated gain is +0.001248.
Average the fit change at each fixed routing rule to get +0.000649,
and the routing change at each fixed fit to get +0.000599. These sum
to the full gap. The interaction is −0.000072: switching both steps
does not simply add their effects from the dated starting point.
The symmetric split is an accounting convention, not causal attribution.

## What the incomplete follow-up permits

Of 196 starts in 2010–15, 97 have unresolved five-year labels.
For each spell, evaluate all four forecasts against the **same** possible
outcome before taking the minimum and maximum of any score contrast.
This yields a direct counter-minus-dated range of [−0.002421, +0.005538],
not a subtraction of separate forecast bounds. The fit component
can range from −0.003143 to +0.004816. The routing component is
+0.000722 under every allowed completion in this archive: the one
changed routing flag is on a spell with a resolved label. These are
recordwise completion bounds, not sampling intervals; component
interval endpoints need not add. The right edge still does not identify
an overall winner.

[Lean 4](../lean/ArchigosReturnRouting.lean) proves the denominator-cleared
symmetric identity, the interaction identity, and zero routing and
interaction when a record is routed identically under both rules.
It does not verify archive coding, the forecast outcome, or any
causal account of succession. A simulator comparison should report
both observation choices separately rather than adopt the locally better
one as a calibration default. No simulator parameters change and no
new worlds run.

Reproduce with pandas 2.2.3:
`python3 -m empirical.archigos_return_routing.assay /path/to/Archigos_4.1_stata14.dta`.
[Exact report](../empirical/archigos_return_routing/report.json).

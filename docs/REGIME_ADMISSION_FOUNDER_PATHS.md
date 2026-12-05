# More founders crossing does not necessarily mean more end the run away

The [frozen admission-only experiment](REGIME_ADMISSION_EXIT_RESULTS.md)
reported how widening the receiving ceiling from 32 to 36 changes the
relative exit effect on distinct founder movers. That endpoint counts a
founder once if they ever crossed, whether they returned or died before
the close. The [earlier placement-only panel](REGIME_MIGRATION_ENDPOINTS.md)
already separated crossings from endpoints. This extension applies that
distinction to the **admission policy comparison**, using the same 192
worlds as the admission-only experiment. It runs no worlds.

## Archived model result

Follow each opening founder through the ordered committed household
crossings, across eight ticks. The archived origin on every such event
must equal the founder's position in the journal reconstruction. An
event that rejects a move does not change that position. Use the final
living bit to partition distinct movers into (1) alive at a different
traced site, (2) alive back at the opening site, or (3) not alive at the
end. Keep each founder in their opening regime and use the full fixed
opening cohort as denominator. End site is reconstructed through commits,
not a separate observed field. All 48 exit-off pairs had no movements.
The original counts of distinct movers, survivors and all-person crossings
reconcile for every world.

The table shows the change when widening the receiving ceiling: take
neo-monarchy minus comparator in exit-on minus exit-off, then ceiling
36 minus 32. Entries are count contrasts; divide by 480 pooled or 240
within an ecology to obtain effects per opening founder.

| Scope | Comparator | Distinct movers | Alive away | Alive back home | Dead movers |
| --- | --- | ---: | ---: | ---: | ---: |
| Pooled | Resident vote | +10 | +5 | −1 | +6 |
| Pooled | Hereditary | +7 | +9 | 0 | −2 |
| Abundant | Resident vote | +3 | 0 | −1 | +4 |
| Abundant | Hereditary | +4 | +6 | −1 | −1 |
| Constrained | Resident vote | +7 | +5 | 0 | +2 |
| Constrained | Hereditary | +3 | +3 | +1 | −1 |

The pooled change relative to voting is half as large on the alive-away
endpoint (+5 rather than +10). In abundant worlds it is zero on that endpoint
even though distinct moving rises relatively. Conversely, relative to
hereditary rule, the pooled change is larger for alive-away founders (+9)
than for distinct movers (+7). These terms partition contrasts; they do
not show that moving caused deaths, that a death motivated a move, or that
any regime produced greater welfare.

The [exact receipt](../validation/regime_admission_exit_prospective/founder_paths.json)
also keeps absolute counts, excess crossings beyond a founder's first,
and any return to the opening site. Ever returning is not identical to
finishing back home; founders can leave again or die before the end.
The 32 and 36 exit-on arms have respectively 816 and 823 distinct
founder movers across the three opening regimes. Founder crossings
beyond the first total 34 and 44. Other living people are not included
in the founder endpoints; their crossings are reported separately.

## Formal and evidence boundary

[Lean 4](../lean/AdmissionMoverPartition.lean) proves that the signed
widening contrast distributes over the three mover categories, and gives
a finite counterexample to inferring a positive away contrast from a
positive total. The earlier [path lemmas](../lean/MigrationEndpointTrace.lean)
prove minimum crossing requirements for changes and returns. Lean does
not prove the archive or the reported simulation paths correct.

These are post-hoc summaries of four reused seeds, two ecologies and
eight ticks, not a new estimand replacing the original endpoint. Alive
away is an end-of-window state, not permanent migration, an estimate
of welfare, a trial of political exit in the real world, or a
survival-adjusted causal effect. There is no new empirical evidence.

```sh
python3 -m validation.regime_admission_exit_prospective.founder_paths
python3 -m unittest discover -s tests -p test_admission_founder_paths.py
```

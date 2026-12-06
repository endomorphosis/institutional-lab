# When does a historical succession label improve removal forecasts?

The [prior common-support comparison](../empirical/succession/RULER_OVERLAP.md)
found lower fifth-bin deposition rates for reigns carrying the archive's
primogeniture label. That is a within-archive descriptive difference, not
evidence that the label improves forecasts for a different polity or a later
era. This audit asks both prediction questions without assigning the label
a causal effect.

## Matched forecasts

Use the [pinned Harvard Dataverse V1 panel](https://doi.org/10.7910/DVN/M2E5OI)
behind [Blood Is Thicker than Water](https://doi.org/10.1086/715065).
The independently regenerated [reign extract](../validation/succession_ruler_records/reigns.csv)
has 723 rows; 716 accessions in 27 archival polities are observed from entry.
The target is recorded deposition **by the fifth inclusive calendar-year
bin**, not five elapsed years, not the general loss of effective control,
and not the same as a successor's taking office. Evaluate the authors'
deposition code and the alternate Dynasties of the World code separately.
There are 86 versus 39 known fifth-bin events and nine unresolved horizons.

Use the same resolved training reigns and fixed Beta(1,1) predictive mean
in both arms. One leave-whole-polity-out contrast compares a pooled rate with a
rate stratified by the recorded label at accession. A second compares
century with century-by-label using fixed 100-year calendar bins; unsupported
cells would fall back to the matched baseline. No held-out rows needed that
fallback here. These folds may use later accessions from other polities; they
test geographic transport, **not** chronological prediction. Separately, fit
pooled and label rates only on reigns whose complete **calendar window**
could be observed before each century boundary (and whose horizon outcome is
resolved), then score accessions in that next century. No use of post-cutoff
outcomes even when an eligible accession is close to the boundary. All choices,
including the three cutoffs and smoothing, were [locked before this replay](../validation/succession_label_transport/design.json).

## Geography helped on average; one forward result reverses by coding

Positive numbers mean lower mean binary Brier loss after adding the
label, not more depositions or a percent improvement. Each range is the
sharp finite-cohort outcome-completion envelope for the fixed forecasts.

| Reign-weighted comparison | Authors' code | Alternate code |
|---|---:|---:|
| Held-out polity: pooled vs label (716) | +.005369 to +.007337 | +.000875 to +.001841 |
| Held-out polity: century vs century × label (716) | +.003285 to +.005525 | +.000892 to +.002036 |
| Forward 1500–1599 (86) | +.006306 to +.008248 | −.000054 to +.001047 |
| Forward 1600–1699 (72, none unresolved) | **+.001311** | **−.002516** |
| Forward 1700–1799 (62) | +.000952 to +.015279 | −.003587 to +.003734 |

Both geographic contrasts still have positive mean bounds with each
polity weighted equally, but that does not make the gain universal. For
example, archival polity code 10 has a strictly negative held-out gain
under both codings in both comparisons. The reversal for 1600–1699 survives
equal-polity weighting (+.003610 versus −.001546), so it is not just a
different weight for a large polity or a choice of how to fill censored
observations. In 1500–1599 and 1700–1799, equal-polity weighting can
make the authors' forward gain indeterminate even where reign weighting
keeps it positive. Keeping geographic and chronological checks separate
prevents an apparently useful signal from becoming an unconditional
calibration default.

[Lean 4](../lean/SuccessionLabelTransport.lean) checks that the two endpoint
sums bound every admissible sum in common integer units, that both endpoints
are attainable when rows can be independently completed, and that the
strict training-window cutoff excludes test-era outcome dates. These are
conditional facts, not proofs of the Python evaluator or the data's validity.
The archived rule label is not independently verified as an ex ante legal
rule. Folds do not isolate dynasties or eliminate common shocks; the
chronological test can include the same polities on both sides. No intervals
for sampling uncertainty, historical causation, modern regime effects, or
calibration of actual turnover are claimed. No simulation world ran and no
defaults changed.

## Reproduce

```sh
python3 -m empirical.succession.label_transport
python3 -m unittest empirical.tests.test_succession_label_transport -v
python3 -m validation.succession_label_transport.independent_review
# Optional: independently verify the 723-row extract against the pinned raw panel:
python3 -m validation.succession_label_transport.independent_review --raw-tsv /path/to/bloodisthicker_data.tab
```

[Exact results](../validation/succession_label_transport/report.json) include
every fold, both weightings and all unresolved counts. The independent
SQLite oracle derives risk sets and computes scores from the direct squares.

See the [named two-crown case audit](SUCCESSION_JAMES_LINEAGE.md) for a post hoc matched removal of James's two office spells and documentary milestone linkage.

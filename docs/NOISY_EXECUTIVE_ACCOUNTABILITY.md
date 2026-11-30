# Exit versus oversight when the executive cannot see capacity

The [matched accountability assay](MATCHED_EXIT_OVERSIGHT.md) lets the
executive see receiving capacity before choosing whether to extract. Here
the executive sees only a fallible label. Can matching which states have
credible oversight still matter even when institutions have identical
private payoff opportunities and extraction rates?

## Controlled change

Keep the earlier three-jurisdiction worlds, each with probability 1/2.
The two destinations have 50 slots each in the tight world, 200 each in
the roomy world. An extraction costs the origin cohort 380 or 320 utility
units per original adult respectively; movers are included in that cohort.
When the executive restrains, there is no modeled extraction loss.
Residents and the slot allocator respond to the true world and action,
not to the executive's label.

The executive receives the correct label with probability (q), the same
in both worlds, and chooses before learning the true state. The executive
maximizes conditional expected private surplus. Private costs of extraction
remain 200 tight / 800 roomy for residual ownership and aligned oversight,
and 800 / 200 for swapped oversight. Only the executive's immediate
private gain (G) and signal accuracy vary; the resident response table
does not change when (G) changes. Oversight is funded under the previous
fixed reserve rule. Monitoring and response costs are tracked separately,
not assumed paid by origin residents. Do not read the oversight penalty
detection rate as the capacity label accuracy.

The label itself has probability 1/2 either way. Conditional on the
label indicating lower cost, posterior cost is (800-600q); conditional
on the other it is (200+600q). Thus there is a **unique selective**
policy (extract only on the lower-cost label) precisely when
(q > 1/2 + |G-500|/600) for these consequence values. At (G=450)
or (550), this means strictly more than (7/12). At equality one label
is privately indifferent: both relevant pure policies are retained.
At (G=500, q=1/2), all four tie. The report stores every optimal pure
policy rather than choosing a tie-break; randomization gives convex
mixtures of the corresponding outcome vectors.

## Model results, not observational estimates

| Capacity label accuracy, gain 500 | Origin loss per adult, owner / swapped | Mean moves, owner / swapped | Extraction |
|---|---:|---:|---:|
| 1/2 | 0–350 / 0–350 | 0–250 / 0–250 | Not identified by private payoff |
| 3/5 | 178 / 172 | 110 / 140 | 50% both |
| 3/4 | 182.5 / 167.5 | 87.5 / 162.5 | 50% both |
| 1 | 190 / 160 | 50 / 200 | 50% both |

When both channels select strictly, the gain from swapped oversight
for origin residents is (30(2q-1)) units per adult. At 60% accuracy the
six-unit loss gap is one fifth of the 30-unit gap with perfect information.
The extraction rate and optimized executive surplus are identical across
channels in these matched cells, and aligned and swapped oversight have
the same modeled resource cost. At (q=1/2) and gain 450 every channel
restrains; at gain 550 every channel extracts. No welfare distinction is
identified at the centered uninformative tie. Better information can therefore
increase harm at gain 450 or reduce it at gain 550. These findings are about a
binary signal with symmetric mistakes and fixed consequence placement,
not a generic superiority claim about either mechanism.

`lean/ExecutiveCapacitySignal.lean` proves the exact strict thresholds
and the numerator identity for the attenuation of the loss gap. The
[exact Python report](../validation/noisy_executive_accountability/report.json)
enumerates all four pure policies for each arm and reproduces the
perfect-information results at the original gain.

We retain the earlier affordability envelope, not a measured exit rate.
The signal process, penalties and executive behavior are synthetic.
Destination incumbent effects, political feedback, strategic reporting,
asymmetric information, and behavioral selection at ties are outside this
assay. The exercise identifies a measurement need for a fair comparison:
learn what executives actually know about feasible exit and enforcement
at the time they choose policy, not only how often exit and penalties
occur. This is not empirical evidence for a regime ranking.

```sh
python3 -m validation.noisy_executive_accountability.assay
```

[Asymmetric-error follow-up](ASYMMETRIC_EXECUTIVE_SIGNAL.md): the sharp
resident-harm ranking can reverse at the same average accuracy when the
state-specific error rates differ.

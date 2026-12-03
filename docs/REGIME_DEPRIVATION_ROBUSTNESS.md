# How ecology and endpoint weighting change the founder comparison

The [paired founder-deprivation replay](REGIME_FOUNDER_DEPRIVATION.md)
shows that exit can lower deaths and raise repeated zero intake in the
same synthetic starting cohort. Its pooled result alone cannot distinguish
what depends on the mix of ecologies or the weights placed on the two
outcomes. This assay reads the already-retained 48 matched off/on matrices.
It does not run a world or alter the existing panel.

For each starting regime within each ecology, calculate the exit-on minus
exit-off change in the share of founders who die, and in the share who
record a two-adjacent-tick zero-intake streak. Compare the changes for
neo-monarchy founders against resident-vote and hereditary founders
separately. Negative means the outcome worsened less or improved more
under exit for neo-monarchy-origin founders. It does **not** necessarily
mean that exit improved their outcome in absolute terms, or that their
exit-on level was lower than the comparator's.

Give constrained ecology share `p` and death weight `q`, both from 0 to 1.
The remaining weights go to abundant ecology and to the streak outcome.
First blend the two event-rate changes within each ecology, then combine
the ecological contrasts. Every placement gets the same weight within an
ecology. This additive score counts both endpoints if both occur; it is
not the probability of either. It is not a moral recommendation or a
description of the mixture of real societies. The score over the square is
a convex combination of four corners, each of which is attainable as a
choice of `p,q`. All computations use exact fractions.

| Comparator for neo-monarchy-origin change | Abundant: death / streak | Constrained: death / streak | Exact possible range (percentage points, rounded) |
| --- | ---: | ---: | ---: |
| Resident vote | −6.25 / −9.17 | −8.75 / −8.75 | −9.17 to −6.25 |
| Hereditary | −1.25 / +0.42 | −6.25 / +5.83 | −6.25 to +5.83 |

The relative change favors neo-monarchy against resident vote under all
specified weights, but not uniformly against hereditary. Against
hereditary, neo-monarchy has the lower weighted change **above** the
death-weight tie: `1/4` in abundant worlds only, `5/11` at equal ecology
weights, and `14/29` in constrained worlds only. Below the tie the
hereditary-origin change is lower. In general the tie is
`(1 + 13p) / (4 + 25p)` on the original panel. For this comparison, pooling
both rivals would obscure the weight-sensitive hereditary result.

As a finite-panel sensitivity check, drop one whole seed block (all six
placements) in each ecology, with 16 possible choices. Do not drop
individual worlds or reset denominators to 240: every retained origin
now has 180 founders per ecology. The negative resident-vote envelope
persists in all 16 omissions, and every hereditary envelope still contains
both signs. This is not a confidence interval or a generalization to
other seeds, environments, horizons, regime assignments or outcome
definitions.

Lean 4 proves the scaled integer blend bounds and endpoint attainment.
It does not verify Python implementation, simulator dynamics, normative
weights or an empirical hypothesis. The system-wide exit contrast and
initial-cohort labels do not identify an independent intervention by
a ruler. The data are synthetic, the streak is not calibrated nutrition,
and the short window and repeated seeds limit interpretation.

Replay the retained analysis:

    python3 -m validation.regime_deprivation_robustness.assay

The [joint-harm envelope](REGIME_JOINT_HARM.md) allows nonadditive
scores and distinguishes an advantage in the change from an advantage
in the exit-open level.

The [seed-block transfer assay](REGIME_DEPRIVATION_TRANSFER.md) separately
scores the omitted blocks, rather than treating stability in the retained
blocks as held-out agreement.

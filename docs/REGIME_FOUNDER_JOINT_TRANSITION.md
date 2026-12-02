# When matching matters for joint founder harm

The [binary incidence receipt](REGIME_FOUNDER_INCIDENCE.md) asks who gains
or loses a single binary harm indicator. But a founder who already has a
streak and also dies in the other arm remains positive on the "either"
indicator. Conversely, a change from streak-only to death-only should not
be labeled a loss without choosing how to weigh the two outcomes.

Reuse the same 48 synthetic off/on pairs in the
[founder-deprivation replay](REGIME_FOUNDER_DEPRIVATION.md). Compare each
founder's two binary outcomes: death by the end of eight ticks and a
recorded two-adjacent-tick zero-intake streak. A founder worsens if at
least one harm appears and none disappears; improvement is the reverse.
Opposed changes trade one harm for the other, and identical statuses
are unchanged. These are contrasts between arms, not successive events.

## Results in the frozen panel

Equal ecology weights, with 480 paired founder records per opening origin:

| Opening origin | Worsened | Improved | Opposed | Unchanged |
| --- | ---: | ---: | ---: | ---: |
| Neo-monarchy | 86 | 75 | 6 | 313 |
| Resident vote | 121 | 50 | 2 | 307 |
| Hereditary | 93 | 78 | 6 | 303 |

Neo-monarchy has 35 fewer worsened records and 25 more improved records
than resident vote. Against hereditary, it has seven fewer worsened
records **and** three fewer improved records. Neither tally silently
makes a judgment about the tradeoff cases or treats unchanged death
as a good outcome.

Could an analyst recover the relative incidence of worsening from
separate arm summaries, even if both reports retained the joint counts
of death and streak? **No.** When identities are hidden but all four
status counts in each arm remain known separately within each ecology,
seed, placement and origin, the compatible neo-minus-vote worsening gap
is −195 to +157 records per 480 (−40.63 to +32.71 percentage points),
compared with the actual paired −35/480 (−7.29 points). Against
hereditary, the compatible gap is −177 to +184 per 480 despite the
matched −7/480. These are sharp bookkeeping bounds, not confidence
intervals or plausible effects.

For each transition class, form a bipartite graph of eligible off/on
status pairs. The largest possible count is the maximum number of
non-overlapping eligible founder pairs. The program checks a matching
against a same-sized cover found by enumerating the 16 subsets of off
statuses. Removed founders can be paired arbitrarily on the complete
off/on graph; a completion cannot add eligible pairs beyond the cover.
For the minimum, subtract the corresponding maximum in the complement
graph from the full roster. Per-stratum extrema can be attained
independently; extrema for different transition classes generally need
different rematchings. The four intervals are not a simultaneous region.

[Lean 4](../lean/FounderJointTransition.lean) proves the cover upper bound,
the complementary lower bound and that a completion of a partial
matching already saturating the cover cannot add hits. The executable
checks matching and cover sizes on the pinned data; Lean does not certify
the matching code, the simulator, or the equality of random draws after
model arms diverge.

This assay runs no new worlds and changes no model parameters.
The system-wide exit toggle is not an intervention by one ruler; the
opening cohorts are not exit destinations. Death can preclude a streak,
and the streak is not calibrated nutrition. The short panel reuses
seeds; it tests what the retained synthetic records identify, not
a population effect, a claim about real regimes, or a welfare ranking.

Reproduce: `python3 -m validation.regime_founder_joint_transition.assay`.
[Exact report](../validation/regime_founder_joint_transition/report.json).

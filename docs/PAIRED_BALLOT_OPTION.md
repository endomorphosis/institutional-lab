# The same recall margins can hide different incentives

In the [ballot-voice assay](BALLOT_VOICE_DISCIPLINE.md), the incumbent
makes one decision before seeing which provisional ballots count. With
a fixed loss from removal, only the difference in unconditional removal
rates enters that decision. This follow-up asks what those same margins
can tell us if the incumbent instead has enough advance information to
anticipate the recall result under either action. Full information is a
synthetic upper benchmark, not an assumption about existing elections.

## One counted roster, two potential outcomes

Hold the same roster fixed when comparing compliance and diversion. It
is selected before the incumbent chooses and is not altered by that
choice. The 16 ordinary ballots split 8–8 under either action. There
are two disjoint groups of ten provisionals, of whom five count in each.
Counted rosters are sampled uniformly within each group and independently
across groups. A counted quorum of 25 is met by all 26 ballots. A tie
retains the incumbent, so six counted provisionals must support removal.

Each provisional voter has a stipulated binary potential vote after
compliance and after diversion. In each group, exactly five submitted
votes support removal under either action. What changes is whether the
**same voters** support removal under both actions. The probability law
is an exact count over 63,504 labeled pairs of local rosters, not a model
of how a real adjudicator selects ballots or how voters change their minds.

| Types per group (neither, diversion only, compliance only, both) | Removal only after diversion | Informed diversion rate | Informed advantage over always complying |
| --- | ---: | ---: | ---: |
| Persistent (5, 0, 0, 5) | 0 | 100% | 1 |
| Mixed (3, 2, 2, 3) | 7/36 | 29/36 | 25/18 |
| Switching (0, 5, 5, 0) | 503/1512 | 1009/1512 | 1259/756 |

All cases have the same removal probability under each action,
503/1512 (33.27%). The immediate private gain is 1 and the lost office
value is 3. Without roster information, the incumbent always diverts
in all three cases: removal risk cancels in expectation, leaving
expected advantage 1. The informed advantage is a *private payoff*,
not social welfare. In the switching case the informed incumbent diverts
less often, yet earns more by avoiding diversion precisely when only
that action would trigger removal.

## Where the result comes from

Let `R_C,R_D` be paired binary removal outcomes. Conditional on a roster,
diversion rather than compliance gains `g - L*(R_D-R_C)`. The informed
incumbent chooses the better action on each roster. With `0 < g < L`,
diversion is strictly rejected only on `(R_C,R_D) = (0,1)`; the
expected informed payoff exceeds the **always-divert** payoff by
`(L-g)*P(0,1)`. When the two marginal rates are equal, always divert is
also the best blind decision. With equal removal marginal `p`, this
discordant cell can range from zero to `min(p,1-p)`. The persistent and
switching fixtures attain both endpoints here even with the same counted
roster shared across actions and with the same local margins. At
`g = L`, the diversion-only-removal cell is a tie, not a strict choice.

[Lean 4](../lean/PairedBallotOption.lean) checks the scaled payoff identity,
cancellation under equal margins, and the discordance cap in integer
counts. The [exact Python receipt](../validation/paired_ballot_option/report.json)
computes the roster distribution by response type; the unit tests check
it against labeled subset enumeration. The Lean proof is not a proof of
the empirical validity of the roster draw or a refinement proof for the
simulator.

Full information here means that before acting the incumbent knows the
paired results, as would follow from knowing the counted roster and the
stipulated response types. It is stronger than knowing the number of
counted ballots or even both unconditional removal rates. Nothing here
implies that actual incumbents can know voters' private choices. The
[EAC provisional-ballot benchmark](EAVS_PROVISIONAL_BALLOTS.md) does not
measure paired potential votes, disclosure, information timing or recall
response. This synthetic check supplies no behavior estimate, changes no
defaults, launches no new worlds and does not rank institutional regimes.

Reproduce: `python3 -m validation.paired_ballot_option.assay`.

The [partial-information diagnostic](PAIRED_BALLOT_PARTIAL_INFORMATION.md)
compares seeing just one potential recall result with the two extremes.

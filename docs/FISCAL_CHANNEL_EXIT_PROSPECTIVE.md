# Prospective test: fiscal signatures, standing payments and exit

**Outcome-free protocol.** Neither the runner nor any results are part of
this freeze. The question is whether a standing payment route changes
usable exit under a split authorization rule, and whether that difference
varies across neomonarchy, resident voting, and hereditary rule. This
connects the [split-custody ledger](SPLIT_CUSTODY_PAYMENTS.md) to the
three-jurisdiction model without treating a nominal succession or approval
as effective control. No outcome direction or regime ranking is assumed.

## Matched phase openings

Run the ordinary integrated model with exit off up to the native tick-4
migration entry, **after** fiscal settlement and before the migration
snapshot is created. One baseline history per ecology, seed and initial
regime placement. The [design](../validation/fiscal_channel_exit_prospective/design.json)
fixes abundant/constrained ecology, two deterministic seeds, all six
placements, group cap 36, ten founders per site, and exact configuration
pins. Conflict, resistance, and endogenous enforcement are off. The seeds
are checked against the five pinned references, not every prior run.

For each baseline opening, branch at each of its three physical focal
sites and fully cross these three binary assignments:

1. Supplemental fiscal signing roles held jointly or split.
2. Preauthorized channel for the standing payment off or live.
3. Native household exit off or on **for this phase only**, at all sites.

That is 24 baseline histories, 72 focal openings and 576 one-phase
branches. Each physical site hosts each focal regime twice for each
ecology-seed and treatment combination. The role is the initial regime
at the focal site, with opening current regime also recorded. Arms for a
given baseline share the exact state and frozen people; do not assert
that openings match across different placements.

## Supplemental transfer rule

Freeze requests before looking at an arm's gates. If the focal native
executive is not a living adult focal resident, or there are fewer than
two other living adult focal residents, record an ineligible opening
and make neither request, without dropping the opening or rerolling.
Otherwise the native executive is the supplemental requester and
custodian. Choose a separate standing payee by lowest (food, person ID)
among the other adults, and a distinct alternate fiscal approver by
lowest ID among the remaining adults. In the joint arm the requester
is also the supplemental approver; in the split arm the alternate
holds that approval and the request does not have both roles. These
are assigned roles in the supplemental ledger, **not** edits to the
native executive, on-the-ground custody, or legal authority.

Request exactly 2 food units for the standing payee, then exactly 1
discretionary unit for the requester. Standing payment is permitted
when roles are joint or the standing channel is live; discretion is
permitted only when joint. No partials or carryover. Each whole allowed
payment must fit the current focal bank above the fixed native floor
`treasury_reserve + governance_food`, preserving that floor at each
payment. Lack of role eligibility, lack of authorization and liquidity
shortfall are separate. This floor does **not** hold funds for projected
meals or guarantee destination admission. Nonfocal banks and people
receive no supplemental transfers.

Apply actual bank debits and same-amount private credits, with a separate
balanced journal, with no outside funding, policy signal, income or
RNG draw. Do not touch native governance receipts, prior observations
or claims, stage an office change, or alter native score and admission
algorithms. After the transfer, run the unmodified native migration
phase once with the assigned flag, then read closing state immediately;
no branch continues and no branch is fed back into a baseline. The
unassisted baseline completes its normal tick with exit off. A
supplemental rule affects only the designated requests in its branch.

## Scoring and execution gates

Primary: phase-opening alive focal residents recorded alive at a
different native closing site, divided by **all** such residents at
that opening, regardless of age, owner status, eligibility or whether
payment occurred. An empty opening contributes zero numerators and
zero people and is retained, not a zero-person rate. If a reported
scope has zero pooled residents for a regime, withhold that contrast
and report unavailable. Pool counts within each regime/cell and scope,
using the exact common roster across the eight arms, and retain raw
counts to show shifts in effective person weights across regimes.

For each signature state and standing-channel setting first subtract
the exit-off share from the exit-on share. Within split and joint
states separately subtract channel-off from channel-live, then
subtract the resulting joint contrast from the split contrast.
Report **Neo minus resident voting and Neo minus hereditary** for
this interaction, pooled and by each ecology-seed block, with all
eight cells and first stages. This is a phase-exit response, not
long-run welfare, durability, or an inferred penalty for a ruler.
A null with no eligible or funded first stages is not a test of
practical equivalence. Use no empirical significance
or independent-replicate claim.

Retain the immutable opening, all planned arm keys, people and sites,
actor assignments, ordered requests with authorization and funding
reasons, paid amounts, journals and fee outflows, full movement events,
admission rejections by native reason, and opening and final RNG
digests. Reconstruct live closing sites from movement history and
compare with the native closing state. Report focal and nonfocal
movement, screening exposure and affected treasury/private balances
separately. No movement or transport charge is allowed with exit off.
The two joint arms that differ only in standing-channel state must have
identical transfers, native phase outcomes and RNG within each exit
setting. Where no supplemental payment occurs, require parity of
native movement and RNG across the no-payment arms at the same exit
setting. Equal transfers or endpoints are not an assertion of all
hidden state equality.

A later exact runner and scorer must be independently reviewed against
this freeze and pinned before first execution; refuse hash, balance,
coverage or control failures without replacements. Preserve one-shot
markers and immutable traces. This preflight imports no world engine
and reads no outcome trace. It does not authorize another execution
of the earlier frozen panels.

[Lean 4](../lean/FiscalChannelExitDesign.lean) proves contrast
cancellation for terms independent of one factor in integer units and
a common additive contrast shared by both regimes. The exact Python
contrast divides by the common denominator separately within each
regime and scope. This algebra does not prove outcomes or empirically
calibrate transfer, authority, or exit. Real measurement would require
linked, dated authority records, actual payments and usable resident
alternatives, not just authorization or a formal right to leave.

```sh
python3 -m validation.fiscal_channel_exit_prospective.protocol --check
python3 -m unittest discover -s empirical/tests -p test_fiscal_channel_exit_prospective.py -v
```

# A stayed penalty and early escrow can change incentives in opposite directions

The [terminal-claim assay](TERMINAL_CLAIM_THRESHOLD.md) asks how
much *eventual* owner loss would offset a gain from diversion. The
[matched oversight assay](MATCHED_EXIT_OVERSIGHT.md) distinguishes a
detected infraction from an implemented sanction. This extension holds
final enforcement fixed and asks whether an interim cash hold changes the
executive's choice even when it does not change what is ultimately owed.

## Synthetic comparison

At the choice date a risk-neutral executive has liquid funds `B` and
a mandatory near-term cash outlay `O ≤ B`. Extraction adds `g ≥ 0`
immediately, before any hold or outlay. Each action `a` has flag
probability `f_a` and final collection probability `c_a ≤ f_a`.
Here `c_a` is a joint, unconditional mass, not the probability
conditional on a flag. The flagged-and-cleared mass is `f_a − c_a`.

- **Stay:** Post nothing until adjudication. A collected penalty costs
  `P`; a cleared case costs no principal.
- **Early escrow:** Post `P` immediately if flagged. The deposit is
  either applied to the same final penalty or refunded in full. To meet
  the near-term outlay and deposit, the executive can draw an emergency
  line to cover the shortfall. The only incremental cost is a fee
  `r` per unit drawn, charged once; returned deposits and repaid loan
  principal are not extra sanctions.

Financing for adjudicated payments, including loan repayment, is assumed
available at resolution without further financing fees. The line cannot
be used to enlarge the diversion, and the early hold neither changes the
flag or collection distribution nor stops the executive from acting.
The discount factor is one, isolating liquidity costs from discounting.
There is no welfare or resource-cost inference from the executive's fee.

With `g_a = 0` under restraint and `g_a = g` under extraction,
the flagged shortfall is `s_a = max(0, O + P − B − g_a)`. The stay
advantage of extraction is `D = g − P(c_extract − c_restrain)`.
Early escrow shifts it by `r(f_restrain s_restrain − f_extract s_extract)`.
Positive favors extraction; negative favors restraint; zero does not
select an action. If `B ≥ O + P`, neither arm borrows. If flag
probabilities are equal, extraction's gain reduces or leaves unchanged
its shortfall, so escrow cannot lower its relative payoff in this model.

## Executable result and formal scope

Take `B = O = P = 20`, `r = 1`, extraction flag probability
`3/5` and collection probability `1/2`, and zero final collection
under restraint. The expected principal is always 10 for extraction and
zero for restraint. All differences between columns are financing costs.

| Gain | Flag under restraint | Stay advantage | Early escrow advantage |
| ---: | ---: | ---: | ---: |
| 9 | 1/10 | −1 | −5.6 |
| 9 | 1/2 | −1 | +2.4 |
| 11 | 1/10 | +1 | −2.4 |
| 11 | 1/2 | +1 | +5.6 |

In the first reversal (gain 9, flag 1/2), expected financing costs
under restraint and extraction are 10 and 6.6, respectively. In the
other (gain 11, flag 1/10) the costs are 2 and 5.4. Both reversals
require `r > 5/17` for these fixtures; equality gives a tie under
escrow. At `B = 40`, all early advantages equal their same-row stay
advantages. The [pinned report](../validation/interim_escrow/report.json)
records both liquidity tiers and exact rational outputs. No new
society worlds are run and engine defaults are unchanged.

Lean 4 proves the buffer and shortfall relations and the strict
preference thresholds for common scaled integer payoff inputs. Kernel
regressions check the two example payoff reversals once the expected
collection and fee values are supplied. Lean does not certify the
Python probability model or establish that those inputs occur outside
the fixtures.

## Evidence boundary

This is a conditional model of an enforcement decision, not observed
executive behavior or a comparison of political regimes. The
[case-flow benchmark](EEOC_APPEALS_COHORT_BRIDGE.md) contains administrative
counts, not linked records of interim holds, refunds, final collections,
or liquidity. Calibrating this mechanism would require action-linked
flags, interim debit or hold dates and amounts, final collection or
refund dates, and financing exposure. A final collection rate alone
does not measure interim liquidity costs or false flags.

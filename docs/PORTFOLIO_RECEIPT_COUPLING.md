# Exit discipline can depend on when rival claims pay

The [fixed portfolio game](PORTFOLIO_POLICY_COMPETITION.md) studies how
much a controller owns of the receiving jurisdiction. This extension
keeps the same bilateral movement rules but asks what happens if the
controller's financial exposure and the gain from receiving a mover
vary together across states. It holds their marginal distributions
fixed. No new society runs, estimated ownership data or regime rankings
are involved.

## Controlled synthetic game

The two controllers choose restraint (R) or extraction (X)
simultaneously before a shared state is revealed, knowing its
probability law. They maximize expected private cash. Each retains
a fixed half of its local enterprise. The passive residual share
adjusts to cover the other controller's rival stake, so receipts
are not counted twice. The state has two components:

- Each rival stake is 0 or 1/4, equally often. This represents a
  stipulated state-contingent cash-flow claim, not a choice to buy shares.
- Receiving an incoming resident contributes 1 or 7 to that site's
  net future receipts, equally often. A settled local resident
  contributes 4, and extraction adds 3 immediately to local receipts.

Both jurisdictions have one admission slot and one initial resident.
Each resident values any restrained location at 4 and any extracting
location at 0, with moving cost and liquid resources both 1. Residents
observe realized policies. Financial states change neither preferences
nor admission. The one resident at an extracting location moves to
the restraining site under asymmetric policies. Nobody moves under
RR or XX. Thus the movement response conditional on policies is
identical, even when the set of equilibrium policies changes.

## Exact coupling and best responses

Let q be the probability that both rival stake and incoming value are
high; probabilities of low/low, low/high, high/low and high/high are
(q, 1/2−q, 1/2−q, q). Every q in [0,1/2] has the same two marginal
distributions, with means 1/8 and 4. Independence is q=1/4.

Against restraint, extracting causes the local enterprise to lose one
unit, while the rival gains exactly the value of one incoming resident.
The controller's expected incremental extraction payoff is therefore
`−1/2 + E[stake * receiving value] = −3/8 + (3/2) q`.
The product of marginal means would yield zero instead. Against
extraction, the local portion uses only the marginal mean of receiving
value, and the rival increment is a constant four times the stake.
Those terms cancel, and that extraction payoff difference is zero for
every coupling.

| Coupling | Extraction margin against R | Extraction margin against X | Pure equilibria |
| --- | ---: | ---: | --- |
| Opposite pairing, q=0 | −3/8 | 0 | RR (strict), XX (weak) |
| Independent, q=1/4 | 0 | 0 | RR, RX, XR, XX (all weak) |
| Same pairing, q=1/2 | +3/8 | 0 | RX, XR, XX (all weak) |

The central comparator using fixed mean inputs gives **all four** of
the same expected payoffs as the independent law in this fixture. It
cannot reproduce the two opposite signs at the other couplings.
If q<1/4, only RR and XX are equilibria even when independent mixing
is allowed. At q=1/4 every pair of mixing probabilities is an
equilibrium. If q>1/4, any pair with at least one controller extracting
with probability one is an equilibrium. The strict reply to a
restraining rival reverses, but this does not make joint extraction the
unique equilibrium. No equilibrium selection is assumed.

## Verification and limits

[Lean 4](../lean/PortfolioReceiptCoupling.lean) verifies the scaled
cash-moment shift, sharp margin extrema, sign threshold, and cancellation
against extraction. Python reuses the bilateral receipt and exact
independent-equilibrium solvers on four deterministic states; tests
separately check their receipt tables and support conditions. The
formal proof does not verify the full simulator or solve a private
information game. If controllers observe their own state before
choosing, the ex-ante comparison does not apply.

For empirical calibration, distributions of stakes and inflow values
measured separately are not enough for this channel. Observe the
state-contingent cash-flow claim and the net receipt change associated
with arrivals on the same regime-neutral time and accounting basis.
These are synthetic values, not estimates of coordinated behavior,
social welfare or neomonarchy's real-world stability.

```sh
python -m validation.portfolio_receipt_coupling.assay
python -m unittest discover -s tests -p test_portfolio_receipt_coupling.py -v
```

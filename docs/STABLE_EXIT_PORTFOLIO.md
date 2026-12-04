# The same departures can give opposite accountability incentives

The [stable exit assay](STABLE_EXIT_ADMISSION.md) retains two stable
routes with the same set of departures. The [portfolio competition
assay](PORTFOLIO_POLICY_COMPETITION.md) shows that an owner can also
benefit from a destination's receipts. Put these mechanisms together:
can an exit count, or even an exact list of leavers, determine whether
extraction pays? Not if alternative stable routings change the owner's
receipts elsewhere.

## Same capacities, preferences, and leavers

Reuse the crossed-choices fixture. Two residents, F and R (the
retained fixture IDs are `flexible` and `restricted`), can both use A
or B. F ranks A above B, R ranks B above A, and both rank their two
options above staying. A prioritizes R and B prioritizes F. Each has
one place. This leaves exactly two pairwise-stable continuations:

- **Residents' first choices:** F goes to A and R goes to B. No
  resident wants to switch.
- **Destinations' first choices:** R goes to A and F goes to B. Each
  resident would prefer to switch, but the desired destination ranks its
  current occupant higher.

In this fixture these also correspond to which side proposes first in
deferred acceptance, because each side's first proposals are conflict-free.
The implementation retains both stable routings; it does not implement a
general proposer-based allocator or assume either selection is more likely.

## Portfolio payoff

Under restraint, nobody moves; under extraction, consider each stable
continuation above. The origin owner's immediate extraction gain is 10.
The owner loses 4 when F leaves and 7 when R leaves, regardless of route.
Before counting destination receipts, extraction therefore gives a
margin of −1 in both continuations.

Add a share `s` of A's signed incremental net receipts and zero
ownership of B. A earns zero when it receives F, and 4 when it receives
R; B is normalized to zero. The remaining portion of destination
receipts belongs to its other owners. The reported owner and other-owner
amounts sum to the gross signed receipt. The destination stake is not
a vote or a claim to choose its priority list.

| Owner share of A | A's net receipt from R | Residents' first choices | Destinations' first choices |
| ---: | ---: | ---: | ---: |
| 0 | 4 | −1 | −1 |
| 1/4 | 4 | −1 | 0 |
| 1/2 | 4 | −1 | +1 |
| 1/2 | −4 | −1 | −3 |

Positive favors extraction, negative favors restraint, and zero is a
tie. In the positive-receipt fixture the second margin is `−1 + 4s`,
so the signs strictly oppose above a one-quarter stake. The half-stake
witness holds the eligible routes, both residents' identities, both realized
occupancies and total loss at origin fixed. A costly arrival goes the
other way. The result is about **where** residents go and what the
origin owner earns there, not how many can leave.

Lean 4 enumerates the two stable routings for the stated two-resident
fixture, proves the strict sign conditions and proves that equal
cross-receipts give equal margins. It does not verify the general
Python matcher. Python uses the existing stable matching enumeration
and records exact rational shares and both financial continuations.

## Limits and calibration target

This is an opt-in static, synthetic mechanism, not new society-world
runs, actual portfolio holdings, a regime ranking, or residents'
welfare. Preferences, priorities and capacity are fixed; destination
priorities are not chosen to maximize the financial receipts in this
assay. Moving eligibility and settlement are stipulated, and there is
no strategic applicant reporting, dynamic ownership, exit under
restraint or assignment probability. An empirical use would need
joint observations of actual routes and receiving net receipts along
with the origin owner's cross-holdings and the rule selecting the
routing. A pooled departure count does not supply those inputs.

```sh
python3 -m institutional_lab.stable_exit_portfolio
python3 -m unittest discover -s tests -p test_stable_exit_portfolio.py
```

[Exact retained report](../validation/stable_exit_portfolio/report.json).

The [ownership alignment assay](OWNERSHIP_ALIGNMENT.md) holds routing
and receipts fixed and instead varies which disclosed stakes link to them.

The [paired-policy coupling audit](STABLE_EXIT_POLICY_COUPLING.md)
allows stable exits in both arms and holds the selection rule fixed.

# Accounting for household exit and return

[The native route audit](NATIVE_ROUTE_LEDGER.md) distinguishes private
holdings, claim title, relationships, and local office. The optional
[`household_boundary_ledger`](../institutional_lab/household_boundary_ledger.py)
projection carries this distinction across a literal outside boundary.
It starts from an immutable snapshot of a three-site world; outside is
not a fourth government. No native transition or random draw is changed.

- A resident adult exits with the full set of dependents assigned by the
  native rule: each child goes with their lowest-ID living adult
  co-resident parent. The other parent is not compelled to move. An
  outside episode records exactly which household departed together;
  independently departing households are not grouped together simply
  because both are now outside. In this fixed-roster projection,
  re-entry moves that same household under its original IDs.
- Each executed leg spends the configured per-adult fee above the
  two-unit food reserve rule adapted from the native engine. Charges are
  re-quoted at commit and reconciled to a separate sink. The total private
  food plus sink is conserved. The caller must explicitly authorize the
  route; a valid quote is not an admission decision. Stale openings and
  repeated event IDs are rejected on a single maintained ledger. This is
  not a distributed concurrency or authorization protocol.
- Title terms, issuer, beneficiary, local accounts, and stored parent
  and partner references stay fixed during the crossing. Title retention
  does not imply the claim pays outside. A departing executive vacates
  their office; return neither restores that office nor grants a new
  one. Treatment of vacancy belongs in a separate institutional step.

The model tests include a settled seed-520 snapshot with a controlled
dependent and second parent. The executive and dependent leave together;
on return, both original IDs, family references, and claim title remain.
The executive pays two units over the round trip; the office stays
vacant whether they return to the issuer or a different site. In a second
case, a household with five units can pay one unit to leave, yet cannot
pay the return fee while keeping the four-unit household reserve. This
is a funded-access asymmetry, not a prediction of real departures.

Lean checks the conservation identity for any finite list of individually
funded debits and the two-leg debit identity. It does not prove that the
Python implementation refines the simulator or that real migration is
modeled accurately. There is no passage of time between crossings in
this projection: no aging, deaths outside, income, settlement,
relationship updates, capacity, or queue discipline. A later coupling
must specify those rules before treating exit or return as a behavioral
option in the main experiment.

```sh
python -m unittest discover -s empirical/tests -p test_household_boundary_ledger.py -v
bash lean/check.sh
```

The [boundary claim-channel fixture](BOUNDARY_CLAIM_CHANNEL.md) adds an
explicit, optional funded payment between the two accounting crossings.

The optional [sponsored admission fixture](SPONSORED_BOUNDARY_ADMISSION.md)
adds separate public service and intake funding on an authorized inbound
route. It does not change this accounting-only projection or native admission.

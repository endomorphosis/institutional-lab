# Native household routes: what crosses and what stays

The [route ledger](../validation/native_route_ledger/report.json)
independently accounts for the migration phase in the eight paired
diversion starts, with exit enabled and audit off, through all seven
windows. It observes the native engine without changing route choices.
Both arms reproduce the pinned routes, fees, surviving roster, matched
opening digest, and endpoint RNG digest. It is a distinct replay
scope from [the outsider shadow ledger](NATIVE_OUTSIDE_SIGNAL.md).

Across the 112 arm-windows, 89 contained moves. There were 504 household
crossings involving 504 person crossings, not 504 unique people. All
were singleton household moves in this replay. Fertility is disabled in
this panel. A separate controlled unit case moves a guardian and child,
keeps the other parent in the source site, and charges one unit through
the actual engine; it is not part of the native panel totals.

The following distinctions matter before modeling a fourth location:

- **Private stock is portable; movement consumes food.** The before/after
  audit matches 504 private food units charged to the movement sink,
  exactly once per recorded payment. Untouched identities keep their
  balances in the phase, and administrative arrivals and departures
  reconcile at each site. No treasury, escrow or site resource state is
  moved by the household migration phase.
- **Claim title stays in its issuing jurisdiction.** The books, including
  beneficiaries, did not change during movement. 164 claim-slot
  observations newly had a nonresident beneficiary due to a move;
  206 mover-slot observations ended with a beneficiary outside the
  issuing site, including ones already nonresident at phase opening.
  These are repeated slot-by-window observations, not unique owners
  or new distributions. The audit does not assume a payment is portable
  just because a beneficiary can reside elsewhere.
- **Residence and executive office move differently.** In 83 windows
  the opening and closing executive vectors differ. Every seated
  post-phase executive was a living resident of the jurisdiction
  whose office they occupied. This is net change within the phase,
  not a count of executive movements or office turnover events.
- **Kinship and residence are separate.** Parent links and stored partner
  records are unchanged within the phase, even when endpoints no longer
  share a site: 416 partner-link observations became cross-site.
  This is not a count of intact ongoing partnerships beyond the phase;
  maintenance and household decisions in later phases are separate.

An explicit outside implementation should therefore use a stable global
identity and location partition, preserve kinship references, specify
whether and how an outside resident can be paid by their original
claim book, and re-evaluate office separately from residence. It needs
its own migration-sink reconciliation and cannot implement departure by
deleting people, reclaiming their balances, or cloning a jurisdiction.
This audit does not enable outside movement. It covers current
within-panel moves, not returns from outside or real-world behavior.

Lean checks the two-member stock/fee reclassification identity in
[OpenEndpoints.lean](../lean/OpenEndpoints.lean). The Python observer
checks structural equality on the run itself; the separate retained
trace reviewer recomputes route, fee, group-counter, and relationship
arithmetic. The Lean result does not certify the engine as a whole.

```sh
python -m validation.native_route_ledger.assay
python -m validation.native_route_ledger.independent_review
```

See the separate [household boundary ledger](HOUSEHOLD_BOUNDARY_LEDGER.md)
for an accounting-only exit/re-entry projection built on these distinctions.

The [native claim receipt assay](NATIVE_CLAIM_RECEIPTS.md) separately
follows payments by the original issuer on later settlement ticks.

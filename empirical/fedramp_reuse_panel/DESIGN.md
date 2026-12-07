# Run 465 design: FedRAMP reuse records between exports

Freeze the five contiguous daily same-schema ATO exports ending with the
Run 464 pin: 2026-12-03 through 2026-12-07 UTC, source commit sequence
935a0fb042e59b9e22d24303bea7585df03bc5af,
80895857ba8b32153b884b80feb8d26fe93657b9,
bde9604b7ba1761e377432e403035fd6f77da96b,
51c489d061cf539016d2289083b8068490030f65,
e95253330104f45446be1be1e6c8536ac5661b77.
Use each file's export clock, not the commit time. Fail on repeated UUID,
bad flags, inconsistent row count, date without zone, or increasing-time
failure. Include exact literal product-agency keys (including blank
agency with separate count), no cross-source IDs, parent remapping, or
legacy normalization. Do not retain source rows or identities in artifacts.

Compare four adjacent pairs and the endpoints. Across each union of
UUIDs, tabulate present and qualifying records (active and reuse), row
status transitions (absent, out of scope, earlier, blank, at/after), and
nonexclusive field changes on matched UUIDs (product key, agency key,
each flag, stored expiry string). For UUIDs qualifying in both snapshots,
separate pure clock crossings with exactly unchanged timestamp string
from other changes. On literal pairs, report initial, final, added,
removed, and shared qualifying pairs and corresponding recorded
at-or-after witness counts. Freeze old rows and advance only the clock:
measure witness loss, then compare the rolled old witness set with the
observed new one. Report the two signed contributions in this order;
the second bundles all registry updates. Do not attribute effects to
behavior or make any assumptions about unobserved values of blank dates.

Use exact zoned timestamps; equality is not earlier. Independently
check endpoint UUID, state and pair arithmetic through SQL with exact
integer microseconds. Lean checks the signed telescope, no creation by
the fixed-record clock, and set bridge accounting conditionally. Neither
missing nor new UUIDs imply real changes in authorizations. No live
deployment, cost savings, outcome, causality, or default simulator change.

# Pre-output design: shared ballots in the Gervais recall

Base 9d36050dfa08b28bf42395a3317d90576cfb5f64. Use the June 18, 2024
Marion County official cumulative results, pages 1–2 (July 15 report),
cross-checked against the preserved Oregon recall-stages fixture.
Freeze the four offices in published order and 446 returned ballots.
Distinguish Yes, No and undervote margins; for the target count each
ballot's number of Yes answers, collapse No and undervote to non-Yes.
Do not assign votes to nonvoters or treat questions as independent.

Bound number of ballots with at least k Yes answers, k=1,2,3,4.
Use first-moment row capacity for outer bounds, strengthened by
maximal single margin for k=1 and smallest single margin for k=4.
Show endpoint sharpness by deterministic integer pattern tables,
also extending each endpoint to No/undervote margins with a
nonlinked artificial allocation rule. Independently validate
the same extremes with a degree sequence feasibility check and
separate marginal checks. Compare to 224, a strict majority of
returned ballots, not a legal joint decision threshold. Retain
distinct bounds and do not assume endpoints are simultaneous.
No engine/default changes, fitted parameters, ballot reconstruction,
individual inference, succession effect, or causal/governance ranking.

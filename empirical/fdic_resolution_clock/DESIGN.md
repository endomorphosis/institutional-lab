# Locked design: terminal bank-resolution code versus initial recipient

Use FDIC BankFind failure/assistance API window 2008-01-01 through
2025-12-31. Keep only RESTYPE=FAILURE in the main analysis, track
exclusions explicitly. Use immutable BankFind row ID, document FIN and
certificate, fail on repeated termination identifiers, unknown
resolution codes, or bad numeric inputs; do not treat null as zero.
Sum QBFDEP in nominal USD thousands as last pre-effective-date
reported deposits, not money transferred, insured balances or liquidity.
Retain breakdown by year and transaction code; compare all failures,
2023 separately, and all years except 2023. Calculate count/deposit-mass
shares of PA vs other code rows; do not infer alternate routes from codes.

Cross-check exactly two predesignated 2023 PA failures, Silicon Valley
Bank FIN 10539 and Signature Bank FIN 10540, against the 2023 FDIC
final special assessment rule (GovInfo). The rule documents an
FDIC-operated bridge for each and a later private successor transaction.
Use reported bridge dates and subsequent transaction chronology in the
rule, distinguishing agreement/reopening/announcement if language differs.
No manual coding of other initial recipients, no blanket exemption/
access/ownership inference from PA. Show the largest possible share of
2023 and overall PA counts and deposit weights that could have had a
same-closing-date private deposit-assumption route given only these
documented exclusions. That estimate is an upper bound on a
bank-event classification, not a balance-transfer estimate. Keep
unknown coverage distinct from zero or proof of a private successor.
Document Signature's asset/deposit carveout where stated.

Reproduce exact raw extract, scope and arithmetic by independent SQL;
Lean verifies the weighted upper-bound rule and clock distinctions
conditional on input. No causal inference, model parameter change,
new simulation worlds, actual household choice, payment timestamps,
or assessment of any country's regime.

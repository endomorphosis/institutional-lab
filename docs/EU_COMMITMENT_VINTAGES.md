# A lifting decision does not restore expired commitments

This benchmark follows specific original-year commitment amounts in the
EU's Hungary budget-conditionality episode. It distinguishes the initial
suspension, definitive cancellation, lifting, and transfer for budget
entry. These are distinct institutional events, not a single sanction
balance or a series of cash flows.

## The rule and the observed ledger

[Council Implementing Decision (EU) 2022/2506, Article 2](https://eur-lex.europa.eu/eli/dec_impl/2022/2506/oj/eng)
suspended 55% of commitments under three listed cohesion programmes and
imposed a separate restriction on commitments involving public interest
trusts. The percentage does not apply to all Hungary-related EU funding.
The latter restriction is outside this monetary ledger.

[Article 6 of the Multiannual Financial Framework Regulation](https://eur-lex.europa.eu/eli/reg/2020/2093/oj/eng)
provides for transferring suspended commitments after a lift and sets
year *n*+2 as the last year to enter commitments originally from *n*
in the general budget. It is a limit on budget entry, not a two-year
cash-payment deadline. The [corrigendum to the Conditionality Regulation](https://eur-lex.europa.eu/eli/reg/2020/2092/corrigendum/2023-12-05/oj/eng)
corrects the cross-reference in Article 7(3) to MFF Article 6.

| Original year | Last entry year | Official observation |
|---|---:|---|
| 2022 | 2024 | EUR 1,044 million in related commitment appropriations definitively cancelled by end-2024, including EUR 30 million under NGEU |
| 2023 | 2025 | EUR 1,078 million in related commitment appropriations definitively cancelled by end-2025, including EUR 30 million under NGEU |
| 2024 | 2026 | EUR 1,079,657,748 transferred to 2026 in the adjustment |
| 2025 | 2027 | EUR 1,121,507,024 transferred to 2026 in the adjustment |

The earlier rows are as reported in the [2024 outturn](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A52025XC04944)
and [2025 outturn](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A52026XC04821),
§6.2.2 and §2.2.2 respectively. They use millions and expressly include the stated
NextGenerationEU amounts. The later rows are sums of four exact
current-price fund lines in [COM(2026) 822, §2](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A52026DC0822).
Do not treat the four observations as a reconciled total of all
suspended funds or compute a recovery fraction across these sources.

[Decision (EU) 2026/2324](https://op.europa.eu/en/publication-detail/-/publication/c10911ee-cd2f-11f1-8b4c-01aa75ed71a1/language-en)
lifted the measures and repealed the 2022 decision. Adoption on
October 13, effect on notification October 14, and Official Journal
publication October 21 are separate dates. The reports show that the
later lift did not re-enter older appropriations already cancelled.
The 2024 and 2025 transfer amounts total **EUR 2,201,164,772**. The
[amending budget record](https://oeil.europarl.europa.eu/oeil/en/procedure-file?reference=2026%2F0314%28BUD%29)
shows the November 25 Council approval and Parliament decision. Neither
the ceiling adjustment nor the budget procedure is a receipt for payment
to Hungary, a project, or an individual officeholder.

## Fixed-ledger timing sensitivity

Holding only the observed four-fund, two-vintage transfer ledger fixed,
entry in 2026 passes the year cap for both vintages. Entry in 2027 would
pass only for the EUR 1,121,507,024 from 2025; entry in 2028 would pass
for neither. The 2026 to 2027 timing difference is exactly the 2024
vintage's EUR 1,079,657,748 in this arithmetic exercise. This is not a
prediction of what a different Council decision date would cause:
a lift does not itself guarantee entry, and later or different ledgers
may contain different amounts.

[Lean 4](../lean/CommitmentVintageCliff.lean) proves for any fixed ledger
of already-suspended amounts under this year cap that moving entry one
budget year later removes exactly the amounts at their last admissible
year. The proof treats the upper cap only; the replay also rejects entry
in the original or an earlier year. Lean checks the two-vintage numbers.
This is not a
proof of legal interpretation, source fidelity, payment, or compliance.

**Empirical evidence:** dated decisions and reported budget transfers and
cancellations. **Model result:** the fixed-ledger timing sensitivity only;
no worlds or parameters changed. In a governance comparison, keep the
reversible hold, irreversible expiry, authorized re-entry, and cash
payment distinct. Do not attribute this episode to a regime mechanism
or infer that a budget commitment maps to the decision-maker's payoff.

## Reproduce

The artifact replays a normalized, independently checked transcription
of the cited official tables and accounting observations. The replay pins
that transcription. To check the Commission transfer figures directly
against a byte-pinned PDF, supply the [official Austrian Parliament copy
of COM(2026) 822](https://www.parlament.gv.at/dokument/XXVIII/EU/97956/imfname_11687341.pdf).
The optional check uses `pdftotext`; it does not authenticate all source
documents.

```sh
python3 -m empirical.eu_commitment_vintages.build_benchmark \
  --verify-mff-pdf /path/to/COM-2026-822.pdf \
  | diff -u empirical/eu_commitment_vintages/benchmark.json -
python3 -m unittest discover -s empirical/tests -p test_eu_commitment_vintages.py -v
```

The [payment-stages companion](EU_PAYMENT_STAGES.md) independently
reconciles the reinstatement lines and tracks a separate payment review.

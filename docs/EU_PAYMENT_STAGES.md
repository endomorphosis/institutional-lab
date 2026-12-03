# Commitments, payment review, and cash are different ledgers

Two official records concerning Hungary distinguish several observations
that a single `funding_lifted` or `funding_suspended` field would obscure.
This companion to the [commitment-vintage audit](EU_COMMITMENT_VINTAGES.md)
reconciles one budget table and describes a **different programme's**
preliminary payment review. The programmes are not joined or netted.

## Cohesion reinstatement: commitments, not new payment appropriations

[Draft Amending Budget No. 3/2026, COM(2026) 950 §2.2](https://publications.europa.eu/resource/cellar/45e51e03-c3bb-11f1-bfcb-01aa75ed71a1.0001.03/DOC_1)
was proposed on October 9 and made the four reinstatement lines
conditional on the lift and MFF adjustment. The lift was adopted
October 13 and took effect October 14. Each commitment line
independently matches the sum of that
fund's 2024 and 2025 vintages from the [MFF adjustment, COM(2026) 822 §2](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A52026DC0822).

| Budget line | Commitment appropriation increment (EUR) | Payment appropriation increment (EUR) |
|---|---:|---:|
| 05.02.01 ERDF | 1,581,014,834 | 0 |
| 05.03.01 Cohesion Fund | 493,160,347 | 0 |
| 07.02.01 ESF+ | 105,527,341 | 0 |
| 09.03.01 Just Transition Fund | 21,462,250 | 0 |
| **Total** | **2,201,164,772** | **0** |

The [budget procedure record](https://oeil.europarl.europa.eu/oeil/en/procedure-file?reference=2026%2F0314%28BUD%29)
records the November 25 Parliament and Council decisions. The arithmetic
above uses the draft's identifiable reinstatement lines, not separate
payment-appropriation changes elsewhere in that budget. A zero **increment**
on these four lines says nothing by itself about existing payment authority
or whether any cash was disbursed.

## RRF: a preliminary decision on milestones, not disbursement

The [Commission's November 20 preliminary assessment, pp. 1–2](https://reforms-investments.ec.europa.eu/document/download/ca39b69b-4fa4-4c07-b245-2d465fe17451_en?filename=C_2026_8445_1_EN_annexe_acte_autonome_nlw_part1_v1.pdf#page=1)
records a September 30 first payment request with 120 grant and seven
loan milestones and targets. The Commission preliminary count was
126 of 127 satisfactory: **119 of 120 grant, seven of seven loan**.
The raw-verified replay also counts the positive assessments in the
separate grant and loan sections of the document.
The sole exception, milestone 93, was in the grant portion. The
Commission opened an Article 24(8) procedure that could lead to a
proportionate reduction and suspended the payment time limit for the
amount that may be reduced, not the whole request.

Completion by August 31 is separate from the September 30 request and
evidence deadline. The assessment excludes measures taken after the
completion deadline as a cure for this case; that is distinct from
supplying evidence that action was already taken in time. The two-month
observations period runs from communication of the conclusions, not
from the printed date by assumption. The [Commission calendar, §3.2](https://reforms-investments.ec.europa.eu/document/download/3d001b2d-e81b-47c4-afdf-f5ec7e92a1b5_en?filename=C_2026_2647_1_HU_ACT_part1_v3.pdf#page=4)
lists December 8 for the intended committee opinion, December 18 for
planned authorization, and December 31 as the general payment deadline.
None supplies this request's actual authorization or payment date.
On December 3 the [Commission country page](https://reforms-investments.ec.europa.eu/recovery-and-resilience-facility-1/country-pages/hungarys-recovery-and-resilience-plan_en)
linked the preliminary assessment; this receipt does not identify a
final reduction amount, final authorization, or cash transfer.

## Why milestone counts are not cash weights

The Commission's [RRF suspension methodology, COM(2023) 99 Annex II](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A52023DC0099)
uses weights and adjustments, not a one-item-one-share rule. The fraction
119/120 is an item count and cannot be applied to an instalment amount.

[Lean 4](../lean/MilestoneWeightIdentification.lean) proves a separate
result for a hypothetical additive ledger with positive integer weights:
if the total is `T`, `n` milestones pass and one remains unresolved,
then every unresolved weight from 1 through `T - n` is possible when
nothing else constrains the weights. The 119-pass regression witnesses
hold the total fixed at 12,000 **synthetic units** and realize different
unresolved weights. The proof is not the RRF formula or a bound on what
Hungary will receive.

**Empirical evidence:** official appropriations and dated assessment
records. **Model result:** no society simulations or parameters changed.
For comparable regime experiments, record the legal basis, programme,
vintage, stage, amount type, and source separately. Leave unknown cash
unknown, rather than assigning zero or carrying over a commitment total.
No causal sanction effect or regime ranking is inferred.

## Reproduce

The default replay reads a pinned normalized receipt and the pinned
companion benchmark. To cross-check against the two primary artifacts,
download the linked draft budget and assessment to a directory as
`dab.html` and `rrf.pdf`. The optional check uses `pdftotext`.
It does not verify a later authority or cash event.

```sh
python3 -m empirical.eu_payment_stages.build_benchmark \
  --verify-source-dir /path/to/sources \
  | diff -u empirical/eu_payment_stages/benchmark.json -
python3 -m unittest discover -s empirical/tests -p test_eu_payment_stages.py -v
```

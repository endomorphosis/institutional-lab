# A transfer counter is not a measure of a better exit option

A resident can look for another provider without immediately giving up an
incumbent option. That distinction matters for testing whether actual
outside options discipline an institution. The historical example below
motivates the fallback rule; it does not calibrate the model or rank
regimes.

## Three different administrative observations

- The [East Sussex Healthcare NHS Trust November 2023 announcement](https://www.esht.nhs.uk/2023/11/06/new-efforts-to-reduce-the-time-people-are-waiting-for-treatment-in-sussex/)
  describes contacting patients waiting longer than 40 weeks without an
  appointment in the next eight weeks. It says that if no alternative is
  found and agreed within eight weeks, the patient remains with their
  provider and keeps their position. Some patients were not clinically
  eligible. This describes the historical offer, not current rights or
  whether a given patient actually kept queue position.
- The [University Hospitals of Northamptonshire December board pack,
  PDF p. 127](https://www.northamptongeneral.nhs.uk/About/Our-Trust-Board/Meeting-and-papers/Downloads/Year-2023-PDFs/UHN-Boards-of-Directors-Public-Agenda-and-reports-08-December-2023.pdf#page=127)
  reports 200 people opting for alternative provision via the digital
  initiative in an NGH action note. The image-only page is pinned and
  checked with independent OCR. That row does not link the 200 to
  accepted offers, moves, treated patients, or a take-up denominator.
- The [Humber and North Yorkshire 2023/24 annual report, PDF p. 13](https://humberandnorthyorkshire.icb.nhs.uk/wp-content/uploads/2024/07/NHS-HNY-ICB-Annual-Report-2024_Web.pdf#page=13)
  reports more than 200 patients moving between providers through
  combined mutual-aid efforts, including the national patient-initiated
  initiative. It gives no separate count by channel in that passage.

These records concern different places and stages. The two counts
cannot be used as numerator and denominator of a funnel, or as an
estimate of earlier treatment or clinical benefit.

## Matched model: preserve or surrender fallback on request

A patient may stay or pay a search cost C. The same search can yield an
easy alternative with gain G over staying, an earlier nominal appointment
with generalized net burden D (e.g. travel), or no suitable alternative.
Only the fallback differs: protect the original place, or lose priority
by L upon requesting. Once an outcome is seen, the patient takes an
alternative only if strictly better than the now-available fallback.
They ask only if expected gains strictly exceed the cost. There are no
interactions between patients or providers.

For fast and burdensome probabilities f and b, the protected net
potential is fG−C. Surrendering the fallback reduces it by
b·min(D,L)+(1−f−b)L. Protection therefore weakly increases voluntary
requests and generalized gains under these assumptions. It does not
order all transfers: an onerous move can be preferable to the worse
fallback, while still being worse than the original staying option.

Let f=b=1/4, G=8, D=1, L=3. With zero search cost, both policies request.
Protection yields 1/4 expected moves and 2 gain units; release yields
1/2 expected moves but only 1/4 gain unit. They both make 1/4 expected
strictly improving moves. At search cost 1/2, only protection induces
a request (1/4 moves and 3/2 gain units versus zero). At search cost 2,
the protection arm is exactly indifferent; the stipulated tie rule
chooses staying.

Across 2,880 paired parameter cases (5,760 modeled decision arms),
protection led to more requests in 326 and no fewer. Total expected
moves were higher with protection in 326, higher with release in 194,
and tied in 2,360. All 194 release-higher cases had requests in both
arms. Strictly improving moves never fell with protection, and expected
gain was strictly greater in 798 cases with no reversals. These are
grid counts, not probabilities over actual patients.

## Verification and limits

[Source pins](../empirical/nhs_transfer_fallback/sources.json),
[design](../empirical/nhs_transfer_fallback/DESIGN.md),
[report](../empirical/nhs_transfer_fallback/report.json),
[independent audit](../empirical/nhs_transfer_fallback/INDEPENDENT.txt).
With exact source bytes, use Python 3, Poppler and Tesseract for the
source replay. The large UHN PDF is not tracked in the repository.

```sh
python empirical/nhs_transfer_fallback/report.py --source-dir ../source --output /tmp/nhs-fallback.json
cmp /tmp/nhs-fallback.json empirical/nhs_transfer_fallback/report.json
python empirical/nhs_transfer_fallback/independent.py --source-dir ../source
python -m unittest discover -s empirical/tests -p test_nhs_transfer_fallback.py -v
bash lean/check.sh
```

[Lean](../lean/NhsTransferFallback.lean) checks eight conditional
statements about nonnegative losses, participation, improvement and
the two move directions. It does not verify how the records were
reported or prove that this simulator captures actual healthcare choices.
The main limitation is fixed, identical alternative offers, with no
admission and treatment shocks after accepting. Neither actual mobility,
clinical suitability, receiving capacity, service delivery, causal
effect, nor institutional performance is estimated. No world mode or
default was changed.

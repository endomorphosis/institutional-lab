# Newport admission numbers are not observed hard caps

A receiving institution can have a published admission number, some
allocations above that number, and unfilled places at other destinations.
A model that takes the published number to be a hard cap at each destination
cannot reproduce such snapshots, even if the total fits. Conversely,
aggregate room does not show that any particular applicant can reroute.

## Administrative observations

Newport City Council published school-level snapshots for the same September
2025 secondary admissions round:
[3 March](https://live.newport.gov.uk/sites/default/files/media/media-documents/Secondary%20admissions%20summary%2025.02.2025.pdf),
[16 June](https://live.newport.gov.uk/sites/default/files/media/media-documents/Secondary%20admissions%20summary%202025_0.pdf),
[10 July](https://live.newport.gov.uk/sites/default/files/media/media-documents/Secondary%20admissions%20summary%2010.07.2025.pdf),
and [4 September](https://www.newport.gov.uk/sites/default/files/media/media-documents/Secondary%20Admissions%20Summary%202025.pdf).
The March report labels the number of places available the published
admission number. The later reports shorten the heading; the eight
school-specific numbers are unchanged.

| As of 2025 | Sum of published numbers | Sum of two allocation columns | Sum of reported refusals | Sum of reported remaining | Pooled numerical slack | Sum of local excesses |
|---|---:|---:|---:|---:|---:|---:|
| Mar 3 | 1,921 | 1,699 | 118 | 222 | 222 | 0 |
| Jun 16 | 1,921 | 1,735 | 183 | 191 | 186 | 5 |
| Jul 10 | 1,921 | 1,738 | 176 | 186 | 183 | 3 |
| Sep 4 | 1,921 | 1,758 | 203 | 170 | 163 | 7 |

In September, Newport High (206 allocated against 203), St. Julian's
(244 against 242), and The John Frost School (250 against 248) account
for all seven above-number allocations. Bassaleg reports 71 refusals
and zero remaining places; Llanwern separately reports zero refusals
and 48 places remaining. The refusals are sums of reported school
counts, not unique refused children. The snapshots are not linked
records or a flow ledger. The June-to-July drop in refusal counts
does not identify a later offer, a reroute, or a change in preferences
for any child. We do not infer physical capacity, the reason for any
above-number allocation, wrongdoing, or final enrollment.

## Formal bookkeeping and model implication

For nonnegative integers with published number (p) and allocated count
(a), local remaining is the positive part of (p-a), and local excess
is the positive part of (a-p). Every reported remaining count equals
the former in these tables. [Lean 4](../lean/AdmissionNumberAccounting.lean)
proves (p + excess = a + remaining), its aggregate counterpart, and
that pooling cannot increase measured excess. If a hypothetical cap may
not reduce a school's published number or displace any recorded
allocation, its smallest choice is `max(p, a)`. The Lean lower bound
holds for the sum of any caps meeting both local conditions; choosing
that minimum at each school attains the bound. The September total under
these assumptions is 1,928. It is a bookkeeping counterfactual, not
a policy proposal or a capacity estimate.

The [destination ceiling adapter](DESTINATION_ADMISSION_CEILINGS.md) tests
an explicitly hard policy threshold inside a synthetic world. This benchmark
shows why calibration should distinguish a published number from the
enforced admission or physical constraint. It does not identify a local
priority, exception or compliance parameter for migration. Unlike
person-linked choice and allocation data, these tables cannot identify
which alternatives an applicant preferred, was eligible for, or would
accept. No new simulated society was run and there is no empirical
ranking of governance regimes.

## Reproduce

```sh
python3 -m empirical.newport_admission_numbers.replay
python3 -m empirical.newport_admission_numbers.replay --source-dir ../source
python3 -m unittest discover -s empirical/tests -p test_newport_admission_numbers.py -v
```

The first command replays the retained public rows. Put all four official
PDFs in the source directory using the filenames in
[`source_rows.json`](../empirical/newport_admission_numbers/source_rows.json).
The second command requires `pdftotext`, verifies file sizes and SHA-256
digests, then checks each displayed date and row against the transcription.
[The retained report](../empirical/newport_admission_numbers/report.json)
includes the source and result per snapshot. The earlier snapshots keep
their printed dates, not inferred dates from PDF filenames.

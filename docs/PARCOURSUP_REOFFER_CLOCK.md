# A date for an offer does not identify which released seat it replaced

[Run 499](PROTECTED_EXIT_FALLBACK.md) found that a protected fallback
can help its holder while keeping the next resident from exiting.
This follow-up checks a potential admissions benchmark. It separates
public documentation, actual observations and a synthetic
identification test. It does not estimate an admissions or exit rate.

## What the public documentation verifies

| CASD source | Verified in this pass | Not established by that source |
| --- | --- | --- |
| [Parcoursup brut 2025, V1](https://doi.org/10.34724/CASD.526.6433.V1) | Separate raw source, cataloged as exhaustive application extracts, with restricted access | Field-level 2025 layout, offer delivery, outside expiry, or a link from a released reservation to its successor |
| [Psup’stat 2025, V1](https://doi.org/10.34724/CASD.469.6359.V1) | Separate end-of-process statistics source; description concerns formations outside apprenticeship | The 2025 clock field names, widths and values, complete event history, or any study access entitlement |
| [Psup’stat 2019 wishes, V3 dictionary](https://www.casd.eu/en/product-page/?id_prd=3345&tab=3) | Three different day-resolution labels among 36 documented fields: `DAT_VOE` is proposal date, `DAT_REP_VOE` response date, `DAT_PROP_VOE` candidate operation date | Which event produced each value, whether all rounds are retained, intraday chronology, and whether the same labels are found or mean the same thing in the 2025 files |

The apparently similar date fields are not interchangeable. The 2019
tab also lists candidate dossier and formation codes, a ranking **group**
code, and situation codes `SITU_VOE`, `ANC_SITU_VOE` and
`SITU_FIN_VOE`. A group code is not an individual rank. The last field
is labeled as a new version of the situation, not the timestamp of a
distinct final event. Status labels that mention enrollment do not
establish actual enrollment timing or occupancy. This audit inspected
public HTML metadata only, not rows from either product. It does not
assert that the undisclosed 2025 raw layout lacks those fields or that
no better data exist. The earlier [public aggregate audit](PARCOURSUP_OFFER_CLOCK.md)
is a third source, not a stand-in for either restricted product.

The ministry's [2019 algorithm description, pp. 5–6](https://www.enseignementsup-recherche.gouv.fr/sites/default/files/content_migration/document/Presentation_Algorithmes_Parcoursup2019_1133522.pdf#page=5)
documents daily batches and settings that can send more offers than
seat capacity. It gives a concrete reason not to infer that a new
proposal is the successor to one specific withdrawal, even for the
same formation. These old rules are not assumed to describe 2025.

## Synthetic clock stress test, not Parcoursup estimates

Consider a closed set of two releases at ticks 0 and 1 and two offers
at ticks 2 and 3. Suppose it is **already verified**, independently
of these counts, that every release yields exactly one first reoffer
in the batch, every offer comes from a distinct release, and the
windows use the same clock. A reoffer counts as timely if issued no
more than two ticks after its release, including equality.

| Assignment (release → offer) | Delays | Timely share |
| --- | --- | ---: |
| 0→2 and 1→3 | 2 and 2 | 100% |
| 0→3 and 1→2 | 3 and 1 | 50% |

Both assignments preserve all observed release and offer times, even
excluding same-tick links. Matching earliest to earliest would select
100% without evidence. One verified link would settle this **toy**
batch; the remaining uncertainty is not a sampling interval. If
closure is not verified, the diagnostic does not return even that
conditional range. On day-level data the result would concern
calendar-bin separation, not an exact number of hours. The evaluator
handles at most eight labeled releases, permits verified fixed links,
and refuses a rate for inconsistent or empty inputs. For a different observation contract that allows
unlinked releases and offers, see the [partial reoffer bounds](PARTIAL_REOFFER_BOUNDS.md).

## Validation and application boundary

- **Empirical metadata:** three public [source pins](../empirical/parcoursup_reoffer_clock/sources.json)
  and a reproducible [receipt](../empirical/parcoursup_reoffer_clock/report.json).
  A current source-level DOI is not a variable-level codebook or an
  observation of event coverage. Neither decompression of personal files
  nor access requests were made.
- **Model:** exact assignment enumeration conditional on the supplied
  closure, observed chronology and links. The demonstration is
  synthetic. It neither imposes nor rules out extra information about
  dispatch order in a real queue.
- **Lean:** five audited statements check the inclusive clock and
  two observationally indistinguishable histories with different
  counts. They do not prove Python refinement or data suitability.

Before fitting even a descriptive latency benchmark, verify a
denominator of released reservations including unreoffered releases,
same-queue chronology, and a slot or validated allocation trace
linking each release to its first dispatch. Taking up an outside
option additionally requires the next person's eligibility, notice
delivery, option expiry, and actual use. A causal comparison further
needs plausibly exogenous timing or a justified counterfactual. This
run changes no policy default, full-world run, or empirical parameter
and makes no claim about regime performance.

```sh
python3 -m empirical.parcoursup_reoffer_clock.benchmark --sources /path/to/pinned-html > /tmp/reoffer.json
cmp /tmp/reoffer.json empirical/parcoursup_reoffer_clock/report.json
python3 -m unittest discover -s empirical/tests -p test_parcoursup_reoffer_clock.py -v
```

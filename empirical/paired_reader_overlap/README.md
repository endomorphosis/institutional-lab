# Paired reader overlap in an observed index-screen cohort

[Martiniussen et al., European Radiology (2022), Figure 2, PDF page 5](https://link.springer.com/content/pdf/10.1007/s00330-022-08711-9.pdf#page=5)
reports initial readings and downstream outcomes for 487,118 BreastScreen
Norway participants with a 2006–2017 index examination. Two radiologists
initially scored each case separately, with score ≥2 considered positive.
At least one positive called for consensus discussion, not automatic recall.
The same image supplies evidence to both readers.

`figure2_index.csv` transcribes the three initial reading bins, recall,
screen-detected diagnoses, and interval diagnoses on the negative, dismissed,
and recalled branches. In the zero-flag branch there is no recall, and in
the one- and two-flag branches the interval outcomes are on either the
dismissed or recalled path. The
[publisher's figure image](https://media.springernature.com/full/springer-static/image/art%3A10.1007%2Fs00330-022-08711-9/MediaObjects/330_2022_8711_Fig2_HTML.png)
used to verify the transcription had SHA-256
`82ada0e279c505cdb21748851a9855a47e9e6e24bf355019d05871f42c830f46`.
The subsequent-screen diagnoses analyzed among 392,677 participants are
excluded rather than merged into the index denominator.

## Audit of the independence assumption

For `n` cases, let `b` be the both-positive count, `o` the exactly-one count,
and `m = o + 2b` the pooled positive count. Separate marginal counts
`p` and `q` are not reported, but necessarily `p + q = m`. A model with
independent, constant reader probabilities in this cohort, matching that
pooled marginal exactly, predicts both-positive fraction `pq/n²`. Since
`4pq ≤ (p+q)²`, it cannot exceed `m²/(4n²)`, even if the two readers'
marginal rates differ. The report compares descriptive proportions with
the upper endpoint rather than guessing the two marginal counts.

| Cohort or recorded outcome | n | Both-positive | Exact-fit ceiling |
| --- | ---: | ---: | ---: |
| All index cases | 487,118 | 2.916% | 0.435% |
| Index-screen diagnosis only | 3,024 | 76.951% | 78.279% |
| Interval diagnosis only | 911 | 5.379% | 1.525% |
| Either index-screen or interval diagnosis | 3,935 | 60.381% | 50.199% |
| Neither of those recorded diagnoses | 483,183 | 2.448% | 0.368% |

On the full cohort, both-positive flags occurred about 6.71 times as
often as the largest exact independence prediction at the observed
pooled marginal. Lean proves the arithmetic ceiling and exact-fit
exclusion for integer counts and verifies the five certificate values.
The index-screen-only row does not exceed the ceiling; this does not
establish independence.

## Interpretation boundary

This is a cross-domain measurement check for the
[corroboration model](../../docs/RECIPROCAL_CORROBORATION.md), not a transfer of
clinical rates into that model. The analysis does not estimate sampling
uncertainty or test a population-level null. Reader or case heterogeneity
can produce aggregate overlap even if ratings are independent conditional on
additional information. The recorded diagnosis strata are not ground truth
about disease at screening; initial flags affect who gets downstream
workup. No effect of changing the escalation rule, clinical recommendation,
rate for institutional enforcement, or result about regimes follows.

Regenerate the exact report with:

```sh
python -m empirical.paired_reader_overlap.audit
```

A [verification coverage replay](../verification_coverage/README.md) holds the
recorded outcomes fixed and tests what a flags-only review would hide.

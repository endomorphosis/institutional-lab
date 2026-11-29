# Can the incoming-panel repeat-mobility multiplier transfer again?

The [2025 Census SIPP release](https://www.census.gov/data/datasets/2025/demo/sipp/2025-data.html)
covers January–December **2024**. The primary target is the incoming 2025
Wave 1 panel only. This is a frozen retrospective comparison: the public file
was already released, but we pinned the comparators, domain and primary error
before examining its outcomes. This is not the ACS migration workbook.

The [Census 2025 guide](https://www2.census.gov/programs-surveys/sipp/tech-documentation/methodology/2025_SIPP_Users_Guide.pdf)
documents 9,490 Wave 1 people (Figure 1-2), the new sampling-area redesign
(§2.1.2), below-average unit response (§1.5), and edited mover codes with
incomparable January flags for new respondents (§4.1.11). The 2025 panel is
the first sample under that redesign. Reference year and sample design
change together.

## Protocol

Use the [prior transport domain](PANEL_TRANSPORT.md): December age at least
18, complete 12-month domestic in-frame histories with household status 1–4,
valid nonzero TMOVER and AMOVER in February–December, and one December
primary person weight per history. TMOVER 2–7 indicates a flagged month, not
the exact number of moves. January contributes to the eligibility screen but
not to outcomes. Edited and allocated values are retained when valid.

The three frozen comparators use exact rational multipliers: monthly
independence (1), the reference-2022 all-panel training receipt (about 2.2466),
and the reference-2023 incoming Wave 1 receipt (about 1.5321). The selected
target's own monthly rates q_i are inputs to every candidate. The models
predict joint probability M q_i q_j and a flagged-month count law: with
probability 1/M use independent Bernoulli trials with probabilities M q_i;
otherwise use a zero count. The primary error is absolute error in the **sum**
of joint probabilities across the 55 distinct calendar pairs. The secondary
errors are absolute differences in weighted repeat (two or more) and any
flagged-month shares. The observed multiplier is descriptive and is not
fitted back into any of the three predictions.

## Results

Of 9,490 incoming people in 4,116 public sample units, 1,811 were outside
the December adult domain, 29 failed the complete-history screen and none
lacked December. The 7,650 retained people contribute one exact December
weight each. Neither their **raw incoming cohort's** person keys nor its
sample-unit identifiers matched either earlier public release. All five
same-panel continuing comparisons had positive overlap at both identifier
levels. These are panel-scoped public IDs, not proof that underlying people,
addresses or samples are statistically independent.

| Candidate | Absolute pair-sum error | Repeat error (percentage points) | Any error (percentage points) |
|---|---:|---:|---:|
| Independence | 0.00306523 | 0.17139 | 0.23907 |
| 2022 all panels | 0.00268678 | 0.30942 | 0.28785 |
| 2023 incoming Wave 1 | **0.00061015** | **0.04217** | **0.00981** |

The observed pooled pair sum was 0.00767936 (1.6643 times independence);
0.6085% had at least two flagged months and 9.4396% had any. The prior
incoming-panel multiplier was closest on all three metrics. The older pooled
multiplier beat independence on the primary metric this time but was worse
on repeat and any. The comparison favors retaining a modest repeat-clustering
sensitivity for the mobility layer, not hard-coding 1.5321 or treating it as
a universal parameter. It does not change simulator defaults.

## Formal and empirical boundaries

`lean/MobilityPairCount.lean` proves a deterministic counting identity for
Boolean histories: twice the number of unordered positive pairs plus the
positive diagonal equals the square of the number of positive entries.
Thus the pair sum and half the second factorial moment are two ways of
computing the same statistic; they are not independent validation targets.
The Lean result neither reads survey bytes nor validates a statistical
model. The exact benchmark predictions are model outputs; the weighted
rates are descriptive observations from the selected survey cohort.

There is no forecast of monthly move rates, replicate-weight/design-based
uncertainty, national inference, causal effect, or identification of
political exit, willingness, admission or ruler restraint. Differences
could reflect sampling, selection, response, weights, edits or true
mobility change. This test refines a mobility observable, not Yarvin's
neomonarchy thesis as a whole.

## Reproduction

Place the six URL- and SHA-256-pinned files in `INPUT_ROOT/{2023,2024,2025}`
as named in the [aggregate receipt](../../validation/sipp_panel_transport_2025/report.json).
Run `python3 -m empirical.sipp_mobility.panel_transport_2025 INPUT_ROOT`.
The receipt stores the exact frozen inputs, aggregates, candidate
distributions and errors. No respondent records or IDs are written.

For the primary ranking's paired target-sample uncertainty, see
[PANEL_BRR_2025.md](PANEL_BRR_2025.md).

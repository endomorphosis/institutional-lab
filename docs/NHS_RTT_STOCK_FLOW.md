# A falling waiting list is not a treatment count

Run524 audits the national submitted-only stock and flow for March 2026,
using both original NHS England press notices: February 2026 Table 1
(PDF p. 8, published 16 April) and March 2026 Table 1 (PDF p. 7,
published 14 May). The [source manifest](../empirical/nhs_rtt_stock_flow/sources.json)
pins both files. Both notices name Sheffield Teaching Hospitals (RHQ)
as not submitting for the respective month. Table 1 excludes estimates
for missing acute trusts; do not combine it with the estimated national
headlines. These are original published snapshots, not a reconstruction
at a common revision vintage or a matched cohort. One person can have
more than one RTT pathway.

## What was observed

| Submitted English pathways (not unique patients) | Count |
|---|---:|
| Incomplete at the end of February | 7,124,952 |
| New RTT periods in March | 1,925,831 |
| Reported admitted completions in March | 319,211 |
| Reported non-admitted completions in March | 1,370,774 |
| Reported completions, both types | 1,689,985 |
| Incomplete at the end of March | 7,014,879 |
| Decline in the published incomplete stock | 110,073 |

The March notice (PDF pp. 10–11) defines a signed balancing item, called
*unreported removals*: opening stock plus new periods minus reported
completions minus closing stock. Here the published starts exceeded
reported completions by **235,846**; assigning zero to the balance would
imply an increase of that amount. The actual published decline of
110,073 yields a signed residual of **+345,919**. This is a reconciliation
of the two press-notice tables, not a separately observed flow, nor a
claim that NHS miscoded care. Stock changes, new clock periods and
completed pathways are different observations. For example, a period
can start and close in the same month. Late reporting, corrections,
coverage or classification differences, or other unmeasured flows are
not allocated by this calculation.

Each notice's four additive count columns independently sum over its 23
named treatment functions. Using the same signed convention in each
function, 22 have positive residuals summing to **346,294**. Other –
Mental Health Services has a residual of **−375**:
`3,028 + 873 − (8 + 1,103) − 3,165 = −375`. If each signed
function balance is represented as nonnegative outflow minus
nonnegative inflow, the simultaneous directional minima are 346,294
and 375. At the pooled level the minima are instead 345,919 and zero.
These are sharp algebraic decompositions, not measured flows or
behavioral bounds: an accounting transfer between functions could
appear in both components, and arbitrary equal amounts cancel. A
nonnegative removal-only adjustment cannot reproduce every function.

## What is not identified

The March definitions say a reported admitted completion is an
inpatient or day-case treatment start, while a non-admitted completion
can be a treatment start or a non-treatment clock stop. From these
counts and labels alone, within **reported March completions** the
possible treatment-start count is **319,211 to 1,689,985**: the two
algebraic endpoints assign none or all of the 1,370,774 non-admitted
completions to treatment, leaving the published counts unchanged.
This is a deliberately weak bookkeeping bound on pathways *inside*
the reported subset, not an interval for nationwide care, unique
people, treatment waiting times, missing-event causes or policy
effects. No residual is imputed to treatment. No simulator defaults
or regime rankings change. The observation rule matters for a fair
regime test: compare care delivered, not a change to the reporting
balance attributed to care.

The preceding [clock-episode study](NHS_RTT_CLOCK_EPISODE.md) shows one
synthetic way an observation changes with care held fixed. This run
does not say that mechanism caused any of the observed residual.

## Reproduce

From the checkout root, provide the two original PDFs as `feb26.pdf`
and `mar26.pdf` in the same folder (Poppler `pdftotext` is required):

```sh
python3 -m empirical.nhs_rtt_stock_flow.replay --source-dir /path/to/pdfs --output /tmp/nhs-rtt-stock-flow.json
cmp /tmp/nhs-rtt-stock-flow.json empirical/nhs_rtt_stock_flow/report.json
NHS_RTT_STOCK_FLOW_SOURCE_DIR=/path/to/pdfs python3 -m unittest discover -s empirical/tests -p test_nhs_rtt_stock_flow.py -v
bash lean/check.sh
```

[Exact replay](../empirical/nhs_rtt_stock_flow/report.json) ·
[Lean statements](../lean/NhsRttStockFlow.lean). Lean checks signed
identities, component minima and the conditional completion bounds;
it does not attest the PDFs or prove a clinical or causal claim.

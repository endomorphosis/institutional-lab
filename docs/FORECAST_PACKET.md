# Origin-only forecast packets and later scoring

This standalone workflow closes a software separation gap: a one-month forecast
can be frozen without opening an outcome dataset, then scored later against an
explicit single-month outcome file. It does **not** establish prospective or
holdout validity. The retained, revised observations through 2024 were already
inspected in development. Splitting that snapshot produces a development
reproduction, not a new scientific trial or historical real-time forecast.

## Two explicit operations

Prepare separate directories for origin history, later outcomes, frozen packets,
and score reports. Supply your own CSV inputs; neither command downloads,
refreshes, verifies against, or implicitly opens the bundled source snapshot.
For example, given an independently prepared history through December 2024:

```sh
python3 -m empirical.v24.forecast_packet freeze \
  --history runs/packet-input/history.csv --origin 2024-12 \
  --output runs/frozen-packets/dec2024.json
```

The command prints the SHA-256 of the exact output file. Retain that digest
separately, together with the packet and the exact implementation checkout.
Only after the declared January 2025 observations become available:

```sh
python3 -m empirical.v24.forecast_packet score \
  --forecast runs/frozen-packets/dec2024.json \
  --forecast-sha256 "$RETAINED_FORECAST_SHA256" \
  --outcome runs/packet-outcomes/jan2025.csv \
  --output runs/packet-scores/dec2024.json
```

These examples assume supplied files, not bundled 2025 observations. Do not
recompute the retained digest from an untrusted replacement and call that a
prior commitment. SHA-256 checks content integrity against a trusted record;
it is not a signature, authenticated timestamp, external source verification,
or evidence that the observations were actually available at the stated origin.
No wall-clock issue time or availability claim is inferred from calendar labels.

## Input and file contract

Both inputs use the exact ordered v22 monthly schema:

```text
month,E,U,N,EE,EU,EN,UE,UU,UN,NE,NU,NN,OE,OU,ON,EO,UO,NO
```

- History starts in December 2021, contains at least 13 contiguous monthly
  rows, and ends **exactly** at the explicit origin. Later rows are rejected,
  never silently truncated. This fixed history start preserves the existing
  expanding-pool and December 2022 online evaluation-start definitions.
- The outcome CSV has exactly one row, at the next calendar month. December
  rolls into January correctly. It must not be an entire historical dataset.
- Months are bounded to 2021–2100. Each file is at most 8 MiB. Stocks/core
  masses are nonnegative plain decimals, at most 10 integer digits and six
  fractional digits; stock totals and all three core row exposures must be
  positive. Signed scope fields use the same digit limits but may be negative.
  Scope fields are validated and retained, not used in prediction or scoring.
- Exact headers, field counts, chronological order and contiguous unique
  history months are required. Missing values, duplicate months, gaps,
  exponent notation, NaN and infinities are rejected. Freeze also enforces the
  unchanged scoring helpers’ 128-bit numerator/denominator limit on transition
  probabilities. Long high-precision inputs can exceed this limit even when
  each CSV cell is individually valid; such forecasts are rejected before issuance
  rather than rounded or issued as packets that cannot later be scored.
- Outputs must be outside the repository's empirical tree and outside every
  supplied input file's parent-directory tree. Use sibling directories as
  shown above. Resolved symlink paths are checked. Exclusive creation refuses
  existing files; no input or previous report is overwritten. These local
  safeguards are not a defense against hostile concurrent filesystem changes.

## Frozen mathematics and later scores

All four methods are retained: expanding pooled, lagged, persistence (identity
transition matrix), and the online pooled/lagged blend. The first history row
provides the initial calendar anchor; pooled transitions start January 2022.
Each historical training prediction uses only rows through its own origin.
The blend minimizes equal-row excess Brier using the most recent up-to-six
completed origin/target pairs, beginning December 2022, on the same 0.001 grid.
Exact halfway ties choose the lower lagged weight; no pairs or zero curvature
uses pooled. A pair ending at the current origin is available for training.
The current target outcome never enters the frozen forecast.

The packet embeds the exact origin-history bytes, their hash, origin and target,
initial shares, all four matrices and one-month share forecasts, training pairs,
objective coefficients, blend weight, rule identifier, and implementation-file
hashes. The history is deliberately included to allow independent reconstruction.
It is not a privacy-redacted artifact.

Scoring checks the externally retained file digest and internal content digest,
then rebuilds the entire packet from embedded origin-only history and demands
an exact canonical match, including protocol types, rules and false validation
flags. Unsupported or altered packets fail closed. **Retain the exact source
checkout used to freeze the packet.** Implementation hashes include the full
packet module and direct mathematical dependencies; even a documentation-only
edit inside a hashed Python file prevents scoring under that changed version.
Restore the original implementation to score; do not edit hashes to force a pass.

Only after packet verification does scoring open the explicitly supplied outcome.
It reports:

- Expected multiclass Brier, observed-distribution term and excess Brier under
  equal-row, origin-stock and realized-core-origin weightings.
- Log loss, observed entropy and excess log loss in nats, with no smoothing.
  Positive observed mass at zero forecast probability is `positive_infinity`.
- Normalized stock-share total variation, separately for every method.
- Exact forecast-file, forecast-content, history and outcome hashes, observed
  transition rows, normalized shares, scoring weights and realized core mass.

Brier and stock TV use exact rational arithmetic. Log scores retain existing
floating arithmetic and signed roundoff. Realized core weights are retrospective
outcome-dependent evaluation weights. They do not enter the frozen forecast.
Infinite identity transition log loss does not invalidate stock persistence.
One endpoint is not a pooled multi-month estimate or an independent trial.

## Verification and evidence boundaries

```sh
python3 -m unittest tests.test_forecast_packet -v
```

The focused tests reconcile all 24 existing development endpoints against the
unchanged blend, Brier and log reports and cover chronology, year rollover,
malformed values, missing outcomes at freeze time, altered packets, retained
byte hashes, overwrite refusal and resolved-symlink input protection. This
is software regression evidence, not an additional empirical holdout.

A future prospective study still needs an independently dated preregistration,
authenticated as-of input vintages, release/availability rules, a frozen
implementation and scoring plan, and genuinely unseen outcomes. This utility
does not supply those evidentiary conditions, causal identification, regime
robustness, individual calibration, uncertainty intervals, demographic
coupling, or whole-society validation. Existing defaults and retained unfavorable
comparisons are unchanged.

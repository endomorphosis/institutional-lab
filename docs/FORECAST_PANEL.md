# Complete declared forecast-panel evaluation

The [single-packet workflow](FORECAST_PACKET.md) can freeze and score one origin.
This separate utility declares a consecutive monthly calendar, requires a packet
and outcome for **every** slot, and recomputes all scores before returning any
panel summary. It closes an aggregation and coverage gap, not an empirical
validation gap. It cannot establish when a calendar or forecast was committed,
whether input vintages were available at the origin, or whether outcomes were
unseen. Choosing a favorable calendar after seeing results remains possible.

Existing packet generation, mathematical functions, model defaults and retained
unfavorable comparisons are unchanged. Existing packet implementation hashes
are not invalidated by this separate module.

## Declare the calendar without reading outcomes

For a hypothetical January–December 2025 target panel, declare the preceding
December 2024–November 2025 origins:

```sh
python3 -m empirical.v24.forecast_panel plan \
  --first-origin 2024-12 --last-origin 2025-11 \
  --output runs/panel-plans/2025.json
```

The inclusive calendar contains 1–120 consecutive monthly origins, starting no
earlier than December 2022. Every target is the next calendar month and must be
within the packet workflow's 2021–2100 support. The 120-endpoint limit bounds
computation; it is not a statistical sample-size requirement. The plan specifies
all four methods, all three transition weightings, both aggregation conventions,
the separate stock-share metric and the panel implementation hash.

This operation reads no forecast or outcome data. Retain the printed **file
SHA-256** separately with the exact plan and implementation. A file hash binds
bytes to a retained record; it is not a signature or timestamp. For a prospective
study, independently dated preregistration and authenticated source-availability
rules remain necessary. This command supplies neither.

## Supply a complete inventory, then score

Freeze each packet using the single-packet workflow at its own origin, retaining
its printed file digest separately. Do not recompute that retained digest from
an untrusted replacement. After outcomes are available, prepare a JSON array
with exactly these four fields per origin:

```json
[
  {
    "origin_month": "2024-12",
    "forecast": "../frozen-packets/dec2024.json",
    "forecast_sha256": "THE_SEPARATELY_RETAINED_64_CHARACTER_LOWERCASE_FILE_DIGEST",
    "outcome": "../packet-outcomes/jan2025.csv"
  }
]
```

The shown record illustrates the schema, not a complete twelve-month inventory.
Include every planned origin exactly once. Paths can be absolute or relative to
the inventory file's directory, regardless of the process working directory.
The order of records does not matter; output follows the declared calendar.
No path globbing, automatic source refresh, implicit bundled outcomes or cached
score reports are used. Each outcome must be a single exact target-month CSV as
specified by the packet workflow.

```sh
python3 -m empirical.v24.forecast_panel score \
  --plan runs/panel-plans/2025.json \
  --plan-sha256 "$RETAINED_PLAN_SHA256" \
  --inventory runs/panel-inputs/2025.json \
  --output runs/panel-reports/2025.json
```

These examples assume separately supplied inputs. No bundled 2025 observations
or first-release vintages are introduced. The inventory is an explicit local
input list, not an authenticated issuance ledger. It records each separately
retained packet digest; the score report records the exact inventory digest and
each outcome's bytes digest. Outcome hashes describe the files actually scored,
not whether their revision vintage is the intended one. Later revised outcomes
require a separately retained report and still do not authenticate first release.

The command verifies the retained plan digest and canonical reconstruction,
including JSON types and implementation hash, before reading the inventory.
Omitted, duplicate, extra or undeclared origins fail before scoring begins.
It then uses the unchanged packet verifier and scorer for every entry, requiring
the resulting origin/target to match its assigned slot. An absent file, modified
packet, wrong target, or invalid observation aborts the entire evaluation.
There is no available-case summary, imputation, silent intersection, or partial
result labeled complete. Until every endpoint is supplied, no panel report is
written. Individual packet scores can still be produced separately.

Plan and inventory files share the 8 MiB input bound. Packet and outcome files
retain their existing bounds. JSON duplicate keys and unexpected fields are
rejected. The CLI prints the exact report-file SHA-256 and uses exclusive binary
creation. Outputs must be outside the empirical tree and all supplied plan,
inventory, packet and outcome parent-directory trees, including resolved symlink
targets. Existing outputs and output symlinks are refused. Use sibling directories
as above. These are local safeguards, not protection against hostile concurrent
filesystem changes. The Python `evaluate` API returns data without writing files.

## What the summary means

Every endpoint's complete single-packet score report is retained. For every
method and each equal-row, origin-stock and realized-core-origin weighting,
the panel computes the arithmetic **equal-month mean** of:

- Expected Brier, observed-distribution term and excess Brier.
- Expected log loss, observed entropy and excess log loss in nats.

It also reports the **pooled realized-core** scores: multiply each month's
realized-core-weighted score by that month's total core mass, sum and divide by
total core mass. This is equivalent to weighting all origin/month core exposures
together. It is generally different from giving every monthly core-weighted
score equal weight. Survey masses are not independent people, sample counts or
precision weights.

Normalized stock-share total variation has its own equal-month summary for every
method. It is not combined with transition scores. The report preserves all
online-blend-minus-baseline differences under each declared convention; negative
values favor the blend for that metric. No winning model or metric is selected
to replace the others.

Brier and stock-TV aggregation use exact rational arithmetic. Log aggregation
uses existing floating arithmetic, preserving signed roundoff. Any positive
weight on infinite log loss makes the aggregate infinite, even when the other
months are finite. No finite-only average is reported. Differences retain
`positive_infinity`, `negative_infinity`, and
`undefined_infinity_minus_infinity` instead of NaN or a fabricated tie. Infinite
identity-transition log loss does not invalidate stock persistence.

## Verification and limits

```sh
python3 -m unittest tests.test_forecast_panel tests.test_forecast_packet -v
```

Regression tests compare every endpoint and all aggregate Brier/log results for
the 24 inspected development endpoints to the unchanged historical reports.
They also cover exact calendar matching, one-month and unequal-mass panels,
infinities, year rollover, malformed/altered plans and inventories, missing files,
relative paths and CLI write protection. Synthetic tests are software evidence,
not newly observed data. These checks introduce no new Lean theorem; existing
formal tests retain their original conditional scope.

A complete calendar does not make the endpoints independent, correct survey
measurement error, identify the intended population, or prove prospective
validity. The utility supplies no confidence interval, individual calibration,
causal institutional result, demographic coupling or whole-society validation.
The false validation flags remain explicit in both plan and report.

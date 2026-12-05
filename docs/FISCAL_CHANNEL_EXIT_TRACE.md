# Fiscal-channel exit trace scoring contract

The [frozen design](FISCAL_CHANNEL_EXIT_PROSPECTIVE.md) precedes this
scorer. The scorer is a read-only consumer. It has no runner, imports
no model engine, and cannot construct or execute a world. The test data
are manufactured accounts and events, including intentionally empty
rosters. They are not pilot results or evidence about institutions.

A future producer must be independently reviewed, published and pinned
with this exact scorer before any planned arm executes. It must capture
native observations, events, phase-opening and closing state, and RNG
digests from the engine rather than constructing them from the
scorer's replay. Its one-shot lock and execution provenance are the
responsibility of that producer and the execution procedure, not the
scorer. This contract is not execution authorization.

## Input

The scorer takes an existing UTF-8 JSON file. Object keys may not be
duplicated. Its top-level keys are `schema`, `design_sha256`, `openings`
and `arms`. The schema is `institutional-lab/fiscal-channel-exit-trace/v1`;
the design hash is the frozen raw file SHA-256. The scorer rechecks the
design, frozen receipt and pinned inputs. Exact key order is the frozen
protocol order; no missing, duplicate, reordered or extra records
are accepted. Canonical digests use the protocol's sorted-key JSON
encoding.

- Each of the **24 baseline openings** has a `key` of
  `[environment, seed, initial_placement]`, a PID-ordered list
  `people` of all living people (`pid`, `site`, `food`, `age`), and
  site-ordered `banks`, `executives` (nullable IDs), and
  `current_regimes`. Also record `opening_rng_sha256` and
  `observation_sha256` just before any supplement. Each baseline is
  shared by its three focal sites and eight factor cells.
- Each of **576 arms** has the full ordered `key` with focal site and
  Booleans `[joint_at_request, standing_channel_live, exit_enabled]`
  appended, and `opening_sha256` referencing the entire baseline
  record. Record supplemental `roles`, ordered `requests` and
  the separate, ordered supplemental transfer `journal`. Record
  whole `native_events` from the phase, `closing_people` (same PID
  order, no age field), `closing_banks`, `transport_food` as the
  phase-only sink increment, `closing_rng_sha256` and
  `observation_sha256` at native phase close. A supplemental journal
  row has tick, source account, destination account, amount and cause.
  Requests retain recipient, face amount, status, paid amount and bank
  before/after. A one-unit discretionary payment can still fit if the
  earlier two-unit standing request was authorized but unfunded.

Native event fields are retained alongside the scorer's accounting checks.
The integrated phase can emit contact expiration immediately after a
commit. It is not an application or transport charge, but is retained
and compared in the matched controls. Due audit removals have already
been processed by settlement at this boundary; a new, unexpected
event fails closed rather than being silently discarded.
The scorer reconstructs sequential paid requests, people and site stocks,
adult transport fees, and each native commit's ordered private debits.
It compares those reconstructions with the supplied closing records. It
does not rerun admission or verify observation/RNG contents from their
digests. The future execution archive must retain independently produced
receipts; the scorer cannot authenticate the producer or prove that a supplied
archive came from the native engine. Exit-off is a closure event with no
moves or fees. Joint rail on/off and no-payment arms are checked for
matched phase outcomes and RNG at the same exit setting.

## Output

Pooled and one section per ecology-seed block, by **initial focal
regime**. Each section retains all eight raw cells, focal denominator
and alive-away numerator, focal openings retained (including empty
ones), nonfocal moves, transport fees, per-request first stages and
screening counts by native reason. Use counts pooled within a regime,
not an average of site rates. Report exact rational strings for the
interaction and separately for Neo minus voting and Neo minus hereditary.
A regime with zero pooled focal residents has null rates and interaction;
only comparisons involving that regime are withheld. Null due to missing
support and measured zero have different meanings. Even when a rate is
measurable, check role eligibility, funded payments and screening before
interpreting a null interaction.

[Lean 4](../lean/FiscalChannelExitDesign.lean) proves the frozen
contrast's cancellation identities, not the correctness of the producer,
simulation outcomes, empirical facts, or a regime ranking.

```sh
python3 -m unittest discover -s empirical/tests -p 'test_fiscal_channel_exit*.py' -v
python3 -m validation.fiscal_channel_exit_prospective.scorer path/to/existing-trace.json
```

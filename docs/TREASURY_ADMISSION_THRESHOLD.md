# Why the same exit grant can close an admission gate

The [treasury financing test](TREASURY_EXIT_READINESS.md) matched private
credits exactly and varied who paid. This follow-up proves the relevant
public-liquidity threshold and separately checks it against the integrated
simulator. It does not assume all changes in migration are caused by this gate.

For meal buffer `b`, incumbent food `x_i`, and nonnegative grant `c_i`:

- Public need is the sum of `max(0, b − x_i)` over incumbents.
- The grant cuts public need by a number between zero and the grant amount.
  A local treasury debit therefore cannot improve its own public admission
  slack at fixed roster: its slack loss is **the part of the debit not filling
  incumbent meal deficits**. Credit above the buffer, including a planned
  transport allowance, does not raise public headroom.
- With an exact outside match, post-grant private food and need are initially
  equal. If the treasury debits `d`, its slack is exactly `d` lower.
  The outside arm passes while the treasury arm fails **if and only if**
  outside headroom is in `[0, d)`. The boundary at zero passes; at `d`,
  both arms pass the public gate.

These statements are about the public gate, not an assumption that private
funding, vacancy, or strict score advantage also passes.

## What remains fixed even when the roster moves

A successful integrated transfer pays only from the moving household and
requires all movers to remain at or above the same meal buffer after payment.
A mover contributed zero deficit to the origin before moving and contributes
zero to the destination afterward. The Lean theorem proves the deficit
identity for any such transfer. The simulator check additionally verifies that
migration actions do not change public bank stock. That makes the public
threshold stable across requests *within this migration phase*, even when
the roster, vacancies, class matches and order-dependent outcomes change.
It is not stable across later taxes, grants, consumption, deaths or shocks.
Moving or removing an underfunded resident by some other rule need not
preserve the threshold.

## Check against the simulator

Across 48 matched states and all three arms, the instrumented replay checked
all **9,453** migration requests, including 210 commits and 307 first public
rejections. Every action left site bank stock and total incumbent deficits
unchanged; all public refusals had negative headroom, and every committed
quote's required bank matched the threshold.

Of the 18 treasury food units transferred, 11 reduced meal deficits and 7
went above the buffers. The funding source flipped the public gate in
**three site-phases**. All **23** previously reported outside-accepted,
treasury-refused requests used destinations in those three site-phases.
These are 23 route outcomes, not 23 blocked people or independent events.
In particular, the financing test's other changes in request processing,
completed moves and rerouting are not fully explained by the public gate.

No simulator default changes. Lean verifies the algebra conditional on its
stated premises; the Python replay verifies the connection on these retained
synthetic paths. Neither is validation against observed migration.

```sh
bash lean/check.sh
python -m validation.treasury_exit_readiness.threshold_audit
python -m unittest discover -s empirical/tests -p test_treasury_admission_threshold.py
```

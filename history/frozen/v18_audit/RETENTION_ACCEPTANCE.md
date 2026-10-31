# Independent retention / admission conditions

Development review, 2026-10-30; no main GO, no main outcomes.

Compact retention may omit redundant full legacy `report()` histories if **every** branch retains:

- A complete source/input manifest, all mutable initial physical/person/claim/controller state, exact types and iteration order, all RNG states (or unambiguously generated replacement streams), and branch policy/time conventions sufficient for deterministic replay.
- Every tick's inherited `ledgers.row` result, including complete mechanism, reproductive, circular and conflict event deltas, people before/after, finances, resource stocks and opening plan; endpoint state/RNG hashes.
- Actual actions and original actor IDs, exposure/transition dates, unchanged rival mappings (including office-vs-person semantics), and branch status/errors. Failures must not disappear from denominators.
- An explicit artifact inventory and digests, independent score reconstruction from retained events, and successful replay/hash comparison of a predeclared development control before admission. Do not select verbose logs after seeing which branch is favorable.

A complete event log alone is not a restorable world: inherited latent attitudes, histories used by decisions, and random generator states can matter. Conversely, retaining identical complete legacy histories for all branches is unnecessary if immutable inputs plus exact replay and complete per-tick audit rows are established. One-time shared snapshots are acceptable when each branch explicitly references their digest.

Selection must consume planning results only. Held-out branch outcomes must not enter selection, context screening, tie-breaking, policy menu or revised retention. All 432 proposed branches are paired policy continuations, not 432 independent societies. Any maximized held-out matrix is an ex-post sample diagnostic, distinct from the held-out performance of a planning-selected policy.

Componentwise owner comparisons hold the manager policy fixed; manager comparisons hold rebate/barrier fixed. Simultaneously changing both is a joint/coalitional deviation, or explicitly specified owner-commitment/manager-response analysis, not unilateral Nash regret. Neither realized sample regret nor one held-out gain is expected ESS.

# Independent implementation review (in progress)

Reviewed new `integrated_society.py` / `integrated_ledger.py` against canonical base 6930819. No legacy implementation edited by reviewer. Only bounded new-engine probes/core tests run; no historical study or fixture reruns.

## Sound scope decisions observed

- New distributions are explicitly **fungible actual treasury food/cash**, not v18 physical-surplus allowance, corporate profit or private gross production. This is a new economic contract, not backward equivalence.
- Adapter journal posts actual source/destination transfers, and reconciliation rejects missing legs. It does not invent balancing receipts. Native inherited transactions retain native ledgers; therefore this is not a single complete historical transaction journal.
- Net-state person observations explicitly say NOT transaction receipts and use a terminal-nutrition proxy. Do not market these as exact consumption or investment-return receipts.
- Financial closeout occurs after the full rich MRO returns, including resistance; authority is the inherited controller with a read-only executives view, and franchise holdings are synchronized from conserved ClaimBooks.
- Production shifts remain separate from a declared abstract political round. Political rounds are not additional paid production shifts; this is a stated modeling limitation.

## Findings and disposition

1. **Fixed and rechecked:** Audit removal with no alternative could immediately reselect removed actor while reporting vacancy. Author added effective-tick actor bans; independent single-survivor component probe now leaves vacancy.
2. **Fixed:** Absent diversion actor would bind to successor at payout; announcement now binds original incumbent. Core regression passes.
3. **Fixed:** Default distribution cap4 minus mandatory stipend1 prevented quarter-block payouts. Cap changed to5. Positive payout coverage still must be witnessed.
4. **Fixed and independently rechecked:** Tax-enabled migration produced `invalid political network` from retained cross-society contact cache. Author expires affected live edges while retaining historical contact events. Ten core tests now pass (command below).
5. **BLOCKING at discovery; sent author:** `_allocations` reserve clipping distributed rounding leftovers over every living person's allocation key, including original zero/ineligible/nonlocal recipients. Independent direct component probe with site1 bank11, spend_universal, reserve4 gave site0 PIDs0–3 one food each plus three site1 recipients. This violates selected recipient policy and needs eligible-only remainder plus regression. Probe mutates isolated test state only and is not a trajectory witness.
6. **Review request pending:** Default resource controller includes private equipment operate/retire orders without authorizers; one private machine can reject entire atomic plan including unrelated governance/care. Either implement declared owner consent, or skip unsupported private orders and document public-only default.
7. **Review request pending:** Opening authority/claim events use pre-increment self.tick while phase/reconciliation scope can be next_tick. Add explicit effective/phase tick semantics so opening succession/removal does not appear to occur in previous completed tick.

## Evidence and coverage warning

Independent command: `python -m unittest tests.test_integrated_society_core -v` — ten tests pass after the migration cache fix, before the new allocation regression.

Initial default seed0 ten-tick smoke passed conservation but had zero adapter transaction events and zero dividends; positive governance receipts alone were not financial integration evidence. The cross-layer suite must retain explicit missing-witness blockers. Passing a numerical suite that permits status=blocked does **not** establish all six interaction scenarios. The validation plan's genuine-step witnesses, escrow/succession, nonzero payments, plural-bond/endowment births, turnover and admission cases remain the acceptance standard.

This document is an incremental review, not final release approval. Final source snapshot and tests must be rechecked after author edits.

## Recheck at 06:30 UTC

Author fixed finding5: positive-original-recipient-only rotated rounding; independent site1/bank11 reproduction now has zero foreign recipients. Private machinery is now skipped by the public-only default controller (custom explicit owner-authorized controllers remain supported). Opening journal/events now use `event_tick` tied to effective authority tick. Meal observations now capture actual post-meal nutrition for all people who reached the mortality loop, including subsequent age/starvation deaths; premeal combat casualties contribute zero. Final net-stock observations are refreshed after movement, so fees are included. The prior terminal-proxy wording above describes the earlier reviewed revision, not current code.

Independent rerun of the current core suite: **10/10 passed**. Requested permanent regressions for clipped site1 recipients and single-survivor audit, since existing tests missed these originally. No currently reproduced accounting implementation blocker remains; full cross-layer coverage is still not certified. Validation author added independent exact energy/heat equations and reserved-vs-combat-displaced exclusion.

## Permanent independent regressions, 06:34 UTC

With implementation author's coordination, added `tests/test_integrated_accounting_regressions.py` (reviewer's only code addition; no core edits). `python -m unittest tests.test_integrated_accounting_regressions -v`: **4/4 passed**. Coverage: clipped universal/contributor allocation cannot create foreign/ineligible recipients; single-survivor audit stays vacant under repeated chooser calls; a predecessor's diversion request cannot execute under successor during an actual positive-cash settlement; zero-fee admission remains pure and cannot capitalize future private harvest. Test docstrings explicitly distinguish direct component controls from endogenous interaction evidence.

## Fiscal-feedback and vacancy pass, 06:35 UTC

Current combined core14 + independent4 = **18 tests passed**. Fiscal feedback is information-only: committed opening private financing adds an observed burden after inherited extraction/proposal scoring and before grievance; late tax/rebate is observed next political round. No duplicate money, rent or sink is created; migrant experience carries explicit origin. These sequencing limitations are documented.

**New authority finding sent author/root:** effective-tick office bans applied in `_choose_controller` can be bypassed by inherited `_replacement`, which directly installs its selected successor. Component reproduction: native-kill all site0 people except actor0; audit-removal due1 leaves controller None; `_replacement(0,[0])` succeeds, sets controller0; `_apply_authority_transitions(1)` retains0. If audit ban means whole-tick exclusion, replacement/closeout must enforce it. If revolutionary override is intended, explicitly distinguish it from banned ordinary reappointment; current generic ban claim is too broad. This direct replacement probe validates an authority route, not endogenous contest probability.

## Final independent accounting recheck, 06:38 UTC

Audit-ban bypass fixed: replacement preflights its actual post-transition-funded successor and rejects a disqualified winner without transition charges; closeout revalidates bans. Independent original reproduction now returns False, leaves controller None, and preserves all account balances. Current core17 plus independent4: **21/21 passed**. Added public resource protection consumes its explicitly reserved production shift and governance food once; it does not duplicate a reproductive-reserve sink.

Reviewed source hashes at this checkpoint:
- integrated_society.py `3129fc9b98c2940418acb70c1598418ea40a27e1bbd368e8ae83bd36b28dd6ea`
- integrated_ledger.py `b0add0d1d55f00fb38999c0c8d0c20f11bde99f43570b228f3457efab3fcaa49`

**No remaining reproduced accounting implementation blocker within this review scope.** This is not full release approval: final source changes require recheck; complete six-scenario causal witnesses, numerical diagnostics, aggregate compatibility checks and publication remain separate gates owned by the parent task. No empirical human-trait or institutional superiority claims follow from this review.

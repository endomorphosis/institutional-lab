# Proposed infrastructure-only recovery amendment (not GO)

Original scientific freeze: `1ba3e21e14b6cc7c1afe276e92ad60254ce19c317e73598fb7a1207fb4180946`.
The executor disappeared at the environment transition around 22:41–22:42 UTC.
The original output has 172 logical admissions, 171 completed planning branches,
one admitted branch with all 12 tick rows but no endpoint/payoff/completion,
zero heldout transitions and no planning commitment. All 74 frozen hashes and
Python/platform runtime still match. No outcome-directed decision is involved.

Preserve original results, consumed marker and source byte-for-byte, with the
independent audit's 1,214-file seal. No ordinary runner restart. Supplementary
recovery harness and authorization are separate from the original freeze.

1. Reconstruct both warmup live objects using the exact frozen tick-zero factory
   and 12 deterministic warmup transitions each, in separate replay directories.
   Verify frozen initial states, every original warmup tick row and full endpoint
   state/RNG hashes. This preserves the original runtime's alias identities;
   merely decoding `typed()` values would not establish those alias semantics.
2. Create a new logical result directory. Reference exactly the 171 sealed
   completed original branch directories; copy their original logical admission
   receipts, including the one existing admission for interrupted branch #172.
   Verify references resolve to the sealed originals; never overwrite originals.
3. Replay only `planning/joint_s17002_favorable_p3/r1_b1_honest` into the new
   directory with a separate supplementary attempt receipt. Reconstruct its
   initial RNG/config/actions from the original freeze. Every one of its 12
   retained tick rows must equal the original before adopting the completed
   replay. Any mismatch stops and quarantines, not retries.
4. Continue exactly the remaining 260 never-admitted logical branches under the
   original registry, menu, sources, objectives and streams. No duplicate logical
   admission. Source and amendment integrity checks precede every admission.
5. Only after all 216 planning branches are complete, compute the same frozen
   summary selection and publish one global planning commitment. Then run the
   original 216 heldout branches. No heldout-guided changes or omission of cases.
6. Independently audit all logical branches, original seals, replay comparisons,
   receipt objectives, initialization/endpoint/RNG and exact total compute.

Budget accounting: 432 logical branches / 5,184 branch ticks, original warmups
24 ticks, supplementary interrupted-branch replay 12 ticks, supplementary warmup
replays 24 ticks. Planned physical total 5,208 becomes 5,244, explicitly +36.
The interrupted first attempt remains retained and counted, not erased.

No execution or main-context replay is authorized by this proposal. Require a
new root GO binding reviewed recovery code, incident/seal and this amendment.

Portability guard: project paths derive from the recovery code location, source
bindings use project-relative paths, and retained-result symlinks are relative.
The full 1,214-file original seal and original consumed-marker evidence are
bundled inside recovery/audit_sources. Absolute paths retained in manifests are
historical provenance only, not the basis for locating relocated evidence.
An absent or empty original results directory cannot pass the exact inventory
comparison. The initial unconsumed recovery freeze was superseded before any
model transitions to incorporate this packaging guard.

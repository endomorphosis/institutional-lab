# Independent v0.12 recruitment pre-outcome review

Scope is only the isolated `institutional_lab_v12` copy. Historical engine methods, experiment protocols, original v0.11 completed attempt, and accounting-corrected replay remain untouched by this audit.

## Evidence

- `tests/test_recruitment_audit.py`: nine independent tests covering full instance state/all RNG stream parity and observer purity, source-level one-expression mechanism isolation, birth funding despite free bonds, endowment transfer conservation, unique inherited-copy and two-parent counting, repeated/late observer rejection, and cohort event/censor clocks.
- Combined recruitment tests include finite-reserve care fixtures, conservation, early-maturity starvation, endowment-versus-care activation, fixed-age versus maturity-conditioned denominators, and bounded design checks.
- `recruitment_independent_tests.txt` retains the latest combined test invocation output. These are controlled engineering fixtures, not substantive study outcomes.
- `docs/RECRUITMENT_INFERENCE_LIMITS.md` records interpretation boundaries before study execution.

## Audit findings

No confirmed physical-ledger or observer-neutrality defect in tested paths. Reserve 2 matches the legacy engine's entire instance state after excluding only the new explicit config field; observers do not call the mutating labor predicate. The source-parity test confirms that only the affordability expression differs in the copied pairing/birth method. Reserve 0 does not waive birth funding. Endowments and ongoing care conserve inventory rather than adding sinks. Child counts are distinct from two-parent offspring credit; each child contributes exactly one inherited source per reproductive locus.

Maturity crossing does not imply productive recruitment. The fixture with no juvenile provision crosses maturity alive and dies before any adult labor; the first-reproduction endpoint may occur on the maturity tick. End-of-tick deaths at a fixed target tick are counted as dead, not alive. Birth-based fixed-age follow-up includes children dying before maturity; the separately labeled maturity-conditioned denominator does not. Late cohorts are not imputed failures. Horizon-incomplete groups can contain known deaths, so their size must not be called a censoring count.

Founder first observed reproduction is not lifetime first reproduction. A founder left-truncation flag is necessary even if a reproduction is observed. Physiological capability, actual labor-gate passage, and positive extraction are distinct. Death causes can meet both hunger and age conditions and should retain both rather than claim a uniquely identified cause.

## Release conditions

Pre-outcome freeze must bind stable sources, all recruitment test sources, inference/model/protocol documents and passing test evidence. The runner must retain exact replay checks and full-state/RNG legacy parity, not public-report agreement alone. Any postfreeze amendments require retained superseded artifacts and explicit disclosure. No study result is endorsed by this pre-outcome review.

No political/ESS follow-on is authorized or supported here. Future such work requires a separately declared adequate baseline and matched challenges. Human-fit and neomonarchy-winner claims remain unsupported. This review does not relax or reinterpret the historical no-qualification result as a successful invasion study.

## Formal companion semantic review

The new `lean/RecruitmentAccounting.lean` and `docs/RECRUITMENT_FORMALIZATION.md` were reviewed for their relation to the runtime definitions. No semantic flaw was found: the five-state partition is endpoint-specific and assumes observed newborn maturation before or with recruitment; a death after an endpoint remains observed. The natural-number funding gap handles endowment above need by truncation, and the post-bond-debit affordability equivalence requires feasible payment. Ledger identities require physically feasible stocks. Reserve monotonicity is local only and parental credit arithmetic is not inherited-locus accounting. Proof compilation remains separate evidence from this semantic review and runtime tests; no formal refinement of Python is claimed.

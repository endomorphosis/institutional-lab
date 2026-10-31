# Independent post-run v0.12 audit

## Verdict

PASS within the declared synthetic mechanism scope. No unresolved physical ledger, cohort counting, censoring, contrast, or replay-identity defect found. This does not validate human calibration, a persistent baseline, an institutional winner, or ESS.

## Verifier correction independently reproduced

On abundant/11/reserve2/maturity2 seed12007 at120 ticks, the original JSON-roundtrip check was logically equal but canonically unequal because integer dictionary keys became strings, changing sorted key order. Native deepcopy produced exact legacy complete-report equality (`b96839c6a0d1e083026cafd8e4cdaa3555fab7f786ea0d9016e6ee015fe32ebc`) and complete instance/all-RNG equality (`cf187a9df1885d5394247de9a19dee4ebbb6babb47015d37abdcfef6d3bda9eb`). The source report retained its new config field unmodified.

The archived source diff contains only the deepcopy import/use in the checker and its integer-key regression test. Engine, observer, protocol, conditions, seeds and horizon did not change. The original completed384-world attempt and original source archive remain retained in `validation/v12_recruitment_original_checker_attempt`. The corrected384-world replay is the same evidence, not another independent sample. This correction is separate from the retained v0.11 accounting-correction disclosure.

## Independent all-world checks

`audit_recruitment_outputs.py` checked both attempts and established:

- all384 complete loaded rows identical, therefore every recorded complete-report/state/cohort hash identical;
- food and mineral conservation, every reproductive-locus allele ledger, and phenotype census;
- birth and survivor census, endowment and care totals, exactly two parent birth credits, and exactly one sampled source per child/locus;
- birth-to-maturity clock, exclusion of crossing-tick deaths, actual-work and adult-survival timing, net-output ≤ gross-output ≤ attempted-action ticks;
- adequately-fed surviving adult ticks ≤ adult surviving ticks;
- endpoint observation/competing-death/right-censor classifications for fully observed newborns;
- fixed-age birth+maturity+1/+3/+6 denominators including pre-maturity deaths, separately conditioned maturation denominators, exact endpoint-day deaths and null empty rates;
- all48 condition means and every matched-seed main-effect/interaction contrast;
- every frozen source archive member against its recorded SHA256, and every corrected artifact manifest entry against byte length/SHA256;
- all three prescribed exact replays and all three complete legacy state/RNG boundary checks present and successful.

Machine-readable evidence: `recruitment_corrected_independent_output_audit.json`. Independent checker diagnosis: `checker_correction_independent.json`. Scripts and this review are new post-run audit artifacts; they do not replace frozen pre-outcome test evidence.

## Interpretation review

The corrected results retain4 descriptive gate passes among384 worlds, all abundant; all256 constrained/scarce worlds are extinct at120. Lowering the reserve and extending maturity therefore did not rescue either limited-resource ecology in this design. Abundant pass counts are not a predeclared successful profile selection or institutional invasion result. The120-tick diagnostic must not be relabeled as the historical72-tick selection screen.

`docs/RECRUITMENT_RESULTS.md` appropriately distinguishes the historical sample, initial completed verifier-failed attempt, corrected same-world replay, and future studies. Its fertility/investment and maturity caveats remain necessary: investment bundles endowment with care, and maturity also changes founder ages and adult reproductive exposure. First reproduction is offspring-person incidence, not number of births or locus fitness. Pooled child survival fractions are descriptive, not independent-child significance tests. No political/ESS assay is licensed by these results.

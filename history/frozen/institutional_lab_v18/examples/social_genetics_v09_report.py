import gzip, hashlib, json
from pathlib import Path
from statistics import mean
# Post-run presentation only: consumes frozen summaries, never reruns or retunes models.
root=Path(__file__).resolve().parents[1]
out=root/'examples'
expression=json.loads((out/'social_genetics_v09_expression_summary.json').read_text())
intro=json.loads((out/'social_genetics_v09_introductions_summary.json').read_text())
controlled=json.loads((out/'social_genetics_v09_controlled.json').read_text())
manifest=json.loads((out/'social_genetics_v09_artifacts.json').read_text())
freeze=json.loads((out/'social_genetics_v09_design.json').read_text())
assert expression['world_runs']==288 and intro['world_runs']==576
assert expression['horizon']==intro['horizon']==60
assert expression['independent_seeds']==intro['independent_seeds']==8
assert expression['provenance']==intro['provenance']==freeze['provenance']==manifest['provenance']

def fmt(v):
    if v is None: return 'undefined'
    return ('0' if abs(v) < .0005 else f'{v:.3f}'.rstrip('0').rstrip('.'))
def ci(row):
    center=fmt(row['mean_difference']); interval=row['approximate_t95']
    return center + (' ['+', '.join(fmt(x) for x in interval)+']' if interval is not None else ' [no interval]')
def lookup(report,e,t,metric):
    return next(r for r in report['paired_comparisons'] if r['environment']==e and r['treatment']==t and r['metric']==metric)

lines=['# v0.9 source-frozen pilot results','',
'## What these results mean','',
'This is a finite-horizon synthetic experiment with invented loci, not evidence about human genes, ethnic behavior, or the best real-world political institution. The expression contrasts identify the **whole new-channel intervention**, not a uniquely genetic share of every observed action. The reciprocal rare-vs-neutral contrasts isolate one specified inherited allele intervention on its matched resident background. No winner-directed retuning or post-hoc seed/horizon extension was performed.','',
'Biological outcomes (births, survival, maturation, transmitted origin copies), cultural outcomes (learned norms and attitudes), and institutional copying are different. Resource transfers alone are not reproductive fitness. None of the tables certifies an ESS or comprehensive resistance to all possible mutants.','',
'## Main findings','',
'- No off-baseline contrast on the six prespecified expression-panel biological/resource outcomes has an unadjusted interval excluding zero. This small pilot does not resolve a broad benefit or harm; it does not establish equivalence.',
'- One other prespecified expression contrast has an unadjusted nonzero interval: constrained `both − state_only` gives +3 founder matured parenthood events [1.075, 4.925], without a resolved final-population difference. This isolated result among many comparisons is not a broad ranking and has no multiplicity adjustment.',
'- No primary rare-vs-neutral contrast for exploitation or resistance excludes zero in either direction. Both gains and losses remain plausible in the wider intervals; this is not evidence that the inherited variants are equivalent or stable.',
'- Every scarce main-study world is extinct by tick 60. Its zero final-population contrast means shared collapse, not success or harmlessness.',
'- The added mechanisms do activate: 2,196 paid personal-defense purchases, 2,970 units of state help, and 2,238 units of additional state extraction across the expression panel. These are realized channel totals, not isolated genetic causal increments.',
'- Matching nonhelpers receive the same cue-triggered aid probability as matching helpers; recombination creates marker/help mismatches. Neither result establishes invasion success or long-run stability.',
'',
'## Frozen execution and validation','',
f"- Freeze: `{freeze['frozen_utc']}`; Python `{freeze['python_version']}`.",
f"- Combined source/protocol/tests SHA256: `{freeze['provenance']['combined_sha256']}`.",
f"- Main runs: {expression['world_runs']} expression + {intro['world_runs']} introduction = {expression['world_runs']+intro['world_runs']}; 8 independent seeds, 3 ecologies, 3 cyclic assignments, 60 ticks.",
f"- Controlled inheritance: {controlled['dynamic_world_runs']} additional expression-off worlds; {controlled['fixed_dyad_conditions']} fixed-dyad conditions, 128 keyed cue observations each (not biological replications).",
'- Food and every new-locus census independently close in every retained world; pre-intervention physical, old/new genetic, identity and political state matching checks pass.',
f"- Largest new-locus selection identity residual: {max(expression['accounting_checks']['selection_max_absolute_residual'],intro['accounting_checks']['selection_max_absolute_residual']):.3g}.",
'- Disabled individual/state action counters are exactly zero in their predeclared off-channel controls. Births/deaths/inheritance still occur in the no-expression control.',
'- Both predeclared final-seed, rotation-2 replays match the complete compact record and full-report SHA256 exactly.',
'- Event/full-report hashes use engine-side Python structures before JSON serialization. PID-indexed maps have integer keys; independent rehashing of parsed JSON restores those schema-known numeric keys rather than lexically sorting them. Deterministic replay also verifies the original hashes.',
'- Main-world raw history is compact gzip JSONL. Every world has ledgers, aggregate new events, hashes and replay inputs; seed 0/rotation 0 in every condition retains complete new-trait/new-behavior/new-political-field audits. Legacy all-world political histories are intentionally not retained.',
'','## Expression effects','',
'Entries are treatment minus matched baseline, averaged over rotations inside each seed, then over eight seeds. Brackets are unadjusted approximate 95% t intervals for model seed variation; displayed values are rounded to three decimals and full precision remains in JSON. `off` means only new v0.9 expression off; v0.8 mechanisms remain. These tables include all predeclared contrasts, not only favorable or nonzero ones.','',
'| Ecology | Contrast | Population | Births | Matured offspring | Deaths | Nutrition fraction | Founder matured parenthood |',
'|---|---|---:|---:|---:|---:|---:|---:|']
# Same treatment appears with multiple baselines: use explicit key.
metrics=('population','births','offspring_matured','deaths','nutrition_fraction','founder_direct_matured_offspring')
pairs=(('individual_only','no_expression'),('state_only','no_expression'),('both','no_expression'),('both','individual_only'),('both','state_only'))
for ecology in ('abundant','constrained','scarce'):
 for treatment,baseline in pairs:
  rows=[next(r for r in expression['paired_comparisons'] if r['environment']==ecology and r['treatment']==treatment and r['baseline']==baseline and r['metric']==metric) for metric in metrics]
  lines.append('| '+ecology+' | '+treatment+' − '+baseline+' | '+' | '.join(ci(r) for r in rows)+' |')
lines += ['','The factorial interaction `both - individual - state + off`, all secondary outcomes, missing-seed counts, and initial-regime intent-to-treat contrasts are in the machine-readable summary. They are not additional independent trials.','','## Reciprocal allele introductions','',
'Final founder survival is mechanically zero at this horizon because the model maximum age is 12; a zero survival contrast must not be read as evidence of equal lifetime survival. Offspring, maturation and living transmitted-copy paths are the informative biological endpoints here.', '',
'Each row compares a single rare variant with the neutral same-locus origin marker on the same resident background, with mutation disabled. The focal introduction is balanced over physical sites and initial regimes; initial frequency is 1/36 globally and 1/6 locally. An origin marker follows the sampled parental source at that locus, not generic genealogy or all copies of the same allele.','',
'| Ecology | Rare variant (vs own neutral) | Final origin mass | Origin mass-time | Origin offspring | Origin matured offspring | Origin survival | World population |',
'|---|---|---:|---:|---:|---:|---:|---:|']
intro_metrics=('introduction_final_mass','introduction_mass_time','introduction_origin_offspring','introduction_origin_matured_offspring','introduction_origin_alive','population')
for ecology in ('abundant','constrained','scarce'):
 for trait in ('exploitation','resistance'):
  for direction in ('high','low'):
   treatment=f'rare_{direction}_{trait}'
   lines.append('| '+ecology+' | '+direction+' '+trait+' | '+' | '.join(ci(lookup(intro,ecology,treatment,m)) for m in intro_metrics)+' |')
lines += ['','Complete local population, origin mass and frequency paths are retained. As a descriptive audit (not another primary contrast), final local frequency is defined in 105/192 abundant and 63/192 constrained introduction worlds, and 0/192 scarce worlds; local extinction leaves it undefined. Every observed origin copy stays in its initial group in these blocked-migration worlds. A lack of global fixation therefore cannot be interpreted as failed invasion across accessible groups; the rare transient global-fixation observations result from other groups disappearing, not colonization. Local denominator changes and absolute origin mass must be examined together.', '',
'Exact-zero origin loss, whole-world extinction, fixation and finite-horizon right censoring are distinct outcomes. Empty-population frequencies are undefined. The raw complete origin trajectories and summary fate contrasts are retained; a 60-tick origin-count difference is not long-run fixation probability or an ESS proof.','',
'### Origin fates (treatment minus neutral)','',
'| Ecology | Variant | Loss | World-extinction fate | Fixation | Right-censored |',
'|---|---|---:|---:|---:|---:|']
for ecology in ('abundant','constrained','scarce'):
 for trait in ('exploitation','resistance'):
  for direction in ('high','low'):
   treatment=f'rare_{direction}_{trait}'
   lines.append('| '+ecology+' | '+direction+' '+trait+' | '+' | '.join(ci(lookup(intro,ecology,treatment,'introduction_fate_'+f)) for f in ('loss','world_extinction','fixation','right_censored'))+' |')
lines += ['','## Controlled marker/recognition/help mechanisms','',
'The marker has two matching colors, not an ethnic identity or on/off biological type. A matching nonhelper (false beard) receives exactly the same help probability as an otherwise identical matching helper. Actors cannot inspect the recipient’s hidden helping allele. The fixed-dyad probe measures probability, not executed aid or fitness.','',
'| Recognition error | Matching-color analytic aid probability | Different-color analytic aid probability | Matching-color keyed-observation mean | Different-color keyed-observation mean |',
'|---:|---:|---:|---:|---:|']
for error in (0.,.25,.5):
 groups=[[r for r in controlled['dyads'] if r['error']==error and r['target_marker']==marker and r['target_help']==1] for marker in (1,0)]
 values=[mean(r['analytic_expected_aid_probability'] for r in g) for g in groups]+[mean(r['mean_aid_probability'] for r in g) for g in groups]
 lines.append('| '+fmt(error)+' | '+' | '.join(fmt(v) for v in values)+' |')
lines += ['','At error .5 the *analytic* matching advantage vanishes; finite keyed observations need not equal the expectation exactly. These observation keys are not biological replicates.','',
'| Inheritance mode | Births | New-locus mutations | Marker/help mismatch births | Marker/help different-parent-source births |',
'|---|---:|---:|---:|---:|']
for mode in ('linked','unlinked'):
 rows=[r for r in controlled['inheritance'] if r['linkage']==mode]
 lines.append('| '+mode+' | '+' | '.join(str(sum(r[k] for r in rows)) for k in ('births','mutations','marker_help_mismatches','marker_help_different_sources'))+' |')
lines += ['','The inheritance assay deliberately starts every founder with an engineered marker/recognition/help haplotype 000 or 111, alternating by founder ID. It is not a sample of naturally evolved populations. The controlled linked bundle has recombination zero; the unlinked comparison uses .5 at each interval. Both have expression off and mutation zero. Within each seed their demographic paths agree, so this is an inheritance-mechanics comparison, not evidence of a fitness advantage. The main linked worlds instead retain the frozen default .02 recombination. Independent recombination can separate marker, recognition and helping; linkage is not a guarantee against false beards.','',
'## Culture and interpretation','',
'Final cultural attitudes and political grievance/resistance-norm means, horizontal copy counts, and institutional adoption are separately retained. New inherited resistance changes stipulated marginal protection/contest benefits conditional on observed harm; it does not erase learned grievance or supply cost-free immunity. Its individual actions pay for defense; state participation retains its costs, sanctions and failure risk.','',
'Founder genotype aggregates use **pre-intervention/background genotype**. Even the edited focal founder remains in its original background class in that descriptive table. They are not post-intervention genotype effects; the paired rare-vs-neutral/origin comparisons support the tested direction.', '',
'Social action counters are **all realized actions while that channel is enabled**, not isolated genetic increments. Only paired treatment contrasts support statements about the modeled intervention. Selection bookkeeping separates survival, reproduction, transmission sampling and mutation, but these exact identities are accounting decompositions, not empirical causal estimates. Sums cover only defined nonempty-population transitions; they are not universal per-generation selection coefficients, and extinction does not create a zero-valued frequency.','',
'The pilot has only eight seed blocks, a single horizon, a blocked-exit main setting, and no multiple-testing adjustment. Wide or zero-crossing intervals remain inconclusive; no extra worlds were added to resolve them. No empirical human or ethnic inference is justified.','',
'## Artifacts','',
'| File | Bytes | SHA256 |','|---|---:|---|']
for name,data in manifest['artifacts'].items():
 lines.append(f"| `{name}` | {data['bytes']} | `{data['sha256']}` |")
lines += ['',f"Total listed study artifact size: **{sum(data['bytes'] for data in manifest['artifacts'].values()):,} bytes**. Each raw compressed part is below 30 MB. The progress log and this report are additional small files.",'',
'Run the frozen module command from [the protocol](SOCIAL_GENETICS_EXPERIMENTS.md) into a fresh output directory to reproduce; an existing freeze is never silently replaced. See [formalization](SOCIAL_GENETICS_FORMALIZATION.md) and [inference limits](SOCIAL_GENETICS_INFERENCE_LIMITS.md) for assumption boundaries.']
culture_table = ['### Planned secondary cultural/institutional outcomes', '',
'`both − no_expression` uses the same paired seed design. Final norm/attitude means require complete surviving rotation outcomes: constrained uses only 4 paired seed blocks (4 missing), scarce has none (8 missing). Cumulative copy/adoption counts retain all 8 seeds, including extinct worlds. These are culture/institution outcomes of the full intervention, not biological fitness or isolated effects of the learning rate.', '',
'| Ecology | Learned resistance-norm mean | Ingroup-help attitude mean | Horizontal attitude copies | Institutional adoptions |',
'|---|---:|---:|---:|---:|']
for ecology in ('abundant', 'constrained', 'scarce'):
    keys = ('political_culture.resistance_norm.mean', 'culture.ingroup_help.mean_attitude',
            'coevolution.cultural_copies', 'institutional_adoptions')
    rows = [next(r for r in expression['paired_comparisons'] if r['environment']==ecology
                 and r['treatment']=='both' and r['baseline']=='no_expression' and r['metric']==key)
            for key in keys]
    culture_table.append('| ' + ecology + ' | ' + ' | '.join(ci(r) for r in rows) + ' |')
culture_table.append('')
index = lines.index('## Culture and interpretation') + 2
lines[index:index] = culture_table
(root/'docs/SOCIAL_GENETICS_RESULTS.md').write_text('\n'.join(lines)+'\n')
print(root/'docs/SOCIAL_GENETICS_RESULTS.md')

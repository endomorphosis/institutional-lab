"""Generate descriptive report only; does not modify frozen model/protocol."""
from pathlib import Path
from collections import Counter, defaultdict
from statistics import mean
import gzip,json

ROOT=Path(__file__).resolve().parents[1]
EX=ROOT/'examples';DOC=ROOT/'docs'
PANELS=('individual','kin','roles','bundles','institutions','resources')
PREFIX='reproductive_ecology_v010_'

def read(name):return json.loads((EX/(PREFIX+name+'.json')).read_text())
def number(x):return 'undefined' if x is None else str(round(x,4))
def interval(row):
    ci=row['approximate_t95']
    return ('undefined' if ci is None else '['+', '.join(number(x) for x in ci)+']')
def sign(row):
    ci=row['approximate_t95']
    return 'undefined' if ci is None else 'positive' if ci[0]>0 else 'negative' if ci[1]<0 else 'unresolved'
def table(headers,rows):
    return ['| '+' | '.join(headers)+' |','| '+' | '.join(['---']*len(headers))+' |']+['| '+' | '.join(map(str,r))+' |' for r in rows]+['']

def main():
    freeze=read('design');manifest=read('artifacts')
    summaries={p:read(p+'_summary') for p in PANELS}
    raw={}
    for p in PANELS:
        rows=[]
        for item in summaries[p]['raw_artifacts']:
            with gzip.open(EX/item['filename'],'rt') as f:rows.extend(map(json.loads,f))
        raw[p]=rows
    allrows=[r for rows in raw.values() for r in rows]
    lines=['# v0.10 reproductive and resource-strategy results','',
        '## What was tested','',
        f"The source-frozen pilot completed **{len(allrows):,} worlds**, with a 12-tick resident burn-in and 36-tick follow-up. "
        'It tests hypothetical inherited strategies, not identified human genes or ethnic types. '
        'The finite population, finite horizon, changing mineral stocks and limited mutant menu do not establish an ABM ESS.', '',
        f"Freeze UTC: `{freeze['frozen_utc']}`. Scientific source bundle: `{freeze['provenance']['combined_sha256']}`.", '',
        'Individual assays have eight independent seeds; kin, complementary-role, combination, institutional and assumption suites have four. '
        'Three rotations/sites are averaged within each seed. Confidence intervals are unadjusted descriptive simulation intervals. '
        'All planned comparisons, including undefined and opposite-direction outcomes, are retained.', '']
    lines+=table(['Suite','Worlds','Introduced','No eligible focal adult','Not an introduction'],
        [[p,len(raw[p]),sum(r['introduction_status']=='introduced' for r in raw[p]),
          sum(r['introduction_status']=='not_introduced_no_eligible_adult' for r in raw[p]),
          sum(r['introduction_status']=='not_applicable' for r in raw[p])] for p in PANELS])
    origin_tests=[r for p in ('individual','kin','roles','bundles') for r in summaries[p]['paired_comparisons'] if r['metric']=='origin_final_mass']
    lines+=['## Main findings','',
        f"Across {len(origin_tests)} planned final-origin contrasts, {sum(sign(r)=='undefined' for r in origin_tests)} were undefined and {sum(sign(r)=='unresolved' for r in origin_tests)} had intervals including zero. This does not establish neutrality or evolutionary stability.",'',
        'The strongest broad failure was loss of a viable resident population under the constrained and scarce settings. '
        'Abundant-world outcomes were sensitive to renewable regeneration, mineral availability and the cost of maintaining bonds. '
        'These are conditional properties of the model, not estimates of human reproductive strategies.','']
    lines+=['## Resident failure and exposure','',
        'A resident world that has already lost its eligible adults cannot supply a rare-mutant assay. '
        'Those runs remain in the results as non-exposure, never mutant defeat. '
        'Living adults do not prove a stationary or reproductively replacing population. '
        'The table also flags introduced runs with no matured offspring during burn-in.', '']
    rows=[]
    for p in PANELS:
        for env in ('abundant','constrained','scarce'):
            selected=[r for r in raw[p] if r['cell']['environment']==env]
            exposed=[r for r in selected if r['introduction_status']=='introduced']
            rows.append([p,env,len(exposed),len(selected),sum(r['pre_intervention_viability']['matured']==0 for r in exposed),
                         sum(r['metrics']['world_extinct'] for r in selected),number(mean(r['metrics']['population'] for r in selected))])
    lines+=table(['Suite','Ecology','Exposed','All worlds','Exposed: no burn-in maturation','Extinct at horizon','Mean final population'],rows)
    lines+=['## Strategy invasion contrasts','',
        'The following tables use complete three-rotation seed blocks. A missing rotation makes that seed undefined for the metric. '
        'The JSON summaries separately retain exposure-conditioned comparisons and their denominators; those are a different estimand. '
        'A zero interval caused by loss/extinction is a floor, not proof of neutrality or ESS. '
        'A positive finite-horizon origin contrast is conditional evidence about the intervention, not an asymptotic growth rate.', '']
    for p in ('individual','kin','roles','bundles'):
        lines += [f'### {p}', '']
        if p=='kin':lines+=['Clusters contain living adult parents, children and shared-parent siblings, not ethnic or spatial groups. They do not fission or reproduce as groups.','']
        if p=='roles':lines+=['Opposite abstract reproductive roles are required; only role 0 has the modeled birth interval. Role-conditioned contrasts are retained separately and have small, variable exposure.','']
        if p=='bundles':lines+=['The origin outcome is the intersection of two independently transmitted origins. Temporary loss of the joint combination can reverse by recombination; irreversible loss requires a marginal origin to vanish. Marginal paths and joint phenotype frequencies are retained.','']
        selected=[r for r in summaries[p]['paired_comparisons'] if r['metric']=='origin_final_mass']
        lines+=table(['Rare strategy / resident ecology','Origin mass difference','95% interval','Defined seeds','Interpretation'],
            [[r['condition_id'],number(r['mean_difference']),interval(r),r['seed_blocks'],sign(r)] for r in selected])
    lines+=['## Institutional persistence','',
        'A single institution is replaced in a world assigned uniformly to a regime at initialization. Endogenous constitutional changes can make the burn-in background nonuniform before intervention. This is a matched finite one-of-three experiment, '
        'not a guaranteed homogeneous-resident or rare genetic invasion. The primary metric counts occupied sites retaining both the introduced origin label and its rule. '
        'Origin labels alone can survive constitutional changes. The raw number of sites using the named challenger starts at different '
        'levels for neutral and challenger worlds, so it is descriptive only and excluded from paired contrasts.', '']
    burn_audit=json.loads((ROOT/'validation/v10_institution_burnin_audit.json').read_text())
    lines += [f"Validation reconstructed all {burn_audit['unique_preintervention_replays']} distinct institutional burn-in worlds and matched all {burn_audit['counts']['worlds']} retained pre-intervention hashes. The assigned initial rule remained uniform at intervention in {sum(r['remains_uniform_initial_regime'] for r in burn_audit['states'])}/{burn_audit['unique_preintervention_replays']} prefix worlds. The frozen protocol's uniform-resident wording was therefore not realized in every run; the results are labeled by initial assignment. In {burn_audit['counts']['neutral_arms_that_restore_changed_regime']} introduced neutral arms, the intervention actively restored the initial rule. Such contrasts compare forced challenger assignment against forced initial-rule restoration rather than leaving the evolved status quo unchanged.",'']
    selected=[r for r in summaries['institutions']['paired_comparisons'] if r['metric']=='institution_origin_rule_occupied_sites']
    lines+=table(['Challenger / resident ecology','Occupied-origin-rule difference','95% interval','Defined seeds','Interpretation'],
        [[r['condition_id'],number(r['mean_difference']),interval(r),r['seed_blocks'],sign(r)] for r in selected])
    lines+=['## Resource and mating assumptions','',
        'These profiles vary regeneration, initial mineral availability, care, selectivity, planning, bond costs and exit. '
        'Short planning retains voluntary stewardship restraint; permissive status retains richer-partner ranking. They do not repeat every rare-mutant contrast under every assumption. Cheap exit changes migration in a mixed-regime '
        'world; it is not a complete test of neocameralist ownership and exit theory. '
        'Symmetric strict upward preferences can make mutual acceptance impossible by construction; that compatibility result is not a universal human claim.', '']
    selected=[r for r in summaries['resources']['paired_comparisons'] if r['metric']=='population_time_post']
    lines+=table(['Profile / ecology','Post-burn population-time difference','95% interval','Defined seeds'],
        [[r['condition_id'],number(r['mean_difference']),interval(r),r['seed_blocks']] for r in selected])
    activation=Counter()
    for p in PANELS:activation.update(summaries[p]['activation'])
    lines+=['## Mechanism activation and exact accounting','',
        'All retained worlds passed independent-from-status arithmetic checks of food/biomass, minerals/capital retirement, and the five new locus ledgers. '
        'The final release also includes the separate audit report; accounting correctness is not empirical model validation.', '']
    lines+=table(['New mechanism counter','Across all worlds'],[[k,number(v)] for k,v in sorted(activation.items())])
    lines += [f"Public reserve enforcement was weakly exposed: {activation['reproductive.reserve_authorizations']:,} authorizations and {activation['reproductive.reserve_enforced_actions']:,} enforced harvest actions across all worlds. Public capital investment was active, but these runs do not broadly test the effectiveness of reserve enforcement.",'']
    positive=[r for r in allrows if r['mineral_ledger']['initial']>0]
    lines += [f"Initially positive mineral stocks were fully exhausted in {sum(r['metrics']['mineral_depleted_from_positive'] for r in positive):,}/{len(positive):,} worlds. "
              'Mineral-free controls start at zero and are not counted as extraction-induced depletion.', '']
    cluster=[r for r in raw['kin'] if r['introduction_status']=='introduced']
    if cluster:lines += [f"Exposed pedigree-cluster sizes ranged from {min(len(r['cluster']) for r in cluster)} to {max(len(r['cluster']) for r in cluster)} adults "
                        f"(mean {mean(len(r['cluster']) for r in cluster):.3f}); perturbations are not uniformly 1/6 of a population.",'']
    lines+=['## Exact conditional ESS statements','',
        'The separate two-strategy game uses exact rational payoffs and the classical two-condition ESS criterion. '
        'All 625 integer matrices over [-2,2], both ordered residents (1,250 cases), pass exact small-mutant-share checks. '
        'Coordination has two pure ESS, anti-coordination has an interior ESS, and exact neutrality is not strict ESS.', '',
        'For the hypothetical resource-restraint game, restraint is ESS exactly when **b + p > c + g**, for nonnegative sanction and enforcement costs. '
        'Here b is the ecological reproductive-value benefit, p the sanction on an overharvester, c the restraint cost, and g the private overharvest gain. '
        'Equality fails the second ESS condition in this game. These are conditional Lean-checked game statements, not estimated ABM payoffs.', '']
    games=read('exact_games')['resource_games']
    lines+=table(['Resource game','Parameters u,b,c,g,p,k','Pure ESS [restraint,overharvest]','Classification'],
        [[name,','.join(map(str,g['parameters'].values())),str(g['pure_ess']),g['classification']] for name,g in games.items()])
    lines+=['## What remains unresolved','',
        '- Finite mineral economies generally change over time. Renewable-only worlds still need an established stationary distribution before asymptotic invasion analysis.',
        '- Eight/four independent seeds and a restricted mutant menu cannot rule out untested strategies, coalitions or long-run reversals.',
        '- Single-locus and two selected two-locus challenges do not exhaust the 32 possible five-locus profiles or arbitrary reaction norms.',
        '- Kin relatedness is a recorded short pedigree, not a complete genetic relatedness matrix. Group fission, multi-generation inclusive fitness and reproductive-value weighting remain absent.',
        '- Status is observed current food. Symmetric and two-role mating are bounded hypotheses, not calibrated human mate choice, gestation, legal marriage or sex differences.',
        '- Institutions are implemented franchise procedures. Residual ownership, enforcement, migration, war and policy learning remain simplified; no general neo-monarchy verdict follows.',
        '- Matured parenthood can include offspring conceived before intervention. The separate origin paths are the genetic transmission measure.', '',
        '## Reproduction and retained evidence','',
        f"All {len(manifest['replays'])} prespecified exact full-report/compact-row replays passed. "
        'Every raw shard has at most 128 worlds and is checksummed. Detailed new-layer histories are retained for seed 0 / rotation 0 in every condition; '
        'bulky legacy histories are regenerated from source and seed rather than retained for every world.', '',
        'Run the frozen module into a new output directory; it refuses to overwrite a design freeze:', '',
        '`python -m institutional_lab.reproductive_ecology_experiments --workers 4 --output-dir /tmp/v010-reproduction`','',
        'See `reproductive_ecology_v010_design.json`, all six suite summaries and raw shards, `reproductive_ecology_v010_artifacts.json`, '
        '`REPRODUCTIVE_ECOLOGY_RESULTS_TABLES.md`, and the independent validation artifacts.','']
    (DOC/'REPRODUCTIVE_ECOLOGY_RESULTS.md').write_text('\n'.join(lines))
    alltable=['# All v0.10 planned primary contrasts','',
        'Unadjusted descriptive intervals; undefined entries and zero floors are retained.','']
    for p in PANELS:
        alltable += [f'## {p}','']
        alltable+=table(['Condition','Metric','Difference','95% interval','Defined seeds','Missing seeds'],
            [[r['condition_id'],r['metric'],number(r['mean_difference']),interval(r),r['seed_blocks'],r['missing_seed_blocks']]
             for r in summaries[p]['paired_comparisons'] if r['primary']])
    (DOC/'REPRODUCTIVE_ECOLOGY_RESULTS_TABLES.md').write_text('\n'.join(alltable))
    print(json.dumps(dict(worlds=len(allrows),contrasts=sum(len(s['paired_comparisons']) for s in summaries.values()),
        primary_contrasts=sum(sum(r['primary'] for r in s['paired_comparisons']) for s in summaries.values()),
        introduced=sum(r['introduction_status']=='introduced' for r in allrows),
        no_eligible=sum(r['introduction_status']=='not_introduced_no_eligible_adult' for r in allrows),
        report_bytes=(DOC/'REPRODUCTIVE_ECOLOGY_RESULTS.md').stat().st_size)))

if __name__=='__main__':main()

"""Results-only report; does not change the frozen selection or model."""
from collections import Counter,defaultdict
import gzip,json,hashlib
from pathlib import Path
from statistics import mean
ROOT=Path(__file__).resolve().parents[1]
EX=ROOT/'examples';PREFIX='viable_invasion_v011_'
def read(name):return json.loads((EX/(PREFIX+name)).read_text())
def rows(panel):
 out=[]
 for p in sorted(EX.glob(PREFIX+panel+'_part*.jsonl.gz')):
  with gzip.open(p,'rt') as f:out.extend(map(json.loads,f))
 return out
freeze=read('diagnostic_design.json');summary=read('diagnostic_summary.json');second=read('challenge_design.json');manifest=read('artifacts.json')
data=rows('diagnostics');selected=summary['selection']['selected']
lines=['# v0.11 viability and clean-control results','',
 '## Scope and provenance','',
 f'The corrected analysis contains **{len(data)} distinct diagnostic worlds**, each72 ticks. Profiles were not fitted to human data. The fixed grid varies bond cost, maximum lifespan, a bundled conflict/resistance/social-expression ablation, three resource environments and all four fertility–care resident vectors. Four discovery seeds are used in each cell.', '',
 f'Corrected source bundle: `{freeze["provenance"]["combined_sha256"]}`. Corrected replay freeze: `{freeze["frozen_utc"]}`.', '',
 'The first attempt completed before an intended engineering stop took effect. A terminal-log check exposed its selection result after two correction requests: include treaty escrow in total edible inventory and match held-out burn-in to the72-tick diagnostic age. The entire initial attempt and its exact frozen sources are retained. This is a **disclosed accounting correction/replay, not an untouched preregistration or a second independent sample**. No diagnostic physical parameters, seeds, profiles or selection order were changed. The audit compares all original and corrected complete engine/state hashes.', '',
 '## Fixed selection outcome','',
 '| Ecology | Selected profile |', '| --- | --- |']
for environment,profile in selected.items():lines.append(f'| {environment} | {profile or "None"} |')
lines+=['',f'The held-out design contains **{second["world_runs"]} worlds**. A profile needed at least3 of4 gate passes for at least one resident vector. The first eligible profile in a fixed order would be selected. All other results remain visible. If no profile qualifies, no held-out mutation or institutional outcome is invented.', '',
 'The four-strategy mutation menu and true status-quo institutional controls are implemented and unit-tested. An unexecuted guarded assay is not evidence of their long-run outcomes. The diagnostics test homogeneous resident vectors, not their invasion by challengers.', '',
 '## Resident profiles','',
 '00=lower fertility/lower care;01=lower fertility/higher care;10=higher fertility/lower care;11=higher fertility/higher care. These are hypothetical independent strategy settings, not human genetic classes. Maximum-age24 is an explicit modeling alternative, not a measured lifespan.', '',
 '| Ecology / profile | Gate passes00 |01 |10 |11 | Eligible |', '| --- | ---: | ---: | ---: | ---: | --- |']
for r in summary['selection']['pass_rates']:
 c=r['passes_by_resident'];lines.append(f'| {r["environment"]}/{r["profile_id"]} | {c["00"]}/4 | {c["01"]}/4 | {c["10"]}/4 | {c["11"]}/4 | {r["eligible"]} |')
passed=[r for r in data if r['gate']['passed']]
if passed:
 lines+=['','Passing worlds are reported as diagnostics, not selected winners:']
 for row in passed:
  lines.append(f'- {row["condition_id"]}, seed{row["seed"]}: final population{row["metrics"]["population"]}, site populations{row["history"][-1]["site_populations"]}. A pooled-world gate can pass while a site is extinct; this is not evidence that every government or society survived.')
lines+=['','## Failure map','','Gate components are conjunctive. Failure counts overlap and must not be added as separate worlds. The screen is deliberately finite and operational, not a stationarity test. Passing still permits some population decline and does not establish stability of every society.','',
 '| Ecology | Worlds | Passed | Extinct at72 | Mean final population | Founders alive at72 |','| --- | ---: | ---: | ---: | ---: | ---: |']
for e in ('abundant','constrained','scarce'):
 subset=[r for r in data if r['environment']==e]
 lines.append(f'| {e} | {len(subset)} | {sum(r["gate"]["passed"] for r in subset)} | {sum(r["metrics"]["world_extinct"] for r in subset)} | {mean(r["metrics"]["population"] for r in subset):.3f} | {sum(r["history"][-1]["founder_survivors"] for r in subset)} |')
lines+=['','| Gate failure | Abundant | Constrained | Scarce |','| --- | ---: | ---: | ---: |']
failures=sorted({key for r in data for key in r['gate']['failure_reasons']})
for key in failures:lines.append('| '+key+' | '+' | '.join(str(sum(key in r['gate']['failure_reasons'] for r in data if r['environment']==e)) for e in ('abundant','constrained','scarce'))+' |')
lines+=['','## What the budget diagnosis means','',
 'A baseline cooperative harvest of4 pays1 unit of effort, leaving3 units. Adult maintenance2 plus one bond endpoint cost1 leaves no private margin for reproduction or dependent care absent transfers or other income. This is a budget identity under stated actions, not proof that every cooperator must fail. Care transfers and newborn endowments move food rather than create an additional system-wide sink.', '',
 'The constrained maximum regrowth20 per group is smaller than a six-adult fully fed budget of12 maintenance +6 positive-harvest effort +6 bond endpoints =24, even before birth costs. Scarce maximum regrowth5 is below six-adult maintenance12 alone. Population, actions, food transfers and unmet need can change, so these are conditional starting-budget infeasibilities, not universal extinction theorems.', '',
 'The new screen therefore checks recent adult replacement and population retention after founders age out, positive occupied-group stock, nondepleting24-tick occupied-group biomass, nondepleting available food in occupied societies, and nondepleting total edible inventory including escrow. Empty-group regrowth, abandoned treasuries and escrow release cannot alone turn a deficient active economy into a passing case.', '',
 '## Interpretation','',
 'A no-pass result means none of this finite menu met the declared robustness threshold. It does **not** show that no viable human society or evolutionary strategy exists, nor that the gate is a proven necessary condition for biological persistence. It also does not disprove all parameter choices of the simulator. No post-result relaxation or additional parameter search was used to manufacture a passing baseline.', '',
 'Inherited-origin ancestry is distinct from actual phenotype. Single-bit challenges use their changed-locus origin; two-bit challenges retain both marginal origins and their intersection. Actual00/01/10/11 phenotype counts are recorded separately. Recombination can preserve or reassemble a strategy after loss of a particular joint ancestry tag.', '',
 'Institutional controls now leave actual evolved rules untouched, with only behavior-neutral lineage tagging. Named-rule treatments record the actual incumbent; installing an already-incumbent rule is a no-change control, not a novel invasion. The old forced-restoration confound is removed from the new API, but implementation tests alone are not empirical evidence that a government is ESS.', '',
 'Even testing all four pure vectors would not exhaust continuous strategies, conditional policies or all mixed-mutant coalitions. The separate Lean companion proves conditional bookkeeping/control/feasibility statements and demonstrates why pure-mutant tie tests can miss mixed invaders. No full-simulator ESS follows.', '',
 '## Reproducibility','',
 f'The corrected manifest retains {len(manifest["artifacts"])} artifacts and {len(manifest["replays"])} prescribed exact replays. All diagnostic raw rows retain full configuration, histories, gates, physical/genetic ledgers, complete-report/state hashes and event-stream hashes. The seed100 subset retains complete new-layer events. Omitted legacy histories require replay.', '',
 'Run `python -m institutional_lab.viable_invasion_experiments --output-dir /tmp/viability-reproduction --workers4` with a fresh output directory (write `--workers 4` as two arguments). The original completed-but-superseded attempt is not pooled as additional independent evidence.']
# Keep normal executable command formatting.
lines=[s.replace('--workers4','--workers 4').replace(' (write `--workers 4` as two arguments)','') for s in lines]
# Full condition-level failure map, not only attractive or statistically resolved cells.
keys=sorted({key for r in data for key in r['gate']['checks']})
groups=defaultdict(list)
for row in data:groups[(row['environment'],row['profile_id'],row['resident'])].append(row)
tables=['# Complete v0.11 diagnostic failure tables','',
 'Four discovery seeds per condition. Failure counts overlap. These are diagnostic descriptions, not a parameter-optimization score. All raw72-tick histories are retained.', '',
 '| Ecology/profile/resident | Passes | Mean final population | '+ ' | '.join(keys)+' |',
 '| --- | ---: | ---: | '+' | '.join('---:' for _ in keys)+' |']
for key,group in sorted(groups.items()):
 tables.append('| '+ '/'.join(key)+' | '+str(sum(r['gate']['passed'] for r in group))+'/4 | '+f"{mean(r['metrics']['population'] for r in group):.2f}"+' | '+' | '.join(str(sum(not r['gate']['checks'][k] for r in group)) for k in keys)+' |')
tables+=['','## Site-specific trajectories','',
 'Each sequence is the mean across the same four seeds at ticks0→24→48→72. These summaries do not replace complete per-world histories or imply an extinct site was viable. Biomass sums the site’s groups; available food is treasury plus living personal stores and excludes escrow, which has its own total-food gate.','',
 '| Ecology/profile/resident | Site | Population0→24→48→72 | Biomass0→24→48→72 | Available food0→24→48→72 |',
 '| --- | ---: | --- | --- | --- |']
for key,group in sorted(groups.items()):
 for site in range(3):
  populations=[];biomasses=[];food=[]
  for tick in (0,24,48,72):
   snaps=[next(h for h in r['history'] if h['tick']==tick) for r in group]
   populations.append(mean(h['site_populations'][site] for h in snaps))
   biomasses.append(mean(sum(b for b,si in zip(h['biomass'],h['group_societies']) if si==site) for h in snaps))
   food.append(mean(h['food_by_society'][site] for h in snaps))
  fmt=lambda seq:'→'.join(f'{v:.2f}' for v in seq)
  tables.append('| '+ '/'.join(key)+f' | {site} | '+fmt(populations)+' | '+fmt(biomasses)+' | '+fmt(food)+' |')
(ROOT/'docs/VIABLE_INVASION_FAILURE_TABLES.md').write_text('\n'.join(tables)+'\n')
lines+=['','See [complete condition-level failures and site trajectories](VIABLE_INVASION_FAILURE_TABLES.md). Failure counts overlap; no cell is hidden because it fails.']
(ROOT/'docs/VIABLE_INVASION_RESULTS.md').write_text('\n'.join(lines)+'\n')
print(json.dumps(dict(worlds=len(data),selected=selected,heldout_worlds=second['world_runs'],report=str(ROOT/'docs/VIABLE_INVASION_RESULTS.md'))))

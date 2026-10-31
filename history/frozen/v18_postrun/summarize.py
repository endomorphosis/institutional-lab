"""Read-only frozen result summary. No transition, optimizer or policy selection."""
import gzip,json,hashlib,os
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
ROOT=Path(__file__).resolve().parent.parent
RESULT=ROOT/'institutional_lab_v18/validation/v18_assay/results_recovery2'
with gzip.open(RESULT/'analysis.json.gz','rt') as f:analysis=json.load(f)
assert (RESULT/'EXECUTION_COMPLETE.json').exists() and not (RESULT/'STOP.json').exists()
fields=('heldout_owner_unilateral_gain','heldout_manager_unilateral_gain','heldout_owner_anticipation_gain')
summary=dict(independent_audit_status='PASS for declared bounded assay',independent_audit_seal='186d1a9c066e94c90cf9b1a39cdc0a32e5d7b95a2b02c85bee9d3baa9bd94f08',unique_literal_profiles=396,unique_primary_comparison_pairs_per_stage=11,scope=analysis['scope'],logical_branches=432,logical_branch_ticks=5184,original_warmup_ticks=24,verification_replay_ticks=72,total_physical_ticks=5280,
             final_analysis_sha256=hashlib.sha256((RESULT/'analysis.json.gz').read_bytes()).hexdigest(),counts={},rows=[])
def bid(a):return f'r{a[0]}_b{int(a[1])}_{a[2]}'
for field in fields:
    values=[F(row[field]) for row in analysis['rows']]
    summary['counts'][field]=dict(Counter('positive' if v>0 else 'negative' if v<0 else 'zero' for v in values))
for row in analysis['rows']:
    s=row['planning_selection'];table=row['tables']['heldout'];base=table[bid(s['baseline'])];mgr=table[bid(s['manager_unilateral'])];own=table[bid(s['owner_unilateral'])]
    summary['rows'].append(dict(context=row['context'],selection=s,**{field:row[field] for field in fields},
      baseline_exposure=base['exposure'],selected_manager_exposure=mgr['exposure'],selected_owner_exposure=own['exposure'],
      selected_manager_contract_gain=str(F(mgr['manager_contract'])-F(base['manager_contract']))))
(ROOT/'v18_postrun/SUMMARY.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
lines=['# v18 completed bounded assay — result summary','',
'Execution completed successfully and the independent audit passed for the declared bounded assay. Audit seal: 186d1a9c066e94c90cf9b1a39cdc0a32e5d7b95a2b02c85bee9d3baa9bd94f08. No model rerun or policy reselection was used for this summary.','',
'## Heldout paired gains of planning-selected choices','',
'| Comparison | Positive | Zero | Negative |','|---|---:|---:|---:|']
for field,label in zip(fields,('Owner unilateral (manager fixed)','Manager unilateral (owner fixed)','Owner anticipation (not unilateral Nash)')):
    c=summary['counts'][field];lines.append(f"| {label} | {c.get('positive',0)} | {c.get('zero',0)} | {c.get('negative',0)} |")
lines += ['', 'Twelve contexts share two seeds and paired streams; exact grouping yields 396 unique literal profiles among 432 branches and 11 unique baseline/primary-comparison pairs per stage; these counts are not independent sample proportions or estimates of expected sign. The focal baseline is the original-person adaptation of v17, not its legacy office-level baseline. Rivals retain their committed legacy policies.', '',
'## Specific findings','',
'- The owner-selected paid restriction appeared in two contexts. It was actually funded for all 12 heldout ticks in both, yet the owner comparison lost in both (exact gain −225603044016503/10240000000000). The two context labels are one exact physical-policy comparison repeated (17001/p3,p5), not two independent replications. This loss under one synthetic one-food/one-worker enforcement technology is not a general impossibility result.',
'- Manager-only changes improved actual original-person financial flows in six contexts and tied in six. Two positive cases switched first-tick diversion to honesty: contract-only pay fell by 1 while total actual financial gain was 2308499/3200000. Four switched honesty to first-tick diversion. The objective genuinely distinguishes contractual pay from total received financial stake.',
'- Two baseline/selected-manager contexts had no funded original-person diversion opportunity. They must not be counted as deterrence or incentive compatibility. Other ties may have exposure but do not establish robustness.',
'- All original managers died by the horizon endpoint and no endogenous original-person reappointment occurred. Controlled development tests establish reappointment semantics only. Actual personal financing and migration debits are zero in the main trajectories; nonzero debit handling is verified by development tests, not by these main outcomes.',
'- In 17002/p3,p5 the first-only scheduled tick is unfunded despite later opportunities: zero scheduled diversion there is not deterrence. Repeated diversion reaches a later opportunity but is not selected.',
'- Across all 108 heldout restriction-on/off matched pairs, the ex-post owner difference is positive in 1, zero in 23 and negative in 84. The sole positive closure was not planning-selected. These are descriptive realized differences, not validated expected gains or a pure exit-effect decomposition.',
'- Owner anticipation changes the manager response jointly with owner instruments; it is expressly not a unilateral Nash deviation or coalition-value objective.', '',
'## Exact context table','',
'Action format: rebate, paid restriction, original-person schedule. Gains are rounded only in this display; exact rationals remain in SUMMARY.json and frozen analysis.', '',
'| Context | Owner choice | Manager choice | Owner gain | Manager gain | Anticipation gain |','|---|---|---|---:|---:|---:|']
for row in summary['rows']:
    s=row['selection'];vals=[float(F(row[k])) for k in fields]
    lines.append(f"| {row['context']['id']} | {s['owner_unilateral']} | {s['manager_unilateral']} | {vals[0]:.6f} | {vals[1]:.6f} | {vals[2]:.6f} |")
lines += ['', '## Execution and provenance','',
'432 logical branches × 12 ticks = 5,184 branch ticks; original warmups add 24. Two independently approved infrastructure recoveries each required 24 warmup-verification ticks and one 12-tick interrupted-branch replay, adding 72 verification ticks. Total physical compute: 5,280 ticks. The two interrupted first attempts and all prior outputs remain sealed, not erased; replays are not new samples.',
'Both recoveries matched every retained replay row; warmup endpoints matched exactly. The second recovery copied and pinned the already-established planning commitment byte-for-byte (SHA256 050bcfb0cbe5b9d248fdb7fa02dc43191595a2a06f5370825004acabef813d1d) and never recomputed selection.',
'Complete source/input bindings, all per-tick ledgers, typed endpoints/RNG, initial states, admission/replay records, and exact financial/welfare/migration outcomes are retained for the whole matrix. Relative links preserve the original/recovery evidence chain.', '',
'## Limits','',
'This is a finite-menu, finite-horizon conditional local incentive assay in previously observed favorable contexts. It does not identify expected-value signs, unrestricted Nash equilibrium, evolutionary stability/ESS, institutional fitness/transmission, real enforcement feasibility, or normative constitutional rankings. Endpoint survival is finite-horizon censoring, not indefinite stability. Empirical companion aggregates are not calibration of this simulator.']
(ROOT/'v18_postrun/SUMMARY.md').write_text('\n'.join(lines)+'\n')
roots=['institutional_lab_v18/validation/v18_assay/results','institutional_lab_v18/validation/v18_assay/results_recovery','institutional_lab_v18/validation/v18_assay/results_recovery2']
index=dict(schema='v18-complete-artifacts-v1',scope='All logical files, dereferencing retained relative links; duplicate referenced bytes are intentional, not extra samples.',roots={})
for name in roots:
    root=ROOT/name;files={};links={}
    for directory,dirs,names in os.walk(root,followlinks=True):
        for n in dirs+names:
            p=Path(directory)/n
            if p.is_symlink():links[str(p.relative_to(root))]=os.readlink(p)
        for n in names:
            p=Path(directory)/n;files[str(p.relative_to(root))]=dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
    index['roots'][name]=dict(files=files,links=links)
p=ROOT/'v18_postrun/ARTIFACT_INDEX.json';p.write_text(json.dumps(index,indent=2,sort_keys=True)+'\n')
(ROOT/'v18_postrun/ARTIFACT_INDEX.sha256').write_text(hashlib.sha256(p.read_bytes()).hexdigest()+'  ARTIFACT_INDEX.json\n')
print(json.dumps(dict(counts=summary['counts'],indexed_files={k:len(v['files']) for k,v in index['roots'].items()}),indent=2))

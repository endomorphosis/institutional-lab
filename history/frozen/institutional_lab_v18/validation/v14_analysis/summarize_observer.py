import json,gzip,collections,statistics,argparse
from pathlib import Path
ANALYSIS_DIR=Path(__file__).resolve().parent
parser=argparse.ArgumentParser(description="Summarize retained read-only observer replays.")
parser.add_argument("--input-dir",type=Path,default=ANALYSIS_DIR)
parser.add_argument("--output-dir",type=Path,default=ANALYSIS_DIR)
args=parser.parse_args()
output=args.output_dir.resolve();output.mkdir(parents=True,exist_ok=True)
rows=[json.loads(x) for x in gzip.open(args.input_dir/'observer_replays.jsonl.gz','rt')]
assert len(rows)==432
summary={}
for env in ['abundant','constrained','scarce','all']:
 rr=[r for r in rows if env=='all' or r['environment']==env];ss=[s for r in rr for s in r['observations'] if s['tick']>0];live=[s for s in ss if s['population']]
 summary[env]=dict(worlds=len(rr),deaths_by_cause=dict(sum((collections.Counter(r['deaths_by_cause']) for r in rr),collections.Counter())),born_worked=sum(r['born_worked'] for r in rr),born_reproduced=sum(r['born_reproduced'] for r in rr),hunger2_person_endpoints=sum(s['hunger2'] for s in ss),hunger2_food_short_person_endpoints=sum(s['hungry_food_short'] for s in ss),hunger2_person_endpoints_with_same_site_other_surplus=sum(s['hunger2_with_others_surplus'] for s in ss),worlds_with_hunger2_and_same_site_surplus=sum(any(s['hunger2_with_others_surplus'] for s in r['observations'][1:]) for r in rr),mean_tick_gini=statistics.mean(s['food_gini'] for s in live if s['food_gini'] is not None),mean_tick_top20_food_share=statistics.mean(s['top20_food_share'] for s in live if s['top20_food_share'] is not None),extinct_worlds_food_remains=sum(r['observations'][-1]['total_food']>0 for r in rr),last_living_food_sum=sum(r['observations'][-2]['total_food'] for r in rr))
json.dump(summary,open(output/'observer_summary.json','w'),indent=2)
print(json.dumps(summary,indent=2))

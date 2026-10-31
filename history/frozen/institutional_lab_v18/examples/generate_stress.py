"""Reproduce all v0.4 prespecified stress panels, retaining run-level outputs."""
import argparse
import json
from pathlib import Path
import sys
import time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from institutional_lab.stress_experiments import (run_factorial,run_allele_challenges,
    run_institution_challenges,run_viability_controls)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--workers',type=int,default=4)
    parser.add_argument('--seeds',type=int,default=30)
    parser.add_argument('--allele-seeds',type=int,default=36)
    parser.add_argument('--horizon',type=int,default=30)
    parser.add_argument('--panel',choices=('all','factorial','alleles','institutions','viability'),default='all')
    args=parser.parse_args()
    if min(args.workers,args.seeds,args.allele_seeds,args.horizon)<1:parser.error('arguments must be positive')
    panels=(('factorial',run_factorial,args.seeds),('alleles',run_allele_challenges,args.allele_seeds),
            ('institutions',run_institution_challenges,args.seeds),('viability',run_viability_controls,args.seeds))
    output=Path(__file__).resolve().parent
    for name,fn,seeds in panels:
        if args.panel not in ('all',name):continue
        start=time.monotonic()
        report=fn(seeds=seeds,horizon=args.horizon,workers=args.workers)
        path=output/f'stress_v04_{name}.json'
        path.write_text(json.dumps(report,separators=(',',':'))+'\n')
        summary={k:v for k,v in report.items() if k not in ('runs','seed_blocks')}
        (output/f'stress_v04_{name}_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
        print(json.dumps({'panel':name,'world_runs':report['world_runs'],'seconds':time.monotonic()-start,
                          'bytes':path.stat().st_size}),flush=True)

if __name__=='__main__':main()

"""Prospective exact finite design; no evaluation state transitions here."""
SEEDS=(17001,17002)
PROBABILITY=.65
WARMUP=12
EVALUATION_HORIZON=12
PLANNING_HORIZONS=(12,24)
STREAMS=(0,1)
REBATES=(0,1,2)
FIRST_ACTIONS=(False,True)
BRANCH_TICKS=15840
WARMUP_TICKS=24
CONDITIONS={
    'favorable':dict(exit_enabled=True,audit_effective=True,global_birth_ceiling=72,movement_fee_per_adult=0),
    'blocked_exit':dict(exit_enabled=False,audit_effective=True,global_birth_ceiling=72,movement_fee_per_adult=0),
    'ineffective_audit':dict(exit_enabled=True,audit_effective=False,global_birth_ceiling=72,movement_fee_per_adult=0),
    'natural_capacity':dict(exit_enabled=True,audit_effective=True,global_birth_ceiling=None,movement_fee_per_adult=0),
    'fee1':dict(exit_enabled=True,audit_effective=True,global_birth_ceiling=72,movement_fee_per_adult=1),
}

def contexts():
    return [dict(id=f's{seed}_{condition}_g{site}',seed=seed,condition=condition,site=site)
            for seed in SEEDS for condition in CONDITIONS for site in range(3)]

def branches(context):
    entries=[]
    for horizon in PLANNING_HORIZONS:
        for stream in STREAMS:
            for rebate in REBATES:
                for divert in FIRST_ACTIONS:
                    entries.append(dict(id=f'plan_h{horizon}_s{stream}_r{rebate}_d{int(divert)}',kind='planning',horizon=horizon,stream=stream,rebate=rebate,divert=divert))
    for rebate in REBATES:
        for divert in FIRST_ACTIONS:
            entries.append(dict(id=f'eval_h12_r{rebate}_d{int(divert)}',kind='evaluation',horizon=12,stream=None,rebate=rebate,divert=divert))
    return entries

from itertools import permutations
PERMUTATIONS=tuple(permutations(('owner','resident','slot0')))
def joint_cells():
    return [dict(id=f'joint_s{seed}_{condition}_p{index}',seed=seed,condition=condition,permutation=list(roles),horizon=12)
            for seed in SEEDS for condition in CONDITIONS for index,roles in enumerate(PERMUTATIONS)]

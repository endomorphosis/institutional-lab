"""Read-only simultaneous food-access diagnostic, NOT a modeled intervention.

Existing personal food remains assigned; donors retain two food units. Bank and
private surplus are assumed accessible within each society solely for this
counterfactual. Allocate smallest deficits first then pid, maximizing complete
meals among hunger>=2 people. Each food unit is spent at most once. Timing,
consent and logistics are NOT established by this bound.
"""
def simultaneous_food_access(world):
    records=[]
    for si,society in enumerate(world.societies):
        people=[p for p in world.living() if p.society==si]
        pool=society['bank']+sum(max(0,p.food-2) for p in people)
        remaining=pool
        needy=sorted((p for p in people if p.hunger>=2 and p.food<2),key=lambda p:(2-p.food,p.pid))
        allocations=[]
        for p in needy:
            grant=min(remaining,2-p.food);remaining-=grant
            allocations.append(dict(pid=p.pid,deficit=2-p.food,grant=grant,complete=grant==2-p.food))
        records.append(dict(society=si,available=pool,spent=pool-remaining,remaining=remaining,
                            needy=len(needy),full_meals=sum(x['complete'] for x in allocations),allocations=allocations))
    return records

if __name__=='__main__':
    from types import SimpleNamespace as N
    people=[N(pid=0,society=0,food=0,hunger=2),N(pid=1,society=0,food=0,hunger=2),N(pid=2,society=0,food=4,hunger=0)]
    world=N(societies=[{'bank':0}],living=lambda:people)
    row=simultaneous_food_access(world)[0]
    if row['full_meals']!=1 or row['spent']!=2 or people[2].food!=4:raise RuntimeError('double-count or mutation')
    print('PASS: two needy people sharing two units fund one complete meal, not two; world unchanged.')

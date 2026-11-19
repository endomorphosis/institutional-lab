"""Certified integer admission matching and signed owner-loss frontiers."""
from copy import deepcopy


def _inputs(residents,capacities):
    if not isinstance(residents,(list,tuple)) or len(residents)>64 or not isinstance(capacities,dict) or not 1<=len(capacities)<=8:
        raise ValueError('At most64 residents and1..8 destinations required')
    def name(x):return type(x) is str and 1<=len(x)<=64
    if any(not name(k) or type(v) is not int or not 0<=v<=64 for k,v in capacities.items()):
        raise ValueError('Destination names and integer capacities0..64 required')
    rows=[];seen=set()
    for r in residents:
        if not isinstance(r,dict) or set(r)!= {'id','loss','destinations'}:raise ValueError('Resident fields required')
        if not name(r['id']) or r['id'] in seen or type(r['loss']) is not int or abs(r['loss'])>10**9:
            raise ValueError('Unique resident IDs and bounded signed integer losses required')
        ds=r['destinations']
        if not isinstance(ds,(list,tuple)) or any(type(d) is not str or d not in capacities for d in ds) or len(set(ds))!=len(ds):
            raise ValueError('Unique known feasible destinations required')
        seen.add(r['id']);rows.append(dict(id=r['id'],loss=r['loss'],destinations=sorted(ds)))
    return sorted(rows,key=lambda r:r['id']),dict(sorted(capacities.items()))


def _network(rows,capacities,sign):
    nodes=[['source']]+[['resident',r['id']] for r in rows]+[['destination',d] for d in capacities]+[['sink']]
    source=0;sink=len(nodes)-1;dest={d:1+len(rows)+i for i,d in enumerate(capacities)};arcs=[]
    for i,r in enumerate(rows,1):
        arcs.append((source,i,1,sign*r['loss']))
        for d in r['destinations']:arcs.append((i,dest[d],1,0))
    for d,c in capacities.items():arcs.append((dest[d],sink,c,0))
    return nodes,arcs,source,sink


def _residual(arcs,flow):
    result=[]
    for i,((u,v,cap,cost),f) in enumerate(zip(arcs,flow)):
        if f<cap:result.append((u,v,cap-f,cost,i,1))
        if f:result.append((v,u,f,-cost,i,-1))
    return result


def _potentials(n,residual):
    # Super-source zero arcs to all nodes: detects any negative residual cycle.
    distance=[0]*n
    for _ in range(n-1):
        changed=False
        for u,v,_,cost,_,_ in residual:
            if distance[v]>distance[u]+cost:distance[v]=distance[u]+cost;changed=True
        if not changed:break
    if any(distance[v]>distance[u]+cost for u,v,_,cost,_,_ in residual):
        raise ArithmeticError('Negative residual cycle')
    return distance


def _frontier(rows,capacities,sign):
    nodes,arcs,source,sink=_network(rows,capacities,sign);flow=[0]*len(arcs);frontier=[]
    while True:
        residual=_residual(arcs,flow);potentials=_potentials(len(nodes),residual)
        assignments=[dict(resident=nodes[u][1],destination=nodes[v][1]) for (u,v,_,_),f in zip(arcs,flow)
                     if f and nodes[u][0]=='resident' and nodes[v][0]=='destination']
        losses={r['id']:r['loss'] for r in rows}
        frontier.append(dict(count=len(assignments),loss=sum(losses[a['resident']] for a in assignments),
                             assignment=assignments,potentials=potentials))
        distances=[None]*len(nodes);distances[source]=0;previous={}
        for _ in range(len(nodes)-1):
            changed=False
            for edge in residual:
                u,v,_,cost,_,_=edge
                if distances[u] is not None and (distances[v] is None or distances[v]>distances[u]+cost):
                    distances[v]=distances[u]+cost;previous[v]=edge;changed=True
            if not changed:break
        if distances[sink] is None:
            reachable={source};changed=True
            while changed:
                changed=False
                for u,v,*_ in residual:
                    if u in reachable and v not in reachable:reachable.add(v);changed=True
            cut=sum(cap for u,v,cap,_ in arcs if u in reachable and v not in reachable)
            if cut!=len(assignments):raise ArithmeticError('Maximum cardinality cut mismatch')
            return nodes,frontier,dict(source_side=sorted(reachable),capacity=cut)
        v=sink;visited=set()
        while v!=source:
            if v in visited or v not in previous:raise ArithmeticError('Invalid augmenting path')
            visited.add(v);u,_,_,_,index,direction=previous[v];flow[index]+=direction;v=u


def analyze(residents,capacities):
    rows,capacities=_inputs(residents,capacities)
    nodes,lower,cut=_frontier(rows,capacities,1);_,upper,_=_frontier(rows,capacities,-1)
    if len(lower)!=len(upper):raise ArithmeticError('Cardinality mismatch')
    return dict(schema='institutional-lab/joint-exit-allocation/v1',residents=deepcopy(rows),capacities=capacities,
        nodes=nodes,maximum_exit_count=len(lower)-1,maximum_count_cut=cut,
        frontier=[dict(count=k,minimum=a,maximum=b) for k,(a,b) in enumerate(zip(lower,upper))],
        scope='Exact capacitated bipartite matching of supplied eligibility edges. Every resident uses at most one destination slot. '
              'Signed integer losses independent of destination; minimum/maximum over all assignments at each exact count. '
              'Maximum-cardinality admission is an extra behavioral rule, not implied by permission or work conservation. '
              'Edges, slots, incremental departure response and additive net losses are supplied assumptions, not inferred empirical facts.')


def _verify(residents,capacities,result):
    """Validate primal witnesses, cut and residual dual inequalities, without optimizing."""
    rows,caps=_inputs(residents,capacities);nodes,arcs,source,sink=_network(rows,caps,1)
    if result['nodes']!=nodes or result['residents']!=rows or result['capacities']!=caps:return False
    frontier=result['frontier'];maximum=result['maximum_exit_count']
    if type(maximum) is not int or not 0<=maximum<=len(rows) or len(frontier)!=maximum+1:return False
    losses={r['id']:r['loss'] for r in rows};allowed={r['id']:set(r['destinations']) for r in rows}
    for k,entry in enumerate(frontier):
        if type(entry['count']) is not int or entry['count']!=k:return False
        for label,sign in (('minimum',1),('maximum',-1)):
            witness=entry[label];assignments=witness['assignment'];chosen={}
            used={d:0 for d in caps}
            for a in assignments:
                r,d=a['resident'],a['destination']
                if r not in allowed or d not in allowed[r] or r in chosen:return False
                chosen[r]=d;used[d]+=1
            if type(witness['count']) is not int or type(witness['loss']) is not int or len(chosen)!=k or witness['count']!=k or any(used[d]>caps[d] for d in caps):return False
            if witness['loss']!=sum(losses[r] for r in chosen):return False
            potential=witness['potentials']
            if len(potential)!=len(nodes) or any(type(p) is not int or p.bit_length()>128 for p in potential):return False
            flow=[]
            for u,v,cap,cost in arcs:
                if u==source:f=int(nodes[v][1] in chosen)
                elif v==sink:f=used[nodes[u][1]]
                else:f=int(chosen.get(nodes[u][1])==nodes[v][1])
                flow.append(f)
            signed=[(u,v,c,sign*w) for u,v,c,w in arcs]
            if any(cost+potential[u]-potential[v]<0 for u,v,_,cost,_,_ in _residual(signed,flow)):return False
    side=result['maximum_count_cut']['source_side']
    if not isinstance(side,list) or len(set(side))!=len(side) or any(type(i) is not int or not 0<=i<len(nodes) for i in side):return False
    if source not in side or sink in side:return False
    cut=sum(c for u,v,c,_ in arcs if u in side and v not in side)
    return cut==maximum==result['maximum_count_cut']['capacity']


def verify(residents,capacities,result):
    """Reject malformed or invalid certificates without running the optimizer."""
    try:
        return _verify(residents,capacities,result)
    except (KeyError,TypeError,IndexError,ValueError):
        return False

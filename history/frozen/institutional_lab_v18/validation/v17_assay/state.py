"""Fail-closed typed state, process-independent planning RNG and exact clones."""
import gzip,hashlib,inspect,json,random,importlib
from collections import Counter,defaultdict
from collections.abc import Mapping
from copy import deepcopy
from dataclasses import fields,is_dataclass
from fractions import Fraction as F
from pathlib import Path
from types import FunctionType,MappingProxyType
from institutional_lab.circular_recruitment import exact_json
from institutional_lab.institutional_mechanisms import bank_first_controller,MechanismConfig,InstitutionalMechanismWorld
from institutional_lab.circular_resources import Recipe,ResourceTechnology,Equipment,ResourceState,ResourceOrder,ResourcePlan
from institutional_lab.circular_recruitment import CareAssignment,GovernanceAssignment,SitePlan,TickPlan
from institutional_lab.recruitment_ecology import RecruitmentConfig
from institutional_lab.claims_finance import ClaimBook,ClaimSlot
from institutional_lab.multilevel import Person
from institutional_lab.conflict import Identity
from institutional_lab.institutions import InstitutionalGenome
from validation.v16_headroom.common_fixture import neutral_headroom_controller
APPROVED_DATACLASSES=(Recipe,ResourceTechnology,Equipment,ResourceState,ResourceOrder,ResourcePlan,CareAssignment,GovernanceAssignment,SitePlan,TickPlan,RecruitmentConfig,ClaimBook,ClaimSlot,MechanismConfig,Person,Identity,InstitutionalGenome)
APPROVED_FUNCTIONS=(bank_first_controller,neutral_headroom_controller)
RNG_FIELDS=('rng','conflict_rng','strategic_rng','trait_rng','attitude_rng','resistance_rng','social_trait_rng','reproductive_rng','reproductive_trait_rng','reproductive_role_rng')
def require(ok, message):
    if not ok: raise RuntimeError(message)

def typed(x):
    """Injective typed JSON representation; unknown types fail rather than disappear."""
    name=lambda v:type(v).__module__+'.'+type(v).__qualname__
    if x is None or type(x) in (bool,int,str): return [name(x),x]
    if type(x) is float: return ['float',x.hex()]
    if type(x) is F: return ['Fraction',x.numerator,x.denominator]
    if type(x) is random.Random:
        return ['Random',typed(x.getstate()),typed(x.__dict__)]
    if isinstance(x,FunctionType):
        require(x in APPROVED_FUNCTIONS and not x.__closure__ and not x.__defaults__ and not x.__kwdefaults__ and not x.__dict__, 'unapproved or stateful controller')
        return ['function',x.__module__,x.__qualname__,hashlib.sha256(inspect.getsource(x).encode()).hexdigest()]
    if is_dataclass(x):
        require(type(x) in APPROVED_DATACLASSES,'unapproved dataclass exact type')
        extra=set(vars(x))-{f.name for f in fields(x)}
        require(not extra, 'dataclass has extra state: '+str(extra))
        return [name(x),[[f.name,typed(getattr(x,f.name))] for f in fields(x)]]
    if isinstance(x,Mapping):
        require(type(x) in (dict,MappingProxyType,Counter,defaultdict) and not getattr(x,'__dict__',{}), 'unsupported mapping state')
        rows=[[typed(k),typed(v)] for k,v in x.items()]
        # Preserve mapping iteration order: it can affect trajectories.
        result=[name(x),rows]
        if hasattr(x,'default_factory'):
            factory=x.default_factory
            require(factory in (None,int,list,set,dict), 'unknown defaultdict factory')
            result.append(None if factory is None else factory.__name__)
        return result
    if type(x) in (list,tuple): return [name(x),[typed(v) for v in x]]
    if type(x) in (set,frozenset): return [name(x),sorted([typed(v) for v in x],key=lambda v:json.dumps(v,sort_keys=True))]
    raise TypeError('unsupported state type '+name(x))

def canonical_json(x):
    """One JSON conversion, then one key walk; reject coercion collisions."""
    def keys(value):
        if isinstance(value,dict):
            result={}
            for key,item in value.items():
                require(type(key) in (str,int,bool) or key is None,'unsupported JSON map key')
                name=key if type(key) is str else 'true' if key is True else 'false' if key is False else 'null' if key is None else str(key)
                require(name not in result,'JSON key coercion collision')
                result[name]=keys(item)
            return result
        if isinstance(value,(tuple,list)):return [keys(v) for v in value]
        return value
    return keys(exact_json(x))

def digest(x):return hashlib.sha256(json.dumps(canonical_json(x),sort_keys=True,separators=(',',':')).encode()).hexdigest()
GLOBAL_MODULES=('circular_resources','multilevel','conflict','strategic','coevolution','resistance','social_genetics','reproductive_ecology','recruitment_ecology','circular_recruitment','evolution','claims_finance','household_migration','institutional_mechanisms')
def global_state():
    result={}
    for name in GLOBAL_MODULES:
        module=importlib.import_module('institutional_lab.'+name)
        # F aliases Fraction itself in the new mechanism module, not mutable config.
        values={k:v for k,v in vars(module).items() if k.isupper() and not(k=='F' and v is F)}
        result[name]=typed(values)
    for name in ('validation.v16_headroom.common_fixture','validation.v17_mechanisms.common_fixture','validation.v17_assay.design'):
        result[name]=typed({k:v for k,v in vars(importlib.import_module(name)).items() if k.isupper() and not(k=='F' and v is F)})
    return result

def state_hash(w):
    require(type(w) is InstitutionalMechanismWorld,'unapproved exact world type')
    return digest([typed(w.__dict__),global_state()])
def write_json(path,obj):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    if path.suffix=='.gz':
        with gzip.open(path,'wt') as f:json.dump(canonical_json(obj),f,separators=(',',':'))
    else:path.write_text(json.dumps(canonical_json(obj),indent=2,sort_keys=True)+'\n')
def checked_report(w):
    before=state_hash(w);result=w.report();require(state_hash(w)==before,'report mutates state/RNG/globals');return result

def discover_rng_paths(value,path=(),seen=None):
    """Find every stochastic generator without reading any generator state."""
    seen=set() if seen is None else seen
    if isinstance(value,random.Random):
        require(type(value) is random.Random and set(vars(value))<= {'gauss_next'},'unapproved Random subtype/extra state')
        return [path]
    if id(value) in seen:return []
    seen.add(id(value));found=[]
    if isinstance(value,Mapping):
        for k,v in value.items():
            found.extend(discover_rng_paths(k,path+('<key>',str(k)),seen))
            found.extend(discover_rng_paths(v,path+(str(k),),seen))
    elif isinstance(value,(tuple,list,set,frozenset)):
        for i,v in enumerate(value):found.extend(discover_rng_paths(v,path+(str(i),),seen))
    elif is_dataclass(value):
        require(type(value) in APPROVED_DATACLASSES,'unapproved dataclass exact type')
        for field in fields(value):found.extend(discover_rng_paths(getattr(value,field.name),path+(field.name,),seen))
    return found

def planning_seeds(state_seed,stream):
    require(type(stream) is int and stream in (0,1),'exactly two planning streams')
    # Independent of evaluation generator states, candidate, case, site and horizon.
    return {name:int(hashlib.sha256(f'v17-first-decision-planning-v1|{state_seed}|{stream}|{name}'.encode()).hexdigest(),16) for name in RNG_FIELDS}

def deep_immutable(value):
    if value is None or type(value) in (bool,int,str,float,F):return True
    if type(value) in (tuple,frozenset):return all(deep_immutable(v) for v in value)
    if type(value) is MappingProxyType:return all(deep_immutable(k) and deep_immutable(v) for k,v in value.items())
    if is_dataclass(value):
        return type(value) in APPROVED_DATACLASSES and value.__dataclass_params__.frozen and set(vars(value))=={f.name for f in fields(value)} and all(deep_immutable(getattr(value,f.name)) for f in fields(value))
    return False

def clone_world(w,seeds=None):
    require(type(w) is InstitutionalMechanismWorld,'unapproved exact world type')
    paths=discover_rng_paths(w.__dict__)
    require(sorted(paths)==sorted((name,) for name in RNG_FIELDS),'uncovered/missing stochastic generator')
    require(len({id(getattr(w,k)) for k in RNG_FIELDS})==len(RNG_FIELDS),'aliased stochastic generators')
    require(deep_immutable(w.technology),'technology is not deeply immutable')
    nonrandom={k:v for k,v in w.__dict__.items() if k not in RNG_FIELDS}
    typed(nonrandom) # fail closed before deepcopy can invoke unsupported object hooks
    memo={id(w.technology):w.technology}
    if seeds is not None:
        require(set(seeds)==set(RNG_FIELDS),'planning RNG coverage')
        # deepcopy sees only replacement RNG objects; it never copies evaluation RNG state.
        memo.update({id(getattr(w,k)):random.Random(seeds[k]) for k in RNG_FIELDS})
    result=type(w).__new__(type(w));result.__dict__=deepcopy(w.__dict__,memo)
    require(result.technology is w.technology,'immutable technology identity')
    if seeds is None:require(typed(result.__dict__)==typed(w.__dict__),'evaluation clone state mismatch')
    else:
        original={k:v for k,v in w.__dict__.items() if k not in RNG_FIELDS}
        copied={k:v for k,v in result.__dict__.items() if k not in RNG_FIELDS}
        require(typed(original)==typed(copied),'planning changed non-RNG physical/person state')
    require(all(getattr(result,k) is not getattr(w,k) for k in RNG_FIELDS),'shared RNG object')
    return result

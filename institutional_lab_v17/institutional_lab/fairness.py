"""Conditional cooperation: a transparent toy evolutionary game, not ethnographic data.

E cooperates by tag, F initially cooperates then excludes observed defectors,
D never cooperates. Tags are independent of strategies, observation never falsely
accuses cooperators, and leakage is the discounted fraction of pre-detection help.
All analytic calculations use Fractions. Finite-population dynamics use expected
payoffs (not individual sampled donation games) and Fermi pairwise imitation.
They are not the papers' spatial/clonal model or the resource/governance simulator.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
import math
import random
from typing import Sequence

STRATEGIES = ("E", "F", "D")
ALL_STRATEGIES = ("E", "F", "D", "H")


def _q(value) -> Fraction:
    if isinstance(value, bool):
        raise ValueError("boolean is not a numeric parameter")
    try:
        return value if isinstance(value, Fraction) else Fraction(str(value))
    except (ValueError, TypeError, ZeroDivisionError) as exc:
        raise ValueError("parameters must be finite rational numbers") from exc


def _integer(value, name, minimum=0):
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ValueError(f"{name} must be an integer >= {minimum}")
    return value


def _index(strategy):
    if strategy not in ALL_STRATEGIES:
        raise ValueError("strategy must be E, F, D, or H")
    return ALL_STRATEGIES.index(strategy)


@dataclass(frozen=True)
class Parameters:
    benefit: Fraction = Fraction(3)
    cost: Fraction = Fraction(1)
    same_tag: Fraction = Fraction(1, 2)
    monitoring: Fraction = Fraction(1, 10)
    leakage: Fraction = Fraction(1, 10)
    assortment: Fraction = Fraction(0)

    def __post_init__(self):
        for name in self.__dataclass_fields__:
            object.__setattr__(self, name, _q(getattr(self, name)))
        if not self.benefit > self.cost > 0:
            raise ValueError("benefit > cost > 0 is required")
        if self.monitoring < 0:
            raise ValueError("monitoring must be nonnegative")
        for name in ("same_tag", "leakage", "assortment"):
            if not 0 <= getattr(self, name) <= 1:
                raise ValueError(f"{name} must lie in [0,1]")

    def as_dict(self):
        return {name: str(getattr(self, name)) for name in self.__dataclass_fields__}


def payoff_matrix(p: Parameters):
    """A[row actor][column partner], normalized discounted donation payoffs."""
    b, c, s, k, l = p.benefit, p.cost, p.same_tag, p.monitoring, p.leakage
    v = b - c
    return ((s*v, s*v+(1-s)*l*b, -s*c),
            (s*v-(1-s)*l*c-k, v-k, -l*c-k),
            (s*b, l*b, Fraction(0)))


def full_payoff_matrix(p: Parameters):
    """Four-strategy robustness game, adding H: unconditional, no monitoring.

    H can invade an otherwise cooperative F population by saving monitoring
    cost. It remains exploitable by D/E. No universal fairness ESS is claimed.
    """
    A = payoff_matrix(p)
    b,c,s,k = p.benefit,p.cost,p.same_tag,p.monitoring
    v=b-c
    return (A[0]+(b-s*c,), A[1]+(v-k,), A[2]+(b,),
            (s*b-c,v,-c,v))


def full_effective_payoff_matrix(p: Parameters):
    A=full_payoff_matrix(p)
    a=p.assortment
    return tuple(tuple(a*A[i][i]+(1-a)*A[i][j] for j in range(4)) for i in range(4))


def effective_payoff_matrix(p: Parameters):
    """B_ij = a A_ii + (1-a) A_ij, infinite-population assortment closure.

    a>0 at arbitrarily low frequency presupposes access to a same-strategy
    partner, e.g. clustered entrants. It is NOT isolated-mutant random matching.
    Mixtures/ESS below are defined for this effective three-strategy game.
    """
    A = payoff_matrix(p)
    a = p.assortment
    return tuple(tuple(a*A[i][i]+(1-a)*A[i][j] for j in range(3)) for i in range(3))


def invasion_advantage(p: Parameters, mutant: str, resident: str):
    i, j = _index(mutant), _index(resident)
    B = full_effective_payoff_matrix(p)
    return B[i][j]-B[j][j]


def fairness_invasion_threshold(p: Parameters):
    """Exactly equal to F invading E advantage, not an empirical estimate."""
    s, a, b, c, l, k = (p.same_tag, p.assortment, p.benefit, p.cost,
                        p.leakage, p.monitoring)
    return (1-s)*(a*(b-c)-(1-a)*l*c)-k


def pure_ess(matrix: Sequence[Sequence], resident: str):
    """Full pure-ESS test including mixtures of first-order tied alternatives.

    In a three-strategy game ties leave at most a one-dimensional simplex.
    Minimize A[r,q]-A[q,q] exactly on that interval, including its interior
    quadratic minimum. A strictly positive minimum is required. This does not
    assert ESS against strategies absent from the supplied matrix.
    """
    if len(matrix) != 3 or any(len(row) != 3 for row in matrix):
        raise ValueError("a 3 by 3 matrix is required")
    A = tuple(tuple(_q(x) for x in row) for row in matrix)
    r = _index(resident)
    if r >= 3:
        raise ValueError("pure_ess checks only the E/F/D restricted game")
    rivals = [i for i in range(3) if i != r]
    margins = {STRATEGIES[i]: A[r][r]-A[i][r] for i in rivals}
    if any(v < 0 for v in margins.values()):
        return {"ess": False, "strict": False, "margins": margins,
                "reason": "profitable rare mutant", "tie_minimum": None}
    tied = [i for i in rivals if A[r][r] == A[i][r]]
    if not tied:
        return {"ess": True, "strict": True, "margins": margins,
                "reason": "strict resident advantage", "tie_minimum": None}
    if len(tied) == 1:
        i = tied[0]
        minimum = A[r][i]-A[i][i]
    else:
        i, j = tied
        # q=t e_i+(1-t)e_j; g(q)=constant+linear*t+quadratic*t*t.
        constant = A[r][j]-A[j][j]
        linear = A[r][i]-A[r][j]-A[i][j]-A[j][i]+2*A[j][j]
        quadratic = -A[i][i]+A[i][j]+A[j][i]-A[j][j]
        values = [constant, constant+linear+quadratic]
        if quadratic > 0:
            vertex = -linear/(2*quadratic)
            if 0 < vertex < 1:
                values.append(constant+linear*vertex+quadratic*vertex*vertex)
        minimum = min(values)
    return {"ess": minimum > 0, "strict": False, "margins": margins,
            "reason": "second ESS condition checked over all tied mixtures",
            "tie_minimum": minimum}


def analytic_report(p: Parameters):
    B = effective_payoff_matrix(p)
    return {"parameters": p.as_dict(), "base_matrix": payoff_matrix(p),
            "effective_matrix": B,
            "invasion_advantages": {m+"_into_"+r: invasion_advantage(p, m, r)
                                    for m in STRATEGIES for r in STRATEGIES if m != r},
            "pure_ess": {r: pure_ess(B, r) for r in STRATEGIES},
            "full_matrix_with_unconditional_H": full_payoff_matrix(p),
            "H_into_F_margin": invasion_advantage(p,"H","F"),
            "robustness_warning": "For positive monitoring cost H invades all-F; restricted E/F/D ESS is not full-game ESS",
            "scope": "effective three-strategy game; positive assortment assumes partners exist"}


def _pair(population, count, mutant, resident):
    _integer(population, "population", 2)
    _integer(count, "mutant_count", 1)
    if count >= population:
        raise ValueError("mutant_count must be below population")
    i, j = _index(mutant), _index(resident)
    if i == j:
        raise ValueError("mutant and resident must differ")
    return i, j


def finite_payoffs(p: Parameters, population: int, mutant_count: int,
                   mutant: str, resident: str):
    """Self-excluded expected payoffs with available-partner assortment.

    With probability a choose an actual same-strategy partner; otherwise choose
    uniformly from all N-1 other individuals. If either extant strategy is a
    singleton, a is zero for BOTH classes. This common fallback preserves
    reciprocal encounter rates and prevents fictitious same-type partners.
    Tags are analytically averaged via same_tag, not explicitly inherited here.
    """
    i, j = _pair(population, mutant_count, mutant, resident)
    A, a = full_payoff_matrix(p), p.assortment
    x, y, denominator = mutant_count, population-mutant_count, population-1
    mi = ((x-1)*A[i][i]+y*A[i][j])/denominator
    re = (x*A[j][i]+(y-1)*A[j][j])/denominator
    if x > 1 and y > 1:
        mi = a*A[i][i]+(1-a)*mi
        re = a*A[j][j]+(1-a)*re
    return mi, re


def _selection(beta):
    if isinstance(beta, bool):
        raise ValueError("selection intensity must be nonnegative and finite")
    try:
        result = float(beta)
    except (ValueError, TypeError, OverflowError) as exc:
        raise ValueError("selection intensity must be nonnegative and finite") from exc
    if not math.isfinite(result) or result < 0:
        raise ValueError("selection intensity must be nonnegative and finite")
    return result


def _payoff_delta(beta, difference):
    if beta == 0:
        return 0.0
    try:
        result = beta*float(difference)
    except (OverflowError, ValueError) as exc:
        raise ValueError("payoff/intensity exceeds numerical simulation range") from exc
    if not math.isfinite(result):
        raise ValueError("payoff/intensity exceeds numerical simulation range")
    return result


def _sigmoid(x):
    if x >= 0:
        return 1/(1+math.exp(-x))
    e = math.exp(x)
    return e/(1+e)


def transition_probabilities(p: Parameters, population: int, mutant_count: int,
                             mutant: str, resident: str, beta=1.0):
    """One attempted imitation update: ordered distinct learner/model agents.

    Adoption probability is logistic(beta*(model payoff-learner payoff)).
    No additive fitness shift is needed for negative payoffs. beta=0 is neutral.
    """
    beta = _selection(beta)
    mi, re = finite_payoffs(p, population, mutant_count, mutant, resident)
    delta = _payoff_delta(beta,mi-re)
    pair = mutant_count*(population-mutant_count)/(population*(population-1))
    up = pair*_sigmoid(delta)
    down = pair*_sigmoid(-delta)
    return up, down, 1-up-down


def exact_fixation_probability(p: Parameters, population: int, initial_mutants: int,
                               mutant: str, resident: str, beta=1.0):
    """Exact birth-death-chain formula, evaluated in floating point log space.

    'Exact' refers to the chain formula, not arbitrary-precision numeric output.
    Uses the same finite available-partner kernel as simulate_invasion.
    """
    _pair(population, initial_mutants, mutant, resident)
    beta = _selection(beta)
    logs = [0.0]
    for count in range(1, population):
        mi, re = finite_payoffs(p, population, count, mutant, resident)
        term = -_payoff_delta(beta,mi-re)
        cumulative = logs[-1]+term
        if not math.isfinite(cumulative):
            raise ValueError("cumulative fixation log weights exceed numerical range")
        logs.append(cumulative)
    scale = max(logs)
    weights = [math.exp(x-scale) for x in logs]
    return math.fsum(weights[:initial_mutants])/math.fsum(weights)


def simulate_invasion(p: Parameters, *, population=50, initial_mutants=1,
                      mutant="F", resident="E", beta=1.0, seed=0,
                      max_updates=100000):
    """Reproducible absorbing two-strategy process, with no mutations/immigration.

    Geometric holding times skip unchanged updates exactly; max_updates counts
    attempted imitation updates, not only jumps. Censored is not extinction.
    """
    _pair(population, initial_mutants, mutant, resident)
    _integer(seed, "seed")
    _integer(max_updates, "max_updates")
    beta = _selection(beta)
    rng, count, elapsed, jumps = random.Random(seed), initial_mutants, 0, 0
    transitions = {}
    while 0 < count < population and elapsed < max_updates:
        if count not in transitions:
            transitions[count] = transition_probabilities(p, population, count,
                                                          mutant, resident, beta)
        up, down, _ = transitions[count]
        change = up+down
        wait = math.floor(math.log1p(-rng.random())/math.log1p(-change))+1
        if wait > max_updates-elapsed:
            elapsed = max_updates
            break
        elapsed += wait
        count += 1 if rng.random() < up/change else -1
        jumps += 1
    outcome = "fixation" if count == population else "extinction" if count == 0 else "censored"
    return {"outcome": outcome, "final_mutants": count, "updates": elapsed,
            "jumps": jumps, "seed": seed}


def _wilson(successes, trials):
    z, proportion = 1.959963984540054, successes/trials
    denom = 1+z*z/trials
    center = (proportion+z*z/(2*trials))/denom
    half = z*math.sqrt(proportion*(1-proportion)/trials+z*z/(4*trials*trials))/denom
    return [max(0.0, center-half), min(1.0, center+half)]


def invasion_trials(p: Parameters, *, trials=200, seed=0, population=50,
                    initial_mutants=1, mutant="F", resident="E", beta=1.0,
                    max_updates=100000):
    _integer(trials, "trials", 1)
    _integer(seed, "seed")
    seed_rng = random.Random(seed)
    runs = [simulate_invasion(p, population=population, initial_mutants=initial_mutants,
                            mutant=mutant, resident=resident, beta=beta,
                            seed=seed_rng.randrange(2**63), max_updates=max_updates)
            for _ in range(trials)]
    counts = {name: sum(r["outcome"] == name for r in runs)
              for name in ("fixation", "extinction", "censored")}
    return {"parameters": p.as_dict(), "population": population,
            "initial_mutants": initial_mutants, "mutant": mutant, "resident": resident,
            "selection_intensity": float(beta), "trials": trials, "seed": seed,
            "max_updates": max_updates, "counts": counts,
            "observed_fixation_fraction": counts["fixation"]/trials,
            "fixation_by_horizon_wilson_95": _wilson(counts["fixation"], trials),
            "eventual_fixation_empirical_bounds": [counts["fixation"]/trials,
                  (counts["fixation"]+counts["censored"])/trials],
            "neutral_eventual_fixation": initial_mutants/population,
            "chain_eventual_fixation": exact_fixation_probability(p, population,
                             initial_mutants, mutant, resident, beta),
            "mean_updates": sum(r["updates"] for r in runs)/trials,
            "runs": runs,
            "kernel": "self-excluded expected-payoff Fermi imitation; available-partner assortment",
            "interpretation": "strategy copying, not biological reproduction, resource accounting, or regime replacement"}


def json_ready(value):
    if isinstance(value, Fraction):
        return str(value)
    if isinstance(value, dict):
        return {k: json_ready(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [json_ready(v) for v in value]
    return value


def population_payoffs(p: Parameters, counts):
    """Reciprocal available-partner kernel for E/F/D/H expected payoffs.

    Common assortment is disabled for all classes if any extant class is a
    singleton; otherwise stratified same-strategy matching is feasible. Zero
    classes have no payoff/agent; no phantom mutants participate.
    """
    if len(counts) != 4:
        raise ValueError("four E/F/D/H counts required")
    for n in counts:
        _integer(n,"count")
    N=sum(counts)
    if N<2:
        raise ValueError("at least two agents required")
    A=full_payoff_matrix(p)
    a=p.assortment if all(n!=1 for n in counts) else QZERO
    answer=[]
    for i,n in enumerate(counts):
        if n==0:
            answer.append(None)
            continue
        baseline=sum((counts[j]-(j==i))*A[i][j] for j in range(4))/(N-1)
        answer.append(a*A[i][i]+(1-a)*baseline)
    return tuple(answer)


QZERO=Fraction(0)


def simulate_population(p: Parameters, *, counts=(17,16,17,0), beta=1.0,
                        seed=0,max_updates=100000):
    """Four-type Fermi copying process. No mutations, births, or resources.

    Uses the same common reciprocal assortment fallback as two-type runs.
    Geometric holding-time acceleration preserves attempted-update time.
    """
    population_payoffs(p,counts)
    _integer(seed,"seed")
    _integer(max_updates,"max_updates")
    beta=_selection(beta)
    counts=list(counts)
    N=sum(counts)
    rng=random.Random(seed)
    elapsed=jumps=0
    cache={}
    while sum(n>0 for n in counts)>1 and elapsed<max_updates:
        key=tuple(counts)
        if key not in cache:
            payoffs=population_payoffs(p,counts)
            transitions=[]
            for i in range(4):
                for j in range(4):
                    if i!=j and counts[i] and counts[j]:
                        delta=_payoff_delta(beta,payoffs[j]-payoffs[i])
                        rate=counts[i]*counts[j]/(N*(N-1))*_sigmoid(delta)
                        transitions.append((i,j,rate))
            cache[key]=transitions
        transitions=cache[key]
        change=math.fsum(t[2] for t in transitions)
        wait=math.floor(math.log1p(-rng.random())/math.log1p(-change))+1
        if wait>max_updates-elapsed:
            elapsed=max_updates
            break
        elapsed+=wait
        target=rng.random()*change
        cumulative=0
        for i,j,rate in transitions:
            cumulative+=rate
            if target<cumulative:
                counts[i]-=1
                counts[j]+=1
                break
        else:
            # Floating-point summation endpoint: select final nonzero transition.
            i,j,_=next(t for t in reversed(transitions) if t[2]>0)
            counts[i]-=1
            counts[j]+=1
        jumps+=1
    survivors=[ALL_STRATEGIES[i] for i,n in enumerate(counts) if n]
    return {"outcome":survivors[0] if len(survivors)==1 else "censored",
            "final_counts":dict(zip(ALL_STRATEGIES,counts)),"updates":elapsed,
            "jumps":jumps,"seed":seed}


def experiment_suite(*, replicates=200,population=50,max_steps=100000,seed=0):
    """JSON-ready, prespecified scenarios including a nonmonitoring challenger.

    Scenarios are illustrative, not calibrated data or a parameter search for
    preferred winners. Restricted three-type and expanded four-type contests
    are kept separate. No claim of spatial-paper replication or monarchy testing.
    """
    _integer(replicates,"replicates",1)
    _integer(population,"population",4)
    _integer(max_steps,"max_steps")
    _integer(seed,"seed")
    configs={"random":Parameters(),
             "assorted":Parameters(assortment="1/5"),
             "expensive_monitoring":Parameters(assortment="1/5",monitoring=1)}
    pairs=[("F","E"),("E","F"),("D","F"),("F","D"),
           ("D","E"),("E","D"),("H","F"),("F","H")]
    rng=random.Random(seed)
    scenarios=[]
    for name,p in configs.items():
        pair_reports=[]
        for m,r in pairs:
            for initial in sorted({1,min(5,population-1)}):
                pair_reports.append(invasion_trials(p,trials=replicates,seed=rng.randrange(2**63),
                    population=population,initial_mutants=initial,mutant=m,resident=r,
                    max_updates=max_steps))
        thirds=(population//3,population//3,population-2*(population//3),0)
        quarters=(population//4,population//4,population//4,population-3*(population//4))
        multi=[]
        for label,initial in (("restricted_EFD",thirds),("expanded_EFDH",quarters)):
            runs=[simulate_population(p,counts=initial,seed=rng.randrange(2**63),
                                      max_updates=max_steps) for _ in range(replicates)]
            multi.append({"label":label,"initial_counts":dict(zip(ALL_STRATEGIES,initial)),
                "counts":{x:sum(r["outcome"]==x for r in runs) for x in ALL_STRATEGIES+("censored",)},
                "runs":runs,"neutral_fixation_baselines":dict(zip(ALL_STRATEGIES,[n/population for n in initial]))})
        scenarios.append({"name":name,"analysis":analytic_report(p),
                          "pairwise_trials":pair_reports,"multitype_trials":multi})
    return json_ready({"model":"conditional_cooperation_v0.3","seed":seed,
         "replicates_per_condition":replicates,"population":population,"max_steps":max_steps,
         "selection_intensity":1.0,"scenarios":scenarios,
         "limits":["Toy cultural strategy-copying process, not biological reproduction or regime evolution",
                   "Not a replication of the spatial/clonal papers; no empirical calibration",
                   "Analytic effective assortment assumes partners at rarity; finite kernel requires actual partners",
                   "Finite common assortment is zero whenever any extant strategy is singleton",
                   "F may be ESS in E/F/D yet invadable by unconditional nonmonitoring H",
                   "Payoffs are expected values; tags averaged, no explicit kinship or resources",
                   "Censored runs retained; by-horizon fixation differs from eventual chain fixation"]})

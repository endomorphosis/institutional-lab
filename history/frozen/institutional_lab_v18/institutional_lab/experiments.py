"""Small, auditable counterexample search; no regime-specific reward bonus."""
from dataclasses import asdict
import hashlib
import json
import random
from .kernel import World, Stock, Order
from . import __version__


def canonical_hash(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def initial_world(seed=0):
    rng = random.Random(seed)
    # Common random-number initializations: all compared policies share one world.
    return World({
        "A": Stock(ore=100 + rng.randrange(10), mining_energy=3),
        "B": Stock(ore=100 + rng.randrange(10), mining_energy=1),
    }, ownership={"A": "A shareholders", "B": "B shareholders"},
       control={"A": "removable executive", "B": "removable executive"})


def portfolio_experiment(seed=0):
    cases = {}
    start = initial_world(seed).state()
    for name, allocation in {"P": (10, 10), "Q": (12, 4)}.items():
        world = initial_world(seed)
        actions = [Order("A", "mine", allocation[0]), Order("B", "mine", allocation[1])]
        result = world.step(actions)
        a, b = world.sites["A"].material, world.sites["B"].material
        cases[name] = {"actions": [asdict(a) for a in actions], "final_state": world.state(),
                       "accounting": result, "value_A": a, "value_B": b,
                       "alice": 6*a + 3*b, "bob": 4*a}
    opposed = cases["P"]["alice"] > cases["Q"]["alice"] and cases["P"]["bob"] < cases["Q"]["bob"]
    certificate = {
        "schema": "institutional-lab/counterexample/v1", "model_version": __version__,
        "model": "integer_resource_reference_v1", "seed": seed,
        "claim": "Common ownership alone guarantees identical total portfolio policy rankings",
        "source_claim_id": "shareholder_total_portfolio_alignment", "status": "model_counterexample" if opposed else "not_found",
        "assumptions": ["Fixed one-unit output valuation proxy, not estimated long-horizon equity values",
                        "Investors may hold claims in multiple jurisdictions",
                        "Shared grid capacity 40; mining energy per output is 3 in A and 1 in B",
                        "The allocator can choose either feasible production plan",
                        "No compensation, portfolio rebalancing, demand model, or market clearing"],
        "initial_state": start, "cases": cases,
        "violated_conclusion": "identical_policy_rankings", "opposed_preferences": opposed,
        "scope": "Existence within this model only; not a political-system performance ranking or empirical refutation",
    }
    certificate["payload_sha256"] = canonical_hash(certificate)
    return certificate


def verify_certificate(cert):
    """Re-execute from supported model inputs; reject tampering, not just a hash."""
    if cert.get("schema") != "institutional-lab/counterexample/v1":
        raise ValueError("unsupported certificate schema")
    seed = cert.get("seed")
    if type(seed) is not int:
        raise ValueError("invalid seed")
    expected = portfolio_experiment(seed)
    if cert != expected:
        raise ValueError("certificate does not match deterministic replay")
    return True


def matched_policy_sweep(seeds=range(10)):
    """Allocator parameters, not asserted models of named political regimes.

    Shareholder weights select the portfolio optimizer. Production efficiency
    and investor welfare are deliberately distinct reported outputs.
    """
    policies = {"equal_quota": {"a_quota": 10, "b_quota": 10},
                "a_output_priority": {"a_quota": 12, "b_quota": 4},
                "productive_efficiency": {"a_quota": 0, "b_quota": 40}}
    rows = []
    for seed in seeds:
        for policy, parameters in policies.items():
            world = initial_world(seed)
            before = canonical_hash(world.state())
            r = world.step([Order("A", "mine", parameters["a_quota"]),
                            Order("B", "mine", parameters["b_quota"])])
            a, b = world.sites["A"].material, world.sites["B"].material
            rows.append({"seed": seed, "policy": policy, "constitutional_parameters": parameters,
                         "initial_sha256": before, "output_A": a, "output_B": b,
                         "total_output": a+b, "alice_portfolio": 6*a+3*b, "bob_portfolio": 4*a,
                         "energy_used": r["energy"]["used"], "invariants": r["invariants"]})
    return {"model_version": __version__, "interpretation": "Matched physical allocator controls, not trained governments", "rows": rows}

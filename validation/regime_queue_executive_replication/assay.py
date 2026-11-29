"""Out-of-seed replication of the queue-3 executive scoring experiment."""
from hashlib import sha256
import json

from validation.regime_queue_executive_freeze import assay as factorial

PREFIX = b"institutional-lab/queue-executive-replication/v1/"
SEED_COUNT = 8
DEVELOPMENT_SHA256 = "a5e986d218f24b919564b312d557e182ab3fbeab259a05b7ffb6dfc5744a9c48"
RISK = factorial.reversal.risk


def replication_seeds():
    return tuple(int.from_bytes(sha256(PREFIX + str(i).encode("ascii")).digest()[:4], "big")
                 for i in range(SEED_COUNT))


def blocks(cells, seeds):
    result = {}
    for seed in seeds:
        rows = [c for c in cells if c["seed"] == seed]
        agg = factorial.summarize(c["outcomes"] for c in rows)
        result[str(seed)] = dict(
            worlds=len(rows),
            exposure=sum(c["exposure"] for c in rows),
            contrasts=agg["contrasts"],
            crossing_count_interaction=agg["crossing_count_interaction"],
            order_sensitive_identities=factorial.order_sensitivity(rows),
        )
    return result


def deletion(deltas):
    """Descriptive signs with each complete seed block omitted in turn."""
    deltas = list(deltas)
    if not deltas:
        raise ValueError("empty replication design")
    total = sum(deltas)
    remaining = [total - d for d in deltas]
    return dict(sum=total,
                positive_blocks=sum(d > 0 for d in deltas),
                zero_blocks=sum(d == 0 for d in deltas),
                negative_blocks=sum(d < 0 for d in deltas),
                omit_one_min=min(remaining), omit_one_max=max(remaining),
                all_omit_one_positive=max(deltas) < total,
                all_omit_one_negative=total < min(deltas))


def report():
    raw = factorial.reversal.HERE.parent.joinpath("regime_queue_executive_freeze", "report.json").read_bytes()
    if sha256(raw).hexdigest() != DEVELOPMENT_SHA256:
        raise ValueError("development report hash mismatch")
    dev = json.loads(raw)
    seeds = replication_seeds()
    if len(set(seeds)) != SEED_COUNT or set(seeds) & {c["seed"] for c in dev["cells"]}:
        raise ArithmeticError("replication seeds overlap or repeat")
    expected = {(env, seed, tuple(p)) for env in RISK.base.ENVIRONMENTS
                for seed in seeds for p in RISK.base.PLACEMENTS}
    cells = []
    for env, seed, p, case, snapshots in RISK.observed_panel(seeds, factorial.ExecutiveWorld):
        expected.remove((env, seed, tuple(p)))
        roster, _, capture = snapshots[factorial.TICK]
        arms = capture["arms"]
        live = arms["live_baseline"]["movers"]
        if live != factorial.reversal.timing.movers(case["trace"][factorial.TICK - 1]):
            raise ArithmeticError("queue receipt differs from full trace")
        founders = dict(case["founders"])
        eligible = {pid: src for pid, src in roster.items() if pid in founders}
        if any(founders[pid] != src for pid, src in eligible.items()):
            raise ArithmeticError("founder no longer at initial origin")
        outs = factorial.contrasts(eligible, arms)
        by_origin = {r: factorial.contrasts({i: s for i, s in eligible.items() if s == k}, arms)
                     for k, r in enumerate(p)}
        if factorial.summarize(by_origin.values()) != factorial.summarize([outs]):
            raise ArithmeticError("origin strata fail to reconcile")
        differing = []
        for pid in sorted(eligible):
            routes = {key: arm["movers"].get(pid, (None, None))[1] for key, arm in arms.items()}
            if len(set(routes.values())) != 1:
                differing.append(dict(founder=pid, origin=eligible[pid], destinations=routes))
        cells.append(dict(environment=env, seed=seed, placement=list(p),
                          exposure=len(eligible), baseline_trace_sha256=case["trace_sha256"],
                          opening_sha256=capture["opening_sha256"],
                          common_rng_sha256=capture["common_rng_sha256"],
                          executive_at_opening=capture["executive_at_opening"],
                          queue_households=capture["queue_households"],
                          all_households={k: a["households"] for k, a in arms.items()},
                          all_food_cost={k: a["cost"] for k, a in arms.items()},
                          order_sha256={k: a["order_sha256"] for k, a in arms.items()},
                          executive_at_close={k: a["executive_at_close"] for k, a in arms.items()},
                          outcomes=outs, origins=by_origin, differing_founders=differing))
    if expected:
        raise ArithmeticError("missing frozen replication cells")
    total = factorial.summarize(c["outcomes"] for c in cells)
    changes = factorial.order_sensitivity(cells)
    if (changes["persists"] + changes["disappears"] != total["contrasts"]["order_live"]["identity_changed"]
            or changes["persists"] + changes["emerges"] != total["contrasts"]["order_opening"]["identity_changed"]):
        raise ArithmeticError("replication identity cells do not reconcile")
    by_seed = blocks(cells, seeds)
    signs = {k: deletion(s["contrasts"][k]["net"] for s in by_seed.values())
             for k in ("order_live", "order_opening")}
    signs["interaction"] = deletion(s["crossing_count_interaction"] for s in by_seed.values())
    return dict(schema="institutional-lab/regime-queue-executive-replication/v1",
                scope="new deterministic simulation seeds; not empirical validation or independent people",
                seed_prefix=PREFIX.decode("ascii"), seed_indices=list(range(SEED_COUNT)), seeds=list(seeds),
                development_report_sha256=DEVELOPMENT_SHA256, design_sha256=RISK.pinned.DESIGN_SHA256, queue=factorial.TICK, worlds=len(cells),
                exposure=sum(c["exposure"] for c in cells), by_seed=by_seed, sign_diagnostics=signs,
                order_sensitive_identities=changes, total=total,
                by_environment={e: factorial.summarize(c["outcomes"] for c in cells if c["environment"] == e)
                                for e in RISK.base.ENVIRONMENTS},
                by_origin_regime={r: factorial.summarize(c["origins"][r] for c in cells)
                                  for r in RISK.base.PLACEMENTS[0]},
                all_households={k: sum(c["all_households"][k] for c in cells) for k in factorial.ARMS},
                cells=[{k: v for k, v in c.items() if k != "origins"} for c in cells])


if __name__ == "__main__":
    print(RISK.base.encode(report()).decode("ascii"), end="")

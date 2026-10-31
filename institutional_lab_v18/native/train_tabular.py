"""Centralized tabular Q-learning on real native PufferLib callbacks, NOT PPO.

This is a fixed-world engineering baseline, not learned political institutions.
"""
import argparse
import ctypes
import hashlib
import json
import math
import os
from pathlib import Path
import random
import shlex
import statistics
import subprocess

HERE = Path(__file__).resolve().parent
ACTIONS = [(a, b) for a in range(13) for b in range(13)]
FEASIBLE = [i for i, (a, b) in enumerate(ACTIONS) if 3*a+b <= 40]
PIN = "ea7f989371270d2948f96728bda8aec5e7634a4c"


def build():
    destination = HERE / "build" / "libtrain_bridge.so"
    destination.parent.mkdir(exist_ok=True)
    subprocess.run(shlex.split(os.environ.get("CC", "cc")) + [
        "-std=c11", "-O2", "-shared", "-fPIC", "-I"+str(HERE / "vendor/pufferlib"),
        "-I"+str(HERE / "vendor/raylib"), str(HERE / "train_bridge.c"), "-lm",
        "-o", str(destination)], check=True)
    return destination


class NativeEnv:
    def __init__(self, library):
        self.lib = ctypes.CDLL(str(library))
        self.lib.lab_create.restype = ctypes.c_void_p
        self.lib.lab_reset.argtypes = [ctypes.c_void_p]
        self.lib.lab_destroy.argtypes = [ctypes.c_void_p]
        self.lib.lab_step.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int,
                                      ctypes.POINTER(ctypes.c_int)]
        self.lib.lab_step.restype = ctypes.c_double
        self.ptr = self.lib.lab_create()
        if not self.ptr:
            raise MemoryError("native environment allocation failed")
    def reset(self):
        self.lib.lab_reset(self.ptr)
    def step(self, action):
        if type(action) is not int or not 0 <= action < len(ACTIONS):
            raise ValueError("action index outside joint action space")
        state = (ctypes.c_int * 5)()
        reward = self.lib.lab_step(self.ptr, *ACTIONS[action], state)
        return reward, tuple(state)
    def close(self):
        if self.ptr:
            self.lib.lab_destroy(self.ptr)
            self.ptr = None
    def __enter__(self):
        return self
    def __exit__(self, *_):
        self.close()


def greedy(values, rng):
    best = max(values)
    return rng.choice([i for i, value in enumerate(values) if value == best])


def train(library, episodes=30000, seed=42, decision_limit=16):
    if type(episodes) is not int or episodes < 1 or type(decision_limit) is not int or decision_limit < 8:
        raise ValueError("positive episodes and decision_limit >= 8 required")
    rng = random.Random(seed)
    q, visits = {}, {}
    total_decisions = 0
    truncated = 0
    recent_returns = []
    with NativeEnv(library) as env:
        for episode in range(episodes):
            env.reset()
            tick = 0
            score = 0.0
            epsilon = max(0.10, 1.0 - episode / max(1, episodes * .8))
            for attempt in range(decision_limit):
                # Ore cannot constrain an action before 8 successful ticks:
                # each site mines at most 12 per tick, 8*12 < initial 100.
                key = (tick, decision_limit-attempt)
                values = q.setdefault(key, [0.0]*len(ACTIONS))
                counts = visits.setdefault(key, [0]*len(ACTIONS))
                action = rng.randrange(len(ACTIONS)) if rng.random() < epsilon else greedy(values, rng)
                reward, state = env.step(action)
                next_tick, _, _, terminal, _ = state
                total_decisions += 1
                score += reward
                done = terminal or attempt+1 == decision_limit
                future = 0.0 if done else max(q.setdefault((next_tick, decision_limit-attempt-1), [0.0]*len(ACTIONS)))
                counts[action] += 1
                # Fixed-rate stochastic approximation; no convergence guarantee.
                values[action] += 0.15 * (reward + future - values[action])
                tick = next_tick
                if done:
                    truncated += int(not terminal)
                    break
            if episode >= episodes-100:
                recent_returns.append(score)
    # Deterministic smallest-index tie break for a portable evaluation policy.
    policy = {f"{tick},{remaining}": min(i for i,x in enumerate(v) if x == max(v))
              for (tick,remaining),v in sorted(q.items())}
    return {"schema": "institutional-lab/tabular-policy/v1", "algorithm": "centralized joint-action tabular Q-learning",
            "upstream_pin": PIN, "training_seed": seed, "episodes": episodes,
            "decision_limit": decision_limit, "gamma": 1.0, "alpha": .15,
            "state": "successful_tick, remaining_decision_budget", "actions": ACTIONS,
            "policy": policy, "training_decisions": total_decisions,
            "training_truncations": truncated,
            "last_100_exploratory_mean_return": statistics.mean(recent_returns),
            "scope": "Fixed mine-only world; no PPO, decentralized learning, GPU, or political conclusions"}


def evaluate(library, policy, seeds=range(1000, 1100)):
    limit = policy["decision_limit"]
    rows = {label: [] for label in ("learned_greedy", "uniform_joint_random", "uniform_feasible_random", "feasible_output_control")}
    with NativeEnv(library) as env:
        for seed in seeds:
            for label in rows:
                rng = random.Random(seed)
                env.reset()
                tick = 0
                score = 0.0
                rejections = 0
                terminal = 0
                for attempt in range(limit):
                    if label == "learned_greedy":
                        action = policy["policy"].get(f"{tick},{limit-attempt}", 0)
                    elif label == "uniform_joint_random":
                        action = rng.randrange(len(ACTIONS))
                    elif label == "uniform_feasible_random":
                        action = rng.choice(FEASIBLE)
                    else:
                        action = ACTIONS.index((9,12))
                    reward, state = env.step(action)
                    tick, _, _, terminal, rejected = state
                    score += reward
                    rejections += rejected
                    if terminal:
                        break
                rows[label].append({"seed": seed, "return": score, "decisions": attempt+1,
                                    "rejections": rejections, "truncated": not bool(terminal)})
    summary = {}
    for label, records in rows.items():
        returns = [x["return"] for x in records]
        summary[label] = {"episodes": len(records), "mean_return": statistics.mean(returns),
                          "return_stdev": statistics.stdev(returns) if len(returns)>1 else 0,
                          "mean_decisions": statistics.mean(x["decisions"] for x in records),
                          "mean_rejections": statistics.mean(x["rejections"] for x in records),
                          "truncations": sum(x["truncated"] for x in records)}
    return {"summary": summary, "episodes": rows,
            "interpretation": "Evaluation seeds control baseline random actions only. The world is fixed; these are not held-out worlds or generalization evidence. No evaluation updates or exploration for learned policy."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--episodes", type=int, default=30000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--eval-seed", type=int, default=1000)
    parser.add_argument("--eval-episodes", type=int, default=100)
    parser.add_argument("--decision-limit", type=int, default=16)
    parser.add_argument("--output", type=Path, default=HERE.parent / "examples/native_training")
    args = parser.parse_args()
    if args.eval_episodes < 1:
        parser.error("--eval-episodes must be positive")
    library = build()
    policy = train(library, args.episodes, args.seed, args.decision_limit)
    metrics = evaluate(library, policy, range(args.eval_seed, args.eval_seed+args.eval_episodes))
    args.output.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(policy, indent=2, sort_keys=True)+"\n"
    (args.output / "policy.json").write_text(raw)
    metrics["policy_sha256"] = hashlib.sha256(raw.encode()).hexdigest()
    metrics["training"] = {k: policy[k] for k in ("episodes", "training_seed", "training_decisions", "training_truncations")}
    (args.output / "metrics.json").write_text(json.dumps(metrics, indent=2, sort_keys=True)+"\n")
    print(json.dumps({"training":metrics["training"], "evaluation":metrics["summary"]}, indent=2))

if __name__ == "__main__":
    main()

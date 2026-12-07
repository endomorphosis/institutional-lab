"""Audit the archived admission draw and score every signal policy by joint cells."""
import argparse
from fractions import Fraction as Q
from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REL = "validation/joint_admission_policy/report.json"
PIN = "3fa53cf36c7a7ef600731b03065acfb2ce7ee90bcabe25249c951190ecf5c43a"


def check(ok):
    if not ok:
        raise ValueError("independent priority-signal check failed")


def fixture():
    raw = (ROOT / REL).read_bytes()
    check(sha256(raw).hexdigest() == PIN)
    rendered = subprocess.check_output(
        [sys.executable, "-m", "institutional_lab.joint_admission_examples"], cwd=ROOT
    )
    check(rendered == raw)
    label = "expected_not_every_draw"
    old = next(row for row in json.loads(raw)["cases"] if row["name"] == label)
    check(old["capacities"] == {"A": 1})
    losses = {r["id"]: r["loss"] for r in old["residents"] if r["destinations"] == ["A"]}
    draws = [losses[first] for first, _ in permutations(losses)]
    check(sorted(draws) == [2, 10] and old["gain"] == 5)
    check({d["loss"]: (d["count"], Q(d["probability"]))
           for d in old["random_priority"]["distribution"]} ==
          {x: (1, Q(draws.count(x), len(draws))) for x in draws})
    return dict(path=REL, sha256=PIN, case=label, gain=5, losses=[2, 10],
                prior=["1/2", "1/2"])


def scored(p, q):
    # Enumerate four (true draw, signal observation) cells directly.
    conf = ((p, 1-p), (1-q, q))
    results = []
    for actions in product((0, 1), repeat=2):
        exit_rate = loss = gain = Q()
        for truth, label in product((0, 1), repeat=2):
            if not actions[label]:
                continue
            weight = conf[truth][label]/2
            loss_here = (2, 10)[truth]
            exit_rate += weight
            loss += weight * loss_here
            gain += weight * (5-loss_here)
        results.append(dict(policy=list(actions), gain=str(gain), exit_rate=str(exit_rate),
                            linked_loss=str(loss),
                            mean_loss_given_exit=str(loss/exit_rate) if exit_rate else None))
    best = max(Q(row["gain"]) for row in results)
    optimal = [row for row in results if Q(row["gain"]) == best]
    least = min(Q(row["exit_rate"]) for row in optimal)
    most = max(Q(row["exit_rate"]) for row in optimal)
    return dict(p=str(p), q=str(q), accuracy=str((p+q)/2), maps=results,
                canonical=[min(row["policy"][i] for row in optimal) for i in (0, 1)],
                optimal_maps=[row["policy"] for row in optimal],
                exit_rate_range=[str(least), str(most)]), best


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, default=HERE / "report.json")
    args = parser.parse_args()
    prior = fixture()
    evaluated = [scored(Q(p, 8), Q(q, 8)) for p, q in product(range(9), repeat=2) if p+q >= 8]
    rows = [r for r, _ in evaluated]
    headline = dict(grid_rows=len(rows), strict_extraction_rows=sum(b > 0 for _, b in evaluated),
                    action_tie_rows=sum(len(r["optimal_maps"]) > 1 for r in rows),
                    distinct_optimal_exit_rate_rows=sum(r["exit_rate_range"][0] !=
                                                       r["exit_rate_range"][1] for r in rows))
    report = json.loads(args.report.read_bytes())
    check(report == dict(schema="institutional-lab/exit-priority-signal/v1",
                         source=prior, headline=headline, rows=rows))
    for p, q, gain, exit_rate in (
        (Q(1), Q(), "0", "0"), (Q(1, 2), Q(1, 2), "0", "0"),
        (Q(1), Q(1), "3/2", "1/2"), (Q(5, 8), Q(5, 8), "0", "0"),
        (Q(1), Q(1, 4), "0", "0"), (Q(1, 4), Q(1), "3/8", "1/8"),
    ):
        row, value = scored(p, q)
        check(str(value) == gain and row["exit_rate_range"][0] == exit_rate)
    print("verified exact archived one-slot selection fixture; losses 2/10, gain 5")
    print("literal four-cell replay: " + json.dumps(headline, sort_keys=True, separators=(",", ":")))
    print("all maps and six prespecified signal controls matched")


if __name__ == "__main__":
    main()

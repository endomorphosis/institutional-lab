"""Recount source stages and exhaust attainable acceptance counts independently."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent


def check(ok):
    if not ok:
        raise ValueError("independent transfer-funnel check failed")


def excerpt(folder, name, pin, page):
    path = folder / name
    check(sha256(path.read_bytes()).hexdigest() == pin)
    return subprocess.check_output(
        ["pdftotext", "-layout", "-f", str(page), "-l", str(page), str(path), "-"],
        text=True,
    )


def observed(folder):
    notts = excerpt(folder, "notts-pidmas-2024.pdf",
                    "7de5572e13912914109dc82db3b5ebfed421e1178f0c85036434bdd36bd5a178", 25)
    uhnm = excerpt(folder, "uhnm-pidmas-2023.pdf",
                   "bf89e525136528de5163be3a4de8a0444e278cd496aa6933b15a79a724f256c6", 1)
    fit = re.search(
        r"received (\d+) requests.+?Capacity was identified for (\d+) patients and (\d+) of these patients accepted",
        " ".join(notts.split()))
    check(fit is not None)
    a = tuple(map(int, fit.groups()))
    follow = tuple(x.replace(",", "") for x in re.findall(
        r"^A[123]\s+([0-9,]+|Zero)", uhnm, re.M))
    check("two sites combined" in uhnm and "31 October 2023" in uhnm and "1 December 2023" in uhnm)
    check(follow == ("12742", "4597", "Zero"))
    return a, (int(follow[0]), int(follow[1]), 0)


def enumerate_counts(a):
    requests, found, base = a
    willingness = {base+x for x in range(found-base+1)}
    capacity = {}
    joint = {}
    for k in range(requests-found+1):
        # x can take any new acceptance count up to the number k eligible
        # for added capacity; y concerns the separate prior-capacity group.
        capacity[k] = {base+x for x in range(k+1)}
        joint[k] = {c+y for c in capacity[k] for y in range(found-base+1)}
    return willingness, capacity, joint


def run(folder):
    a, b = observed(folder)
    willingness, capacity, joint = enumerate_counts(a)
    report = json.loads((HERE / "report.json").read_bytes())
    requests, found, accepted = a
    from fractions import Fraction
    check(report["observed"] == dict(
        requests=requests, capacity_identified=found, accepted=accepted,
        capacity_not_identified=requests-found, identified_not_accepted=found-accepted,
        capacity_fraction=str(Fraction(found, requests)),
        acceptance_given_identified=str(Fraction(accepted, found)),
        acceptance_per_request=str(Fraction(accepted, requests))))
    target = min(n for n in range(requests+1) if 2*n >= requests)

    def range_and_goal(xs):
        limits = [min(xs), max(xs)]
        check(len(xs) == limits[1]-limits[0]+1)
        return limits, dict(possible=any(i >= target for i in xs),
                            guaranteed=all(i >= target for i in xs))

    rows = []
    for k in capacity:
        c, ct = range_and_goal(capacity[k])
        j, jt = range_and_goal(joint[k])
        rows.append(dict(k=k, capacity_only=c, capacity_target=ct, joint=j, joint_target=jt))
    w, wt = range_and_goal(willingness)
    first_c = next(row["k"] for row in rows if row["capacity_target"]["possible"])
    first_j = next(row["k"] for row in rows if row["joint_target"]["possible"])
    check(report["synthetic"] == dict(cases=rows, first_possible_capacity_only=first_c,
                                     first_possible_joint=first_j, half_request_target=target,
                                     willingness_only=w, willingness_only_target=wt))
    print("verified independent PDF extraction: Nottingham requests/capacity/acceptance " +
          "/".join(map(str, a)) + "; separate UHNM long-wait/contact/referral " +
          "/".join(map(str, b)))
    print(f"literal reachable-count enumeration: {len(rows)} budgets; target {target}; "
          f"first possible capacity-only {first_c}, joint {first_j}; neither guaranteed")
    print(f"willingness-only {w[0]}..{w[1]}; all report envelopes matched")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--source-dir", type=Path, required=True)
    run(cli.parse_args().source_dir)

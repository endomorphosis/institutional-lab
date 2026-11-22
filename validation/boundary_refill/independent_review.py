"""Verify the retained paired traces without invoking the simulator or observer."""
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path

HOME = {"r1":"focal","r2":"focal","r3":"focal","r4":"focal",
        "a1":"neighbor_a","a2":"neighbor_a","b1":"neighbor_b","b2":"neighbor_b",
        "e1":"outside","e2":"outside"}


def review():
    report = json.loads(Path(__file__).with_name("report.json").read_text())
    cap = report["capacities"]
    expected = {"no_outside_applications": (0, True, Fraction(-9,2)),
                "finite_pool_in_window_refill": (2, True, Fraction(7,4)),
                "same_applications_no_in_window_refill": (2, False, Fraction(-2))}
    remaining = set(expected)
    for r in report["contrasts"]:
        mode = r["mode"]
        remaining.remove(mode)
        pool, reuse, gap = expected[mode]
        assert pool == r["application_windows"] and reuse == r["immediate_refill"]
        totals = {}
        for arm in r["arms"]:
            assert arm["policy"] not in totals
            stocks, budget, paid = dict(HOME), dict.fromkeys(HOME,2), 0
            counter = Counter()
            for t, row in enumerate(arm["flow"],1):
                available = cap["focal"]-sum(site=="focal" for site in stocks.values())
                prescribed = int(arm["policy"]=="extract")
                expected_admits = int(t<=pool and available+reuse*prescribed>0)
                expected_ids = ([f"r{t}"] if prescribed else [])+([f"e{t}"] if t<=pool else [])
                assert [event["id"] for event in row["movements"]] == expected_ids
                assert row["opening_outside_applicants"] == int(t<=pool)
                assert (row["gross_departures"],row["gross_arrivals"]) == (prescribed,expected_admits)
                moved = set()
                for event in row["movements"]:
                    i = event["id"]
                    assert i not in moved and stocks[i] == event["origin"]
                    if i.startswith("r"):
                        assert event["result"]=="exit" and event["destination"]=="outside"
                    elif expected_admits:
                        assert event["result"]=="admitted" and event["destination"]=="focal"
                    else:
                        assert event["result"]=="capacity" and event["destination"]=="focal"
                    crosses = event["result"] in ("admitted","exit")
                    assert event["cost"] == int(crosses)
                    if crosses:
                        stocks[i] = event["destination"]
                        budget[i] -= event["cost"]
                        assert budget[i] >= 0
                        paid += event["cost"]
                        moved.add(i)
                assert row["spending"]==paid and sum(budget.values())+paid==20
                assert stocks==row["locations"]
                assert all(n<=cap[s] for s,n in Counter(stocks.values()).items() if s in cap)
                assert row["focal"] == sum(v=="focal" for v in stocks.values())
                rate = Fraction(1) if arm["policy"]=="reform" else Fraction(5,4)
                assert rate*row["focal"] == Fraction(row["modeled_receipts"])
                counter["receipts"] += rate*row["focal"]
            totals[arm["policy"]] = counter["receipts"]
            assert totals[arm["policy"]]==Fraction(arm["total_modeled_receipts"])
            counts = Counter((HOME[i],stocks[i]) for i in HOME)
            obs = arm["endpoint"]
            assert obs["unit_kind"]=="simulated_person" and obs["matched_endpoint_units"]==len(HOME)
            assert not any(obs["start_only"].values()) and not any(obs["finish_only"].values())
            for s, row in obs["counties"].items():
                assert row["outgoing"]=={n:counts[s,n] for n in (*cap,"outside")}
                assert row["incoming"]=={n:counts[n,s] for n in (*cap,"outside")}
            assert obs["excluded_outside_to_outside"]==counts["outside","outside"]
        assert totals["extract"]-totals["reform"]==gap==Fraction(r["extraction_receipt_advantage"])
        assert r["owner_choice"]==("extract" if gap>0 else "reform")
    assert not remaining
    print("Six open-boundary arms independently reconciled")


if __name__ == "__main__":
    review()

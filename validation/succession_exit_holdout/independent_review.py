"""Compare every closed holdout to its prior receipt and replay raw open cells."""

from collections import Counter
import json
from pathlib import Path

from validation.succession_exit_mortality.independent_review import replay

RAW_SEEDS = (100, 105, 110, 115)


def check(report):
    assert report["steps"] == 48
    old = json.loads((Path(__file__).parent.parent / "succession_mortality_holdout/report.json").read_text())
    assert [r["seed"] for r in report["rows"]] == list(range(100, 116))
    for law, prior in (("fixed", "fixed_cap"), ("near", "near_cap")):
        contrasts = []
        for row, p in zip(report["rows"], old["rows"], strict=True):
            assert row["seed"] == p["seed"]
            closed, opened = (row["matrix"][f"{law}_{m}"] for m in ("closed", "open"))
            for arm, prev in (("rotation", "rotation"), ("priority", "child_priority")):
                prior_cell = p["rules"][prior][prev]
                a = closed[arm]
                assert a["office_ends"] == a["death"] == prior_cell["ends"]
                assert not (a["departure"] or a["household_moves"] or a["person_moves"])
                for field in ("final_living", "living_person_snapshots", "living_office_snapshots"):
                    assert a[field] == prior_cell[field]
                b = opened[arm]
                assert b["office_ends"] == b["death"] + b["departure"]
                assert b["departure"] + b["death_with_prior_phase_exit"] <= b["person_moves"]
                assert b["household_moves"] <= b["person_moves"]
            c, o = [m["rotation"]["office_ends"] - m["priority"]["office_ends"]
                    for m in (closed, opened)]
            contrasts.append(dict(seed=row["seed"], law=law, closed=c, open=o, open_minus_closed=o-c))
        assert contrasts == [r for r in report["pairs"] if r["law"] == law]
        for field, vals in (("change", [x["open_minus_closed"] for x in contrasts]),
                            ("closed", [x["closed"] for x in contrasts]),
                            ("open", [x["open"] for x in contrasts])):
            signs = Counter((x > 0) - (x < 0) for x in vals)
            expected = dict(total=sum(vals), greater=signs[1], less=signs[-1], ties=signs[0])
            totals = report["totals"][law][field]
            assert expected == (totals if field == "change" else totals["gap"])


if __name__ == "__main__":
    r = json.loads(Path(__file__).with_name("report.json").read_text())
    check(r)
    for row in r["rows"]:
        if row["seed"] in RAW_SEEDS:
            for law in ("fixed", "near"):
                for arm in ("rotation", "priority"):
                    counts, _ = replay(row["seed"], law == "near", True, arm == "priority")
                    for f in ("office_ends", "death", "departure", "household_moves", "person_moves"):
                        assert row["matrix"][f"{law}_open"][arm][f] == counts[f]
    print("All 64 closed controls, paired contrasts, and 16 raw open worlds verified.")

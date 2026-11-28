"""Recompute the frozen prediction digest directly from the 2024 delimited table."""
import csv
from fractions import Fraction
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE.parents[1] / "empirical/residential_mobility/raw"


def review(packet_path=HERE / "packet.json"):
    packet = json.loads(packet_path.read_text())
    assert packet["prediction_input_year"] == 2024 and packet["outcome_year"] == 2025
    assert packet["target_outcomes_included"] is False
    assert packet["methods"] == ["state_age", "national_age", "frozen_blend"]
    for filename, sha in packet["prior_sources_sha256"].items():
        assert hashlib.sha256((RAW / filename).read_bytes()).hexdigest() == sha
    with (RAW / "acsdt1y2024-b07001.dat").open(encoding="utf-8-sig", newline="") as f:
        wanted = set(packet["geographies"]) | {"0100000US"}
        counts = {}
        for row in csv.DictReader(f, delimiter="|"):
            g = row["GEO_ID"]
            if g in wanted:
                assert g not in counts
                counts[g] = [int(row[f"B07001_E{i:03}"]) for i in range(1, 97)]
        assert set(counts) == wanted
    metadata = json.loads((RAW / "B07001.json").read_text())["variables"]
    assert [metadata[f"B07001_{i:03}E"]["label"].split("!!")[-1] for i in range(2,17)] == packet["age_bins"]
    weight = Fraction(packet["state_weight"])
    assert weight == Fraction("0.8910513350292882")
    rows = []
    for g in packet["geographies"]:
        for i, age in enumerate(packet["age_bins"], 1):
            nums = [i+16*c for c in range(1, 6)]
            s, n = counts[g], counts["0100000US"]
            left = [Fraction(s[k], s[i]) for k in nums]
            right = [Fraction(n[k], n[i]) for k in nums]
            middle = [y + weight*(x-y) for x,y in zip(left, right)]
            assert all(sum(row) == 1 and all(0 <= x <= 1 for x in row)
                       for row in (left, right, middle))
            rows.append([g, age, [[str(v) for v in row] for row in (left, right, middle)]])
    assert len(rows) == packet["cells"] == 765
    payload = (json.dumps(rows, ensure_ascii=True, sort_keys=True, separators=(",", ":"))+"\n").encode()
    assert hashlib.sha256(payload).hexdigest() == packet["prediction_rows_sha256"]
    return len(rows) * 3 * 5


if __name__ == "__main__":
    print("Independently reproduced exact probabilities:", review())

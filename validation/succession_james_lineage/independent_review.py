"""Recount the selected documentary and archive check without production imports."""
import argparse
from collections import defaultdict
import csv
from datetime import date
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).parent
DERIVED = HERE.parent / "succession_ruler_records" / "reigns.csv"
PRIOR = HERE.parent / "succession_label_transport" / "report.json"
RAW = "23b5740558bba45c50af20e99f38343451d8ed4dcc965c6cfefce7b9af14b4d7"
KEYS = ((8, 281), (25, 813))
CODINGS = ("authors_deposition", "dow_deposition")


def _pin(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"{path.name}: pin mismatch")


def _raw_crosswalk(path):
    _pin(path, RAW)
    n = lambda s: int(Decimal(s))
    groups = {key: [] for key in KEYS}
    with path.open(newline="", encoding="utf-8") as handle:
        for r in csv.DictReader(handle, delimiter="\t"):
            key = n(r["id_country"]), n(r["id_reign"])
            if key in groups:
                groups[key].append(r)
    result = []
    for (p, key), rows in groups.items():
        rows.sort(key=lambda r: n(r["year"]))
        assert [n(r["year"]) for r in rows] == list(range(1685, 1690))
        assert [n(r["reign_end"]) for r in rows] == [0, 0, 0, 0, 1]
        assert all(n(r["dum_interregnum"]) == 0 for r in rows)
        fixed = ("id_monarch", "name", "country", "birth", "death", "ascension", "descension")
        assert all(len({r[k] for r in rows}) == 1 for k in fixed)
        first, final = rows[0], rows[-1]
        assert n(first["ascension"]) == n(first["year"])
        assert n(final["descension"]) == n(final["year"])
        result.append(dict(
            polity=p, reign=key, ruler=n(first["id_monarch"]), archive_name=first["name"],
            country=first["country"], birth=n(first["birth"]), death=n(first["death"]),
            accession=n(first["ascension"]), terminal_year=n(final["year"]),
            source_label=n(first["primogeniture"]), authors_deposition=n(final["deposed_our"]),
            dow_deposition=n(final["deposed_dow"]),
        ))
    return result


def _mean(values):
    values = tuple(values)
    return sum(values, Fraction()) / len(values)


def _gain(train, test):
    # Evaluate the two squared losses directly, with training records immutable.
    pooled_values = tuple(y for _, _, y in train)
    p = Fraction(sum(pooled_values) + 1, len(pooled_values) + 2)
    by_label = {}
    for label in (0, 1):
        outcomes = [y for _, lab, y in train if lab == label]
        by_label[label] = Fraction(sum(outcomes) + 1, len(outcomes) + 2) if outcomes else p
    cells = defaultdict(list)
    for k, label, y in test:
        cells[k[0]].append((k, (y-p)**2 - (y-by_label[label])**2))
    remaining = {p: [cell for cell in vals if cell[0] not in KEYS] for p, vals in cells.items()}
    assert all(remaining.values()) and len(cells) == len(remaining)
    full = {k: score for vals in cells.values() for k, score in vals}
    omit = {k: score for vals in remaining.values() for k, score in vals}
    return dict(train_resolved=len(train), full_n=len(full), omit_n=len(omit),
                full_reign_gain=str(_mean(full.values())), omit_reign_gain=str(_mean(omit.values())),
                full_equal_polity_gain=str(_mean(_mean(s for _,s in v) for v in cells.values())),
                omit_equal_polity_gain=str(_mean(_mean(s for _,s in v) for v in remaining.values())),
                omitted_pair_scores=[str(full[k]) for k in KEYS])


def _review_forecast(report):
    _pin(DERIVED, "530eeae1cee2f606756b6d447d9a8a9deec9711008c4196535023356a96685f2")
    _pin(PRIOR, "4eed74d7535b025725923315777e2b62195ffeb645f8342c4247d5f3f1ff97e9")
    prior = json.loads(PRIOR.read_text())
    with DERIVED.open(newline="", encoding="utf-8") as handle:
        records = [{k: int(v) for k,v in row.items()} for row in csv.DictReader(handle)]
    keys = [(r["polity"],r["reign"]) for r in records]
    assert len(keys) == len(set(keys)) == 723
    for code in CODINGS:
        train, test = [], []
        for r in records:
            a = r["accession"]
            if a != r["first"] or a > 1699:
                continue
            end = a + 4
            if end >= 1600 and a < 1600:
                continue  # embargo the full horizon, not just accession date
            if r["last"] < end and r["terminal_observed"] == 0:
                assert a < 1600
                continue
            y = int(r["terminal_observed"] == 1 and r["last"] <= end and r[code] == 1)
            item = (r["polity"],r["reign"]), r["initial_primogeniture"],y
            (test if a >= 1600 else train).append(item)
        independent = _gain(train, test)
        frozen = prior["codings"][code]["forward"]["1600"]
        assert frozen["unresolved"] == 0
        assert independent["full_reign_gain"] == frozen["resolved_mean_gain"]
        assert independent["full_equal_polity_gain"] == frozen["polity_equal"]["resolved_mean_gain"]
        assert independent == report["forward"][code], (code, independent, report["forward"][code])


def _review_timeline(r):
    # England: Convention resolution (UK Parliament); presentation, acceptance,
    # and later assent (enacted Bill of Rights, Gazette). Scotland: RPS
    # 1689/3/94, 1689/3/108, A1689/6/4. These are milestones, not control dates.
    expected = {
        ("England", "vacancy"): "1689-02-06", ("England", "offer"): "1689-02-13",
        ("England", "acceptance"): "1689-02-13", ("England", "assent"): "1689-12-16",
        ("Scotland", "vacancy"): "1689-04-04", ("Scotland", "offer"): "1689-04-11",
        ("Scotland", "acceptance"): "1689-05-11",
    }
    assert len(r["events"]) == len(expected)
    assert {(e["country"],e["kind"]): e["date"] for e in r["events"]} == expected
    assert set(r["as_of"]) == set(expected.values()) | {"1689-02-05"}
    for day, countries in r["as_of"].items():
        assert countries == {country: {
            kind: (country, kind) in expected and expected[country, kind] <= day
            for kind in ("vacancy", "offer", "acceptance", "assent")}
            for country in ("England", "Scotland")}
    day = lambda c, k: date.fromisoformat(expected[c,k])
    assert r["distance_days"] == dict(
        english_decision_to_scottish_decision=(day("Scotland","vacancy")-day("England","vacancy")).days,
        scottish_decision_to_scottish_acceptance=(day("Scotland","acceptance")-day("Scotland","vacancy")).days,
        english_acceptance_to_scottish_acceptance=(day("Scotland","acceptance")-day("England","acceptance")).days,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-tsv", type=Path)
    parser.add_argument("--report", type=Path, default=HERE / "report.json")
    args = parser.parse_args()
    report = json.loads(args.report.read_text())
    if args.raw_tsv is not None:
        assert _raw_crosswalk(args.raw_tsv) == report["archive"]
        print("Exact raw crosswalk: two jurisdiction records, five annual rows each.")
    _review_timeline(report["timeline"])
    _review_forecast(report)
    print("Independently checked seven milestones, three date distances, and both frozen forecast codings.")


if __name__ == "__main__":
    main()

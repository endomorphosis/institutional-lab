"""Re-read MSPB Table 2 and verify exact signed standardization."""
import argparse
from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
PINS = {
    "2024": ("c1aa13431f3897e5a13f14e9635e557d204302a7cc7cafaa4f9ae1b43c863cf5", 6),
    "2025": ("47c19e7fbc11037a15bef7b6905651f4aa7423b8533340c7da3c72656196e63c", 7),
}
KEYS = ("adverse", "probation", "rif", "performance", "aloc", "suitability",
        "csrs_legal", "csrs_disability", "csrs_overpayment", "fers_legal",
        "fers_disability", "fers_overpayment", "fercca", "ira", "userra", "veoa", "other")
LABELS = ("Adverse Action by Agency", "Termination of Probationers", "Reduction in Force",
          "Performance", "Acceptable Level of", "Suitability", "CSRS Retirement: Legal",
          "CSRS Retirement: Disability", "CSRS Retirement:", "FERS Retirement: Legal",
          "FERS Retirement:", "FERS Retirement:", "FERCCA", "Individual Right of Action",
          "USERRA", "VEOA", "Other", "Total")


def check(ok):
    if not ok:
        raise ValueError("independent MSPB table mismatch")


def read(path, year):
    pin, n = PINS[year]
    check(sha256(path.read_bytes()).hexdigest() == pin)
    text = subprocess.check_output(
        ["pdftotext", "-layout", "-f", str(n), "-l", str(n), str(path), "-"], text=True
    )
    check("Disposition of Appeals Decided in the Regional and Field Offices, by Type of Case"
          in " ".join(text.split()))
    data = {}
    counts = r"(?:\d{1,3}(?:,\d{3})+|\d+)"
    pct = r"\d+(?:\.\d+)?%?"
    pattern = re.compile(rf"\s{{2,}}({counts})\s+({counts})\s+{pct}\s+({counts})\s+{pct}\s+({counts})\s+{pct}\s*$")
    lines = text.splitlines()
    matched = [(j, ln[:m.start()].strip(), tuple(int(x.replace(",", "")) for x in m.groups()))
               for j, ln in enumerate(lines) if (m := pattern.search(ln))]
    check(len(matched) == len(LABELS))
    for (j, actual, cells), label, key in zip(matched, LABELS, (*KEYS, "total"), strict=True):
        if not actual:
            actual = lines[j-1].strip()
        check(actual == label or
              (key == "other" and re.fullmatch(r"Other [67]", actual)) or
              (key == "rif" and actual == "Reduction in Force (RIF)"))
        if key in ("csrs_overpayment", "fers_overpayment", "fers_disability") and actual.endswith(":"):
            check(lines[j+1].strip() == key.split("_")[1].title())
        check(sum(cells[1:]) == cells[0] and cells[0] > 0)
        data[key] = cells
    check(tuple(sum(data[k][i] for k in KEYS) for i in range(4)) == data["total"])
    return data


def reconstruct(values):
    scopes = {}
    for scope, exclusions in (("all", ()), ("no_other", ("other",)),
                              ("no_probation", ("probation",)), ("neither", ("other", "probation"))):
        keys = [k for k in KEYS if k not in exclusions]
        n24, n25 = (sum(values[y][k][0] for k in keys) for y in ("2024", "2025"))
        outcomes = {}
        for j, label in enumerate(("dismissed", "settled", "adjudicated"), 1):
            projected = [Q(), Q(), Q(), Q()]
            components = []
            for key in keys:
                a, b = [values[y][key] for y in ("2024", "2025")]
                q00 = Q(a[j], n24)
                q10 = Q(b[0]*a[j], n25*a[0])
                q01 = Q(a[0]*b[j], n24*b[0])
                q11 = Q(b[j], n25)
                for i, v in enumerate((q00, q10, q01, q11)):
                    projected[i] += v
                mix = ((q10-q00)+(q11-q01))/2
                within = ((q01-q00)+(q11-q10))/2
                components.append(dict(key=key, mix=str(mix), within=str(within)))
            delta = projected[3]-projected[0]
            m, w = [sum(Q(v[k]) for v in components) for k in ("mix", "within")]
            check(m+w == delta)
            outcomes[label] = dict(corners=dict(zip(("24w24r", "25w24r", "24w25r", "25w25r"),
                                                     map(str, projected), strict=True)),
                                   change=str(delta), mix=str(m), within=str(w), components=components)
        scopes[scope] = dict(n24=n24, n25=n25, outcomes=outcomes)
    return dict(scopes=scopes)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fy24", type=Path)
    parser.add_argument("--fy25", type=Path)
    args = parser.parse_args()
    fixture = json.loads((HERE / "cases.json").read_bytes())
    check(tuple(r["key"] for r in fixture["rows"]) == KEYS)
    values = {}
    for year, path in (("2024", args.fy24), ("2025", args.fy25)):
        check(fixture["sources"][year]["sha256"] == PINS[year][0])
        from_fixture = {r["key"]: tuple(r[year]) for r in fixture["rows"]}
        from_fixture["total"] = tuple(fixture["totals"][year])
        if path:
            check(read(path, year) == from_fixture)
        values[year] = from_fixture
    check(reconstruct(values) == json.loads((HERE / "report.json").read_bytes()))
    print("verified exact Table 2 counts, 17 case types and three dispositions across two reports")
    print("independent crossed-cell arithmetic: four scopes, 12 outcome comparisons, all contributions matched")


if __name__ == "__main__":
    main()

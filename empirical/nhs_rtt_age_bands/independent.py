"""Recount RTT rounding and construct threshold endpoints independently."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
SHA = "77af5c9f508b0c9a03850751997b3a16069575082a9030d653faf769d77dfa80"


def need(ok):
    if not ok:
        raise ValueError("independent RTT age-band check failed")


def extract(pdf):
    need(sha256(pdf.read_bytes()).hexdigest() == SHA)

    def page(n):
        return subprocess.check_output(
            ["pdftotext", "-layout", "-f", str(n), "-l", str(n), str(pdf), "-"], text=True
        )

    text = " ".join(page(1).split())
    raw = re.search(
        r"in ([\d,]+) cases the patient was waiting more than 52 weeks, in ([\d,]+) cases "
        r"they were waiting more than 65 weeks, in ([\d,]+) cases they were waiting more than 78 weeks, "
        r"and in ([\d,]+) cases they were waiting more than 104 weeks", text
    )
    need(raw is not None)
    tail = tuple(int(x.replace(",", "")) for x in raw.groups())
    rows = []
    for line in page(6).splitlines():
        # Tabular delimiters are two or more spaces; names contain only
        # single internal spaces in the publisher's layout.
        cells = re.split(r"\s{2,}", line.strip())
        if len(cells) == 5 and cells[2].endswith("%"):
            label, size, pct = cells[:3]
            rows.append((label, int(size.replace(",", "")), pct[:-1]))
    need(len(rows) == 24 and rows[-1][0] == "Total")
    p7 = page(7)
    line = next(r.split() for r in p7.splitlines() if r.startswith("Oct-23 "))
    need(len(line) == 4 and "aggregate data, rather than patient level data" in p7)
    return rows, tail, line[2]


def rounded(size, pct):
    midpoint = size * Fraction(pct) / 100
    radius = Fraction(size, 2000)
    lo, hi = midpoint-radius, midpoint+radius
    return -((-lo.numerator)//lo.denominator), hi.numerator//hi.denominator


def construct(rows, tail, small_total, mid_at_or_above):
    small = [rounded(n, p)[0] for _, n, p in rows]
    outstanding = small_total - sum(small)
    for i, (_, n, p) in enumerate(rows):
        take = min(rounded(n, p)[1]-small[i], outstanding)
        small[i] += take
        outstanding -= take
    need(outstanding == 0)
    slack = [n-x for (_, n, _), x in zip(rows, small)]
    masses = (tail[0]-tail[1], tail[1]-tail[2], tail[2]-tail[3], tail[3], mid_at_or_above)
    need(all(x >= 0 for x in masses))
    # Greedy assignment by source specialty; remaining space lies between
    # 18 and 40. Representative weeks realize each exact tail threshold.
    samples = [(18, small_total)]
    for week, mass in zip((53, 66, 79, 105, 41), masses):
        samples.append((week, mass))
        for i, vacant in enumerate(slack):
            take = min(vacant, mass)
            slack[i] -= take
            mass -= take
        need(mass == 0)
    samples.append((19, sum(slack)))
    need(sum(c for _, c in samples) == sum(n for _, n, _ in rows))
    need(tuple(sum(c for w, c in samples if w > t) for t in (52, 65, 78, 104)) == tail)
    need(sum(c for w, c in samples if w >= 40) == tail[0]+mid_at_or_above)
    return samples


def run(pdf):
    rows, tail, percentile = extract(pdf)
    specialties, (_, n, pct) = rows[:-1], rows[-1]
    need(sum(size for _, size, _ in specialties) == n)
    nat = rounded(n, pct)
    summ = [sum(rounded(size, percent)[i] for _, size, percent in specialties)
            for i in (0, 1)]
    joint = [max(nat[0], summ[0]), min(nat[1], summ[1])]
    need(joint[0] <= joint[1])
    national = [tail[0], n-nat[0]]
    main = [tail[0], n-joint[0]]
    sensitivity = [max(tail[0], (2*n)//25+1), main[1]]
    need(sensitivity[0] <= sensitivity[1])
    need(25*sensitivity[0] > 2*n)
    witnesses = {k: dict((str(w), c) for w, c in construct(specialties, tail, joint[0], x-tail[0]))
                 for k, x in zip(("primary_low", "primary_high", "conditional_low"),
                                 (main[0], main[1], sensitivity[0]))}
    report = json.loads((HERE / "report.json").read_bytes())
    tenths = lambda val: int(10 * Fraction(val))
    need(report["observed"] == dict(
        total=n, within18_pct_tenths=tenths(pct), over_weeks=dict(zip(("52", "65", "78", "104"), tail)),
        p92_weeks_tenths=tenths(percentile),
        specialties=[dict(name=label, total=size, within18_pct_tenths=tenths(percent))
                     for label, size, percent in specialties]))
    need(report["margins"] == dict(national_within18=list(nat), summed_specialty_within18=summ,
                                   joint_within18=joint))
    need(report["bounds"] == dict(national_only_at_least40=national, joint_at_least40=main,
                                  conditional_at_least40=sensitivity))
    need(report["witnesses"] == witnesses)
    print(f"verified official PDF: {n} incomplete pathways, {len(specialties)} specialties, "
          f">52/65/78/104={','.join(map(str, tail))}, estimated p92={percentile}")
    print(f"within 18: national={list(nat)}; specialty={summ}; joint={joint}")
    print(f"at least 40: national={national}; joint={main}; conditional={sensitivity}; "
          f"{len(witnesses)} specialty-feasible endpoint allocations verified")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--source", type=Path, required=True)
    run(cli.parse_args().source)

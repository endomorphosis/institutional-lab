"""Audit the historical source and deadline re-arming through independent checks."""
import argparse
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent


def check(ok):
    if not ok:
        raise ValueError("independent patent clock check failed")


def source(location):
    pin = json.loads((HERE / "sources.json").read_bytes())["final_decision_2010"]
    pdf = (location / pin["local_name"]).resolve()
    data = pdf.read_bytes()
    check((len(data), sha256(data).hexdigest()) == (pin["bytes"], pin["sha256"]))
    required = {
        2: (r"april 5, 2\s*0\s*0\s*5", r"june 27, 2005", r"june 26, 2006",
            r"august\s+1, 2006"),
        3: (r"july 26, 2007", r"september 27, 2007", r"reapplication",
            r"february 26, 2008", r"225 days", r"842 days to 1067"),
        5: (r"four months after",),
        6: (r"september 27, 2007", r"june 27, 2005", r"patent were not met"),
        7: (r"adjustment of 3\s*0 days is correct", r"2\s*2\s*5\s*\) days"),
    }
    for page, patterns in required.items():
        n = str(page)
        extracted = subprocess.check_output(
            ["pdftotext", "-layout", "-f", n, "-l", n, str(pdf), "-"], text=True
        )
        normalized = " ".join(extracted.lower().split())
        check(all(re.search(pattern, normalized) for pattern in patterns))
    with TemporaryDirectory() as tmp:
        base = str(Path(tmp) / "page")
        subprocess.run(["pdftoppm", "-f", "1", "-l", "1", "-r", "210",
                        "-singlefile", "-png", str(pdf), base], check=True)
        page = subprocess.check_output(["tesseract", base + ".png", "stdout"],
                                       stderr=subprocess.DEVNULL, text=True)
    check(re.search(r"which is\s+872\D{0,3}days after", page, re.I))
    check(re.search(r"AUG\s+30\s*2010", page))


def split(label):
    return tuple(map(int, label.split("-")))


def serial(label):
    """Civil-day serial using complete prior Gregorian years and month prefix."""
    y, m, d = split(label)
    prior = y - 1
    prefix = (0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334)
    leap = (y % 4 == 0 and y % 100 != 0) or y % 400 == 0
    return 365*prior + prior//4 - prior//100 + prior//400 + prefix[m-1] + (m > 2 and leap) + d


def four_months(label):
    y, m, d = split(label)
    q, r = divmod(m - 1 + 4, 12)
    y += q
    m = r + 1
    following = f"{y+(m==12):04d}-{m%12+1:02d}-01"
    first = f"{y:04d}-{m:02d}-01"
    return f"{y:04d}-{m:02d}-{min(d, serial(following)-serial(first)):02d}"


def gate(report):
    axes = ("payment", "notice", "current_reply", "payment_link", "confirmed",
            "reopened_after", "after_reply")
    expected = []
    for facts in product((False, True), repeat=len(axes)):
        capable = not any(a != b for a, b in zip(facts, (True,)*5+(False, True)))
        expected.append(dict(zip(axes, facts), trigger="2007-09-27" if capable else None))
    check(report["synthetic"] == {"rows": expected, "cases": 128, "qualified": 1, "abstained": 127})


def iso(serial_day, year):
    for y in range(year-1, year+3):
        for m in range(1, 13):
            first = serial(f"{y:04d}-{m:02d}-01")
            following = serial(f"{y+(m==12):04d}-{m%12+1:02d}-01")
            if first <= serial_day < following:
                return f"{y:04d}-{m:02d}-{serial_day-first+1:02d}"
    raise ValueError("date outside historical horizon")


def historical(report):
    o = json.loads((HERE / "observations.json").read_bytes())
    # This audited retrospective trace distinguishes snapshots from the
    # prospective synthetic evidence variants.
    dates = ("2005-04-05", "2005-06-27", "2006-06-26", "2006-08-01",
             "2007-07-26", "2007-09-27")
    issue = "2008-02-26"
    labels = ("notice", "fee_received", "reopen", "reopen", "notice", "reply")
    check([(e["day"], e["type"]) for e in o["events"]] == list(zip(dates, labels)))
    check(o["issued"] == issue and o["agency_final_decision_mail"] == "2010-08-30")
    check(o["adjudicated_component_days"] == 30
          and o["adjudicated_total_pta_days"] == 225)
    check(o["contention"] == {"receipt_date": dates[1], "printed_component_days": 872,
                              "requested_total_pta_days": 1067,
                              "requested_increment_over_adjudicated_total": 842})
    check(1067 - 225 == 842)
    check(o["events"][1]["payment"] == o["events"][-1]["payment"] and
          o["events"][-2]["cycle"] == o["events"][-1]["cycle"] and
          o["events"][-1]["confirmed"] is True)
    ready = dates[-1]

    def elapsed(start, cutoff):
        return dict(trigger=start, cutoff=cutoff, days=serial(issue)-serial(cutoff))

    accepted = elapsed(ready, four_months(ready))
    fee = elapsed(dates[1], four_months(dates[1]))
    notice = elapsed(dates[-2], four_months(dates[-2]))
    fixed = elapsed(ready, iso(serial(ready)+120, 2007))
    check(report["historical"] == dict(
        adjudicated=accepted, adjudicated_total=225, first_fee_counterfactual=fee,
        fresh_notice_counterfactual=notice, fixed_120_counterfactual=fixed,
        printed_contention=o["contention"],
        readiness=[dict(as_of=day, trigger=ready if day >= ready else None)
                   for day in dates+(issue,)]))
    check(four_months("2023-10-31") == "2024-02-29"
          and four_months("2022-10-31") == "2023-02-28")
    print("verified pinned official PDF: printed claim 872, adjudication 30 (225 total)")
    for name, result in (("binding reply", accepted), ("original fee", fee),
                         ("fresh notice", notice), ("fixed 120 days", fixed)):
        print(f"{name}: cutoff {result['cutoff']}, elapsed {result['days']} days")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, required=True)
    source(parser.parse_args().source_dir)
    report = json.loads((HERE / "report.json").read_bytes())
    historical(report)
    gate(report)
    print("independent seven-switch replay: 128 variants; 1 trigger and 127 abstentions")


if __name__ == "__main__":
    main()

"""Project official ETA 539 report-week initial counts for Oregon and Washington."""
import argparse
import csv
from datetime import date, timedelta
from hashlib import sha256
import io
import json
from pathlib import Path
import re


SOURCE = "https://oui.doleta.gov/unemploy/csv/ar539.csv"
MAP = "https://oui.doleta.gov/dmstree/handbooks/402/402_4/4024c6/4024c6.pdf#page=41"
STATES = ("OR", "WA")
YEARS = (2019, 2020)
START, END = date(2019, 1, 5), date(2020, 12, 26)
DATES = tuple((START + timedelta(days=i)).isoformat() for i in range(0, (END-START).days+1, 7))
FRAME = {(s, d) for s in STATES for d in DATES}


def project(raw):
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
    cols = reader.fieldnames or []
    if len(set(cols)) != len(cols) or not {"st", "rptdate", "c2", "c3"} <= set(cols):
        raise ValueError("unexpected ETA 539 CSV columns")
    records = {}
    for row in reader:
        s, d = row["st"], row["rptdate"]
        if s not in STATES or not d or d[:4] not in {"2019", "2020"}:
            continue
        if (s, d) not in FRAME or (s, d) in records:
            raise ValueError("unexpected week or duplicate state observation")
        reflected = (date.fromisoformat(d) - timedelta(days=7)).isoformat()
        if row["c2"] != reflected:
            raise ValueError("reflected-week clock does not match expected lag")
        if not re.fullmatch(r"[0-9]+", row["c3"] or ""):
            raise ValueError("expected nonnegative initial claim count")
        records[s, d] = int(row["c3"])
    if set(records) != FRAME:
        raise ValueError("missing report weeks")
    return {
        "schema": "institutional-lab/eta-539-or-wa/v1",
        "source": SOURCE,
        "map": MAP,
        "source_sha256": sha256(raw).hexdigest(),
        "rows": [{"week_ending": d, **{s: records[s, d] for s in STATES}} for d in DATES],
    }


def render(data):
    return json.dumps(data, indent=2, sort_keys=True) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    print(render(project(parser.parse_args().csv.read_bytes())), end="")

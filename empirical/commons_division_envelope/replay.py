"""Audit the fixed first-sitting cohort after the oath interval in Run512."""

import argparse
from dataclasses import asdict
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path

from institutional_lab.commons_division_envelope import margin_envelope

HERE = Path(__file__).resolve().parent
SOURCES = HERE / "sources.json"
DIVISIONS = ((1618,310),(1619,311),(1620,312),(1621,313),(1622,314))
IDs = tuple(key for key, _ in DIVISIONS)
COHORT = (
    (4993,"Keir Mather","Selby and Ainsty"),
    (4995,"Sarah Dyke","Somerton and Frome"),
    (4994,"Steve Tuckwell","Uxbridge and South Ruislip"),
)
DAY = "2023-09-04"


def exact_projection(payloads: dict[int, bytes]) -> list[dict]:
    """Project ordinary sides from the official named lists, not inferred from totals."""
    if set(payloads) != set(IDs):
        raise ValueError("missing or extra primary division record")
    result = []
    latest = None
    for requested, number in DIVISIONS:
        row = json.loads(payloads[requested])
        stamp = datetime.fromisoformat(row["Date"])
        if (row["DivisionId"] != requested or row["Number"] != number
                or stamp.date().isoformat() != DAY or stamp.tzinfo is not None
                or (latest is not None and latest >= stamp) or row["IsDeferred"] is not False):
            raise ValueError("mismatch of division ID, session number, time or method")
        latest = stamp
        votes = []
        for pid,person,seat in COHORT:
            hits = [(group,m) for group in ("Ayes","Noes","AyeTellers","NoTellers","NoVoteRecorded")
                    for m in row[group] if m["MemberId"] == pid]
            if len(hits) != 1:
                raise ValueError("member must map to exactly one recorded state")
            group, match = hits[0]
            if (group not in ("Ayes","Noes") or match["ProxyName"] is not None
                    or match["Name"] != person or match["MemberFrom"] != seat):
                raise ValueError("unexpected teller, proxy, missing ordinary ballot or wrong member")
            votes.append({"member_id":pid,"name":person,"constituency":seat,
                          "side":"aye" if group=="Ayes" else "no"})
        result.append({
            "division_id":requested,"number":row["Number"],"source_local_time":row["Date"],
            "title":row["Title"],"official_ayes":row["AyeCount"],"official_noes":row["NoCount"],
            "aye_names":len(row["Ayes"]),"no_names":len(row["Noes"]),
            "aye_tellers":len(row["AyeTellers"]),"no_tellers":len(row["NoTellers"]),
            "tracked":votes,
        })
    return result


def pins() -> dict:
    return json.loads(SOURCES.read_text(encoding="utf-8"))


def check_published_bytes(path: Path, ref: dict) -> bytes:
    raw = path.read_bytes()
    if len(raw) != ref["bytes"] or sha256(raw).hexdigest() != ref["sha256"]:
        raise ValueError(f"{path.name} does not match the pinned public snapshot")
    return raw


def check_originals(folder: Path) -> list[dict]:
    src = pins()["original_division_json"]
    out = exact_projection({n:check_published_bytes(folder/f"{n}.json",src[str(n)]) for n in IDs})
    official = json.loads(check_published_bytes(HERE/"observed.json",pins()["projection"]))
    if out != official:
        raise ValueError("raw division projection differs")
    return out


def report() -> dict:
    verified = check_published_bytes(HERE/"observed.json",pins()["projection"])
    rows = json.loads(verified)
    audits = []
    for row in rows:
        possible = {k["side"] for k in row["tracked"]}
        if not possible <= {"aye","no"}:
            raise ValueError("observed ordinary side required")
        c_a = sum(k["side"] == "aye" for k in row["tracked"])
        c_n = sum(k["side"] == "no" for k in row["tracked"])
        envelope = margin_envelope(row["official_ayes"],row["official_noes"],c_a,c_n)
        audits.append({
            "number":row["number"],**asdict(envelope),"strict_sign_preserved":envelope.fixed_other_sign,
            "official_minus_named_ayes":row["official_ayes"]-row["aye_names"],
            "official_minus_named_noes":row["official_noes"]-row["no_names"],
        })
    return {
        "schema":"institutional-lab/commons-division-envelope/v1",
        "projection_sha256":sha256(verified).hexdigest(),
        "observed_oath_sitting_date":DAY,
        "named_ordinary_cohort_ballots":sum(len(r["tracked"]) for r in rows),
        "documentary_rows":rows,
        "conditional_arithmetic":audits,
        "synthetic_boundary":{
            "initial_6_can_tie":asdict(margin_envelope(6,0,3,0)),
            "initial_5_can_flip":asdict(margin_envelope(5,0,3,0)),
        },
    }


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--raw-dir",type=Path)
    args=p.parse_args()
    if args.raw_dir:
        check_originals(args.raw_dir)
    print(json.dumps(report(),indent=2,sort_keys=True))

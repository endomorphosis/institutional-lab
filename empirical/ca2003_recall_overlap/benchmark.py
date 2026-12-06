"""Sharp conditional ballot overlap bounds from California's 2003 recall margins."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
BASE = "https://elections.cdn.sos.ca.gov/sov/2003-special/"
SOURCES = {
    "registration": ("reg.pdf", "2fd251bb25b7a2d745db7fba248f78e426a1fc17cf31775475fd4209d52a8c8c"),
    "question": ("recall_question.pdf", "cb769b44565e407181fc0059f1e6b118921a01c7ed2a09b9efa08572c6a7f972"),
    "governor": ("gov.pdf", "215747121f5a33d99c351a83717ce1ab112d8065d99877cc5f3abb9c5890595a"),
}
FIELDS = ("participation", "yes", "no", "question_not_cast", "winner")
STATE = "State Totals"
QUESTION_GAP = {"Santa Barbara": 6, STATE: 6}
NAME = r"([A-Za-z]+(?: [A-Za-z]+)*)"
INTEGER = r"((?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+))"
INTEGER_TAIL = r"(?![0-9,]|\.)"
LOCATORS = {
    "registration": "PDF pages 3–4, Voter Participation Statistics by County, Total",
    "question": "PDF pages 1–2, Recall Question, For / Against / Votes not Cast",
    "governor": "PDF pages 37–40, Governor, Arnold Schwarzenegger (ninth data column)",
}


def source_pins():
    return {key: {"url": BASE+file, "sha256": sha, "local_name": f"ca2003-{key}.pdf",
                  "locator": LOCATORS[key]} for key,(file,sha) in SOURCES.items()}


def load_pdfs(root):
    texts = {}
    for key,pin in source_pins().items():
        raw = (root/pin["local_name"]).read_bytes()
        if sha256(raw).hexdigest() != pin["sha256"]:
            raise ValueError(f"{key}: PDF digest mismatch")
        texts[key] = subprocess.run(["pdftotext","-layout","-","-"], input=raw,
                                    check=True,capture_output=True).stdout.decode()
    return extract(texts)


def parse_pages(text, indices, width, marker):
    pages = text.split("\f")
    if len(pages) <= indices[-1] or any(marker not in pages[i] for i in indices):
        raise ValueError(f"Missing pinned PDF page marker: {marker}")
    pattern = re.compile(NAME+(r"\s+"+INTEGER)*width+INTEGER_TAIL)
    rows = {}
    for i in indices:
        for line in pages[i].splitlines():
            for groups in pattern.findall(line):
                key = STATE if groups[0] == "State Total" else groups[0]
                if key in rows:
                    raise ValueError(f"Duplicate row: {key}")
                rows[key] = tuple(int(x.replace(",","")) for x in groups[1:])
    if len(rows) != 59 or STATE not in rows:
        raise ValueError("Expected 58 county rows and one printed statewide row")
    return rows


def extract(texts):
    if set(texts) != set(SOURCES):
        raise ValueError("Missing or unexpected raw source")
    reg = parse_pages(texts["registration"], (2,3), 6, "VOTER PARTICIPATION STATISTICS BY COUNTY")
    q = parse_pages(texts["question"], (0,1), 3, "SHALL GRAY DAVIS BE RECALLED")
    g = parse_pages(texts["governor"], (36,37,38,39), 11, "Arnold Schwarzenegger")
    if set(reg) != set(q) or set(q) != set(g):
        raise ValueError("County name join mismatch")
    if any(v[3]+v[4] != v[5] for v in reg.values()):
        raise ValueError("Precinct and absentee participation fail to reconcile")
    return {k:[reg[k][5],*q[k],g[k][8]] for k in sorted(reg)}


def overlap(n, a, b):
    if any(type(x) is not int for x in (n,a,b)) or not (0 <= a <= n and 0 <= b <= n):
        raise ValueError("Invalid common-frame margins")
    return [max(0,a+b-n),min(a,b)]


def witness(n, a, b, joint):
    low, high = overlap(n,a,b)
    if type(joint) is not int or not low <= joint <= high:
        raise ValueError("Unattainable requested intersection")
    return [[joint,a-joint],[b-joint,n-a-b+joint]]


def bounds(row):
    n,y,no,_,b = row
    yl,yu = overlap(n,y,b)
    return {
        "yes_and_winner": [yl,yu],
        "winner_without_yes": [b-yu,b-yl],
        "no_and_winner": overlap(n,no,b),
    }


def describe(rows):
    if len(rows) != 59 or STATE not in rows or "Santa Barbara" not in rows:
        raise ValueError("Expected full joined frame")
    for key, values in rows.items():
        if len(values) != len(FIELDS) or any(type(x) is not int or x < 0 for x in values):
            raise ValueError(f"Invalid source counts: {key}")
        n,y,no,not_cast,b = values
        if n-y-no-not_cast != QUESTION_GAP.get(key,0) or not 0 <= b <= n:
            raise ValueError(f"Unrecognized participation discrepancy: {key}")
    local = {k:v for k,v in sorted(rows.items()) if k != STATE}
    state = rows[STATE]
    if list(map(sum,zip(*local.values()))) != state:
        raise ValueError("County margins do not reconcile to printed statewide margins")
    local_bounds = {k:bounds(v) for k,v in local.items()}
    keys = tuple(bounds(state))
    stratified = {key:[sum(v[key][i] for v in local_bounds.values()) for i in (0,1)] for key in keys}
    yes_endpoints = [
        [[sum(witness(v[0],v[1],v[4],local_bounds[k]["yes_and_winner"][end])[i][j]
              for k,v in local.items()) for j in (0,1)] for i in (0,1)]
        for end in (0,1)]
    examples = {}
    for key in ("Alameda","Santa Barbara",STATE):
        n,y,_,_,b = rows[key]
        examples[key] = [witness(n,y,b,joint) for joint in overlap(n,y,b)]
    return {
        "schema": "institutional-lab/ca-2003-recall-overlap/v1",
        "event": "California 2003-10-07 special statewide election",
        "scope": ("Conditional common-participation-frame bounds; no ballot linkage, "
                  "causality or regime evidence. Positive unclassified difference is not imputed."),
        "counties": 58, "source_columns": list(FIELDS), "printed_statewide": dict(zip(FIELDS,state)),
        "participation_minus_reported_question_total_nonzero": QUESTION_GAP,
        "pooled_bounds": bounds(state), "county_stratified_bounds": stratified,
        "county_rows": {k:{"counts":v,"bounds":local_bounds[k]} for k,v in local.items()},
        "yes_by_winner_witness_layout": {"rows":["yes","not_yes"],"columns":["winner","not_winner"],
                                         "endpoint_order":["min_intersection","max_intersection"]},
        "selected_pooled_or_county_witnesses": examples,
        "county_stratified_statewide_witnesses": yes_endpoints,
    }


def encode(x):
    return json.dumps(x, sort_keys=True, separators=(",",":"))+"\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir",type=Path)
    args = parser.parse_args()
    retained = json.loads((HERE/"source_rows.json").read_bytes())
    if args.source_dir is not None and load_pdfs(args.source_dir) != retained:
        raise ValueError("Raw replay differs from retained counts")
    print(encode(describe(retained)),end="")

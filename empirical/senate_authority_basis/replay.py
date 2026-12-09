"""Replay Run514's fixed December 9 oath cohort and its observed authority bases."""
import argparse
from collections import Counter
from datetime import date, datetime
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
import subprocess
from xml.etree import ElementTree

from institutional_lab.senate_authority_basis import AuthoritySpell, summarize

HERE = Path(__file__).resolve().parent
START, STOP = date(2024, 12, 9), date(2025, 1, 3)
COHORT = (
    ("CA", "Adam B. Schiff", "S427", "Laphonza R. Butler", "B001320", "appointed", "2024-12-08"),
    ("NJ", "Andy Kim", "S426", "George S. Helmy", "H001097", "appointed", "2024-12-08"),
    ("NE", "Pete Ricketts", "S423", "Pete Ricketts", "R000618", "elected_unexpired", "2024-12-02"),
)
STATES = ("CALIFORNIA", "NEW JERSEY", "NEBRASKA")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def clean(text):
    """Normalize layout whitespace and line-end syllable breaks in the record."""
    return " ".join(re.sub(r"-\s*\n\s*(?=[a-z])", "", text).split())


def html_body(body):
    return clean(unescape(re.sub(r"<[^>]*>", "", body.decode("utf-8"))))


def pins():
    return json.loads((HERE / "sources.json").read_bytes())


def checked(path, pin):
    raw = path.read_bytes()
    require(len(raw) == pin["bytes"] and sha256(raw).hexdigest() == pin["sha256"],
            f"public snapshot pin mismatch: {path.name}")
    return raw


def receipt_vote(menu_payload, vote_payload):
    menu = ElementTree.fromstring(menu_payload)
    vote = ElementTree.fromstring(vote_payload)
    require(menu.tag == "vote_summary" and vote.tag == "roll_call_vote"
            and all((x.findtext("congress"), x.findtext("session"), x.findtext("congress_year"))
                    == ("118", "2", "2024") for x in (menu, vote)),
            "wrong roll-call index or session")
    matches = [v for v in menu.findall("votes/vote") if v.findtext("vote_date") == "09-Dec"]
    require(len(matches) == 1 and matches[0].findtext("vote_number") == "00317" and vote.findtext("vote_number") == "317",
            "December 9 roll-call coverage or vote number changed")
    stamp = datetime.strptime(clean(vote.findtext("vote_date")), "%B %d, %Y, %I:%M %p")
    require(stamp.date() == START and matches[0].findtext("issue") == vote.findtext("document/document_name")
            == "PN2016", "wrong day or nomination")
    members = vote.findall("members/member")
    observed = Counter(m.findtext("vote_cast") for m in members)
    recorded = {p: int(vote.findtext("count/" + tag) or 0)
                for p, tag in (("Yea","yeas"), ("Nay","nays"), ("Not Voting","absent"))}
    require(observed == recorded and not vote.findtext("count/present")
            and len({m.findtext("lis_member_id") for m in members}) == len(members) == 100
            and vote.findtext("vote_result") == "Nomination Confirmed",
            "named ballots, official totals, or result changed")
    require((int(matches[0].findtext("vote_tally/yeas")), int(matches[0].findtext("vote_tally/nays")))
            == (recorded["Yea"], recorded["Nay"]), "index totals changed")
    out = {}
    for state, holder, member_id, *_ in COHORT:
        hits = [m for m in members if m.findtext("lis_member_id") == member_id]
        require(len(hits) == 1 and hits[0].findtext("state") == state
                and hits[0].findtext("last_name") == holder.split()[-1], "oath cohort ballot ID mismatch")
        out[state] = hits[0].findtext("vote_cast")
    return {"number": 317, "document": "PN2016", "local_date_time": stamp.isoformat(timespec="minutes"),
            "index_numbers_on_oath_date": [317], "official_totals": recorded, "by_state": out}


def convert_received(raw, dec09_text):
    """Reconstruct the projected documentary row from exact, named official windows."""
    dec09 = clean(dec09_text)
    marker = dec09.index("CERTIFICATES OF APPOINTMENT")
    oaths = dec09.index("ADMINISTRATION OF OATHS OF OFFICE", marker)
    end = dec09.index("Congratulations, Senators", oaths)
    block = dec09[marker:oaths]
    ceremony = dec09[oaths:end]
    require("December 9, 2024" in ceremony
            and re.findall(r"Senator-designate, ([A-Z. ]+), escorted", ceremony)
            == ["ANDY KIM", "PETE RICKETTS", "ADAM B. SCHIFF"]
            and "subscribed to the oath in the Official Oath Book" in ceremony,
            "December 9 oath cohort or record order drift")
    appointment_index = raw["appointed.html"].decode("utf-8")
    rows = []
    for case, state_name in zip(COHORT, STATES, strict=True):
        state, holder, lis, prior, bioguide, basis, certificate = case
        heading = "STATE OF " + state_name
        cursor = block.index(heading)
        cert = block[cursor:block.index("[State Seal Affixed]", cursor)]
        require((heading + " CERTIFICATE OF " + ("APPOINTMENT" if basis=="appointed"
                 else "ELECTION FOR UNEXPIRED TERM")) in cert and holder.upper() in cert.upper(),
                "document type and holder, not ceremony label, establish basis")
        if basis == "appointed":
            require("do hereby appoint" in cert and prior.upper() in cert.upper()
                    and "this 8th day of December" in cert, "appointment predecessor/date")
        else:
            require("5th day of November 2024" in cert and "this 2nd day of December" in cert
                    and "3rd day of January, 2027" in cert, "Nebraska unexpired term/date")
        previous = [frag for frag in re.findall(r"<tr[^>]*>(.*?)</tr>", appointment_index, re.S)
                    if f"/search/bio/{bioguide}" in frag]
        require(len(previous) == 1 and prior in html_body(previous[0].encode())
                and {"CA":"Oct 3, 2023","NJ":"Sep 9, 2024","NE":"Jan 23, 2023"}[state]
                in html_body(previous[0].encode()), "prior appointee linkage")
        rows.append({"state": state, "holder": holder, "lis_member_id": lis,
                     "prior_holder":prior,"prior_basis":"appointed","prior_bioguide_id":bioguide,
                     "dec09_basis":basis,"credential_date":certificate,"oath_date":START.isoformat()})
    cert, oath = html_body(raw["dec19-certificate.html"]), html_body(raw["dec19-oath.html"])
    require("December 19, 2024" in cert and "December 19, 2024" in oath
            and "CERTIFICATE OF ELECTION FOR UNEXPIRED TERM" in cert
            and "on the 5th day of November, 2024, ADAM B. SCHIFF" in cert
            and "ending at noon on the 3rd day of January, 2025" in cert
            and "this 17th day of December" in cert
            and "The Senator-elect, Adam B. Schiff, escorted" in oath
            and "he subscribed to the oath in the Official Oath Book" in oath,
            "California later document, poll, exact term, issue date, or oath changed")
    history = html_body(raw["new-senators.html"])
    require("Also elected in the 2024 special election and sworn in on December 19, 2024; "
            "and elected in the 2024 general election and sworn in on January 3, 2025." in history
            and "Also elected in the 2024 general election and sworn in on January 3, 2025." in history,
            "Senate Historical Office later-oath corroboration changed")
    rows[0]["full_term_oath_outside_window"] = STOP.isoformat()
    rows[1]["full_term_oath_outside_window"] = STOP.isoformat()
    rows[0]["later_qualification"] = {"basis":"elected_unexpired","election_date":"2024-11-05",
                                      "credential_date":"2024-12-17","oath_date":"2024-12-19"}
    rows[2]["unexpired_election"] = {"election_date":"2024-11-05","term_end":"2027-01-03"}
    return {"oath_order":["NJ","NE","CA"], "cases":rows,
            "senate_roll_call":receipt_vote(raw["vote-menu.xml"], raw["vote317.xml"])}


def check_originals(folder):
    raw = {name: checked(folder / name, pin) for name, pin in pins()["raw"].items()}
    text = subprocess.run(["pdftotext","-q","-raw", "-", "-"], input=raw["dec09.pdf"],
                          check=True, stdout=subprocess.PIPE).stdout.decode("utf-8")
    computed = convert_received(raw, text)
    require(computed == observation(), "official source projection changed")
    return computed


def observation():
    return json.loads(checked(HERE / "observed.json", pins()["projection"]))


def report():
    obs = observation()
    rows = []
    for row in obs["cases"]:
        later = row.get("later_qualification")
        cut = date.fromisoformat(later["oath_date"]) if later else STOP
        holder = row["holder"]
        spells = [AuthoritySpell(holder,row["dec09_basis"],START,cut)]
        if later:
            spells.append(AuthoritySpell(holder,later["basis"],cut,STOP))
        rows.append({"state":row["state"],"new_person_at_cohort_oath":holder!=row["prior_holder"],
                     "new_basis_at_cohort_oath":row["dec09_basis"]!=row["prior_basis"],
                     **summarize(spells,START,STOP)})
    # Matched date-slot control only: delay the legal-basis label to end of the
    # window, but stipulate the same occupant and continuous coverage.
    control = summarize([AuthoritySpell(obs["cases"][0]["holder"],"appointed",START,STOP)],START,STOP)
    return {
        "schema":"institutional-lab/senate-authority-basis/v1",
        "projection_sha256":pins()["projection"]["sha256"],
        "half_open_calendar_window":[START.isoformat(),STOP.isoformat()],
        "documentary_rows":obs,
        "date_slot_accounting":rows,
        "synthetic_CA_no_basis_switch_before_window_end":control,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-dir", type=Path)
    args = parser.parse_args()
    if args.raw_dir:
        check_originals(args.raw_dir)
    print(json.dumps(report(), indent=2, sort_keys=True))

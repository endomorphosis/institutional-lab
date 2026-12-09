"""Exact documentary projection and fixed-other threshold calculations for Run515."""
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

from institutional_lab.house_agenda_threshold import AgendaDates, replacement_vote, signature_gate

HERE = Path(__file__).resolve().parent
CHK_ID = "G000606"
TITLE = "Adelita S. Grijalva"
PETITION_KEY = "119-9"
LEGISLATIVE_TARGET = {"committee": "Rules", "resolution": "H.Res.581", "vehicle": "H.R.185"}
VOTES = {
    285: ("2025-11-12", "H R 5371", "On Motion to Concur in the Senate Amendment",
          "YEA-AND-NAY", "strict_majority", "Nay", {"Yea":222, "Nay":209, "Present":0, "Not Voting":2}),
    289: ("2025-11-18", "H R 4405", "On Motion to Suspend the Rules and Pass",
          "2/3 RECORDED VOTE", "two_thirds_inclusive", "Aye", {"Aye":427, "No":1, "Present":0, "Not Voting":5}),
}
PINNED_NAMES = {"canvass.html", "oath.html", "petition.html", "calendar.html", "practice.pdf",
                "roll285.xml", "roll289.xml", "resolutions.html", "filed.pdf"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def clean(text):
    return " ".join(text.split())


def html_body(raw):
    return clean(unescape(re.sub(r"<[^>]*>", "", raw.decode("utf-8"))))


def pdf_text(raw, mode):
    p = subprocess.run(["pdftotext", mode, "-", "-"], input=raw,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
    return p.stdout.decode("utf-8")


def pinned_inputs(source):
    meta = json.loads((HERE / "sources.json").read_bytes())
    require(set(meta) == PINNED_NAMES, "missing or unexpected official document pin")
    rows = {}
    for name,pin in meta.items():
        raw = (source / name).read_bytes()
        require(len(raw) == pin["bytes"] and sha256(raw).hexdigest() == pin["sha256"],
                f"official snapshot pin mismatch: {name}")
        rows[name] = raw
    return rows


def signature_rows(raw):
    page = raw.decode("utf-8")
    first = page.index('data-label="No.">1.')
    last = page.index('id="nomatch"', first)
    snippet = page[first:last]
    require("Discharge Petition No. 9" in page and "H.Res. 581" in page
            and "Committee on Rules" in page and "September 2nd, 2025" in page,
            "wrong Clerk petition")
    signatures = []
    for row in snippet.split("</tr>"):
        ns = re.findall(r'data-label="No\.">(\d+)\.</td>', row)
        if not ns:
            continue
        member = re.findall(r'<a href="(?:/Members/|https?://bioguide\.congress\.gov/scripts/biodisplay\.pl\?index=)([A-Z][0-9]{6})"[^>]*>([^<]+)</a>', row)
        sd = re.findall(r'<span style="display:none;">(\d{2}/\d{2}/\d{4}) 00:00:00</span>', row)
        district = re.findall(r'data-label="District">(\d+)</td>',row)
        region = re.findall(r'data-label="State">([^<]+)</td>',row)
        require(len(ns)==len(member)==len(sd)==len(district)==len(region)==1,
                "ambiguous Clerk signature row")
        who, label = member[0]
        signatures.append({"ordinal":int(ns[0]),"member_id":who,"name":clean(unescape(label)),
                           "date":datetime.strptime(sd[0],"%m/%d/%Y").date().isoformat(),
                           "state":region[0],"district":int(district[0])})
    require([x["ordinal"] for x in signatures] == list(range(1,219)) and
            len({x["member_id"] for x in signatures}) == 218 and
            [x["date"] for x in signatures] == sorted(x["date"] for x in signatures),
            "Clerk petition ordinals, identities or dates drift")
    require(signatures[-2]["date"]=="2025-09-10" and signatures[-2]["member_id"]=="W000831" and
            signatures[-1] == {"ordinal":218,"member_id":CHK_ID,"name":TITLE,"date":"2025-11-12",
                               "state":"Arizona","district":7}
            and sum(x["date"] == "2025-11-12" for x in signatures)==1,
            "last distinct dated signers drift")
    return signatures


def floor_row(raw, number):
    day, document, question, roll_type, rule, expected_ballot, expected_totals = VOTES[number]
    root = ElementTree.fromstring(raw)
    meta = root.find("vote-metadata")
    require(root.tag=="rollcall-vote" and meta is not None and
            (meta.findtext("congress"),meta.findtext("session"),meta.findtext("rollcall-num"),
             meta.findtext("legis-num"),meta.findtext("vote-question"),meta.findtext("vote-type"),
             meta.findtext("vote-result")) == ("119","1st",str(number),document,question,roll_type,"Passed"),
            "wrong specific roll-call metadata")
    require(datetime.strptime(meta.findtext("action-date"),"%d-%b-%Y").date().isoformat()==day,
            "roll call date drift")
    names = root.findall("vote-data/recorded-vote")
    distinct = {x.find("legislator").get("name-id") for x in names}
    counts = Counter(clean(x.findtext("vote")) for x in names)
    total_xml = meta.find("vote-totals/totals-by-vote")
    official = {label:int(total_xml.findtext(tag)) for label,tag in zip(
                expected_totals,("yea-total","nay-total","present-total","not-voting-total"),strict=True)}
    require(official == expected_totals and set(counts) <= set(official) and counts == Counter(official) and len(distinct)==len(names) and None not in distinct,
            "official and named roll-call totals or identities drift")
    match = [x for x in names if x.find("legislator").get("name-id")==CHK_ID]
    require(len(match)==1 and match[0].find("legislator").get("state")=="AZ"
            and match[0].find("legislator").text=="Grijalva" and match[0].findtext("vote")==expected_ballot,
            "focal roll-call identity or action drift")
    return {"roll":number,"date":day,"document":document,"question":question,"rule":rule,
            "focal":expected_ballot,"focal_id":CHK_ID,"totals":official,"official_result":"passed"}


def project(raw):
    cert=html_body(raw["canvass.html"])
    require("Results Certified for CD7 Special Election General Canvass" in cert
            and "October 14, 2025" in cert and "held on September 23, 2025" in cert,
            "certification or poll date not established")
    oath=html_body(raw["oath.html"])
    require("Wednesday, November 12, 2025" in oath and TITLE in oath and
            "was administered the Oath of Office" in oath and "whole number of the House is 433" in oath
            and "was elected Representative to Congress for the Seventh Congressional District of Arizona" in oath,
            "oath, House count or official election identity drift")
    practice=clean(re.sub(r"-\s*\n\s*", "", pdf_text(raw["practice.pdf"],"-layout")))
    require("218 Members, regardless of the current whole number of the House" in practice,
            "House Practice threshold denominator not established")
    calendar=html_body(raw["calendar.html"])
    require(re.search(r"9\s+H\. Res\. 581, providing\s+Rules\s+Mr\. Massie\s+2\s+Nov\. 12\s+for consideration of\s+the bill \(H\.R\. 185\)",calendar)
            and "at least seven legislative days" in calendar and "majority of the total membership" in calendar,
            "House discharge calendar entry or procedural stage drift")
    history = re.search(r"H\. Res\. 581\.--(.*?)H\. Res\. 590\.--",html_body(raw["resolutions.html"]))
    require(history is not None and
            "Required signatures attained and entered Nov. 12, 2025. Discharge Calendar." in history[1] and
            "Laid on the table pursuant to H. Res. 879 Nov. 19, 2025" in history[1],
            "calendar entry/tabling or alternative route not established")
    names=signature_rows(raw["petition.html"])
    file_text = pdf_text(raw["filed.pdf"],"-raw")
    section = file_text.split("MOTION TO DISCHARGE A",1)[1].split("EXECUTIVE COMMUNICATIONS",1)[0]
    require("NOVEMBER 12, 2025." in section and "H. Res. 581" in section
            and [int(x) for x in re.findall(r"(?m)^(\d+)\.\s",section)] == [x["ordinal"] for x in names]
            and re.search(r"217\. James R\.\s+Walkinshaw\.",section)
            and re.search(r"218\. Adelita S\.\s+Grijalva\.",section),
            "printed motion docket, ordinal sequence, or final signers differ from ledger")
    distribution = Counter(x["date"] for x in names)
    return {
        "office":{"district":"AZ-07","winner_id":CHK_ID,"winner":TITLE,"poll":"2025-09-23",
                  "certification":"2025-10-14","oath":"2025-11-12","seated_whole_number_on_oath_date":433},
        "agenda":{"petition_id":PETITION_KEY,"target":LEGISLATIVE_TARGET,"filed":"2025-09-02",
                  "entry":"2025-11-12","calendar_number":2,"tabled":"2025-11-19","table_via":"H.Res.879",
                  "threshold":218,"legislative_wait_norm":7,"date_granularity":"civil date, not timestamp",
                  "signatures_by_date":dict(sorted(distribution.items())),
                  "record_signature_ordinals_cross_checked":len(names),"preceding_signer":names[-2],
                  "focal_signer":names[-1]},
        "roll_calls":[floor_row(raw[f"roll{n}.xml"],n) for n in VOTES]
    }


def analyze(observed):
    o,a = observed["office"],observed["agenda"]
    same,alt = observed["roll_calls"]
    require(same["roll"] == 285 and alt["roll"] == 289 and alt["document"] == "H R 4405"
            and alt["rule"]=="two_thirds_inclusive" and a["target"]==LEGISLATIVE_TARGET
            and a["threshold"]==218 and a["table_via"]=="H.Res.879",
            "different roll-call comparison or procedural docket")
    require(o["winner_id"]==a["focal_signer"]["member_id"]==same["focal_id"]==alt["focal_id"]
            and a["focal_signer"]["ordinal"]==a["record_signature_ordinals_cross_checked"]
            ==sum(a["signatures_by_date"].values())==218
            and a["signatures_by_date"].get(a["focal_signer"]["date"])==1
            and a["focal_signer"]["date"]==same["date"]==o["oath"],
            "unmatched signer, cohort or observation dates")
    ds=AgendaDates(*(date.fromisoformat(x) for x in
       (o["poll"],o["certification"],o["oath"],a["focal_signer"]["date"],a["entry"],alt["date"],a["tabled"])))
    other = a["focal_signer"]["ordinal"] - 1
    fixed = signature_gate(other,a["threshold"])
    seated_error = signature_gate(other,o["seated_whole_number_on_oath_date"]//2+1)
    votes = {}
    for ballot in (same,alt):
        yes_label,no_label = ("Aye","No") if ballot["roll"]==289 else ("Yea","Nay")
        votes[str(ballot["roll"])] = replacement_vote(
            ballot["totals"][yes_label],ballot["totals"][no_label],ballot["rule"],
            "affirmative" if ballot["focal"]==yes_label else "negative")
    return {
        "schema":"house-agenda-threshold-v1","evidence":observed,
        "calendar_day_lags":ds.calendar_day_lags(),
        "held_other_signatures":fixed,
        "wrong_seated_denominator_diagnostic":seated_error,
        "held_other_floor_ballots":votes,
        "synthetic_near_boundary_vote":replacement_vote(2,1,"two_thirds_inclusive","affirmative"),
        "not_identified":{"within_day_timing":None,"legislative_days_calendar_review":None,
                          "alternate_passage_causal_effect":None,"counterfactual_passage_date":None}
    }


def encode(x):
    return (json.dumps(x,indent=2,sort_keys=True,ensure_ascii=True)+"\n").encode()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources",type=Path)
    parser.add_argument("--write",action="store_true",help="write new checked projections from official originals")
    args=parser.parse_args()
    base=HERE / "observed.json"
    out=HERE / "report.json"
    require(args.sources is not None or not args.write,"refuse to write without verified originals")
    data=project(pinned_inputs(args.sources)) if args.sources else json.loads(base.read_bytes())
    result=analyze(data)
    if args.write:
        base.write_bytes(encode(data))
        out.write_bytes(encode(result))
    else:
        require(base.read_bytes()==encode(data) and out.read_bytes()==encode(result),"projection or replay drift")
    print(json.dumps({"observed_sha256":sha256(encode(data)).hexdigest(),
                      "report_sha256":sha256(encode(result)).hexdigest()},sort_keys=True))


if __name__=="__main__":
    main()

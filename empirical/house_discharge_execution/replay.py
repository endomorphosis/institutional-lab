"""Reproduce the observed Rule XV special-order path and held-input contrasts."""
import argparse
from collections import Counter
from dataclasses import replace
from datetime import date, datetime
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
import subprocess
from xml.etree import ElementTree

from institutional_lab.house_agenda_threshold import replacement_vote, signature_gate
from institutional_lab.house_discharge_execution import DischargeInputs, MATURITY_DAYS, SIGNATURES_REQUIRED

HERE = Path(__file__).resolve().parent
BALLOTS = ("Yea", "Nay", "Present", "Not Voting")
MISSING = "Not in roll"
IDS = {"Golden":"G000592", "LaLota":"L000598", "Lawler":"L000599", "Grijalva":"G000606"}
FILED, ENTRY, NOTICE, MOTION, FINAL = (
    "2025-06-04", "2025-11-17", "2025-12-09", "2025-12-10", "2025-12-11",
)
STAGES = {
    321: ("discharge_motion", MOTION, "H RES 432", "On Motion to Discharge", "17:42", (222,200,0,11)),
    331: ("special_rule", FINAL, "H RES 432", "On Agreeing to the Resolution", "15:03", (232,194,0,7)),
    332: ("bill", FINAL, "H R 2550", "On Passage", "16:43", (231,195,0,7)),
}
NAMES = {"petition.html", "filed.pdf", "calendar.html", "notice.html", "motion.html",
         "final.html", "notice-day.pdf", "call-up-day.html", *(f"roll{n}.xml" for n in STAGES)}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=True) + "\n").encode()


def flat(value):
    return " ".join(value.split())


def html_body(raw):
    return flat(unescape(re.sub(r"<[^>]*>", "", raw.decode("utf-8").replace("\x00", ""))))


def pdf_text(raw, mode):
    p = subprocess.run(["pdftotext", mode, "-", "-"], input=raw,
                       capture_output=True, check=True)
    return p.stdout.decode("utf-8")


def pinned_inputs(source):
    meta = json.loads((HERE / "sources.json").read_bytes())
    require(set(meta) == NAMES, "unexpected or missing official source pin")
    rows = {name:(source / name).read_bytes() for name in sorted(meta)}
    for name, raw in rows.items():
        require(len(raw) == meta[name]["bytes"] and sha256(raw).hexdigest() == meta[name]["sha256"],
                f"official snapshot pin mismatch: {name}")
    return rows


def signature_rows(raw):
    page = raw.decode("utf-8")
    require(all(x in page for x in ("Discharge Petition No. 6", "H.Res. 432",
                                   "June 4th, 2025", "Committee on Rules")),
            "wrong Clerk petition")
    data = page.split('data-label="No.">1.', 1)
    require(len(data) == 2 and 'id="nomatch"' in data[1], "signature table not found")
    snippet = 'data-label="No.">1.' + data[1].split('id="nomatch"', 1)[0]
    rows = []
    for row in snippet.split("</tr>"):
        ns = re.findall(r'data-label="No\.">(\d+)\.</td>', row)
        if not ns:
            continue
        members = re.findall(
            r'<a href="(?:/Members/|https?://bioguide\.congress\.gov/scripts/biodisplay\.pl\?index=)'
            r'([A-Z][0-9]{6})"[^>]*>([^<]+)</a>', row)
        dates = re.findall(r'<span style="display:none;">(\d{2}/\d{2}/\d{4}) 00:00:00</span>', row)
        require(len(ns) == len(members) == len(dates) == 1, "ambiguous Clerk signature row")
        rows.append({"ordinal":int(ns[0]), "id":members[0][0], "name":flat(unescape(members[0][1])),
                     "date":datetime.strptime(dates[0], "%m/%d/%Y").date().isoformat()})
    return rows


def roll_row(raw, number):
    stage, day, doc, question, clock, expected_totals = STAGES[number]
    root = ElementTree.fromstring(raw)
    meta = root.find("vote-metadata")
    require(root.tag == "rollcall-vote" and meta is not None, "invalid roll-call XML")
    keys = ("congress", "session", "chamber", "rollcall-num", "legis-num", "vote-question",
            "vote-type", "vote-result", "majority")
    require(tuple(meta.findtext(key) for key in keys) == (
        "119", "1st", "U.S. House of Representatives", str(number), doc, question,
        "YEA-AND-NAY", "Passed", "R"),
        "wrong roll-call metadata")
    require(datetime.strptime(meta.findtext("action-date"), "%d-%b-%Y").date().isoformat() == day
            and meta.find("action-time").get("time-etz") == clock, "roll date or local time drift")
    totals_xml = meta.find("vote-totals/totals-by-vote")
    tags = ("yea-total", "nay-total", "present-total", "not-voting-total")
    require(tuple(int(totals_xml.findtext(tag)) for tag in tags) == expected_totals,
            "official roll totals drift")
    ballots, speaker = {}, []
    for row in root.findall("vote-data/recorded-vote"):
        m = row.find("legislator")
        i = m.get("name-id")
        require(i not in ballots and m.get("role") in {"legislator", "speaker"}, "duplicate or invalid voting identity")
        ballots[i] = row.findtext("vote")
        if m.get("role") == "speaker":
            speaker.append(i)
    require(speaker == ["J000299"], "roll speaker label or identity drift")
    return {"roll":number, "stage":stage, "date":day, "eastern_time":clock, "document":doc,
            "question":question, "result":"passed", "speaker_id":speaker[0], "ballots":ballots}


def extract_procedure(raw):
    cal = html_body(raw["calendar.html"])
    require("December 9, 2025" in cal
            and re.search(r"6\s+H\. Res\. 432, providing\s+Rules\s+Mr\. Golden of\s+3\s+Nov\. 17\s+for consideration of\s+Maine\s+the bill \(H\.R\. 2550\)", cal)
            and all(x in cal for x in (
                "majority of the total membership", "at least seven legislative days",
                "within two legislative days after the day", "shall immediately consider the resolution")),
            "calendar entry or ordinary rule wording drift")
    notice = html_body(raw["notice.html"])
    require(all(x in notice for x in (
        "Tuesday, December 9, 2025", "Mr. GOLDEN of Maine", "I rise to provide notice",
        "Did the gentleman sign the petition?", "I did, Mr. Speaker",
        "within 2 legislative days after the intent to offer such motion")),
        "qualifying notice drift")
    before = flat(re.sub(r"ad-\s*\n\s*journed", "adjourned", pdf_text(raw["notice-day.pdf"], "-raw")))
    after = html_body(raw["call-up-day.html"])
    require("December 9, 2025" in before and "The House met at 12 p.m. and adjourned at 8:14 p.m." in before
            and all(x in after for x in (
                "Wednesday, December 10, 2025", "The House met at 10 a.m. and adjourned at 10 p.m.",
                "motion to discharge the Committee on Rules", "Roll No. 321",
                "Consideration is expected to resume tomorrow, December 11th")),
            "adjournment, first subsequent legislative day, or resumed consideration drift")
    motion = html_body(raw["motion.html"])
    first, separator, second = motion.partition("So the motion to discharge was agreed to.")
    require(separator and all(x in first for x in (
        "call up the motion to discharge previously noticed", "the noes appeared to have it",
        "demand the yeas and nays", "[Roll No. 321]"))
        and all(x in second for x in (
            "H. Res. 432", "Without objection, the previous question is ordered on the resolution.",
            "the ayes appeared to have it", "Mr. GUTHRIE", "clause 8 of rule XX",
            "further proceedings on this question will be postponed.")),
        "discharge, tentative voice indications or separate postponed adoption drift")
    final = html_body(raw["final.html"])
    require(all(x in final for x in (
        "Thursday, December 11, 2025", "The House passed H.R. 2550",
        "Roll No. 332", "the House agreed to H. Res. 432",
        "Roll No. 331", "considered on Wednesday, December 10th")),
        "separate special order and final bill passage not established")
    return {
        "petition":"119-6", "committee":"Rules", "resolution":"H.Res.432", "bill":"H.R.2550",
        "filed":FILED, "calendar_number":3, "calendar_entry":ENTRY,
        "notice_date":NOTICE, "notice_member_id":IDS["Golden"],
        "call_up_date":MOTION, "call_up_legislative_day_offset":1,
        "consideration_started":MOTION, "rule_adoption":FINAL, "house_passage":FINAL,
        "tentative_discharge_voice_indication":"noes", "tentative_special_rule_voice_indication":"ayes",
        "special_rule_recorded_vote_postponed":"Rule XX clause 8",
    }


def project(raw):
    procedure = extract_procedure(raw)
    sig = signature_rows(raw["petition.html"])
    printed = pdf_text(raw["filed.pdf"], "-raw").split("MOTION TO DISCHARGE A", 1)
    require(len(printed) == 2, "printed motion missing")
    block = printed[1].split("EXECUTIVE COMMUNICATIONS", 1)[0]
    nums = [int(x) for x in re.findall(r"(?m)^(\d+)\.\s", block)]
    require("NOVEMBER 17, 2025." in block and "H. Res. 432" in block
            and nums == list(range(1, SIGNATURES_REQUIRED + 1))
            and re.search(r"217\. Nick\s+LaLota\.", block) and re.search(r"218\. Michael\s+Lawler\.", block),
            "printed motion ordinals or last pair drift")
    procedure["printed_ordinals_cross_checked"] = len(nums)
    return {"procedure":procedure, "signers":sig,
            "roll_calls":[roll_row(raw[f"roll{n}.xml"], n) for n in STAGES]}


def counts(rows):
    c = Counter(rows)
    require(set(c) <= set(BALLOTS) | {MISSING}, "unrecognized ballot")
    return {k:c[k] for k in (*BALLOTS, MISSING)}


def analyze(data):
    proc, signatures, rolls = data["procedure"], data["signers"], data["roll_calls"]
    require((proc["petition"], proc["resolution"], proc["bill"], proc["notice_member_id"],
             proc["filed"], proc["calendar_entry"], proc["notice_date"], proc["call_up_date"],
             proc["consideration_started"], proc["rule_adoption"], proc["house_passage"],
             proc["call_up_legislative_day_offset"], proc["calendar_number"],
             proc["printed_ordinals_cross_checked"]) == (
                 "119-6", "H.Res.432", "H.R.2550", IDS["Golden"], FILED, ENTRY, NOTICE, MOTION,
                 MOTION, FINAL, FINAL, 1, 3, SIGNATURES_REQUIRED), "wrong case or procedure clock")
    id_pattern = re.compile(r"[A-Z][0-9]{6}")
    signer_ids = {row["id"] for row in signatures}
    days = [row["date"] for row in signatures]
    require([row["ordinal"] for row in signatures] == list(range(1, SIGNATURES_REQUIRED + 1))
            and len(signer_ids) == SIGNATURES_REQUIRED and all(id_pattern.fullmatch(i) for i in signer_ids)
            and all(date.fromisoformat(x).isoformat() == x for x in days)
            and days == sorted(days) and days[0] == FILED and days[-2:] == [ENTRY, ENTRY]
            and days.count(ENTRY) == 2 and [x["id"] for x in signatures[-2:]] == [IDS["LaLota"], IDS["Lawler"]]
            and proc["notice_member_id"] in signer_ids and IDS["Grijalva"] not in signer_ids,
            "petition identity, membership or date drift")
    require([row["roll"] for row in rolls] == list(STAGES), "floor stages omitted, reordered or repeated")
    join, yeas = {}, {}
    for row in rolls:
        key = row["roll"]
        stage, day, doc, question, clock, expected = STAGES[key]
        require((row["stage"], row["date"], row["document"], row["question"], row["eastern_time"],
                 row["result"]) == (stage, day, doc, question, clock, "passed"),
                "roll stage or recorded metadata mismatch")
        b = row["ballots"]
        require(len(b) == 433 and all(id_pattern.fullmatch(i) for i in b)
                and set(b.values()) <= set(BALLOTS) and tuple(counts(b.values())[k] for k in BALLOTS) == expected
                and all(b.get(i) == "Yea" for i in IDS.values())
                and row["speaker_id"] == "J000299" and b.get(row["speaker_id"]) == "Nay",
                "roll identities, totals or focal ballots drift")
        sign = counts(b.get(i,MISSING) for i in signer_ids)
        nonsign = counts(v for i,v in b.items() if i not in signer_ids)
        y,n = expected[:2]
        yes_required = (y + n)//2 + 1
        yeas[key] = {i for i,v in b.items() if v == "Yea"}
        join[str(key)] = {
            "stage":stage, "all_roll_entries":len(b), "total":dict(zip(BALLOTS, expected, strict=True)),
            "petition_signers":sign, "other_roll_entries":{k:nonsign[k] for k in BALLOTS},
            "signer_ids_not_in_roll":sorted(signer_ids - b.keys()),
            "affirmatives_required_at_observed_denominator":yes_required,
            "non_signer_yeas_required_at_observed_denominator":max(0,yes_required-sign["Yea"]),
            "speaker_ballot":b[row["speaker_id"]],
            "one_yea_slot":replacement_vote(y,n,"strict_majority","affirmative"),
            "illustrative_member_ballots":{label:{"signed":i in signer_ids,"ballot":b[i]}
                                           for label,i in IDS.items()},
        }
    transitions = {}
    for a,b in ((321,331),(331,332),(321,332)):
        added, removed = yeas[b] - yeas[a], yeas[a] - yeas[b]
        transitions[f"{a}_to_{b}"] = {
            "yea_ids_added":sorted(added), "yea_ids_removed":sorted(removed),
            "signer_yeas_added":len(added & signer_ids), "signer_yeas_removed":len(removed & signer_ids),
        }

    # The chair's documented recognition under the rule is the maturity witness,
    # not an independent computation of the elapsed legislative days.
    base = DischargeInputs(len(signer_ids), True, MATURITY_DAYS, True, True,
                           proc["call_up_legislative_day_offset"],
                           *(join[str(n)]["one_yea_slot"]["variants"]["affirmative"]["passes"] for n in STAGES))
    controls = {
        "ordinary_path_witness":{},
        "without_one_signer":{"signatures":217},
        "without_calendar_entry":{"calendar_entered":False},
        "premature":{"elapsed_legislative_days":6},
        "without_qualifying_notice":{"qualified_notice":False},
        "without_designation":{"designated":False},
        "same_day_slot":{"notice_offset":0},
        "second_day_slot":{"notice_offset":2},
        "late_slot":{"notice_offset":3},
        "discharge_vote_fails":{"discharge_pass":False},
        "rule_vote_fails":{"special_rule_pass":False},
        "bill_vote_fails":{"bill_pass":False},
    }
    start = date.fromisoformat(ENTRY)
    return {
        "schema":"house-discharge-execution-v1", "procedure":proc,
        "civil_days_after_calendar_entry":{k:(date.fromisoformat(proc[k])-start).days
                                           for k in ("notice_date", "call_up_date", "house_passage")},
        "held_other_signatures":signature_gate(len(signer_ids)-1, SIGNATURES_REQUIRED),
        "clerk_signatures_on_entry_date":signatures[-2:],
        "roll_crosswalk":join, "yea_set_transitions":transitions,
        "maturity_witness":{"ordinary_threshold":MATURITY_DAYS,
                            "basis":"recorded Rule XV recognition, not an independent elapsed-day reconstruction"},
        "held_input_execution":{k:replace(base,**v).outcome() for k,v in controls.items()},
        "not_identified":{"exact_elapsed_legislative_days_before_notice":None,
                          "designation_timestamp":None,"why_member_not_in_roll":None,
                          "causal_effect_of_signing_on_ballot":None,
                          "counterfactual_alternate_route":None,"enactment":None},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    require(args.sources or not args.write, "refuse to write without verified originals")
    obs, report = HERE / "observed.json", HERE / "report.json"
    data = project(pinned_inputs(args.sources)) if args.sources else json.loads(obs.read_bytes())
    result = analyze(data)
    if args.write:
        obs.write_bytes(encode(data))
        report.write_bytes(encode(result))
    else:
        require(obs.read_bytes() == encode(data) and report.read_bytes() == encode(result),
                "projection or replay drift")
    print(json.dumps({"observed_sha256":sha256(encode(data)).hexdigest(),
                      "report_sha256":sha256(encode(result)).hexdigest()}, sort_keys=True))


if __name__ == "__main__":
    main()

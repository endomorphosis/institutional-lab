"""Replay a closed, indexed 118th House petition cohort and two alternate routes."""

import argparse
from collections import Counter
from datetime import date, datetime
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
from xml.etree import ElementTree

from empirical.house_discharge_execution.replay import encode, flat, require
from institutional_lab.house_discharge_cohort import AgendaOutcome, suspension_required_yeas
from institutional_lab.house_discharge_execution import SIGNATURES_REQUIRED

HERE = Path(__file__).resolve().parent
BALLOTS = ("Yea", "Nay", "Present", "Not Voting")
MISSING = "Not in roll"
CASES = {11: (961, 5863, 219, True), 16: (1410, 82, 456, False)}
NAMES = {"clerk-list1.html", "clerk-list2.html", "house-calendar-118-final.pdf",
         "resolution-history.html", "bill-history.html", "joint-history.html", "clerk-p11.html", "clerk-p16.html",
         "roll219.xml", "roll456.xml"}
BODY = r"(H\.\s*(?:J\.\s*Res\.|Res\.|R\.))\s*(\d+)"
GPO_DAY = r"([A-Z][a-z]+\.?) (\d{1,2}), (20\d\d)"


def iso(day):
    for fmt in ("%B %d, %Y", "%b %d, %Y"):
        try:
            return datetime.strptime(day.replace("Sept.", "Sep").replace(".", ""), fmt).date().isoformat()
        except ValueError:
            pass
    raise ValueError(f"unrecognized source date: {day}")


def measure(kind, number):
    return f"{''.join(kind.split())}{number}"


def listing(raw):
    text = raw.decode("utf-8")
    blocks = re.split(r"Discharge Petition No\. (\d+)</div>", text)
    rows = []
    for no, section in zip(blocks[1::2], blocks[2::2], strict=True):
        header = section.split('class="view-petition-button"', 1)[0]
        require("Description:" in header, "missing Clerk filing description")
        links = set(re.findall(r'href="/DischargePetition/(\d{10})(?:\?Page=2)?"', section))
        target = re.findall(r'aria-label="Bill Number: '+BODY+r'"', section)
        filed = re.findall(r'<label>Petition Date:</label>\s+([A-Z][a-z]+ \d{1,2})(?:st|nd|rd|th), (20\d\d)', section)
        require(len(links) == len(target) == len(filed) == 1 and "118th Congress" in section,
                "ambiguous Clerk filing identity or date")
        day = iso(", ".join(filed[0]))
        link = links.pop()
        require(link == day.replace("-", "") + f"{int(no):02d}", "Clerk link / petition number disagreement")
        rows.append({"petition":int(no), "subject":measure(*target[0]), "filed":day, "clerk_id":link})
    return rows


def printed_index(raw):
    rows = []
    for page, xmin, width in [(296,283,217),(297,60,220),(297,283,217)]:
        res = subprocess.run(
            ["pdftotext","-f",str(page),"-l",str(page),"-layout","-x",str(xmin),
             "-W",str(width),"-H","792","-","-"],
            input=raw, capture_output=True, check=True,
        ).stdout.decode()
        parts = re.split(r"(?m)^\s*(\d+)\. Discharge the Committee", res)
        require("DISCHARGE PETITIONS" in parts[0], "wrong printed index crop")
        for no, rest in zip(parts[1::2], parts[2::2], strict=True):
            rest = re.sub(r"(?<=[a-z])-\n\s+(?=[a-z])", "", rest)
            f = re.search(r"Filed\s+([A-Z][a-z]+\s+\d{1,2},\s+20\d\d)\.\s+"+BODY, rest)
            require(f, "missing printed petition filing")
            rows.append((int(no), iso(flat(f[1])), measure(f[2], f[3])))
    return rows


def measure_histories(raw, kind):
    txt = raw.decode("utf-8")
    require("January 3, 2025 - 118th Congress, 2nd Session" in txt, "wrong final measure history")
    blocks = re.split(r"(?m)^"+re.escape(kind)+r" (\d+)(?: \([^\n]*\))?\.\-\- ", txt)
    filings, reached, suspended = [], {}, {}
    for number, body in zip(blocks[1::2], blocks[2::2], strict=True):
        text = flat(body)
        if kind == "H.R." and int(number) in {case[1] for case in CASES.values()}:
            vote = re.search(r"Rules suspended\. Passed House( amended)? "+GPO_DAY+
                             r"; Roll No\. (\d+): (\d+)-(\d+)\.", text)
            require(vote and int(number) not in suspended, "missing or ambiguous bill history vote")
            amended, mon, day, year, n, yea, nay = vote.groups()
            suspended[int(number)] = (int(n), iso(f"{mon} {day}, {year}"), bool(amended), int(yea), int(nay))
        fs = re.findall(r"Discharge petition filed "+GPO_DAY+r"; Pet\. 118-\s*(\d+)\.", text)
        if not fs:
            require("Required signatures attained and entered" not in text, "missing filing for attained threshold")
            continue
        require(len(fs) == 1, "ambiguous filing on a measure")
        fm, fd, fy, n = fs[0]
        filed = iso(f"{fm} {fd}, {fy}")
        filings.append((int(n), filed, measure(kind, number)))
        if "Required signatures attained and entered" not in text:
            require("Discharge Calendar" not in text, "unclassified calendar evidence")
            continue
        events = re.search(r"Required signatures attained and entered "+GPO_DAY+r"\. "
                           r"Discharge Calendar\. Laid on table "+GPO_DAY+r"\.", text)
        bill = re.search(r"bill \(H\.R\. (\d+)\)", text)
        require(events and bill and kind == "H. Res." and "Passed House" not in text,
                "unexpected endpoint for calendar-listed special order")
        em, ed, ey, tm, td, ty = events.groups()
        require(int(n) not in reached, "duplicate calendar petition history")
        reached[int(n)] = {"res":int(number), "bill":int(bill[1]), "filed":filed,
                           "entry":iso(f"{em} {ed}, {ey}"), "tabled":iso(f"{tm} {td}, {ty}")}
    return filings, reached, suspended


def signatures(raw, no, common):
    text = raw.decode("utf-8")
    require(f"Discharge Petition No. {no}</" in text
            and re.search(r"H\.Res\.\s+" + str(common["res"]) + r"\b", text)
            and re.search(r"H\.R\.\s+" + str(common["bill"]) + r"\b", text)
            and "Committee on Rules" in text and "118th Congress" in text,
            "wrong detail petition")
    data = text.split('data-label="No.">1.', 1)
    require(len(data) == 2 and 'id="nomatch"' in data[1], "signature table not found")
    snippet = 'data-label="No.">1.' + data[1].split('id="nomatch"', 1)[0]
    rows = []
    for row in snippet.split("</tr>"):
        ns = re.findall(r'data-label="No\.">(\d+)\.</td>', row)
        if not ns:
            continue
        members = re.findall(
            r'<a href="(?:/Members/|https?://bioguide\.congress\.gov/scripts/biodisplay\.pl\?index=)'
            r'([A-Z][0-9]{6})"[^>]*>[^<]+</a>', row)
        days = re.findall(r'<span style="display:none;">(\d{2}/\d{2}/\d{4}) 00:00:00</span>', row)
        require(len(ns) == len(members) == len(days) == 1, "ambiguous signer row")
        rows.append([int(ns[0]), members[0], datetime.strptime(days[0], "%m/%d/%Y").date().isoformat()])
    return rows


def roll(raw, number, bill, amended):
    root = ElementTree.fromstring(raw)
    meta = root.find("vote-metadata")
    require(root.tag == "rollcall-vote" and meta is not None, "invalid roll XML")
    keys = ("congress", "session", "chamber", "rollcall-num", "legis-num", "vote-type", "vote-result")
    require(tuple(meta.findtext(k) for k in keys) == (
        "118","2nd","U.S. House of Representatives",str(number),f"H R {bill}","2/3 YEA-AND-NAY","Passed"),
        "wrong roll identity, threshold or outcome")
    question = "On Motion to Suspend the Rules and Pass" + (", as Amended" if amended else "")
    require(meta.findtext("vote-question") == question, "wrong roll question")
    ballots = {}
    for row in root.findall("vote-data/recorded-vote"):
        code = row.find("legislator").get("name-id")
        vote = row.findtext("vote")
        require(re.fullmatch(r"[A-Z][0-9]{6}",code) and code not in ballots and vote in BALLOTS,
                "invalid or repeated roll identity or vote")
        ballots[code] = vote
    totals = Counter(ballots.values())
    tags = ("yea-total","nay-total","present-total","not-voting-total")
    require([totals[k] for k in BALLOTS] ==
            [int(meta.findtext("vote-totals/totals-by-vote/" + tag)) for tag in tags],
            "member records disagree with roll totals")
    return {"roll":number, "date":datetime.strptime(meta.findtext("action-date"),"%d-%b-%Y").date().isoformat(),
            "question":question,"ballots":ballots}


def extract(raw):
    filings = listing(raw["clerk-list1.html"]) + listing(raw["clerk-list2.html"])
    require([(r["petition"],r["filed"],r["subject"]) for r in filings]
            == printed_index(raw["house-calendar-118-final.pdf"]),
            "printed index and Clerk filings disagree")
    histories, reached, suspended = [], {}, {}
    for name, kind in (("resolution", "H. Res."), ("bill", "H.R."), ("joint", "H.J. Res.")):
        other_filings, other_reached, other_suspended = measure_histories(raw[f"{name}-history.html"],kind)
        histories.extend(other_filings)
        require(not (reached.keys() & other_reached.keys()), "duplicate reached petition")
        reached.update(other_reached)
        suspended.update(other_suspended)
    require([(r["petition"],r["filed"],r["subject"]) for r in filings] == sorted(histories),
            "Clerk filing and measure action history disagree")
    require(set(reached) == set(CASES), "closed reached cohort changed")
    rows = []
    for n, (res, bill, number, amended) in CASES.items():
        events = reached[n]
        require((res,bill)==(events["res"],events["bill"]), "resolution and bill pairing drift")
        passage = roll(raw[f"roll{number}.xml"], number, bill, amended)
        totals = Counter(passage["ballots"].values())
        require(suspended.get(bill) == (number, passage["date"], amended, totals["Yea"], totals["Nay"]),
                "calendar bill history and roll disagree")
        rows.append({"petition":n, "events":events,
                     "signers":signatures(raw[f"clerk-p{n}.html"], n, events), "passage":passage})
    return {"filings":filings, "reached":rows}


def counts(votes):
    c = Counter(votes)
    require(set(c) <= {*BALLOTS,MISSING}, "invalid observed ballot")
    return {k:c[k] for k in (*BALLOTS,MISSING)}


def analyze(data):
    filings = data["filings"]
    require([r["petition"] for r in filings] == list(range(1,21)), "need all 20 distinct filings")
    require([r["petition"] for r in data["reached"]] == sorted(CASES), "incomplete reached cohort")
    output = []
    for row in data["reached"]:
        n, events, signers, vote = (row[k] for k in ("petition","events","signers","passage"))
        res, bill, number, amended = CASES[n]
        require((events["res"],events["bill"],vote["roll"]) == (res,bill,number),
                "wrong matched measure path")
        filing = filings[n-1]
        f, e, p, t = map(date.fromisoformat, (events["filed"],events["entry"],vote["date"],events["tabled"]))
        require(f <= e <= p <= t and filing["filed"] == f.isoformat()
                and filing["subject"] == f"H.Res.{res}", "invalid chronology or filing match")
        ordinals, ids, days = zip(*signers, strict=True)
        require(list(ordinals) == list(range(1,SIGNATURES_REQUIRED+1))
                and len(set(ids)) == SIGNATURES_REQUIRED
                and all(re.fullmatch(r"[A-Z][0-9]{6}",i) for i in ids)
                and days == tuple(sorted(days)) and days[-1] == e.isoformat()
                and all(f <= date.fromisoformat(d) <= e for d in days), "invalid signature identities or clock")
        ballots = vote["ballots"]
        require(all(re.fullmatch(r"[A-Z][0-9]{6}",i) and v in BALLOTS for i,v in ballots.items()),
                "invalid recorded ballots")
        expected = "On Motion to Suspend the Rules and Pass" + (", as Amended" if amended else "")
        require(vote["question"] == expected, "not a verified alternate suspension question")
        signed_ids = set(ids)
        signed = counts(ballots.get(i,MISSING) for i in ids)
        other = counts(v for i,v in ballots.items() if i not in signed_ids)
        y,nay = (signed[x]+other[x] for x in ("Yea","Nay"))
        minimum = suspension_required_yeas(y+nay)
        require(y >= minimum, "observed roll failed the stipulated suspension threshold")
        # The own rule is tabled, not documented as adopted. Leave the
        # discharge-motion flag unidentified; both values yield the same endpoint.
        endpoints = {AgendaOutcome(True, motion, False, False, True).completions()
                     for motion in (False, True)}
        require(len(endpoints) == 1, "endpoint depends on unclassified motion")
        (direct, alternate), = endpoints
        output.append({
            "petition":n,"calendar_entry":e.isoformat(),"rule_tabled":t.isoformat(),
            "house_passage":p.isoformat(),"roll":number,"amended_in_motion":amended,
            "ordinal_218_id":ids[-1], "ordinal_218_vote":ballots.get(ids[-1], MISSING),
            "recorded_signer_votes":signed,"other_listed_votes":other,
            "discharge_motion_action":None,
            "file_to_entry_civil_days":(e-f).days,"entry_to_passage_civil_days":(p-e).days,
            "entry_to_tabling_civil_days":(t-e).days,
            "passage_to_tabling_civil_days":(t-p).days,
            "yea_nay_cast":y+nay,"minimum_yeas_fixed_cast":minimum,
            "observed_yea_margin_over_minimum":y-minimum,
            "additional_yeas_needed_over_recorded_signer_yeas":max(0,minimum-signed["Yea"]),
            "additional_yeas_needed_even_if_all_218_signed_yes":max(0,minimum-SIGNATURES_REQUIRED),
            "direct_passage_recorded":direct,"suspension_passage_recorded":alternate,
        })
    return {
        "congress":118,"scope":"filed Rule XV petitions in both sessions; downstream outcomes only for calendar entrants",
        "filed":len(filings),"calendar_entered":len(output),
        "not_calendar_entered":len(filings)-len(output),
        "downstream_outcome_unclassified":len(filings)-len(output),
        "calendar_entered_with_passage_by_any_traced_route":sum(
            r["direct_passage_recorded"] or r["suspension_passage_recorded"] for r in output),
        "calendar_entered_with_direct_passage":sum(r["direct_passage_recorded"] for r in output),
        "calendar_entered_with_suspension_passage":sum(r["suspension_passage_recorded"] for r in output),
        "reached":output,
        "boundary":"observed path counts; no causal effect, maturity/notice inference, or transport to regime parameters",
    }


def replay(source=None):
    observed = (HERE / "observed.json").read_bytes()
    if source is not None:
        manifest = json.loads((HERE / "sources.json").read_bytes())
        require(set(manifest) == NAMES, "unexpected or missing official source pin")
        raw = {}
        for name, pin in manifest.items():
            raw[name] = (source / name).read_bytes()
            require(len(raw[name]) == pin["bytes"] and sha256(raw[name]).hexdigest() == pin["sha256"],
                    f"official snapshot pin mismatch: {name}")
        require(encode(extract(raw)) == observed, "official extraction differs from frozen observation")
    result = encode(analyze(json.loads(observed)))
    require(result == (HERE / "report.json").read_bytes(), "computed report differs")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path)
    print(replay(parser.parse_args().sources).decode(), end="")

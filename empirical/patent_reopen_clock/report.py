"""One adjudicated reopening clock and synthetic evidence-ablation controls."""
import argparse
import calendar
from datetime import date, timedelta
import hashlib
import itertools
import json
from pathlib import Path
import re
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
SWITCHES = ("payment","notice","current_reply","payment_link","confirmed","reopened_after","after_reply")


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def verify_source(directory):
    p = read("sources.json")["final_decision_2010"]
    source = directory / p["local_name"]
    data = source.read_bytes()
    if len(data) != p["bytes"] or hashlib.sha256(data).hexdigest() != p["sha256"]:
        raise ValueError("historical decision source pin mismatch")
    raw = subprocess.check_output(["pdftotext","-layout",str(source),"-"],encoding="utf-8")
    pages = raw.split("\f")

    def compact(t):
        return "".join(t.lower().split())

    anchors = {
        2: ("onapril5,2005", "onjune27,2005", "originallymailedjune26,2006",
            "august1,2006", "reopeningprosecution"),
        3: ("onjuly26,2007", "onseptember27,2007", "reapplication",
            "february26,2008","adjustmentof30days","842days","1067days"),
        5: ("thelaterofthedate", "reopenedafterallowance"),
        6: ("applicationisagainincondition", "onseptember27,2007",
            "issuefeetransmittal", "alloutstandingrequirements"),
        7: ("periodofadjustmentof30daysiscorrect", "225")
    }
    for i, patterns in anchors.items():
        page = compact(pages[i-1])
        for token in patterns:
            if token not in page:
                raise ValueError(f"source evidence missing on page {i}: {token}")

    # The PDF text layer on page 1 misreads the contention's printed glyphs.
    with tempfile.TemporaryDirectory() as work:
        prefix = Path(work)/"p"
        subprocess.run(["pdftoppm","-f","1","-l","1","-r","230","-png",str(source),str(prefix)],
                       check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
        scan = subprocess.check_output(["tesseract",str(prefix)+"-1.png","stdout"],
                                       encoding="utf-8",stderr=subprocess.PIPE)
        if re.search(r"which is\s+872\W*days after\s+4 months",scan) is None:
            raise ValueError("printed contention not reproduced from first-page image")
    return len(p["pdf_pages"])


def bind(events, as_of):
    """Retrospective evidence binder, not a reconstruction of current rules."""
    days = [date.fromisoformat(r["day"]) for r in events]
    if any(a>=b for a,b in zip(days,days[1:])):
        raise ValueError("source events need strict date order")
    seen,active,trigger = set(),None,None
    for day,event in zip(days,events):
        if day>as_of:
            break
        k = event["type"]
        if k=="notice":
            active,trigger = event["cycle"],None
        elif k=="reopen":
            active,trigger = None,None
        elif k=="fee_received":
            if event["payment"] in seen:
                raise ValueError("duplicate receipt identifier")
            seen.add(event["payment"])
        elif k=="reply":
            if (trigger is None and active is not None and event["cycle"]==active
                and event["payment"] in seen and event["confirmed"] is True):
                trigger = day
        else:
            raise ValueError("unknown historical event type")
    return trigger


def plus_months(day,n):
    y,m = divmod(day.year*12+day.month-1+n,12)
    return date(y,m+1,min(day.day,calendar.monthrange(y,m+1)[1]))


def elapsed(trigger,issued,fixed_days=False):
    if trigger is None:
        return None
    if issued<trigger:
        raise ValueError("issue precedes accepted trigger")
    cutoff = trigger+timedelta(days=120) if fixed_days else plus_months(trigger,4)
    return dict(trigger=trigger.isoformat(),cutoff=cutoff.isoformat(),days=max(0,(issued-cutoff).days))


def iso_or_none(d):
    return d.isoformat() if d else None


def build():
    o = read("observations.json")
    events = o["events"]
    issue = date.fromisoformat(o["issued"])
    first_fee = date.fromisoformat(o["contention"]["receipt_date"])
    new_notice = date.fromisoformat(events[-2]["day"])
    trigger = bind(events,issue)
    if trigger is None:
        raise ValueError("adjudicated trigger not reproducible")
    accepted = elapsed(trigger,issue)
    history = dict(adjudicated=accepted,
                   adjudicated_total=o["adjudicated_total_pta_days"],
                   first_fee_counterfactual=elapsed(first_fee,issue),
                   fresh_notice_counterfactual=elapsed(new_notice,issue),
                   fixed_120_counterfactual=elapsed(trigger,issue,True),
                   printed_contention=o["contention"],
                   readiness=[dict(as_of=r["day"],trigger=iso_or_none(bind(events,date.fromisoformat(r["day"]))))
                              for r in events]+[dict(as_of=o["issued"],trigger=trigger.isoformat())])
    if accepted["days"] != o["adjudicated_component_days"]:
        raise ValueError("adjudicated clock did not match disposition")

    rows = []
    for flags in itertools.product((False,True),repeat=len(SWITCHES)):
        paid,notice,reply,linked,confirmed,reopened,after = flags
        case = events[:1]+(events[1:2] if paid else [])+events[2:4]
        if notice:
            case += events[4:5]
        case += [dict(events[-1],cycle="new" if reply else "old",
                      payment="receipt-A" if linked else "missing",confirmed=confirmed)]
        if reopened:
            case += [dict(day="2007-10-01",type="reopen")]
        as_of = issue if after else new_notice
        rows.append(dict(zip(SWITCHES,flags),trigger=iso_or_none(bind(case,as_of))))
    qualified = sum(r["trigger"] is not None for r in rows)
    return dict(historical=history, synthetic=dict(cases=len(rows),qualified=qualified,
                abstained=len(rows)-qualified,rows=rows))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir",type=Path)
    parser.add_argument("--output",type=Path,required=True)
    opt = parser.parse_args()
    if opt.source_dir is not None:
        verify_source(opt.source_dir)
    opt.output.write_text(json.dumps(build(),indent=2,sort_keys=True)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()

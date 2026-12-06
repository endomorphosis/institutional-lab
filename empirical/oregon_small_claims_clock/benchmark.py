"""Finite Oregon small-claims version/service clock diagnostic; not case guidance."""
import argparse
from datetime import date, timedelta
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
CUTOFF = date(2026, 1, 1)
DURATIONS = (14, 30)
FILINGS = (date(2025, 12, 31), CUTOFF, date(2026, 1, 2))
SERVICE = date(2026, 1, 6)
CHECK_OFFSETS = (0, 14, 15, 20, 30, 31)
WITHIN = "within_baseline_window"
PAST = "past_baseline_window"
SOURCES = {
    "session_law": {
        "name": "oregon-2025orLaw0197.pdf",
        "url": "https://www.oregonlegislature.gov/bills_laws/lawsstatutes/2025orLaw0197.pdf",
        "sha256": "5cc2cbdd825dd5b1a680111d370b53f1d148d7454d17535768cf948de09b5e8e",
        "locator": "2025 chapter 197, sections 1 and 6, pages 1–2",
    },
    "statewide_notice": {
        "name": "oregon-SC-ClmNotice.pdf",
        "url": "https://www.courts.oregon.gov/forms/Documents/SC-ClmNotice.pdf",
        "sha256": "6d66800e8ec0e9f78d765f9db6f3df0753f0280db58692462682e07df6600d5e",
        "locator": "Jan 2026 notice, page 3",
    },
    "clackamas_help": {
        "name": "oregon-clackamas-smallclaims-fed.html",
        "url": "https://www.courts.oregon.gov/courts/clackamas/programs-services/Pages/smallclaims-fed.aspx",
        "sha256": "e8f440e434132fe5d0bedcc06c47aba8d4443d578f364d4aee098fa7b99272e2",
        "locator": "Small claims explanatory panel, snapshot retrieved 2026-12-06",
    },
}


def verify_sources(root):
    texts = {}
    for key, pin in SOURCES.items():
        path = root / pin["name"]
        data = path.read_bytes()
        if sha256(data).hexdigest() != pin["sha256"]:
            raise ValueError(f"{key}: raw source digest mismatch")
        if path.suffix == ".pdf":
            data = subprocess.run(["pdftotext", "-raw", "-", "-"], input=data,
                                  capture_output=True, check=True).stdout
        texts[key] = " ".join(data.decode("utf-8").replace("ser-\nvice", "service").split())
    expected = {
        "session_law": (r"CHAPTER 197 AN ACT HB 2463",
                       r"SECTION 1\. ORS 46\.455 is amended to read:",
                       r"Within \[14\] 30 days after the date of service of the notice and claim upon the defendant as provided in ORS 46\.445",
                       r"SECTION 6\..*?apply to claims filed in a small claims department on or after the effective date",
                       r"Effective date January 1, 2026"),
        "statewide_notice": (r"Within 30 DAYS\* after receiving this notice",
                             r"Page 3 of 3.*?\(Jan 2026\)"),
        "clackamas_help": (r"serves it on the defendant, the defendant has 14 days",),
    }
    for key, patterns in expected.items():
        if not all(re.search(pattern, texts[key]) for pattern in patterns):
            raise ValueError(f"{key}: required source anchor not found")


def duration(filing):
    return DURATIONS[filing >= CUTOFF]


def status(elapsed, days):
    return WITHIN if elapsed <= days else PAST


def evaluate(filing, qualifying_service, as_of):
    """Date inputs are synthetic; service must already be established externally."""
    if (type(as_of) is not date or
            any(x is not None and type(x) is not date for x in (filing, qualifying_service))):
        raise ValueError("expected date or unknown filing/service and a known check date")
    if filing is None:
        # A filing cannot postdate an already-known qualifying service or
        # the check date in this fixture's chronology. Only the later
        # version can be ruled out from such an upper bound.
        latest_filing = qualifying_service if qualifying_service is not None else as_of
        durations = DURATIONS if latest_filing >= CUTOFF else (DURATIONS[0],)
    else:
        durations = (duration(filing),)
    error = None
    if filing is not None and qualifying_service is not None and filing > qualifying_service:
        error = "service_before_filing"
    elif qualifying_service is not None and qualifying_service > as_of:
        error = "check_before_service"
    elif filing is not None and filing > as_of:
        error = "check_before_filing"
    unresolved = [k for k, v in (("filing", filing), ("qualifying_service", qualifying_service))
                  if v is None]
    elapsed = (as_of - qualifying_service).days if qualifying_service and not error else None
    candidates = []
    for days in durations if not error else ():
        candidates.append({
            "duration_days": days,
            "deadline": (qualifying_service + timedelta(days=days)).isoformat() if elapsed is not None else None,
            "status": status(elapsed, days) if elapsed is not None else None,
        })
    return {
        "filing": filing.isoformat() if filing else None,
        "clock_start": qualifying_service.isoformat() if elapsed is not None else None,
        "check": as_of.isoformat(), "elapsed_days": elapsed,
        "missing": unresolved, "invalid_chronology": error,
        "candidates": candidates,
        "status": candidates[0]["status"] if not unresolved and not error else None,
    }


def compare(filing, service, check):
    elapsed = (check-service).days
    return {
        "always_14": status(elapsed, 14),
        "always_30": status(elapsed, 30),
        "service_date_version": status(elapsed, duration(service)),
        "filing_as_clock_start": status((check-filing).days, duration(filing)),
    }


def report():
    rows = []
    mismatch = {}
    for filing in FILINGS:
        for i in CHECK_OFFSETS:
            check = SERVICE + timedelta(days=i)
            x = evaluate(filing, SERVICE, check)
            x["shortcuts"] = compare(filing, SERVICE, check)
            for k, val in x["shortcuts"].items():
                mismatch[k] = mismatch.get(k, 0) + (val != x["status"])
            rows.append(x)
    return {
        "schema": "institutional-lab/oregon-small-claims-clock/v1",
        "cutoff": CUTOFF.isoformat(), "authority": "Oregon Laws 2025 chapter 197 §§1,6",
        "guide_comparison": {"statewide_notice_days": 30, "clackamas_snapshot_days": 14},
        "complete_rows": rows,
        "shortcut_status_mismatches": mismatch,
        "unknown_filing": [evaluate(None, SERVICE, SERVICE+timedelta(days=i)) for i in CHECK_OFFSETS],
        "unknown_service": evaluate(CUTOFF, None, date(2026, 1, 26)),
        "invalid_chronology": [evaluate(filing, service, check) for filing, service, check in (
            (date(2026, 1, 7), SERVICE, date(2026, 1, 26)),
            (CUTOFF, SERVICE, date(2026, 1, 5)))],
        "scope": "Synthetic calendar-day baseline, not a computed real case deadline or outcome.",
    }


def encode(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(",", ":")) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path)
    args = parser.parse_args()
    if args.source_dir is not None:
        verify_sources(args.source_dir)
    print(encode(report()), end="")

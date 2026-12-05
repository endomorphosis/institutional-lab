"""Reconcile Georgia's published March 2019 benefit calendar, not actual receipts."""
import argparse
from datetime import date
from fractions import Fraction
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent


class ScheduleHTML(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cells = []
        self.current = None
        self.text = []

    def handle_starttag(self, tag, attrs):
        if tag in ("td", "th"):
            self.current = []

    def handle_data(self, data):
        self.text.append(data)
        if self.current is not None:
            self.current.append(data)

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.current is not None:
            self.cells.append(" ".join("".join(self.current).split()))
            self.current = None


def _verified_bytes(folder, source):
    data = (folder / source["file"]).read_bytes()
    if len(data) != source["bytes"] or hashlib.sha256(data).hexdigest() != source["sha256"]:
        raise ValueError(f"not the pinned source: {source['file']}")
    return data


def verify_sources(folder, spec):
    source = spec["georgia"]
    page = ScheduleHTML()
    page.feed(_verified_bytes(folder, source).decode("utf-8"))
    ranges = [c for c in page.cells if re.fullmatch(r"[0-9]{2}-[0-9]{2}", c)]
    days = [int(m[1]) for c in page.cells if (m := re.fullmatch(r"([0-9]+)(?:th|st|nd|rd)", c))]
    expected = source["regular_days_by_suffix_band"]
    if ranges != [r for r, _ in expected] or days != [d for _, d in expected]:
        raise ValueError("chart disagrees with transcription")
    text = " ".join(" ".join(page.text).split())
    # Check small factual markers, not unrelated boilerplate or incidental dates.
    for marker in ("February 20, 2019", "about March 2", "half of their monthly benefits"):
        if marker not in text:
            raise ValueError("missing published calendar marker")
    examples = re.findall(r"last issuance on Jan\.\s*(\d+) will receive their first March issuance within (\d+) days", text)
    if [(date(2019, 1, int(d)).isoformat(), int(n)) for d, n in examples] != list(
        map(tuple, reversed(source["illustrative_prior_issuance_dates_and_agency_labeled_days"]))
    ):
        raise ValueError("published examples disagree with transcription")
    _verified_bytes(folder, spec["gao_context"])


def scheduled_fraction(as_of, early, full, fraction):
    """Cumulative scheduled fraction, without modeling spending or receipt."""
    if not early <= full or not 0 < fraction < 1:
        raise ValueError("unordered dates or nonpartial first tranche")
    if as_of >= full:
        return Fraction(1)
    return fraction if as_of >= early else Fraction(0)


def report(folder=None):
    spec = json.loads((HERE / "source.json").read_text())
    if folder is not None:
        verify_sources(folder, spec)
    source = spec["georgia"]
    first = date.fromisoformat(source["first_scheduled"])
    fraction = Fraction(*source["first_fraction"])
    if not 0 < fraction < 1:
        raise ValueError("expected a partial tranche")
    bands = {}
    for suffix, day in source["regular_days_by_suffix_band"]:
        regular = first.replace(day=day)
        lead = (regular - first).days
        if lead <= 0 or suffix in bands:
            raise ValueError("invalid or duplicated suffix band")
        bands[suffix] = {
            "regular_and_full_scheduled_date": regular.isoformat(),
            "elapsed_days_first_to_full": lead,
            "full_advance_days_vs_unsplit_regular_date": 0,
            "scheduled_fraction_days_gained_vs_unsplit_regular_date": str(fraction * lead),
        }
    examples = {}
    for prior, agency_days in source["illustrative_prior_issuance_dates_and_agency_labeled_days"]:
        elapsed = (first - date.fromisoformat(prior)).days
        if elapsed <= 0:
            raise ValueError("invalid prior example")
        examples[prior] = {
            "agency_labeled_days_to_first_march_tranche": agency_days,
            "elapsed_calendar_days_to_first_march_tranche": elapsed,
            "strictly_intervening_calendar_dates": elapsed - 1,
        }
    return {
        "scope": "March 2019 announced ongoing Georgia SNAP schedule, not realized account receipts",
        "first_scheduled_date": first.isoformat(),
        "first_scheduled_fraction": str(fraction),
        "total_scheduled_fraction": "1",
        "suffix_bands_not_household_counts": bands,
        "prior_issuance_examples_not_linked_to_suffix_bands": examples,
        "sources": {k: {f: v[f] for f in ("url", "sha256", "publication_date")} for k, v in spec.items()},
    }


def pretty(data):
    return json.dumps(data, sort_keys=True, indent=2) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, help="verify the pinned public artifacts")
    args = parser.parse_args()
    print(pretty(report(args.source_dir)), end="")


if __name__ == "__main__":
    main()

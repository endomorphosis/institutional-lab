"""Single-request portability clock: synthetic, observation-cutoff conformance cases."""

from dataclasses import asdict, dataclass, replace
from datetime import date
import json

GUIDE = {
    "url": "https://www.hud.gov/sites/dfiles/PIH/documents/HCV-Guidebook_Housing-Search-and-Leasing-Chapter_June-2025.pdf",
    "filename": "hud-search-leasing-june-2025.pdf",
    "bytes": 704551,
    "sha256": "5166f8ef71e5403bcc33a5bc434b9e874a91139f4dbc2084f5ee468ab58cd9d9",
    "pages": [20, 21],
}
FORM = {
    "url": "https://www.hud.gov/sites/dfiles/OCHCO/documents/52665.pdf",
    "filename": "hud-52665.pdf",
    "bytes": 481132,
    "sha256": "9344ab9bc93e346098a94b87394a92913020f879b34284b56e555c6bdf8888a6",
    "page": 2,
}
CFR_PREFIX = "https://www.ecfr.gov/on/2026-12-03/title-24/subtitle-B/chapter-IX/part-982/"
CFR = {name: CFR_PREFIX + path for name, path in (
    ("term", "subpart-G/section-982.303"),
    ("contract", "subpart-G/section-982.305"),
    ("portability", "subpart-H/section-982.355"),
)}


@dataclass(frozen=True)
class Receipt:
    day: int
    recorded: int


@dataclass(frozen=True)
class Decision:
    written_notice: Receipt
    result: str


@dataclass(frozen=True)
class Contract:
    effective: int
    execution: Receipt
    payer: str


@dataclass(frozen=True)
class Case:
    origin_expiry: int
    arrived: int
    issued: int
    baseline_expiry: int
    filing: Receipt | None = None
    decision: Decision | None = None
    contract: Contract | None = None


def _days(*values):
    if any(type(v) is not int or v < 0 for v in values):
        raise ValueError("day indices must be nonnegative integers")


def _receipt(value, lower):
    if not isinstance(value, Receipt):
        raise ValueError("missing dated receipt")
    _days(value.day, value.recorded)
    if not lower <= value.day <= value.recorded:
        raise ValueError("receipt timing or recording order invalid")


def _check(case):
    _days(case.origin_expiry, case.arrived, case.issued, case.baseline_expiry)
    if case.arrived > case.origin_expiry:
        raise ValueError("outside scope: expired at arrival requires an origin extension determination")
    if not case.arrived <= case.issued <= case.baseline_expiry:
        raise ValueError("invalid receiver issuance or expiration order")
    if case.baseline_expiry < case.origin_expiry + 30:
        raise ValueError("receiver baseline term ends before the origin expiry plus 30 days")
    if case.filing is not None:
        _receipt(case.filing, case.issued)
    if case.decision is not None:
        if case.filing is None or case.filing.day > case.baseline_expiry:
            raise ValueError("decision requires a timely filing in this fixture")
        notice = case.decision.written_notice
        _receipt(notice, case.filing.day)
        if notice.recorded < case.filing.recorded or case.decision.result not in ("approved", "denied"):
            raise ValueError("invalid written decision evidence")
    if case.contract is not None:
        if case.decision is None or case.decision.result != "approved":
            raise ValueError("this fixture requires a linked written approval before the contract")
        notice = case.decision.written_notice
        hap = case.contract
        _days(hap.effective)
        _receipt(hap.execution, notice.day)
        if (hap.effective < notice.day or hap.execution.recorded < notice.recorded
                or hap.execution.day > hap.effective + 60 or hap.payer not in ("absorbed", "billed")):
            raise ValueError("contract outside modeled chronology or payer scope")


def resumed_expiry(baseline, filed, notice):
    _days(baseline, filed, notice)
    if filed > min(baseline, notice):
        raise ValueError("expected timely filing and later or same-day notice")
    return baseline + (notice - filed)


def observe(case, cutoff, filings_complete_through=None):
    """Return what the synthetic record supports as of a calendar-day close.

    Completeness is supplied, not inferred. It concerns the first filing
    stream only. A decision absent from the visible prefix is not known.
    The projection starts with known voucher issuance/term configuration.
    """
    _check(case)
    _days(cutoff)
    if filings_complete_through is not None:
        _days(filings_complete_through)
        if filings_complete_through > cutoff:
            raise ValueError("filing coverage cannot certify future dates")

    expiry = case.baseline_expiry
    filing = case.filing
    timely = filing is not None and filing.day <= expiry
    visible = filing is not None and filing.recorded <= cutoff
    if (filing is not None and not visible and filings_complete_through is not None
            and filing.day <= filings_complete_through):
        raise ValueError("claimed filing completeness contradicts the dated trace")
    endpoint = {
        "cutoff": cutoff,
        "filed_on": None,
        "written_notice_on": None,
        "toll_days": None,
        "remaining_search_days": None,
        "resumed_expiry": None,
        "contract": None,
    }

    def status(label):
        return {**endpoint, "status": label}

    if cutoff < case.issued:
        return status("not_yet_issued")
    if not visible:
        if filings_complete_through is None or filings_complete_through < min(cutoff, expiry):
            return status("filing_evidence_incomplete")
        if cutoff > expiry:
            return status("no_timely_filing")
        endpoint["remaining_search_days"] = expiry - cutoff
        return status("search_open_no_recorded_filing")

    endpoint["filed_on"] = filing.day
    if not timely:
        return status("late_first_filing")
    decision = case.decision
    if decision is None or decision.written_notice.recorded > cutoff:
        # Do not claim the administration has not acted; only the written
        # notice has not been observed. The displayed balance is at filing.
        endpoint["remaining_search_days"] = expiry - filing.day
        return status("timely_filing_no_visible_notice")

    notice_day = decision.written_notice.day
    endpoint["written_notice_on"] = notice_day
    endpoint["toll_days"] = notice_day - filing.day
    resumed = resumed_expiry(expiry, filing.day, notice_day)
    endpoint["resumed_expiry"] = resumed
    if decision.result == "denied":
        endpoint["remaining_search_days"] = max(0, resumed - cutoff)
        return status("written_denial_search_open" if cutoff <= resumed else "written_denial_search_expired")

    hap = case.contract
    if hap is None or hap.execution.recorded > cutoff:
        return status("written_approval_no_visible_hap")
    endpoint["contract"] = asdict(hap)
    return status("hap_effective_and_visible" if hap.effective <= cutoff else "hap_visible_not_yet_effective")


def guide_denial_example():
    # Translate the June 2025 guidebook's month/day example to elapsed days.
    epoch = date(2025, 5, 1)

    def day(month, date_of_month):
        return (date(2025, month, date_of_month) - epoch).days

    filed, denied = day(5, 15), day(5, 24)
    # The guidebook's example tests the arithmetic only, not portability.
    return resumed_expiry(day(6, 29), filed, denied), day(7, 8)


def report():
    base = Case(origin_expiry=60, arrived=45, issued=50, baseline_expiry=90)
    timely = replace(base, filing=Receipt(85, 85))
    noticed = replace(timely, decision=Decision(Receipt(105, 107), "approved"))
    billed = replace(noticed, contract=Contract(110, Receipt(112, 114), "billed"))
    absorbed = replace(billed, contract=replace(billed.contract, payer="absorbed"))
    early = replace(billed, filing=Receipt(55, 55), decision=Decision(Receipt(60, 60), "approved"))
    denial = replace(timely, decision=Decision(Receipt(105, 105), "denied"))
    late = replace(base, filing=Receipt(92, 92))
    executed_early = replace(noticed, contract=Contract(110, Receipt(108, 108), "billed"))
    examples = (
        ("timely_billed", billed, ((85, 85), (95, 95), (106, 106), (107, 107), (110, 110),
                                  (112, 112), (114, 114))),
        ("timely_absorbed", absorbed, ((95, 95), (114, 114))),
        ("same_billed_endpoint_earlier_approval", early, ((95, 95), (114, 114))),
        ("written_denial", denial, ((95, 95), (105, 105), (110, 110), (111, 111))),
        ("no_observed_filing", base, ((90, 90), (95, 89), (95, 90))),
        ("late_first_filing", late, ((92, 92),)),
        ("executed_before_effective", executed_early, ((108, 108), (110, 110))),
    )
    modeled, printed = guide_denial_example()
    if modeled != printed:
        raise ArithmeticError("HUD guidebook date control does not reconcile")
    return {
        "schema": "institutional-lab/portability-single-request-clock/v1",
        "evidence_class": "synthetic source-backed conformance, no household data",
        "regulations": CFR,
        "guide": GUIDE,
        "form": FORM,
        "guide_arithmetic_control": {"resumed_expiry_elapsed_day": modeled, "reference_elapsed_day": printed},
        "cases": [
            {"name": name, "input": asdict(case), "observations": [
                {"filings_complete_through": coverage, **observe(case, cutoff, coverage)}
                for cutoff, coverage in cutoffs
            ]}
            for name, case, cutoffs in examples
        ],
    }


def pretty():
    return json.dumps(report(), indent=2, sort_keys=True) + "\n"


if __name__ == "__main__":
    print(pretty(), end="")

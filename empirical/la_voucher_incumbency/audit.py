"""Audit two LA voucher homeownership reporting endpoints, not linked spells."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

SOURCES = Path(__file__).with_name("sources.json")
SCHEMA = "institutional-lab/la-voucher-incumbency/v1"


def _parse_program(page, year):
    """Use the narrative keyed to HACLA, not a neighboring category/count."""
    text = " ".join(page.split())
    narratives = re.findall(
        r"Section 8 Homeownership Program in 2000, HACLA has successfully assisted "
        r"(\d+) clients (?:to become|in becoming) homeowners\. Of (?:the|those) "
        r"(\d+) clients, (\d+) are still (.+?)currently suspended for new enrollments\.",
        text, flags=re.IGNORECASE)
    if len(narratives) != 1:
        raise ValueError("expected exactly one HACLA voucher homeownership narrative")
    total, repeated_total, active, tail = narratives[0]
    count = int(active)
    mean = re.search(
        rf"As of December 31, {year}(?: and of the (\d+) participants receiving assistance,|,)\s*"
        r"the average housing assistance payment for (?:the homeownership program|the (\d+) participants)"
        r" is \$\s*(\d+)\.(\d{2})\.", tail)
    if total != repeated_total or mean is None:
        raise ValueError("inconsistent duplicate count or missing dated HAP quote")
    seen = [int(x) for x in mean.groups()[:2] if x is not None]
    if seen != [count]:
        raise ValueError("mean HAP denominator differs from assisted count")
    continuous = bool(re.search(r"6th Cycle Continuous Since the inception", text)) if year == 2025 else None
    return dict(as_of=f"{year}-12-31", cumulative_clients_assisted_into_homeownership=int(total),
                participants_receiving_assistance=count,
                mean_hap_cents=100 * int(mean[3]) + int(mean[4]),
                new_enrollment_suspended_in_narrative=True,
                continuous_implementation_label=continuous)


def verify_sources(directory, sources):
    for row in sources:
        path = directory / row["filename"]
        data = path.read_bytes()
        if len(data) != row["bytes"] or sha256(data).hexdigest() != row["sha256"]:
            raise ValueError(f"raw source changed: {path.name}")
        page = subprocess.check_output(["pdftotext", "-raw", "-f", str(row["page"]), "-l",
                                        str(row["page"]), str(path), "-"], text=True)
        observation = {k: v for k, v in row.items() if k not in
                       {"filename", "url", "page", "bytes", "sha256"}}
        if _parse_program(page, int(row["as_of"][:4])) != observation:
            raise ValueError(f"source subtotal mismatch: {path.name}")
    return len(sources)


def endpoint_accounting(frame, earlier, later):
    """All integer two-endpoint tables, conditional on a comparable common frame."""
    if any(type(n) is not int or n < 0 for n in (frame, earlier, later)) or max(earlier, later) > frame:
        raise ValueError("invalid common-frame margins")
    results = []
    for overlap in range(max(0, earlier + later - frame), min(earlier, later) + 1):
        results.append(dict(both=overlap, earlier_only=earlier - overlap, later_only=later - overlap,
                            neither=frame - earlier - later + overlap))
    return results


def evaluate(source_dir=None):
    observations = json.loads(SOURCES.read_bytes())
    a, b = observations
    frame = a["cumulative_clients_assisted_into_homeownership"]
    if (a["as_of"], b["as_of"]) != ("2024-12-31", "2025-12-31") or (
        b["cumulative_clients_assisted_into_homeownership"] != frame
    ):
        raise ValueError("expected the two declared snapshots and equal published cumulative totals")
    earlier, later = (r["participants_receiving_assistance"] for r in observations)
    tables = endpoint_accounting(frame, earlier, later)
    report = dict(schema=SCHEMA, observations=observations,
                  net_snapshot_participant_change=later - earlier,
                  nominal_reported_mean_hap_change_cents=b["mean_hap_cents"] - a["mean_hap_cents"],
                  conditional_common_frame=dict(
                      joint_cell_witnesses=tables,
                      no_later_only_scenario=[r for r in tables if r["later_only"] == 0],
                      scope="Two snapshot rosters in one stable comparable frame; no linked people or spells."),
                  scope="City-reported statuses, participants and means; no payment totals, causal effect, "
                        "event-time turnover, probability, or imputation from an enrollment pause.")
    if source_dir is not None:
        report["verified_raw_pdfs"] = verify_sources(source_dir, observations)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path)
    args = parser.parse_args()
    print(json.dumps(evaluate(args.source_dir), indent=2, sort_keys=True))

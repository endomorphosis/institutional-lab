"""Replay the pinned USDA SNAP QC rate tables without linking case frames."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess


SOURCES = Path(__file__).with_name("sources.json")
NATIONAL = "UNITED STATES"
METRICS = ("overpayment", "underpayment", "per", "caper")
TOLERANCE_DOLLARS = {2024: 56, 2025: 57}
HEADERS = {
    "per": r"State/Territory\s+Over Payments\s+Under Payments\s+Payment Error Rates 2",
    "caper": r"State/Territory\s+CAPER",
}
VALUE = r"([0-9]{1,3}\.[0-9]{2})"


def parse_table(layout: str, frame: str, year: int) -> dict[str, tuple[int, ...]]:
    if frame not in HEADERS or year not in TOLERANCE_DOLLARS:
        raise ValueError("unexpected SNAP frame or fiscal year")
    layout = layout.strip()
    if re.findall(r"FISCAL YEAR (\d{4})", layout) != [str(year)]:
        raise ValueError("missing or unexpected fiscal year title")
    title = "PAYMENT ERROR RATES" if frame == "per" else "CASE AND PROCEDURAL ERROR RATES"
    if title not in layout:
        raise ValueError("missing expected frame title")
    if frame == "per" and re.findall(r"the tolerance threshold is \$(\d+)\.", layout) != [
        str(TOLERANCE_DOLLARS[year])
    ]:
        raise ValueError("missing or unexpected active-case tolerance")
    lines = layout.splitlines()
    headers = [i for i, line in enumerate(lines) if re.fullmatch(HEADERS[frame], line.strip())]
    if len(headers) != 1:
        raise ValueError("expected exactly one matching table header")
    count = 3 if frame == "per" else 1
    row = re.compile(r"([A-Z]+(?: +[A-Z]+)*)" + (r"\s+" + VALUE) * count)
    rows = {}
    for line in lines[headers[0] + 1 :]:
        match = row.fullmatch(line.strip())
        if not match:
            if NATIONAL in rows:
                break
            raise ValueError(f"malformed table row: {line.strip()!r}")
        label, *values = match.groups()
        label = " ".join(label.split())
        if label in rows or NATIONAL in rows:
            raise ValueError(f"unexpected or duplicate table row: {label}")
        rates = tuple(int(value.replace(".", "")) for value in values)
        if any(value > 10_000 for value in rates):
            raise ValueError(f"rate out of range: {label}")
        if frame == "per" and abs(rates[2] - rates[0] - rates[1]) > 1:
            raise ValueError(f"component-sum residual exceeds rounding: {label}")
        rows[label] = rates
    if len(rows) != 54 or NATIONAL not in rows:
        raise ValueError("expected 53 jurisdiction labels and the separate United States anchor")
    if any(row.fullmatch(line.strip()) for line in lines[headers[0] + 1 + len(rows) :]):
        raise ValueError("unexpected rate row after end of table")
    return rows


def sign(delta_bp: int, radius_bp: int = 0) -> str:
    return "up" if delta_bp > radius_bp else "down" if delta_bp < -radius_bp else "unresolved"


def compare(old: tuple[int, ...], new: tuple[int, ...]) -> dict:
    deltas = {key: b - a for key, a, b in zip(METRICS, old, new, strict=True)}
    return {
        "fy2024_bp": dict(zip(METRICS, old, strict=True)),
        "fy2025_bp": dict(zip(METRICS, new, strict=True)),
        "fy25_minus_fy24_bp": deltas,
        "display_rounding_change_interval_bp": {
            key: [delta - 1, delta + 1] for key, delta in deltas.items()
        },
        "strict_sign_under_display_rounding": {
            key: sign(delta, 1) for key, delta in deltas.items()
        },
        "printed_per_minus_displayed_component_sum_bp": {
            "fy2024": old[2] - old[0] - old[1],
            "fy2025": new[2] - new[0] - new[1],
        },
    }


def summarize(tables: dict[str, dict], manifest: dict) -> dict:
    labels = set(tables["per24"])
    if len(labels) != 54 or NATIONAL not in labels or any(
        set(table) != labels for table in tables.values()
    ):
        raise ValueError("PDF tables do not share 53 jurisdiction labels and the United States anchor")

    def comparison(label):
        return compare(tables["per24"][label] + tables["caper24"][label],
                       tables["per25"][label] + tables["caper25"][label])

    jurisdictions = {label: comparison(label) for label in sorted(labels - {NATIONAL})}

    def cross_sign(metric_a, metric_b, robust):
        groups = {}
        for label, result in jurisdictions.items():
            values = result["fy25_minus_fy24_bp"]
            key = f"{metric_a}_{sign(values[metric_a], robust)}__{metric_b}_{sign(values[metric_b], robust)}"
            groups.setdefault(key, []).append(label)
        return {key: {"count": len(group), "jurisdictions": group} for key, group in groups.items()}

    return {
        "schema_version": 1,
        "scope": {
            "unit": "integer basis points: 1 bp = 0.01 percentage point",
            "per_frame": "Active-case QC; overpayments and underpayments are benefit-value rates. "
            "The printed PER is retained separately from the sum of its displayed components.",
            "caper_frame": "Separate negative-action QC case and procedural error rate; includes sampled denials, "
            "suspensions and terminations, not the active-case benefit-value denominator.",
            "comparison": "Exact jurisdiction-label join of public rate tables, not a link of underlying cases. "
            "The published US anchor is kept separate, not an unweighted mean.",
            "rounding": "Independent closed display intervals of plus or minus 0.005 percentage point per printed cell "
            "imply an outer interval of plus or minus 1 bp on each change. "
            "A strict sign follows only at an absolute printed change greater than 1 bp. "
            "This is not survey/design uncertainty, and intervals do not impose cross-column identities.",
            "limits": "No pooled rate across frames, causal inference, fraud inference, or jurisdiction performance ranking. "
            "QC tolerance differs across years and rates include only what is in their respective review frame.",
        },
        "sources": manifest,
        "active_case_qc_tolerance_dollars": {f"fy{y}": n for y, n in TOLERANCE_DOLLARS.items()},
        "jurisdiction_count": len(jurisdictions),
        "national_anchor": comparison(NATIONAL),
        "per_caper_displayed_direction": cross_sign("per", "caper", 0),
        "per_caper_strict_rounding_direction": cross_sign("per", "caper", 1),
        "per_underpayment_strict_rounding_direction": cross_sign("per", "underpayment", 1),
        "component_sum_residual_jurisdiction_counts": {
            year: {str(residue): sum(
                r["printed_per_minus_displayed_component_sum_bp"][year] == residue
                for r in jurisdictions.values()
            ) for residue in (-1, 0, 1)} for year in ("fy2024", "fy2025")
        },
        "jurisdictions": jurisdictions,
    }


def build(source_dir: Path) -> dict:
    manifest = json.loads(SOURCES.read_text(encoding="utf-8"))
    tables = {}
    for key, receipt in manifest["documents"].items():
        pdf = (source_dir / f"{key}.pdf").read_bytes()
        if len(pdf) != receipt["bytes"] or sha256(pdf).hexdigest() != receipt["sha256"]:
            raise ValueError(f"pinned PDF differs: {key}.pdf")
        layout = subprocess.run(
            ["pdftotext", "-layout", "-", "-"], input=pdf, capture_output=True, check=True
        ).stdout.decode("utf-8")
        tables[key] = parse_table(layout, key[:-2], 2000 + int(key[-2:]))
    return summarize(tables, manifest)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_dir", type=Path, help="directory with the four pinned official PDFs")
    parser.add_argument("--output", type=Path, help="new path (existing files are never overwritten)")
    args = parser.parse_args()
    rendered = json.dumps(build(args.source_dir), indent=2, sort_keys=True) + "\n"
    if args.output:
        with args.output.open("x", encoding="utf-8") as f:
            f.write(rendered)
    else:
        print(rendered, end="")


if __name__ == "__main__":
    main()

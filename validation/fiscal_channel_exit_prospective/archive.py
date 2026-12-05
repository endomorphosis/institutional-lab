"""Verify a retained fiscal-exit run directory without importing the world engine."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

from .execute import SCHEMA as ACTIVATION_SCHEMA, _file_hashes, _is_git_sha
from .protocol import canonical, ordered_keys, pretty
from .scorer import (DESIGN_SHA, TRACE_SCHEMA, arm_counts, check_controls, get_design,
                     opening_index, require, same, score_trace, unique_object)

SCHEMA = "institutional-lab/fiscal-channel-exit-archive-audit/v1"
NAMES = ("STARTED.json", "captured.jsonl", "trace.json", "score.json", "COMPLETE.json")


def _line(value):
    return canonical(value) + b"\n"


def _read_json(raw):
    return json.loads(raw, object_pairs_hook=unique_object)


def _expected_records(design):
    previous = None
    for key in ordered_keys(design):
        if key[:3] != previous:
            previous = key[:3]
            yield "opening", previous
        yield "arm", key


def _marker(raw, expected):
    start = _read_json(raw)
    require(type(start) is dict and set(start) == {"schema", "activation_commit", "python_version", "manifest"}
            and start["schema"] == ACTIVATION_SCHEMA and _is_git_sha(start["activation_commit"])
            and type(start["python_version"]) is str and start["python_version"].strip(),
            "invalid STARTED receipt")
    require(raw == _line(start), "noncanonical STARTED receipt")
    if expected is not None:
        require(start["activation_commit"] == expected, "wrong activation commit")
    manifest = start["manifest"]
    require(type(manifest) is dict and set(manifest) == {
        "schema", "design_sha256", "reviewed_commit", "independent_review", "sha256", "durable_parent"}
        and manifest["schema"] == ACTIVATION_SCHEMA and manifest["design_sha256"] == DESIGN_SHA
        and _is_git_sha(manifest["reviewed_commit"])
        and type(manifest["independent_review"]) is str and manifest["independent_review"].strip()
        and type(manifest["durable_parent"]) is str and Path(manifest["durable_parent"]).is_absolute(),
        "wrong archived activation identity")
    require(manifest["sha256"] == _file_hashes(), "archive does not match reviewed runtime file pins")
    return start["activation_commit"]


def _spool(path, design):
    """Only newline-finished records enter the prefix. Never trim the source file."""
    expected = iter(_expected_records(design))
    openings, arms = [], []
    base, people, group = None, None, {}
    prefix_hash, tail_hash, tail_bytes = sha256(), None, 0
    if path is not None:
        with path.open("rb") as stream:
            for lineno, line in enumerate(stream, 1):
                if not line.endswith(b"\n"):
                    tail_bytes, tail_hash = len(line), sha256(line).hexdigest()
                    break
                slot = next(expected, None)
                require(slot is not None, "capture contains records after the frozen plan")
                kind, key = slot
                try:
                    data = _read_json(line)
                    require(type(data) is dict and set(data) == {"kind", "row"} and data["kind"] == kind,
                            "wrong capture record kind")
                    require(line == _line(data), "noncanonical capture row")
                    row = data["row"]
                    if kind == "opening":
                        people = opening_index(row, key)
                        base = row
                        openings.append(row)
                    else:
                        arm_counts(row, key, base, people)
                        group[key[4:]] = row
                        if len(group) == 8:
                            check_controls(group)
                            group.clear()
                        arms.append(row)
                except (TypeError, ValueError, KeyError) as exc:
                    raise ValueError(f"capture line {lineno}: {exc}") from exc
                prefix_hash.update(line)
    all_records = next(expected, None) is None
    trace = dict(schema=TRACE_SCHEMA, design_sha256=DESIGN_SHA, openings=openings, arms=arms)
    receipt = dict(verified_openings=len(openings), verified_arms=len(arms),
                   verified_prefix_sha256=prefix_hash.hexdigest(),
                   unfinished_tail_bytes=tail_bytes, unfinished_tail_sha256=tail_hash)
    return trace, receipt, all_records


def audit(directory, *, expected_activation=None):
    """Inspect a quiescent archive copy; no missing file or error permits a rerun."""
    require(directory.is_dir() and not directory.is_symlink(), "require an existing archive directory")
    require(expected_activation is None or _is_git_sha(expected_activation), "expected a full activation SHA")
    files = {}
    for name in NAMES:
        path = directory / name
        require(not path.is_symlink(), "archive symlink refused: " + name)
        if path.exists():
            require(path.is_file(), "non-file archive entry: " + name)
            files[name] = path
    design = get_design()
    report = dict(schema=SCHEMA, design_sha256=DESIGN_SHA,
                  scope="Read-only audit; does not authenticate a producer, certify durability, or permit a rerun.")
    if "STARTED.json" not in files:
        require(not files, "archive artifacts without a STARTED receipt")
        return dict(report, state="claimed_without_receipt", verified_openings=0, verified_arms=0)
    activation = _marker(files["STARTED.json"].read_bytes(), expected_activation)
    trace, counts, all_records = _spool(files.get("captured.jsonl"), design)
    report.update(counts, activation_commit=activation, state="incomplete")

    trace_hash = score_hash = None
    if "trace.json" in files:
        require(all_records and counts["unfinished_tail_bytes"] == 0, "final trace but incomplete capture")
        raw = files["trace.json"].read_bytes()
        require(raw == _line(trace), "final trace does not match the ordered capture")
        trace_hash = sha256(raw).hexdigest()
    if "score.json" in files:
        require(trace_hash is not None, "score without a verified final trace")
        raw = files["score.json"].read_bytes()
        require(raw == pretty(score_trace(trace)).encode(), "published score differs from exact replay")
        score_hash = sha256(raw).hexdigest()
    if "COMPLETE.json" in files:
        require(trace_hash is not None and score_hash is not None, "completion without verified outputs")
        require(files["COMPLETE.json"].read_bytes() == _line(dict(
            trace_file_sha256=trace_hash, score_file_sha256=score_hash, activation_commit=activation)),
            "completion receipt mismatch")
        report["state"] = "complete"
    return dict(report, trace_file_sha256=trace_hash, score_file_sha256=score_hash)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="Existing, quiescent archive directory")
    parser.add_argument("--expected-activation", help="Optional externally recorded activation commit SHA")
    parser.add_argument("--require-complete", action="store_true", help="Exit 2 unless complete and verified")
    args = parser.parse_args()
    try:
        receipt = audit(args.archive, expected_activation=args.expected_activation)
    except (OSError, ValueError) as exc:
        parser.exit(1, "archive refused: " + str(exc) + "\n")
    print(pretty(receipt), end="")
    if args.require_complete and receipt["state"] != "complete":
        raise SystemExit(2)


if __name__ == "__main__":
    main()

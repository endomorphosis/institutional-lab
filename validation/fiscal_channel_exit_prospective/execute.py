"""Outcome-free preflight or explicitly activated, non-repeatable execution."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys

from .protocol import HERE, ROOT, canonical, pretty
from .scorer import DESIGN_SHA, get_design, is_sha, require, score_trace, unique_object

ACTIVATION = HERE / "activation.json"
SCHEMA = "institutional-lab/fiscal-channel-exit-activation/v1"
PUBLIC_ORIGIN = "https://github.com/endomorphosis/institutional-lab.git"
REVIEW_FILES = ("capture.py", "execute.py", "scorer.py", "protocol.py", "design.json", "preflight.json")


def _file_hashes():
    return {name: sha256((HERE / name).read_bytes()).hexdigest() for name in REVIEW_FILES}


def _git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], check=True, capture_output=True,
                          text=True, timeout=120).stdout.strip()


def _is_git_sha(value):
    return type(value) is str and len(value) == 40 and is_sha(value + "0" * 24)


def _verify_activation(expected):
    require(ACTIVATION.is_file(), "no published activation; planned arms remain locked")
    require(_is_git_sha(expected), "activation must be supplied as a full Git commit SHA")
    require(_git("rev-parse", "HEAD") == expected and not _git("status", "--porcelain", "--untracked-files=all"),
            "activation requires its clean exact checkout")
    require(_git("ls-remote", "--exit-code", PUBLIC_ORIGIN, "refs/heads/main")
            == expected + "\trefs/heads/main", "public main is not the requested activation commit")
    manifest = json.loads(ACTIVATION.read_bytes(), object_pairs_hook=unique_object)
    fields = {"schema", "design_sha256", "reviewed_commit", "independent_review", "sha256", "durable_parent"}
    require(type(manifest) is dict and set(manifest) == fields and manifest["schema"] == SCHEMA,
            "wrong activation schema")
    parent = manifest["reviewed_commit"]
    require(_is_git_sha(parent) and _git("show", "-s", "--format=%P", expected) == parent,
            "activation must be a single child of the reviewed release")
    require(_git("diff-tree", "--no-commit-id", "--name-status", "-r", parent, expected)
            == "A\t" + str(ACTIVATION.relative_to(ROOT)), "activation may only add the manifest")
    require(type(manifest["independent_review"]) is str and manifest["independent_review"].strip(),
            "missing independent review receipt")
    require(manifest["design_sha256"] == DESIGN_SHA and manifest["sha256"] == _file_hashes(),
            "exact reviewed code or design hash changed")
    parent_value = manifest["durable_parent"]
    require(type(parent_value) is str and parent_value.startswith("/"), "durable parent must be absolute")
    path = Path(parent_value)
    require(path.is_dir() and path.resolve(strict=True) == path and not (
        path.is_relative_to(ROOT) or path.is_relative_to(Path("/tmp")) or path.is_relative_to(Path("/var/tmp"))
        or path.is_relative_to(Path("/dev")) or path.is_relative_to(Path("/run"))),
        "durable parent must exist outside the checkout and temporary storage, with no symlinks")
    return manifest, path


def _fsync_dir(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _exclusive(path, data):
    with path.open("xb") as out:
        out.write(data)
        out.flush()
        os.fsync(out.fileno())
    _fsync_dir(path.parent)


def _claim(parent, manifest, activation_commit):
    # One directory per frozen design, irrespective of which activation named it.
    # The empty directory itself bars retry even if marker writing is interrupted.
    run = parent / ("fiscal-channel-exit-v1-" + DESIGN_SHA)
    run.mkdir(mode=0o700)
    _fsync_dir(parent)
    _exclusive(run / "STARTED.json", canonical(dict(schema=SCHEMA, activation_commit=activation_commit,
                                                   python_version=sys.version,
                                                   manifest=manifest)) + b"\n")
    return run


def execute(activation_commit):
    design = get_design()
    manifest, path = _verify_activation(activation_commit)
    run = _claim(path, manifest, activation_commit)
    # No engine import, construction or world execution until the claim is durable.
    from .capture import _produce

    with (run / "captured.jsonl").open("xb") as spool:
        _fsync_dir(run)

        def record(kind, row):
            spool.write(canonical(dict(kind=kind, row=row)) + b"\n")
            spool.flush()
            os.fsync(spool.fileno())

        trace = _produce(design, record)
    # Preserve the raw native trace even if final validation or export fails.
    trace_bytes = canonical(trace) + b"\n"
    _exclusive(run / "trace.json", trace_bytes)
    score_bytes = pretty(score_trace(trace)).encode()
    _exclusive(run / "score.json", score_bytes)
    _exclusive(run / "COMPLETE.json", canonical(dict(
        trace_file_sha256=sha256(trace_bytes).hexdigest(),
        score_file_sha256=sha256(score_bytes).hexdigest(),
        activation_commit=activation_commit)) + b"\n")
    return run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    choice = parser.add_mutually_exclusive_group(required=True)
    choice.add_argument("--check", action="store_true", help="verify frozen inputs without importing the engine")
    choice.add_argument("--execute", metavar="ACTIVATION_COMMIT", help="requires published activation and unused lock")
    args = parser.parse_args()
    if args.check:
        get_design()
        print(pretty(dict(activation_file_present=ACTIVATION.is_file(), design_sha256=DESIGN_SHA,
                          reviewed_file_hash_candidates=_file_hashes(), scope="preflight only")), end="")
    else:
        try:
            print(execute(args.execute))
        except (ValueError, OSError, subprocess.SubprocessError) as err:
            parser.exit(1, "refused or stopped without replacement: " + str(err) + "\n")


if __name__ == "__main__":
    main()

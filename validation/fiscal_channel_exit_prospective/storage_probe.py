"""Probe a candidate fiscal-exit storage directory without activating the experiment."""
import argparse
from contextlib import contextmanager
from hashlib import sha256
import json
import os
from pathlib import Path
import re
from secrets import token_hex
import stat

from .protocol import ROOT, canonical
from .scorer import DESIGN_SHA

SCHEMA = "institutional-lab/fiscal-channel-exit-storage-probe/v1"
PREFIX = ".fiscal-channel-exit-storage-probe-"
ID_RE = re.compile(r"[0-9a-f]{32}")
SHA_RE = re.compile(r"[0-9a-f]{64}")


@contextmanager
def _directory(parent):
    if (not parent.is_absolute() or parent == Path("/")
            or parent.resolve(strict=True) != parent
            or any(parent.is_relative_to(p) for p in
                   (ROOT, Path("/tmp"), Path("/var/tmp"), Path("/dev"), Path("/run")))):
        raise ValueError("probe requires an absolute non-temporary directory outside the checkout")
    fd = os.open(parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        yield fd
    finally:
        os.close(fd)


def _payload(parent, probe_id):
    if type(probe_id) is not str or ID_RE.fullmatch(probe_id) is None:
        raise ValueError("invalid probe ID")
    return canonical(dict(schema=SCHEMA, design_sha256=DESIGN_SHA, parent=str(parent),
                          probe_id=probe_id)) + b"\n"


def _prepare_at(fd, parent, probe_id):
    data = _payload(parent, probe_id) + token_hex(32).encode("ascii") + b"\n"
    # A failed write/sync leaves any partial file in place; do not overwrite it.
    leaf = os.open(PREFIX + probe_id, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                   mode=0o600, dir_fd=fd)
    with os.fdopen(leaf, "wb") as out:
        out.write(data)
        out.flush()
        os.fsync(out.fileno())
    os.fsync(fd)
    return sha256(data).hexdigest()


def _check_at(fd, parent, probe_id, expected):
    header = _payload(parent, probe_id)
    size = len(header) + 65
    if type(expected) is not str or SHA_RE.fullmatch(expected) is None:
        raise ValueError("invalid externally retained SHA-256")
    leaf = os.open(PREFIX + probe_id, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW, dir_fd=fd)
    with os.fdopen(leaf, "rb") as inp:
        meta = os.fstat(inp.fileno())
        if not stat.S_ISREG(meta.st_mode) or meta.st_size != size:
            raise ValueError("probe is not a regular file of the expected size")
        actual = inp.read(size + 1)
    if (len(actual) != size or not actual.startswith(header)
            or re.fullmatch(rb"[0-9a-f]{64}\n", actual[len(header):]) is None
            or sha256(actual).hexdigest() != expected):
        raise ValueError("probe bytes or externally retained SHA-256 do not match")


def prepare(parent):
    """Make one fresh, synced probe; do not touch claim, activation or evidence files."""
    probe_id = token_hex(16)
    with _directory(parent) as fd:
        digest = _prepare_at(fd, parent, probe_id)
    return dict(schema=SCHEMA, status="written", probe_id=probe_id, sha256=digest)


def check(parent, probe_id, expected):
    """Verify a completed probe read-only; the caller attests to a separate attach."""
    with _directory(parent) as fd:
        _check_at(fd, parent, probe_id, expected)
    return dict(schema=SCHEMA, status="matched", probe_id=probe_id, sha256=expected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="operation", required=True)
    for name in ("prepare", "check"):
        p = sub.add_parser(name)
        p.add_argument("parent", type=Path)
        if name == "check":
            p.add_argument("probe_id")
            p.add_argument("expected_sha256")
    args = parser.parse_args()
    try:
        output = (prepare(args.parent) if args.operation == "prepare" else
                  check(args.parent, args.probe_id, args.expected_sha256))
    except (OSError, ValueError) as err:
        parser.exit(1, "storage probe refused: " + str(err) + "\n")
    print(json.dumps(output, sort_keys=True))


if __name__ == "__main__":
    main()

"""Evaluate the published ACS 2025 transfer packet without refitting it."""
import json
from pathlib import Path

from empirical.residential_mobility.geographic import GEOGRAPHIES, extract_panel, state_excerpt
from empirical.residential_mobility.ingest import ROOT, load_verified
from .freeze import HERE, PRIOR_TABLE, digest, encoded, predictions, score_frozen

FREEZE_COMMIT = "45bda48e565c4f5687e687ea4a55eb22037ba865"
FREEZE_PACKET_SHA256 = "845ef2eab99e14acc447fec0a274fa70410ffb859e27fe26cf30cd5c203bd371"
OBSERVED = HERE / "observed"
TABLE = "state_excerpt.dat"
META = "metadata_excerpt.json"


def observation_projection(full):
    variables = json.loads(full)["variables"]
    keys = [f"B07001_{i:03}{k}" for i in range(1, 97) for k in ("E", "M")]
    return encoded({"variables": {k: {f: variables[k][f] for f in ("concept", "label")}
                                  for k in keys}})


def load_target(packet, prior_metadata, root=OBSERVED):
    m = json.loads((Path(root) / "manifest.json").read_text())
    if m["outcome_year"] != packet["outcome_year"] or m["freeze_commit"] != FREEZE_COMMIT:
        raise ValueError("Target vintage or freeze commit mismatch")
    if set(m["files"]) != {TABLE, META} or m["source_urls"] != packet["planned_target_sources"]:
        raise ValueError("Target source identity mismatch")
    blobs = {}
    for name in (TABLE, META):
        blob = (Path(root) / name).read_bytes()
        if m["files"][name] != {"bytes": len(blob), "sha256": digest(blob)}:
            raise ValueError("Target archive integrity mismatch")
        blobs[name] = blob
    if state_excerpt(blobs[TABLE]) != blobs[TABLE]:
        raise ValueError("Source excerpt contains out-of-scope geographies")
    if observation_projection(prior_metadata) != blobs[META]:
        raise ValueError("Target metadata descriptions differ from the origin definitions")
    panel = extract_panel(blobs[TABLE], blobs[META])
    if set(panel) != set(GEOGRAPHIES):
        raise ValueError("Target coverage mismatch")
    return panel, m


def evaluate():
    blob = (HERE / "packet.json").read_bytes()
    if digest(blob) != FREEZE_PACKET_SHA256:
        raise ValueError("The retained packet does not match the published freeze")
    p = json.loads(blob)
    prior = load_verified(ROOT)
    rows = predictions(extract_panel(prior[PRIOR_TABLE], prior["B07001.json"]))
    target, manifest = load_target(p, prior["B07001.json"])
    scores = score_frozen(rows, p, target)
    return dict(schema="institutional-lab/acs-b07001-2025-transfer/v1",
                evidence="observed survey endpoint estimates; not causal",
                freeze_commit=FREEZE_COMMIT, freeze_packet_sha256=FREEZE_PACKET_SHA256,
                source_files=manifest["files"], outcome_year=2025,
                coverage=dict(states_dc=51, state_age_cells=765,
                              published_estimate_moe_pairs=52*96),
                prospective_issuance=False, integrated_society_calibrated=False, **scores)


if __name__ == "__main__":
    print(encoded(evaluate()).decode(), end="")

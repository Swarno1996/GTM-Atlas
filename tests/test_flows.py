"""Every committed flow is what the builder produces, passes the linter, and keeps the Atlas rules."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import validate_workflow  # noqa: E402

FILES = sorted((ROOT / "flows").glob("*/workflow.json"))


def test_committed_files_match_builder():
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "build_flows.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout


@pytest.mark.parametrize("path", FILES, ids=lambda p: p.parent.name)
def test_linter_passes(path):
    r = validate_workflow.check(validate_workflow.load(path), node_bin="node")
    assert r["errors"] == []
    assert not [w for w in r["warnings"] if w.startswith(("E-05", "E-06", "E-07"))], r["warnings"]


@pytest.mark.parametrize("path", FILES, ids=lambda p: p.parent.name)
def test_flow_explains_itself(path):
    wf = json.loads(path.read_text())
    notes = [n for n in wf["nodes"] if n["type"].endswith("stickyNote")]
    assert notes and "### Setup" in notes[0]["parameters"]["content"]
    assert wf["settings"]["timezone"] == "Europe/Berlin"


def test_sub_workflow_calls_run_per_item(built):
    for wf in built.values():
        for n in wf["nodes"]:
            if n["type"].endswith("executeWorkflow"):
                assert n["parameters"]["mode"] == "each", n["name"]


def test_no_long_waits_anywhere(built):
    for wf in built.values():
        assert not [n for n in wf["nodes"] if n["type"].endswith(".wait")]


def test_waterfall_never_guesses_emails(built):
    wf = built["gtm-03-enrichment-waterfall"]
    assert not [n for n in wf["nodes"] if "langchain" in n["type"]]
    order = [n["name"] for n in wf["nodes"] if n["name"].startswith("Ask ")]
    assert order == ["Ask Hunter", "Ask Prospeo", "Ask Lusha"]


def test_every_flow_has_a_unique_id(built):
    ids = [wf["meta"]["gtmAtlas"]["id"] for wf in built.values()]
    assert len(ids) == len(set(ids))

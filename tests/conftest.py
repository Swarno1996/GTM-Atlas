import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_flows  # noqa: E402


def flows():
    return build_flows.build()


@pytest.fixture(scope="session")
def built():
    return flows()


class CodeRunner:
    def __init__(self, built):
        self.built = built

    def node(self, flow_prefix, node_name):
        wf = next(w for slug, w in self.built.items() if slug.startswith(flow_prefix))
        return next(n for n in wf["nodes"] if n["name"] == node_name)

    def run(self, flow_prefix, node_name, input, nodes=None):
        node_bin = shutil.which("node")
        if not node_bin:
            pytest.skip("node is not installed")
        n = self.node(flow_prefix, node_name)
        p = n["parameters"]
        job = {"code": p["jsCode"], "mode": "each" if p.get("mode") == "runOnceForEachItem" else "all",
               "input": input, "nodes": nodes or {}}
        r = subprocess.run([node_bin, str(ROOT / "tests" / "harness.js")], input=json.dumps(job), capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError(r.stderr)
        out = json.loads(r.stdout)
        return [o["json"] for o in out] if isinstance(out, list) else [out["json"]]


@pytest.fixture(scope="session")
def code(built):
    return CodeRunner(built)

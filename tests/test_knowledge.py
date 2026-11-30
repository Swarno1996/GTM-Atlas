"""The knowledge base keeps its own promises: one definition per rule, every reference resolves."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODULES = sorted((ROOT / "modules").glob("*.md"))
RULE_DEF = re.compile(r"^\| ([A-Z]-\d\d) \|", re.M)
RULE_REF = re.compile(r"\b([GRSDCIOYKXMAE]-\d\d)\b")


def defined():
    ids = []
    for m in MODULES:
        ids += RULE_DEF.findall(m.read_text())
    return ids


def test_every_rule_is_defined_once():
    ids = defined()
    dupes = sorted({i for i in ids if ids.count(i) > 1})
    assert not dupes, dupes
    assert len(ids) >= 120


def test_every_reference_resolves():
    ids = set(defined())
    texts = [m.read_text() for m in MODULES] + [(ROOT / p).read_text() for p in ("README.md", "skill/gtm-atlas/SKILL.md", "flows/DATA_TABLES.md", "docs/FUNCTIONS.md")]
    missing = sorted({r for t in texts for r in RULE_REF.findall(t)} - ids)
    assert not missing, missing


def test_link_targets_exist():
    for m in MODULES:
        for target in re.findall(r"^\[[A-Z]-\d\d\]: (\S+)$", m.read_text(), re.M):
            assert (m.parent / target).exists(), (m.name, target)


def test_patterns_point_at_real_modules_and_flows():
    d = json.loads((ROOT / "catalog" / "patterns.json").read_text())
    flows = {wf.parent.name.split("-")[0] + "-" + wf.parent.name.split("-")[1] for wf in (ROOT / "flows").glob("*/workflow.json")}
    assert len(d["patterns"]) == 31
    for p in d["patterns"]:
        assert (ROOT / "modules" / f"{p['module']}.md").exists(), p["id"]
        for f in re.findall(r"GTM-\d\d", p["flow"] or ""):
            assert f.lower() in flows, (p["id"], f)


def test_skill_frontmatter():
    s = (ROOT / "skill" / "gtm-atlas" / "SKILL.md").read_text()
    fm = s.split("---")[1]
    name = re.search(r"^name: (.+)$", fm, re.M).group(1)
    desc = re.search(r"^description: (.+)$", fm, re.M).group(1)
    assert name == "gtm-atlas" and 50 < len(desc) <= 1024 and "<" not in desc


def test_skill_bundle_is_current():
    skill = ROOT / "skill" / "gtm-atlas"
    for m in MODULES:
        assert (skill / "references" / m.name).read_text() == m.read_text(), m.name
    assert (skill / "scripts" / "validate_workflow.py").read_text() == (ROOT / "tools" / "validate_workflow.py").read_text()

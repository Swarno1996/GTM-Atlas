"""Assemble skill/gtm-atlas from the repository and zip it for upload to Claude.

    python tools/package_skill.py

SKILL.md is the source; references/, flows/ and scripts/ are copied from modules/, flows/
and tools/ so the skill carries the full Atlas offline.
"""
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skill" / "gtm-atlas"


def main():
    for sub in ("references", "flows", "scripts"):
        shutil.rmtree(SKILL / sub, ignore_errors=True)
    shutil.copytree(ROOT / "modules", SKILL / "references")
    (SKILL / "flows").mkdir()
    for wf in sorted((ROOT / "flows").glob("*/workflow.json")):
        shutil.copy(wf, SKILL / "flows" / f"{wf.parent.name}.json")
    (SKILL / "flows" / "DATA_TABLES.md").write_text((ROOT / "flows" / "DATA_TABLES.md").read_text().replace("](../modules/", "](../references/"))
    (SKILL / "references" / "PATTERNS.md").write_text((ROOT / "catalog" / "PATTERNS.md").read_text().replace("](../modules/", "]("))
    (SKILL / "scripts").mkdir()
    shutil.copy(ROOT / "tools" / "validate_workflow.py", SKILL / "scripts" / "validate_workflow.py")
    out = ROOT / "skill" / "gtm-atlas.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(SKILL.rglob("*")):
            if p.is_file():
                z.write(p, p.relative_to(SKILL.parent))
    print(f"wrote {out.relative_to(ROOT)} ({out.stat().st_size // 1024} KB, {len(list(SKILL.rglob('*')))} entries)")


if __name__ == "__main__":
    main()

"""Assemble skill/gtm-atlas from the repository and zip it for upload to Claude.

    python tools/package_skill.py

SKILL.md is the source; references/, method/, templates/, flows/ and scripts/ are copied from
modules/, catalog/, method/, templates/gtm-context/, flows/ and tools/ so the skill carries the
full Atlas offline. Links to files the skill does not carry become links to the repository.
"""
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skill" / "gtm-atlas"
REPO = "https://github.com/Swarno1996/GTM-Atlas/blob/main/"


def relink(text, depth):
    """Rewrite repository relative links for the skill layout."""
    up = "../" * depth
    text = text.replace(f"]({up}modules/", "](../references/" if depth else "](references/")
    text = text.replace(f"]({up}catalog/PATTERNS.md", "](../references/PATTERNS.md")
    for folder in ("docs/", "examples/", "catalog/", "atlas/", "flows/README.md", "method/"):
        text = text.replace(f"]({up}{folder}", f"]({REPO}{folder}")
    return text.replace(f"]({up}assets/", "](https://raw.githubusercontent.com/Swarno1996/GTM-Atlas/main/assets/")


def main():
    for sub in ("references", "flows", "scripts", "method", "templates"):
        shutil.rmtree(SKILL / sub, ignore_errors=True)
    shutil.copytree(ROOT / "modules", SKILL / "references")
    (SKILL / "flows").mkdir()
    for wf in sorted((ROOT / "flows").glob("*/workflow.json")):
        shutil.copy(wf, SKILL / "flows" / f"{wf.parent.name}.json")
    (SKILL / "flows" / "DATA_TABLES.md").write_text((ROOT / "flows" / "DATA_TABLES.md").read_text().replace("](../modules/", "](../references/"))
    (SKILL / "references" / "PATTERNS.md").write_text((ROOT / "catalog" / "PATTERNS.md").read_text().replace("](../modules/", "]("))
    shutil.copy(ROOT / "catalog" / "sea_index.csv", SKILL / "references" / "sea_index.csv")
    (SKILL / "method").mkdir()
    for md in sorted((ROOT / "method").glob("*.md")):
        text = relink(md.read_text(), 1).replace("](../templates/gtm-context/", "](../templates/")
        (SKILL / "method" / md.name).write_text(text)
    shutil.copytree(ROOT / "templates" / "gtm-context", SKILL / "templates")
    readme = SKILL / "templates" / "README.md"
    readme.write_text(readme.read_text().replace("](../../method/", "](../method/"))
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

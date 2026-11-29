"""Remove quoted lines of sources without a license from Atlas Mapper output before publishing.

    python tools/sanitize_atlas.py atlas/sources atlas/coverage

Counts and links stay; sample lines from unlicensed sources are replaced, and tension pairs
that quote them are reduced to the concept and the source names.
"""
import json
import re
import sys
from pathlib import Path

UNLICENSED = {"kevork-N8N-GTM", "josepino-competitor", "vibe-local-market"}
NOTE = "(text not reproduced: the source repository has no license)"
TEMPLATE = Path(__file__).resolve().parent / "atlas_template.html"


def main(dirs):
    for d in map(Path, dirs):
        data = json.loads((d / "atlas.json").read_text())
        for link in data["links"]:
            if link["source"] in UNLICENSED or link["target"] in UNLICENSED:
                link["samples"] = [NOTE]
        (d / "atlas.json").write_text(json.dumps(data, indent=1))
        html = TEMPLATE.read_text(encoding="utf-8")
        blob = json.dumps({"nodes": data["nodes"], "links": data["links"]}).replace("</", "<\\/").replace("<!--", "<\\!--")
        (d / "atlas.html").write_text(html.replace("/*ATLAS_DATA*/null", blob), encoding="utf-8")
        t = (d / "tensions.md").read_text()
        for src in UNLICENSED:
            t = re.sub(rf"(- \*\*{re.escape(src)}:\*\*) .*", rf"\1 {NOTE}", t)
        (d / "tensions.md").write_text(t)
        print(f"sanitized {d}")


if __name__ == "__main__":
    main(sys.argv[1:])

"""Checks the point list against the official EDPB template, and writes points.md for reading.
Usage: python check_points.py [path to the EDPB template]"""
import re, sys
from collections import Counter
from pathlib import Path
import docx, yaml
from docx.oxml.ns import qn
D = Path(__file__).resolve().parent
TEMPLATE = Path(sys.argv[1]) if len(sys.argv) > 1 else D.parent / "edpb_dpia_template_2026_v1_en.docx"

def toc(path):
    out = {}
    for p in docx.Document(path).element.body.iter(qn("w:p")):
        s = p.find(qn("w:pPr") + "/" + qn("w:pStyle"))
        if s is not None and s.get(qn("w:val")).startswith("TOC"):
            m = re.match(r"(\d(?:\.\d)?(?:\.[a-f])?)\s*(\D.*?)(\d+)$", "".join(e.text or "" for e in p.iter(qn("w:t"))))
            if m: out[m.group(1)] = m.group(2).strip()
    return out

data = yaml.safe_load((D / "points.yaml").read_text(encoding="utf-8")); points = data["points"]; heads = toc(TEMPLATE); err = []
leaf = [k for k in heads if not any(o != k and o.startswith(k + ".") for o in heads)]
used = {p["section"] for p in points}
for k in leaf:
    if k not in used: err.append(f"EDPB {k} {heads[k]}: no point")
for p in points:
    if p["section"] != "X" and p["section"] not in leaf: err.append(f"{p['id']}: section {p['section']} is not a lowest-level EDPB section")
    if set(p) - {"id", "section", "name", "needs", "when"}: err.append(f"{p['id']}: unknown keys")
    if not 1 <= len(p["needs"]) <= 5: err.append(f"{p['id']}: {len(p['needs'])} needs")
    for n in p["needs"]:
        if not n.endswith("?"): err.append(f"{p['id']}: a need must be a question: {n}")
        # wording must not assume who answers; "controller" only as a role asked about
        if re.search(r"\b(we|our|ours|us|you|your|supplier|vendor|customer|provider|client)\b", n, re.I): err.append(f"{p['id']}: assumes a party: {n}")
        if re.search(r"\b(adequate|sufficient|appropriate|compliant|lawful|correct basis|valid ground)\b", n, re.I): err.append(f"{p['id']}: asks for a judgement: {n}")
    for n, x in enumerate(p["needs"]):
        if x.startswith("If ") and "or is it said" not in p["needs"][0]: err.append(f"{p['id']}: follow-up, but the first need does not allow 'no': {x}")
for f in ("id", "name"):
    for k, n in Counter(p[f] for p in points).items():
        if n > 1: err.append(f"duplicate {f}: {k}")
order = {k: n for n, k in enumerate(list(heads) + ["X"])}
if [order.get(p["section"], 999) for p in points] != sorted(order.get(p["section"], 999) for p in points): err.append("points are not in EDPB order")
needs = sum(len(p["needs"]) for p in points)
print(len(points), "points,", needs, "needs,", len(leaf), "EDPB sections,", sum(p["section"] == "X" for p in points), "additions"); print("\n".join(err) or "OK")
if not err:
    (D / "sections.json").write_text(__import__("json").dumps(heads, ensure_ascii=False, indent=1), encoding="utf-8")
    out = ["# Points for review", "", f"Generated from `points.yaml` version {data['version']}. {len(points)} points, {needs} needs. Draft, not reviewed by a DPIA expert.", "", "A point is documented when all its needs are stated."]
    for sec in leaf + ["X"]:
        out += ["", f"## {sec} {heads.get(sec, 'Additions beyond EDPB') if sec != 'X' else 'Additions beyond EDPB'}", ""]
        for p in points:
            if p["section"] == sec: out += [f"- **{p['name']}**" + (f" (only when {p['when']})" if p.get("when") else "")] + [f"  - {n}" for n in p["needs"]]
    (D / "points.md").write_text("\n".join(out) + "\n", encoding="utf-8")
sys.exit(bool(err))

"""Writes one self-contained, read-only page for one or more product records.
Usage: python export_page.py out.html records/haavakaari [records/other ...] [--audience internal]"""
import argparse, base64, hashlib, json
from pathlib import Path
import schema
from actors import ACTORS, grouped
from check import check
from labels import label
from model import Record, evidence

SECTIONS = [("0 Overview", ["ctl.", "processing.", "plan.start", "plan.end", "dpia."], ["processor"]),
            ("1 Description", ["nature", "scope", "context", "crossborder", "transfer"], ["data_subject", "data_item", "purpose", "secondary", "phase", "means", "code"]),
            ("2 Analysis", ["principle.", "right.", "req."], ["legal_basis", "art9", "need", "retention", "quality", "design", "security"]),
            ("3 Necessity and proportionality", ["necessity", "proportionality"], []),
            ("4 Risks and measures", ["risk.method", "plan.actions"], ["risk", "measure", "residual"]),
            ("5 Interested parties", ["dpo.advice", "subjects.views"], []),
            ("6 Decision", ["decision"], []), ("Extensions", [], ["extension"])]
def section(i):
    for name, slots, kinds in SECTIONS:
        if i["kind"] in kinds or any((i.get("slot") or "").startswith(s) for s in slots): return name
    raise SystemExit(f"{i['id']}: no section")

def ev(e):
    if "absent" in e: return {"src": e["src"], "kind": "absent", "text": ", ".join(e["absent"])}
    if "cell" in e: return {"src": e["src"], "kind": "cell", "where": e["cell"], "text": "(empty)" if e["value"] is None else str(e["value"])}
    if "picture" in e: return {"src": e["src"], "kind": "picture", "where": e["picture"], "text": e["quote"], "checked": bool(e.get("checked_by"))}
    return {"src": e["src"], "kind": "quote", "text": e["quote"]}

def product(r, audience):
    """Only what the audience may see leaves this function."""
    err, opn, stat = check(r)
    if err: raise SystemExit(f"{r.folder.name}: not exported, {len(err)} errors. Run check.py.")
    level, public = schema.CONFIDENTIALITY.index(audience), audience == "public"
    seen = {i["id"] for i in r.items if schema.CONFIDENTIALITY.index(i.get("confidentiality", "internal")) <= level}
    items = []
    for i in r.items:
        if i["id"] not in seen: continue
        e = {k: [ev(x) for key, x in evidence(i) if key == k] for k in ("evidence", "background")}
        title = label(i, r, seen)
        items.append({"id": i["id"], "kind": i["kind"], "slot": i.get("slot"), "section": section(i), "title": title, "status": i["status"], "owner": schema.owner(i),
                      "text": i.get("text") or i.get("reason") or "", "support": i.get("support"), "reviewed": bool((i.get("review") or {}).get("by")),
                      "special": i.get("special"), "country": i.get("country"), "eea": i.get("eea"), "basis": i.get("transfer_basis"),
                      "likelihood": i.get("likelihood"), "severity": i.get("severity"),
                      "links": {n: [t for t in ts if t in seen] for n, ts in (i.get("links") or {}).items()},
                      **({} if public else {"evidence": e["evidence"], "background": e["background"], "note": i.get("note"), "question": i.get("question")})})
    ids = {x["id"] for x in r.items}
    groups = {} if public else {a: [{"id": k, "points": v} for k, v in g.items() if k in seen or k not in ids] for a, g in grouped(r, opn).items()}
    return {"name": r.meta["product"], "version": r.meta["version"], "record": r.meta["record_version"], "date": str(r.meta["date"]), "fictional": bool(r.meta.get("fictional")),
            "draft": bool(opn), "items": items, "withheld": None if public else len(r.items) - len(seen), "groups": groups, "passages": None if public else stat["passages"],
            "sources": {} if public else {k: {f: (str(v.get(f)) if v.get(f) is not None else None) for f in ("title", "from", "version", "date", "ai_permission", "clause")} for k, v in r.sources.items()}}

def page(products, audience):
    here = Path(__file__).resolve().parent
    css, js = (here / "page.css").read_text(encoding="utf-8"), (here / "page.js").read_text(encoding="utf-8")
    data = json.dumps({"audience": audience, "actors": ACTORS, "sections": [s[0] for s in SECTIONS], "products": products}, ensure_ascii=False).replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    h = lambda t: "'sha256-" + base64.b64encode(hashlib.sha256(t.encode()).digest()).decode() + "'"
    csp = f"default-src 'none'; style-src {h(css)}; script-src {h(js)}; base-uri 'none'; form-action 'none'"
    names = ", ".join(p["name"] for p in products).replace("&", "&amp;").replace("<", "&lt;")
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="{csp}">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>DPIA records: {names}</title><style>{css}</style></head>'
            f'<body><header id="top"></header><main id="main" tabindex="-1"></main><script type="application/json" id="data">{data}</script><script>{js}</script></body></html>')

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("out"); a.add_argument("records", nargs="+"); a.add_argument("--audience", default="internal", choices=schema.CONFIDENTIALITY)
    a = a.parse_args(); ps = [product(Record(x), a.audience) for x in a.records]
    Path(a.out).write_text(page(ps, a.audience), encoding="utf-8"); print(a.out, sum(len(p["items"]) for p in ps), "items")

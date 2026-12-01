"""Checks the exported documents against the template and the record. Run: python tests/test_export.py"""
import sys, tempfile, copy, zipfile
from pathlib import Path
D = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(D))
import docx
from docx.oxml.ns import qn
import export_word as X, extract
from model import Record, evidence
from check import check
def paras(p):
    d = docx.Document(p)
    return [t for t in ("".join(e.text or "" for e in x.iter(qn("w:t"))).strip() for x in d.element.body.iter(qn("w:p"))) if t]
bad = 0
def ok(name, cond, why=""):
    global bad; bad += not cond; print("PASS" if cond else "FAIL", name, why if not cond else "")
def export(r, audience):
    err, opn, _ = check(r); assert not err, err
    d, o = X.fill(r, audience); X.finish(d, o, opn); f = Path(tempfile.mkdtemp()) / "x.docx"; d.save(f); return f, o
r = Record(D / "records/haavakaari"); files = {a: export(r, a) for a in ("public", "internal", "restricted")}
STATUS_BOXES = {"Planned", "Partially implemented", "Implemented"}
REMOVED = {"For the European Data Protection Board", "The Chair", "Anu Talus", "Version history", "Version 1.0", "Adopted on 10 March 2026",
           "The European Data Protection Board has adopted the following template:", "Version", "Date", "Adoption information", "version 1.0", "10 March 2026",
           "adoption of the guidelines for public consultation", "Template [2026] for Data Protection Impact Assessment (‘DPIA’)"}
tmpl = [t for t in paras(X.TEMPLATE) if t not in REMOVED]
for a, (f, o) in files.items():
    out = paras(f); text = "\n".join(out); pos = 0; lost = []
    for t in tmpl:
        # row numbers are rewritten; status boxes repeat per row and go with blank rows (checked below)
        if len(t) <= 2 or t in STATUS_BOXES: continue
        n = next((k for k in range(pos, len(out)) if t in out[k] or out[k].startswith(t)), None)
        if n is None: lost.append(t[:70])
        else: pos = n
    ok(f"{a}: all template text kept, in order", not lost, lost[:3])
    ok(f"{a}: no EDPB signature or title", not any(x in out for x in REMOVED - {"Version", "Date"}))
    hf = [zipfile.ZipFile(f).read(n).decode() for n in zipfile.ZipFile(f).namelist() if n.startswith(("word/header", "word/footer", "word/document"))]
    ok(f"{a}: no logo, nothing 'Adopted' in headers or footers", not any("<w:drawing" in x or "<w:pict" in x for x in hf) and not any("Adopted" in x for x in hf[1:] + hf[:1] if "<w:hdr" in x or "<w:ftr" in x))
    ok(f"{a}: marked draft and fictional", "DRAFT, not approved" in out[0] and "FICTIONAL EXAMPLE" in text)
    for i in r.items:
        if o.hidden(i):
            if f"‹{i['id']}›" in text or (i.get("text") and i["text"] in text) or any(e.get("quote") and len(e["quote"]) > 14 and e["quote"] in text and e["quote"] not in "\n".join(tmpl) for _, e in evidence(i)): ok(f"{a}: {i['id']} withheld", False); break
        elif i["status"] not in ("reserved", "missing") and i["text"] not in text: ok(f"{a}: {i['id']} text present", False)
        elif f"‹{i['id']}›" not in text: ok(f"{a}: {i['id']} present", False)
    else: ok(f"{a}: every item shown or withheld as it should be", True)
    z = zipfile.ZipFile(f); ok(f"{a}: package intact", z.testzip() is None and {n for n in zipfile.ZipFile(X.TEMPLATE).namelist()} <= set(z.namelist()) | {"docProps/thumbnail.jpeg"}, sorted(set(zipfile.ZipFile(X.TEMPLATE).namelist()) - set(z.namelist())))
dt = docx.Document(files["internal"][0]).tables
ok("every measure row still has its three status boxes", all(all(b in r_.cells[-1].text for b in STATUS_BOXES) for t in (17, 18, 19, 20, 21, 28) for r_ in dt[t - 1].rows[1:]))
main = {a: "\n".join(paras(f)).split("Annex A.")[0] for a, (f, o) in files.items()}
ok("supplier's background is not in the body", all(q not in main["restricted"] for q in ("The legal basis is the consent of the patient", "APPROVED: the processing may proceed immediately.", "DPO advice: Not applicable", "Vähemmän vastaanottokäyntejä")))
ok("public names no supplier parties", not any(n in "\n".join(paras(files["public"][0])) for n in ("Pulsegraph", "pulsegraph", "Saarni", "saarni", "Nordtulkki")))
ok("restricted details only in restricted", "AES-256. In transit" in main["restricted"] and "AES-256. In transit" not in main["internal"])
doc = docx.Document(files["internal"][0]); ticks = [p.text.strip()[:40] for p in doc.element.body.iter(qn("w:p")) if any(s.get(qn("w:char")) == "F052" for s in p.iter(qn("w:sym"))) for p in [docx.text.paragraph.Paragraph(p, doc)]]
from collections import Counter; print("     ticks:", dict(Counter(ticks)))
ok("ticks only special category and operations", all(t.startswith(("Data concerning health", "No", "Collection", "Use", "Storage", "Sharing", "Deletion")) for t in ticks))
ok("no tick in decision, legal basis or reasons", not any(t.startswith(("APPROVED", "REJECTED", "(a)", "Innovative")) for t in ticks))
bad_r = copy.deepcopy(r); bad_r.by_id()["F-decision"]["text"] = "Approved"; ok("errors block export", bool(check(bad_r)[0]))
print(bad, "failures"); sys.exit(bool(bad))

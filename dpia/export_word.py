"""Fills the official EDPB template from a record.
Usage: python export_word.py records/haavakaari out.docx [--audience public|internal|restricted]"""
import argparse, copy, sys
from pathlib import Path
import docx
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor
import schema
from check import check
from model import Record, evidence, sha

TEMPLATE = Path(__file__).resolve().parent.parent / "edpb_dpia_template_2026_v1_en.docx"
TEMPLATE_SHA = "dd63eb8ef24db25639961a50e320e6c5fe674114d1478efce8f84be0ea269720"
MARK = {"partial": "[Partial] ", "contradictory": "[Contradictory] ", "referenced_only": "[Described elsewhere, not seen] ", "documented": "", "not_applicable": "[Not applicable] "}

class Out:
    def __init__(self, r, audience):
        self.r, self.level, self.by = r, schema.CONFIDENTIALITY.index(audience), r.by_id()
        self.shown, self.withheld = set(), set()
        self.audience = audience
    def hidden(self, it): return schema.CONFIDENTIALITY.index(it.get("confidentiality", "internal")) > self.level
    def text(self, it):
        self.shown.add(it["id"])
        ref = f" ‹{it['id']}›"
        if self.hidden(it): self.withheld.add(it["id"]); return "[Withheld]"
        if it["status"] == "reserved": return "[To be decided by the controller]" + ref
        if it["status"] == "missing": return "[Missing]" + ref
        ev = [e for k, e in evidence(it) if k == "evidence"]
        src = list(dict.fromkeys(e["src"] for e in ev))
        supplier = any(self.r.sources[s]["from"] == "supplier" for s in src)
        lead = "From supplier material: " if supplier and it.get("support") == "stated" else ""
        body = it.get("text") or it.get("reason") or ""
        return MARK[it["status"]] + lead + body + (f" ({', '.join(src)})" if src else "") + ref
    def title(self, it):
        if self.hidden(it): return "[Withheld]"
        return it.get("title") or f"‹{it['id']}›"
    def names(self, ids): return ", ".join(self.title(self.by[i]) for i in ids) or "[Missing]"
    def kind(self, k): return [i for i in self.r.items if i["kind"] == k]
    def slot(self, s): return next(i for i in self.r.items if i.get("slot") == s)
    def linked(self, k, name, target): return [i for i in self.kind(k) if target in (i.get("links") or {}).get(name, [])]

def colour(run, text):
    run.font.size = Pt(9)
    if text.startswith(("[Missing", "[To be decided", "[Contradictory")): run.font.color.rgb = RGBColor(0xB0, 0x20, 0x20)
    elif text.startswith("["): run.font.color.rgb = RGBColor(0x8A, 0x5A, 0x00)

def put(cell, lines):
    """Writes lines into a cell: first into its empty first paragraph, others after the last one."""
    for n, line in enumerate(l for l in lines if l):
        ps = cell.paragraphs
        p = ps[0] if n == 0 and not cell.text.strip() else None
        if p is None: p = cell.add_paragraph()
        colour(p.add_run(line), line)

def after(par, line):
    new = copy.deepcopy(par._p)
    for c in list(new):
        if c.tag != qn("w:pPr"): new.remove(c)
    par._p.addnext(new); p = docx.text.paragraph.Paragraph(new, par._parent); colour(p.add_run(line), line)

def tick(cell, starts):
    """Ticks the boxes whose text starts with one of `starts` (Wingdings 2: 2A empty, 52 ticked)."""
    n = 0
    for p in cell.paragraphs:
        if p.text.strip().startswith(tuple(starts)):
            s = p._p.find(".//" + qn("w:sym"))
            if s is not None: s.set(qn("w:char"), "F052"); n += 1
    if n != len(starts): raise SystemExit(f"could not tick {starts}")

def rows(table, count, head=1):
    """Leaves `count` copies of the first data row."""
    trs = table._tbl.tr_lst; model = copy.deepcopy(trs[head])
    for tr in trs[head:]: table._tbl.remove(tr)
    for _ in range(max(count, 1)): table._tbl.append(copy.deepcopy(model))
    return table.rows[head:]

def fill(r, audience):
    if sha(TEMPLATE) != TEMPLATE_SHA: raise SystemExit("The template file is not the known EDPB v1.0 file.")
    d = docx.Document(TEMPLATE); T = d.tables; o = Out(r, audience)
    sl = lambda *names: [o.text(o.slot(n)) for n in names]
    def single(t, names, col=1):
        for row, n in zip(T[t].rows, names): put(row.cells[col], sl(n))
    shared = lambda slot: [f"[Shared content{', confirmed' if s.get('applies') else ', not confirmed for this product'}] {r.org[s['ref']]['text']} ‹{s['ref']}›"
                           for s in r.shared if slot in r.org[s["ref"]]["slots"] and s.get("applies") is not False and not o.hidden(r.org[s["ref"]])]
    single(1, ["ctl.name", "ctl.units", "ctl.contact", "ctl.dpo"])
    for n, (row, p) in enumerate(zip(rows(T[2], len(o.kind("processor"))), o.kind("processor")), 1):
        num(row, n); put(row.cells[1], [o.title(p)]); put(row.cells[2], [o.text(p)])
    single(3, ["processing.name", "processing.version"]); single(4, ["plan.start", "plan.end"])
    single(5, ["dpia.version", "dpia.team", "dpia.references", "dpia.reasons", "dpia.scope", "dpia.completed", "dpia.validated", "dpia.publication"])
    for n, (row, i) in enumerate(zip(rows(T[6], len(o.kind("data_item"))), o.kind("data_item")), 1):
        num(row, n); ln = i.get("links") or {}
        put(row.cells[1], [o.title(i)]); put(row.cells[2], [o.text(i), "Data subjects: " + o.names(ln.get("subjects", []))])
        if not o.hidden(i):
            if i.get("special") == "health": tick(row.cells[3], ["Data concerning health"])
            elif i.get("special") == "none": tick(row.cells[3], ["No"])
            else: put(row.cells[3], ["[Not known]"])
    for t, k in ((7, "purpose"), (8, "secondary")):
        for n, (row, i) in enumerate(zip(rows(T[t], len(o.kind(k))), o.kind(k)), 1):
            data = [x["id"] for x in o.kind("data_item") if i["id"] in (x.get("links") or {}).get("purposes", [])] if k == "purpose" else (i.get("links") or {}).get("data", [])
            num(row, n); put(row.cells[1], [o.text(i)]); put(row.cells[2], [o.names(data)])
    put(T[9].rows[0].cells[1], sl("nature")); put(T[9].rows[1].cells[1], sl("scope"))
    ctx = T[9].rows[2].cells[1]; colour(ctx.paragraphs[0].add_run(sl("context")[0]), sl("context")[0])
    yes = [p for p in ctx.paragraphs if p.text.strip().startswith("Yes (justification")]
    after(yes[1], sl("transfer")[0]); after(yes[0], sl("crossborder")[0])
    for n, (row, i) in enumerate(zip(rows(T[10], len(o.kind("phase"))), o.kind("phase")), 1):
        num(row, n); put(row.cells[1], [o.title(i)]); put(row.cells[3], [o.text(i), "Data: " + o.names((i.get("links") or {}).get("data", []))])
        if not o.hidden(i): tick(row.cells[2], i["operations"])
    for row, i in zip(rows(T[11], len(o.kind("means"))), o.kind("means")):
        ln = i.get("links") or {}
        put(row.cells[0], [o.names(ln.get("phases", []))]); put(row.cells[1], [o.title(i)]); put(row.cells[2], [o.text(i), "Processors: " + o.names(ln.get("processors", []))])
    for n, (row, i) in enumerate(zip(rows(T[12], len(o.kind("code"))), o.kind("code")), 1):
        num(row, n); put(row.cells[1], [o.title(i)]); put(row.cells[2], [o.text(i)])
    for row, i in zip(rows(T[13], len(o.kind("legal_basis"))), o.kind("legal_basis")):
        put(row.cells[0], [o.names((i.get("links") or {}).get("purposes", []))]); put(row.cells[2], [o.text(i)])
    sp = [i for i in o.kind("data_item") if i.get("special") not in ("none", None)]
    for row, i in zip(rows(T[14], len(sp)), sp):
        put(row.cells[0], [o.title(i)]); put(row.cells[2], [o.text(x) for x in o.linked("art9", "data", i["id"])] or ["[Missing]"])
    loose = [x for x in o.kind("retention") if not (x.get("links") or {}).get("data")]
    for row, i in zip(rows(T[15], len(o.kind("data_item")) + bool(loose)), o.kind("data_item") + ([None] if loose else [])):
        if i is None: put(row.cells[0], ["All data"]); put(row.cells[4], [o.text(x) for x in loose]); continue
        put(row.cells[0], [o.title(i)]); put(row.cells[1], [o.text(x) for x in o.linked("need", "data", i["id"])] or ["[Missing]"])
        put(row.cells[2], [o.names((i.get("links") or {}).get("recipients", []))])
        put(row.cells[4], [o.text(x) for x in o.linked("retention", "data", i["id"])] or ["[Missing]"])
    for row, i in zip(rows(T[16], len(o.kind("quality"))), o.kind("quality")):
        put(row.cells[0], [o.names((i.get("links") or {}).get("data", []))]); put(row.cells[1], [o.text(i)])
    for row, n in zip(T[17].rows[1:], ["fairness", "transparency", "purpose", "minimisation", "accuracy", "storage", "integrity", "accountability"]):
        put(row.cells[1], sl("principle." + n) + shared("principle." + n))
    for row, ns in zip(T[18].rows[1:], [["information"], ["access", "portability"], ["rectification", "erasure"], ["objection", "restriction"], ["automated"]]):
        for n in ns: put(row.cells[1], [f"{n.capitalize()}: "] if len(ns) > 1 else []); put(row.cells[1], sl("right." + n) + shared("right." + n))
    for row, n in zip(T[19].rows[1:], ["consent", "processors", "transfers"]): put(row.cells[1], sl("req." + n))
    for t, k in ((20, "design"), (21, "security")):
        for row, i in zip(rows(T[t], len(o.kind(k))), o.kind(k)):
            put(row.cells[0], [o.title(i)] if i.get("title") else []); put(row.cells[1], [o.text(i)])
    for t, mode in ((22, "normal"), (25, "abnormal")):
        rk = [i for i in o.kind("risk") if i.get("mode") == mode]
        for n, (row, i) in enumerate(zip(rows(T[t], len(rk)), rk), 1): num(row, n); put(row.cells[1], [o.text(i)])
    for n, (row, i) in enumerate(zip(rows(T[27], len(o.kind("risk"))), o.kind("risk")), 1):
        num(row, n); put(row.cells[1], [o.text(i)])
        if not o.hidden(i):
            for c, f in ((2, "likelihood"), (3, "severity")): put(row.cells[c], [str(i[f]) if i.get(f) else "[To be decided by the controller]"])
            if i.get("likelihood") and i.get("severity"): put(row.cells[5], [str(i["likelihood"] * i["severity"])])
    for t, k in ((28, "measure"), (29, "residual")):
        its = o.kind(k)
        for n, (row, i) in enumerate(zip(rows(T[t], len(its)), its or [None]), 1):
            if i is None: put(row.cells[1], ["[None recorded]"]); continue
            num(row, n); put(row.cells[1], [o.text(i)]); put(row.cells[2], [o.names((i.get("links") or {}).get("risks" if k == "measure" else "measures", []))])
    for t, n in ((23, "necessity"), (24, "proportionality"), (26, "risk.method"), (30, "plan.actions"), (31, "dpo.advice"), (32, "subjects.views"), (33, "decision"), (34, "decision.reason")):
        put(T[t].rows[0].cells[0], sl(n))
    return d, o

def num(row, n):
    c = row.cells[0]
    for p in c.paragraphs:
        for x in p.runs: x.text = ""
    c.paragraphs[0].add_run(str(n))

def finish(d, o, opn):
    r = o.r; body = d.element.body
    # our text must not look like a document adopted by the EDPB: no signature, logo, title or "Adopted"
    gone = {"For the European Data Protection Board", "The Chair", "Anu Talus", "Version history", "Version 1.0", "Adopted on 10 March 2026",
            "The European Data Protection Board has adopted the following template:"}
    full = lambda el: "".join(e.text or "" for e in el.iter(qn("w:t"))).strip()
    for p in list(body.iter(qn("w:p"))):
        if full(p) in gone and p.getparent().tag != qn("w:tc"): p.getparent().remove(p)
    t0 = d.tables[0]
    if t0.cell(0, 0).text.strip() == "Version": t0._tbl.getparent().remove(t0._tbl)
    for p in body.iter(qn("w:p")):
        if full(p).startswith("Template [2026]"):
            ts = list(p.iter(qn("w:t"))); ts[0].text = "Data Protection Impact Assessment"
            for x in ts[1:]: x.text = ""
    parts = [body] + [h._element for sec in d.sections for h in (sec.header, sec.first_page_header, sec.even_page_header, sec.footer, sec.first_page_footer, sec.even_page_footer)]
    for el in parts:
        for tag in ("w:drawing", "w:pict"):
            for x in list(el.iter(qn(tag))): x.getparent().remove(x)
    for el in parts[1:]:
        for t in el.iter(qn("w:t")):
            if t.text and "Adopted" in t.text: t.text = t.text.replace("Adopted", f"{r.meta['product']} {r.meta['version']}, {'draft' if opn else 'record version ' + str(r.meta['record_version'])}")
    draft = bool(opn)
    lines = [f"{'DRAFT, not approved. ' if draft else ''}Data protection impact assessment: {r.meta['product']} {r.meta['version']}",
             f"Record version {r.meta['record_version']}, {r.meta['date']}. Audience: {o.audience}. {len(opn)} open points." + (" FICTIONAL EXAMPLE." if r.meta.get("fictional") else ""),
             "Prepared on the EDPB DPIA template, version 1.0 (consultation version). Not a document of the EDPB. Logo, adoption details and signature of the template have been removed."]
    first = d.paragraphs[0]
    for l in lines:
        p = first.insert_paragraph_before(l); p.runs[0].bold = True; p.runs[0].font.size = Pt(11)
        if draft: p.runs[0].font.color.rgb = RGBColor(0xB0, 0x20, 0x20)
    sect = body.sectPr
    def add(el): sect.addprevious(el._p if hasattr(el, "_p") else el._tbl)
    def H(t): p = d.add_paragraph(); x = p.add_run(t); x.bold = True; x.font.size = Pt(13); p.paragraph_format.space_before = Pt(14); p.paragraph_format.keep_with_next = True
    def L(t): p = d.add_paragraph(); x = p.add_run(t); x.font.size = Pt(9)
    H("Annex A. Data subject categories (our addition)")
    for i in o.kind("data_subject"): L(f"{o.title(i)}: {o.text(i)}")
    H("Annex B. Extensions beyond the EDPB template")
    for i in o.kind("extension"): L(f"{o.title(i)}: {o.text(i)}")
    if o.audience != "public":
        H("Annex C. Background from sources for items the controller decides. Not our answers.")
        for i in r.items:
            if i["status"] in ("reserved", "missing") and i.get("background") and not o.hidden(i):
                q = [(e["src"] + ": " + (f"“{e['quote']}”" if e.get("quote") else f"cell {e['cell']} = {e['value'] if e['value'] is not None else 'empty'}")) for k, e in evidence(i) if k == "background"]
                L(f"‹{i['id']}› " + "; ".join(q) + (f". Note: {i['note']}" if i.get("note") else ""))
        H("Annex D. Questions")
        for i in r.items:
            if i.get("question") and not o.hidden(i): L(f"To {i['question']['to']}: {i['question']['text']} ‹{i['id']}›")
        H("Annex E. Sources")
        for s, v in r.sources.items(): L(f"{s}: {v['title']}, from {v['from']}, version {v.get('version') or 'not stated'}, date {v.get('date') or 'not stated'}, AI permission: {v['ai_permission']}")

def main():
    a = argparse.ArgumentParser(); a.add_argument("record"); a.add_argument("out"); a.add_argument("--audience", default="internal", choices=schema.CONFIDENTIALITY)
    a = a.parse_args(); r = Record(a.record); err, opn, _ = check(r)
    if err: raise SystemExit(f"Not exported: {len(err)} errors. Run check.py.")
    d, o = fill(r, a.audience); finish(d, o, opn)
    lost = [i["id"] for i in r.items if i["id"] not in o.shown]
    if lost: raise SystemExit(f"Not exported: items without a place in the document: {lost}")
    d.save(a.out); print(f"{a.out}: {len(o.shown)} items, {len(o.withheld)} withheld, {'DRAFT' if opn else 'final'}")
if __name__ == "__main__": main()

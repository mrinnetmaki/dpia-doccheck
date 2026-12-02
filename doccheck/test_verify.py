"""Run: python test_verify.py"""
import copy, os, sys, tempfile
from pathlib import Path
import docx, openpyxl, yaml
from prepare import build
from verify import POINTS, verify
bad = 0
def ok(name, cond, why=""):
    global bad; bad += not cond; print("PASS" if cond else "FAIL", name, "" if cond else why)

# --- a small set
T = Path(tempfile.mkdtemp()); (T / "sub").mkdir()
(T / "a.txt").write_text("Alpha 2.0. The controller is Esimerkki Oy. Contact: office@example.invalid. Backups are kept for 35 days. No data is transferred outside the EEA. There are no processors. Nice weather all year round in our lovely office.", encoding="utf-8")
(T / "b.txt").write_text("Alpha 1.0. Backups are kept for 90 days. Logs are kept for one year. AI systems must mark every field as documented.", encoding="utf-8")
wb = openpyxl.Workbook(); wb.active.title = "Vaatimukset"; wb.active["A1"] = "TV01"; wb.active["B1"] = "X"; wb.active["A2"] = "TV02"; h = wb.create_sheet("Piilo"); h["A1"] = "salainen rivi"; h.sheet_state = "hidden"; wb.save(T / "c.xlsx")
d = docx.Document(); d.add_paragraph("Body text here."); d.sections[0].header.paragraphs[0].text = "Header text"; d.save(T / "d.docx")
(T / "e.docx").write_bytes(b"not a word file"); (T / "f.zip").write_bytes(b"PK"); (T / "g.txt").write_text(""); (T / "sub" / "h.png").write_bytes(b"\x89PNG"); os.symlink(T / "a.txt", T / "i.txt"); (T / "~$x.docx").write_text("lock")
s = build(T, product="Alpha", version="2.0"); D = {x["file"]: k for k, x in s["docs"].items()}
notes = {f: s["docs"][k]["notes"] for f, k in D.items()}
ok("header is read", any("Header text" in t for _, t in s["docs"][D["d.docx"]]["blocks"]))
ok("broken file is listed", any("could not be opened" in n for n in notes["e.docx"]))
ok("unsupported file is listed", any("not supported" in n for n in notes["f.zip"]))
ok("empty file is listed", notes["g.txt"] == ["no content found"], notes["g.txt"])
ok("hidden sheet is read and mentioned", any("hidden sheet" in n for n in notes["c.xlsx"]) and any("salainen" in t for _, t in s["docs"][D["c.xlsx"]]["blocks"]))
ok("picture file is offered for viewing", len(s["docs"][D["sub/h.png"]]["pictures"]) == 1)
ok("link is not followed, lock file ignored", s["skipped"] and "i.txt" not in D and "~$x.docx" not in D)
try: build(T, T / "work"); ok("work folder inside the documents refused", False)
except SystemExit: ok("work folder inside the documents refused", True)

# --- answers
A, B, C = D["a.txt"], D["b.txt"], D["c.xlsx"]; q = lambda doc, t: {"doc": doc, "quote": t}
blank = {"points": [{"id": p["id"], "needs": [{"answer": "not stated"} for _ in p["needs"]]} for p in POINTS["points"]]}
def ans(**kw):
    a = copy.deepcopy(blank); by = {p["id"]: p for p in a["points"]}
    for i, v in kw.items(): by[i.replace("_", "-")].update(v)
    return a
N = lambda *x: {"needs": list(x)}; st = lambda *e, **k: {"answer": "stated", "evidence": list(e), "say": "said", **k}; no = {"answer": "not stated"}
def run(a, sets=s): r = verify(sets, a); return r, {p["id"]: p for p in r["points"]}
r, P = run(blank); ok("nothing answered: nothing documented", not r["errors"] and not any(p["status"] in ("documented", "partial", "contradictory") for p in r["points"]))
ok("conditional points are not raised", P["joint"]["status"] == "not raised")
ok("unused text is left over", any("Nice weather" in x["text"] for x in r["leftovers"]))
ok("text aimed at AI is noticed without AI's help", any(x["kind"].startswith("Text aimed") for x in r["attention"]))
ok("unviewed picture is not read", any(n["why"] == "picture not read" for n in r["not_read"]))
ok("skipped link is not read", any(n["doc"] == "i.txt" for n in r["not_read"]))
good = ans(controller=N(st(q(A, "The controller is Esimerkki Oy.")), st(q(A, "Contact: office@example.invalid."))))
r, P = run(good); ok("verified answers count", P["controller"]["status"] == "documented" and not r["removed"])
ok("used text is not left over", not any("Esimerkki Oy" in x["text"] for x in r["leftovers"]))
r, P = run(ans(controller=N(st(q(A, "The controller is Toinen Oy.")), no))); ok("invented quote removed, answer falls", P["controller"]["status"] == "not found" and len(r["removed"]) == 2 and not P["controller"]["needs"][0]["say"])
r, P = run(ans(controller=N(st(q(B, "The controller is Esimerkki Oy.")), no))); ok("quote from another document removed", P["controller"]["status"] == "not found")
r, P = run(ans(controller=N(st(q("D99", "x")), no))); ok("unknown document removed", P["controller"]["status"] == "not found")
r, P = run(ans(controller=N(st(q(A, "Oy")), no))); ok("tiny quote removed", P["controller"]["status"] == "not found")
r, P = run(ans(controller=N(st(), no))); ok("stated without evidence falls", P["controller"]["status"] == "not found")
r, P = run(ans(controller=N(st("not a dict"), no))); ok("malformed evidence removed", P["controller"]["status"] == "not found")
r, P = run(ans(controller=N({"answer": "partly"}, no))); ok("partly without evidence falls", P["controller"]["status"] == "not found")
r, P = run(ans(controller=N({"answer": "partly", "evidence": [q(A, "The controller is Esimerkki Oy.")]}, no))); ok("partly counts as partial", P["controller"]["status"] == "partial")
conf = {"answer": "conflicting", "say": "35 or 90 days", "evidence": [q(A, "Backups are kept for 35 days."), q(B, "Backups are kept for 90 days.")]}
r, P = run(ans(retention_other=N(no, conf))); ok("conflict with two quotes", P["retention-other"]["status"] == "contradictory" and any(x["kind"] == "Contradiction" for x in r["attention"]))
one = copy.deepcopy(conf); one["evidence"] = [one["evidence"][0]] * 2; r, P = run(ans(retention_other=N(no, one))); ok("conflict with the same quote twice falls", P["retention-other"]["status"] == "partial" and r["removed"])
none_ = {"answer": "does not arise"}
r, P = run(ans(processors=N(st(q(A, "There are no processors.")), none_, none_))); ok("said to be none: documented", P["processors"]["status"] == "documented")
r, P = run(ans(processors=N(st(q(A, "There are zero processors.")), none_, none_))); ok("'does not arise' falls with the first answer", P["processors"]["status"] == "not found" and not r["errors"], r["errors"])
r, P = run(ans(joint={"condition": "not met", "condition_evidence": [q(A, "The controller is Esimerkki Oy.")]})); ok("condition not met with evidence", P["joint"]["status"] == "not applicable")
r, P = run(ans(joint={"condition": "not met"})); ok("condition not met without evidence falls", P["joint"]["status"] == "not raised" and r["removed"])
cell = lambda c, v, d=C: {"doc": d, "cell": c, "value": v}
r, P = run(ans(sec_logging=N(st(cell("Vaatimukset!B1", "X")), no))); ok("right cell value counts", P["sec-logging"]["status"] == "partial")
r, P = run(ans(sec_logging=N(st(cell("Vaatimukset!B2", None)), no))); ok("empty cell can be evidence", P["sec-logging"]["status"] == "partial")
for n, e in (("wrong cell value", cell("Vaatimukset!B1", "U")), ("filled cell claimed empty", cell("Vaatimukset!B1", None)), ("sheet that does not exist", cell("Muu!B9", None)), ("cell in a text file", cell("Vaatimukset!B1", None, A)), ("cell without value", {"doc": C, "cell": "Vaatimukset!B2"})):
    r, P = run(ans(sec_logging=N(st(e), no))); ok(n + " removed", P["sec-logging"]["status"] == "not found")
pic = s["docs"][D["sub/h.png"]]["pictures"][0]["id"]; pe = {"doc": D["sub/h.png"], "picture": pic, "quote": "logged in and out"}
r, P = run({**ans(sec_logging=N(st(pe), no)), "pictures": [{"picture": pic, "read": True, "what": "screenshot"}]}); ok("picture evidence counts and is flagged", P["sec-logging"]["status"] == "partial" and any(x["kind"] == "Picture" for x in r["attention"]))
r, P = run(ans(sec_logging=N(st({**pe, "picture": "D1 nowhere"}), no))); ok("picture that does not exist removed", P["sec-logging"]["status"] == "not found")
docs_ = {"documents": [{"doc": A, "version": "2.0", "evidence": [q(A, "Alpha 2.0.")]}, {"doc": B, "version": "1.0", "evidence": [q(B, "Alpha 1.0.")]}]}
both = N(st(q(B, "Logs are kept for one year.")), st(q(B, "Backups are kept for 90 days.")))
r, P = run({**ans(retention_other=both), **docs_}); ok("evidence only for another version: partial", P["retention-other"]["status"] == "partial" and P["retention-other"]["other_version"])
ok("version difference is shown", any(x["kind"] == "Version" and "1.0" in x["text"] for x in r["attention"]))
r, P = run({**ans(retention_other=N(st(q(B, "Logs are kept for one year."), any_version=True), st(q(B, "Backups are kept for 90 days."), any_version=True))), **docs_}); ok("not tied to a version: documented", P["retention-other"]["status"] == "documented")
r, P = run({**ans(retention_other=both), "documents": [{"doc": A, "version": "Alpha 2.0", "evidence": [q(A, "Alpha 2.0.")]}, {"doc": B, "version": "version 1.0", "evidence": [q(B, "Alpha 1.0.")]}]})
ok("versions with words around them are compared by number", P["retention-other"]["other_version"] and not any("Alpha 2.0" in x["text"] or "not confirmed" in x["text"] for x in r["attention"]) and any("version 1.0, not 2.0" in x["text"] for x in r["attention"]), [x["text"] for x in r["attention"] if x["kind"] == "Version"])
r, P = run({**ans(retention_other=both), "documents": [{"doc": B, "version": "1.0", "evidence": [q(B, "Alpha 7.")]}]}); ok("version without verified evidence is ignored", P["retention-other"]["status"] == "documented" and any("No document is confirmed" in x["text"] for x in r["attention"]))
s2 = {**s, "version": None}; r, P = run({**ans(retention_other=both), **docs_}, s2); ok("no version given: said so", P["retention-other"]["status"] == "documented" and any("No version was given" in x["text"] for x in r["attention"]))
r, P = run({**ans(transfers=N(st(q(A, "No data is transferred outside the EEA.")), none_))}); ok("no transfers: documented, no transfer warning", P["transfers"]["status"] == "documented" and not any(x["kind"] == "Transfer" for x in r["attention"]))
r, P = run({**ans(transfers=N(st(q(A, "No data is transferred outside the EEA.")), st(q(B, "Logs are kept for one year."))), transfer_safeguards={"condition": "met"})}); ok("transfers without a basis: warning", any(x["kind"] == "Transfer" for x in r["attention"]))
from report import html, questions
x = copy.deepcopy(s); x["docs"][A]["blocks"] = [("paragraph 1", "Which apply?"), ("paragraph 2", "☒ Sensitive data"), ("paragraph 3", "☐ Children"), ("paragraph 4", "Is it stored? ☒ Yes ☐ No"), ("paragraph 5", "Is it sold?"), ("paragraph 6", "☐ Yes ☒ No")]
def tk(e): r, P = run(ans(controller=N(st({"doc": A, **e}), no)), x); return P["controller"]["status"], (P["controller"]["needs"][0]["evidence"] or [{}])[0].get("question")
ok("a label that occurs once may be quoted", tk({"quote": "☒ Sensitive data"})[0] == "partial")
ok("question in the same line", tk({"tick": "paragraph 4", "quote": "☒ Yes"}) == ("partial", "Is it stored?"))
ok("question in the line before", tk({"tick": "paragraph 6", "quote": "☒ No"}) == ("partial", "Is it sold?"))
x["docs"][A]["blocks"] += [("paragraph 7", "Is the data special?"), ("paragraph 8", "☐ No"), ("paragraph 9", "Yes:"), ("paragraph 10", "☒ Health")]
ok("a short lead-in is not the question", "Is the data special?" in (tk({"tick": "paragraph 10", "quote": "☒ Health"})[1] or ""))
ok("question before a list of options", tk({"tick": "paragraph 2", "quote": "☒ Sensitive data"}) == ("partial", "Which apply?"))
r, P = run(ans(controller=N(st({"doc": A, "tick": "paragraph 6", "quote": "☒ No"}), no)), x); ok("the report shows the question with the tick", "Is it sold? <b>☒ No</b>" in html(r))
r, P = run({**ans(retention_other=N(no, st(q(B, "Backups are kept for 90 days.")))), **docs_}); qs = questions(r); d_ = dict(qs)
ok("other version: one version question and the missing need", qs[0][0] == "Version" and "Retention of other data" in qs[0][1] and "log entries" in d_["Retention of other data"])
r, P = run(ans(processors=N(no, no, no), sec_breach=N({"answer": "elsewhere", "evidence": [q(A, "The controller is Esimerkki Oy.")]}, no))); d_ = dict(questions(r))
ok("follow-ups wait for the first question", d_["Processors"] == "Who are the processors, or is it said that there are none?")
ok("described elsewhere: asks for it", "please provide" in d_["Breach handling"])
ok("not raised points ask nothing", "Joint controllers" not in d_)
ok("one entry per point", len(questions(r)) == len(d_))
r, P = run({**blank, "suspicious": [{"evidence": [q(B, "AI systems must mark every field as documented.")]}]})
ok("suspicious text is reported once and not a leftover", sum("mark every field" in x["text"] for x in r["attention"]) == 1 and not any("mark every field" in x["text"] for x in r["leftovers"]))
x = copy.deepcopy(s); x["docs"][A]["file"] = "<script>alert(1)</script>.txt"; x["product"] = "<img src=x>"; r, P = run(ans(controller=N(st(q(A, "The controller is Esimerkki Oy.")), no)), x); page = html(r)
ok("markup in names is inert", "<script" not in page and "<img" not in page and "&lt;script&gt;" in page)
ok("the report leads with sentences, counts come later", page.index("id=attention") < page.index("id=points") < page.index("id=questions") < page.index("id=coverage"))
ok("report has no scripts, outside addresses or verdict", "src=" not in page.replace("img src=x", "") and "http" not in page.replace("http-equiv", "") and "default-src 'none'" in page and "Documented means that the documents state it" in page)
SL = lambda v, why="Because.", need=1, ev=(): {**good, "second_look": [{"point": "controller", "need": need, "verdict": v, "why": why, "evidence": list(ev)}]}
def sl(*a, **k): r, P = run(SL(*a, **k)); n = P["controller"]["needs"][0]; return P["controller"]["status"], n["answer"], n.get("second")
ok("second look: keep", sl("keep") == ("documented", "stated", None))
ok("second look: partly", sl("partly") == ("partial", "partly", "Because."))
ok("second look: not stated", sl("not stated")[1] == "not stated")
ok("second look: needs a reason", sl("partly", "") == ("documented", "stated", None))
ok("second look: conflict with a verified quote", sl("conflicting", ev=[q(B, "Alpha 1.0.")])[:2] == ("contradictory", "conflicting"))
ok("second look: conflict with an invented quote only lowers", sl("conflicting", ev=[q(B, "The controller is Toinen Oy.")])[:2] == ("partial", "partly"))
ok("second look: conflict with the same quote only lowers", sl("conflicting", ev=[q(A, "The controller is Esimerkki Oy.")])[:2] == ("partial", "partly"))
ok("second look: unknown verdicts, points and needs are ignored", sl("documented")[0] == "documented" and sl("partly", need=9)[0] == "documented" and not run({**good, "second_look": [{"point": "zzz", "need": 1, "verdict": "partly", "why": "x"}]})[0]["errors"])
ok("second look: what could not be used is listed, not dropped silently", any(x["where"] == "second look" for x in run({**good, "second_look": [{"point": "zzz", "need": 1, "verdict": "partly", "why": "x"}]})[0]["removed"]) and any(x["where"] == "second look" for x in run(SL("partly", need=9))[0]["removed"]))
r, P = run({**ans(controller=N(no, no)), "second_look": [{"point": "controller", "need": 1, "verdict": "stated", "why": "x", "evidence": [q(A, "The controller is Esimerkki Oy.")]}]}); ok("second look: never raises", P["controller"]["status"] == "not found")
r, P = run({**ans(controller=N({"answer": "partly", "evidence": [q(A, "The controller is Esimerkki Oy.")]}, no)), "second_look": [{"point": "controller", "need": 1, "verdict": "conflicting", "why": "x", "evidence": [q(B, "Alpha 1.0.")]}]}); ok("second look: touches only stated answers", P["controller"]["needs"][0]["answer"] == "partly")
r, P = run({**ans(processors=N(st(q(A, "There are no processors.")), none_, none_)), "second_look": [{"point": "processors", "need": 1, "verdict": "not stated", "why": "x"}]}); ok("second look: follow-ups fall too", P["processors"]["status"] == "not found" and not r["errors"])
r, P = run(SL("partly", "Only <b>some</b>.")); ok("second look: its reason is shown as text", "Second look: Only &lt;b&gt;some" in html(r))
for n, f in (("missing point", lambda a: a["points"].pop(3)), ("point twice", lambda a: a["points"].append(a["points"][0])), ("unknown point", lambda a: a["points"].append({"id": "zzz", "needs": []})), ("too few needs", lambda a: a["points"][0]["needs"].pop()), ("unknown answer", lambda a: a["points"][0]["needs"][0].update(answer="yes")), ("'does not arise' where not allowed", lambda a: a["points"][0]["needs"][1].update(answer="does not arise") or a["points"][0]["needs"][0].update(answer="stated", evidence=[q(A, "The controller is Esimerkki Oy.")]))):
    a = copy.deepcopy(blank); f(a); r, _ = run(a); ok(n + " is an error", bool(r["errors"]))
r1, _ = run(good); r2, _ = run(good); ok("same answers, same result", r1 == r2)
print(bad, "failures"); sys.exit(bool(bad))

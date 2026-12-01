"""Run: python test_forms.py (a made-up form; the real ones are not in git)"""
import sys, tempfile
from pathlib import Path
import docx, openpyxl
import forms
from prepare import build
from verify import POINTS, verify
bad = 0
def ok(n, c, why=""):
    global bad; bad += not c; print("PASS" if c else "FAIL", n, "" if c else why)
T = Path(tempfile.mkdtemp()); forms.FILE = T / "f.json"
Q = [f"Question number {i}: describe topic {i}. Use at most {i} lines." for i in range(1, 16)]
def form(path, answers):
    d = docx.Document()
    for i, q in enumerate(Q):
        d.add_paragraph(q)
        if i in answers: d.add_paragraph(answers[i])
    d.sections[0].header.paragraphs[0].text = "Form header"; d.save(path)
def sheet(path, cells):
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = "S"
    for i in range(1, 16): ws[f"A{i}"], ws[f"B{i}"] = f"TV{i:02}", f"Requirement {i}"
    for k, v in cells.items(): ws[k] = v
    wb.save(path)
(T / "blank").mkdir(); form(T / "blank/a.docx", {}); sheet(T / "blank/b.xlsx", {})
from reading import read
import json
forms.FILE.write_text(json.dumps({n: {"type": p.suffix, "prints": sorted(forms.prints(read(p)[0]))} for n, p in (("Form A", T / "blank/a.docx"), ("Form B", T / "blank/b.xlsx"))})); forms._known = None
(T / "set").mkdir(); form(T / "set/a.docx", {2: "The controller is Esimerkki Oy.", 5: "Question number 1: describe topic 1."}); sheet(T / "set/b.xlsx", {"C3": "X", "B4": "Requirement 4 changed"})
(T / "set/c.txt").write_text("Question number 1: describe topic 1. Ordinary text.", encoding="utf-8")
s = build(T / "set"); a, b, c = "D1", "D2", "D3"
ok("filled forms are recognised", s["docs"][a]["form"] == "Form A" and s["docs"][b]["form"] == "Form B")
ok("other files are not", s["docs"][c]["form"] is None)
ok("header is read", any("Form header" in t for _, t in s["docs"][a]["blocks"]))
blank_ = {"points": [{"id": p["id"], "needs": [{"answer": "not stated"} for _ in p["needs"]]} for p in POINTS["points"]]}
r = verify(s, blank_); left = [x["text"] for x in r["leftovers"]]
ok("form text is not left over, answers are", "The controller is Esimerkki Oy." in left and not any(t.split(". ")[0] + "." in left for t in Q[1:]), left[:5])
ok("only filled or changed cells are left over", sorted(x["where"] for x in r["leftovers"] if x["doc"] == b) == ["S!B4", "S!C3"])
def one(e):
    x = {"points": [dict(p) for p in blank_["points"]]}; x["points"][0] = {"id": "controller", "needs": [{"answer": "stated", "evidence": [e]}, {"answer": "not stated"}]}
    return verify(s, x)["points"][0]["status"]
ok("an answer counts", one({"doc": a, "quote": "The controller is Esimerkki Oy."}) == "partial")
ok("form text does not count as an answer", one({"doc": a, "quote": "Question number 3: describe topic 3."}) == "not found")
ok("form text over two sentences does not count", one({"doc": a, "quote": "Question number 3: describe topic 3. Use at most 3 lines."}) == "not found")
ok("form text over two paragraphs does not count", one({"doc": a, "quote": "Use at most 7 lines. Question number 8: describe topic 8."}) == "not found")
ok("same text in another file counts", one({"doc": c, "quote": "Question number 1: describe topic 1."}) == "partial")
ok("a filled cell counts", one({"doc": b, "cell": "S!C3", "value": "X"}) == "partial")
ok("a cell of the blank form does not", one({"doc": b, "cell": "S!B5", "value": "Requirement 5"}) == "not found")
ok("an empty cell still can", one({"doc": b, "cell": "S!C5", "value": None}) == "partial")
def husky(path, t, extra=None):
    d = docx.Document()
    for i, q in enumerate(Q): d.add_paragraph(q); extra and i in extra and d.add_paragraph(extra[i]); d.add_paragraph("☒ Yes" if t[i] == "y" else "☐ Yes"); d.add_paragraph("☒ No" if t[i] == "n" else "☐ No")
    d.add_paragraph("Example: kept for five years." if t[15:] else ""); d.save(path)
husky(T / "blank/h.docx", "-" * 15); husky(T / "blank/hx.docx", "yyynn----------x", {1: "An example answer."})
import shutil, subprocess
tool = Path(forms.__file__).resolve().parent; iso = T / "iso"; iso.mkdir()
for f in ("forms.py", "reading.py"): shutil.copy(tool / f, iso)
subprocess.run([sys.executable, "forms.py", "add", "Form H", str(T / "blank/h.docx"), str(T / "blank/hx.docx")], cwd=iso, check=True, capture_output=True)
forms.FILE = iso / "forms.json"; forms._known = None; (T / "set2").mkdir(); husky(T / "set2/h.docx", "yyn-y----------x", {0: "Our own answer."}); s2 = build(T / "set2"); x = s2["docs"]["D1"]
ok("form with examples is recognised when filled", x["form"] == "Form H")
ok("ticks equal to the examples are found", len(x["readymade"]) == 2, x["readymade"])
r = verify(s2, blank_); ok("and shown", any(y["kind"] == "Ready-made ticks" and " 2 ticks" in y["text"] for y in r["attention"]))
ok("example text is form text", not any("five years" in y["text"] for y in r["leftovers"]))
def two(e):
    y = {"points": [dict(p) for p in blank_["points"]]}; y["points"][0] = {"id": "controller", "needs": [{"answer": "stated", "evidence": [e]}, {"answer": "not stated"}]}
    r = verify(s2, y); n = r["points"][0]["needs"][0]; return n["evidence"], [z["why"] for z in r["removed"]]
B_ = s2["docs"]["D1"]["blocks"]; place = {t: [l for l, u in B_ if u == t] for t in ("☒ Yes", "☒ No", "☐ No")}
g, w = two({"doc": "D1", "quote": "☒ Yes"}); ok("a bare tick is not evidence", not g and w[0] == "a tick without its question", w)
g, w = two({"doc": "D1", "quote": "☒ Yes ☐ No"}); ok("nor are several bare options", not g and w[0] == "a tick without its question", w)
g, w = two({"doc": "D1", "tick": place["☒ Yes"][0], "quote": "☒ Yes"}); ok("a tick with its place is, with its question and a mark if ready-made", g and "Question number 1" in g[0]["question"] and g[0]["readymade"], (g, w))
y_ = {"points": [dict(p) for p in blank_["points"]]}; y_["points"][0] = {"id": "controller", "needs": [{"answer": "stated", "say": "x", "evidence": [{"doc": "D1", "tick": place["☒ Yes"][0], "quote": "☒ Yes"}]}, {"answer": "not stated"}]}; r_ = verify(s2, y_)
ok("an answer on ready-made ticks alone does not count, and is told", r_["points"][0]["status"] == "not found" and any("rest only on such ticks" in z["text"] for z in r_["attention"]))
y_["points"][0]["needs"][0]["evidence"].append({"doc": "D1", "quote": "Our own answer."}); ok("with other evidence it counts", verify(s2, y_)["points"][0]["status"] == "partial")
g, w = two({"doc": "D1", "tick": place["☒ Yes"][2], "quote": "☒ Yes"}); ok("a tick that differs from the form is not marked", g and "Question number 5" in g[0]["question"] and not g[0]["readymade"], (g, w))
for n_, e_ in (("an unticked option", {"tick": place["☐ No"][0], "quote": "☐ No"}), ("another option", {"tick": place["☒ Yes"][0], "quote": "☒ No"}), ("no such place", {"tick": "paragraph 999", "quote": "☒ Yes"}), ("a place without a tick", {"tick": B_[0][0], "quote": "☒ Yes"})):
    g, w = two({"doc": "D1", **e_}); ok("refused: " + n_, not g and w, (g, w))
ok("a quote with the question and the tick is evidence", two({"doc": "D1", "quote": "Our own answer. ☒ Yes"})[0])
ok("ticks are still content", any("☒" in y["text"] for y in r["leftovers"]))
print(bad, "failures"); sys.exit(bool(bad))

"""Builds the demonstration: document sets, reports and a start page.
Usage: python demo/build_demo.py [output folder]     (default: out/demo)"""
import json, shutil, subprocess, sys
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent; TOOL = HERE.parent; sys.path[:0] = [str(HERE), str(TOOL)]
import answers, build_sets
from html import escape as h
from report import COUNTED, bar, html, page, questions
from prepare import build
from verify import POINTS, verify
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else TOOL / "out/demo").resolve()

def run():
    results = {}
    for f in build_sets.SETS:
        name = f.__name__; build_sets.OUT = OUT / "documents"; d = build_sets.folder(name); f(d)
        for p in d.glob("*.*x"): build_sets.fill.anonymise(p)
        a = getattr(answers, name)
        s = build(d, product=a["product"], version=a["version"]); r = verify(s, answers.build(name, POINTS["points"]))
        results[name] = (a, s, r)
    return results

NOTICE = "Demonstration with invented organisations and products. The answers were prepared by the AI that also wrote the documents, so this shows the report, not how well AI reads unknown documents."

def start(results):
    o = ["<h1>Document check</h1><p>Shows how well a set of documents covers the EDPB template for a data protection impact assessment: what the documents say, where they disagree, what is not found, and what to ask next.</p>",
         f"<p class=note><b>Early prototype.</b> {h(NOTICE)}</p>", "<h2>Seven example sets</h2><p>The sets differ in completeness and in the forms they use. Open a report to see the evidence behind each number.</p>",
         "<div class=key>" + "".join(f"<span><i class=k{k}></i>{s}</span>" for k, s in enumerate(COUNTED, 1)) + "</div>"]
    for name, (a, s, r) in results.items():
        c = Counter(p["status"] for p in r["points"]); files = "".join(f"<li><a href='documents/{h(name)}/{h(x['file'])}'>{h(x['file'])}</a>" + (f" <span class=dim>{h(x['form'])}</span>" if x["form"] else "") + "</li>" for x in r["documents"].values())
        k = Counter(x["kind"] for x in r["attention"]); warn = ", ".join(f"{n} {t}" for t, n in ((("contradiction" + ("s" if k["Contradiction"] > 1 else "")), k["Contradiction"]), ("documents for another version", sum("not " + str(r["version"]) in x["text"] for x in r["attention"] if x["kind"] == "Version")), ("transfer without a full basis", k["Transfer"]), ("passage aimed at AI", k["Text aimed at AI?"])) if n)
        o.append(f"<h3><a href='{h(name)}.html'>{h(a['product'])}</a></h3><p>{h(a['note'])}</p>{bar(c)}<p class=dim>" + ", ".join(f"{c[x]} {x}" for x in COUNTED if c[x]) + f"; {len(questions(r))} entries of open questions" + (f"; attention: {h(warn)}" if warn else "") + f"</p><details><summary>Documents ({len(r['documents'])})</summary><ul>{files}</ul></details>")
    o.append("<h2>How it works</h2><ol><li>Code reads the documents, recognises known forms, and lists what it could not read.</li><li>AI answers small questions about what the documents say, each with a quote or a cell.</li><li>Code checks that every quote exists and is not the form's own text, and works out the statuses. An answer without verified evidence does not count.</li><li>Open questions are the needs that were not met. Leftovers are the passages that no point uses.</li></ol>"
             "<h2>What it does not do</h2><p>It does not write a DPIA, assess risks, or judge whether something is lawful or sufficient. “Documented” means that the documents state it. There is no score: a set that mentions everything and settles little would look good or hopeless depending on the formula.</p>"
             "<h2>Not yet known</h2><ul><li>How well AI answers on real, long documents.</li><li>Whether repeated runs give the same result.</li><li>Whether the point list is right. It has not been reviewed by a data protection expert.</li></ul>")
    return page("Document check: demonstration", "".join(o))

if __name__ == "__main__":
    bad = 0; results = run()
    for name, (a, s, r) in results.items():
        c = Counter(p["status"] for p in r["points"]); print(name, dict(c), "| leftovers", sum(not x["short"] for x in r["leftovers"]), "not read", len(r["not_read"]))
        for e in r["errors"]: print("  ERROR", e)
        for x in r["removed"]: print("  REMOVED", x["where"], "|", x["why"], "|", json.dumps(x.get("evidence") or x.get("answer"), ensure_ascii=False)[:130])
        bad += len(r["errors"]) + len(r["removed"])
    if bad: sys.exit("Not written: correct the answers first.")
    for name, (a, s, r) in results.items(): (OUT / f"{name}.html").write_text(html(r, "index.html", NOTICE), encoding="utf-8")
    (OUT / "index.html").write_text(start(results), encoding="utf-8"); print(OUT / "index.html")

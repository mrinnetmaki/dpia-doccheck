"""Checks what leaves the record for each audience. Run: python tests/test_page.py"""
import copy, json, re, sys
from pathlib import Path
D = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(D))
import actors
from check import check
from export_page import page, product
from model import Record, evidence
bad = 0
def ok(n, c, why=""):
    global bad; bad += not c; print("PASS" if c else "FAIL", n, why if not c else "")
r = Record(D / "records/haavakaari"); html = {a: page([product(r, a)], a) for a in ("public", "internal", "restricted")}
payload = lambda h: json.loads(re.search(r'id="data">(.*?)</script>', h, re.S).group(1))
public = html["public"]
ok("public holds no non-public item, quote, question or source", not any(x in public for i in r.items for x in [i["id"], i.get("text") or "\0", (i.get("question") or {}).get("text") or "\0", *[e["quote"] for _, e in evidence(i) if e.get("quote") and len(e["quote"]) > 8]]) and "whitepaper" not in public.lower())
res = [i for i in r.items if i.get("confidentiality") == "restricted"]
ok("internal leaves out restricted items entirely", res and not any(i["id"] in html["internal"] or i["text"] in html["internal"] for i in res))
ok("restricted shows them", all(i["id"] in html["restricted"] for i in res))
p = payload(html["restricted"])["products"][0]; ids = {i["id"] for i in p["items"]}
ok("all items present", ids == {i["id"] for i in r.items})
_, opn, _ = check(r); g = actors.grouped(r, opn)
ok("every open point is in exactly one group", sum(len(m) for x in g.values() for m in x.values()) == len(opn))
ok("same on the page", sum(len(x["points"]) for l in p["groups"].values() for x in l) == len(opn))
ok("links on the internal page point to shown items", all(t in {i["id"] for i in q["items"]} for q in payload(html["internal"])["products"] for i in q["items"] for ts in i["links"].values() for t in ts))
x = copy.deepcopy(r); evil = '</script><img src=x onerror=alert(1)>'; x.by_id()["SC-log"]["text"] = evil; x.by_id()["SC-log"]["title"] = evil; h = page([product(x, "internal")], "internal")
ok("markup in a record cannot end the data block", evil not in h and payload(h)["products"][0]["items"] and h.count("</script>") == 2)
js = (D / "page.js").read_text(); ok("page never inserts HTML", not re.search(r"innerHTML|outerHTML|insertAdjacentHTML|document\.write|eval\(", js))
ok("no outside addresses", not re.search(r'(src|href)="https?:|url\(', html["restricted"].split('id="data"')[0]) and "default-src 'none'" in html["restricted"])
names = [i["title"] for i in payload(html["restricted"])["products"][0]["items"]]
ok("no internal ids as names", not any(i in n for n in names for i in ids))
bgq = [e["quote"] for i in r.items if i["status"] == "reserved" for k, e in evidence(i) if k == "background" and e.get("quote") and len(e["quote"]) > 12]
ok("controller-only items are not named after supplier text", not any(q in n for n in names for q in bgq))
b = copy.deepcopy(r); b.by_id()["F-decision"]["text"] = "Approved"
try: product(b, "internal"); ok("errors block the page", False)
except SystemExit: ok("errors block the page", True)
print(bad, "failures"); sys.exit(bool(bad))

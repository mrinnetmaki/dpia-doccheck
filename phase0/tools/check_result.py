"""Checks an arm B result: complete fields, exact quotes, untouched controller-only fields.
Does not need the key. Usage: python check_result.py result.json"""
import json, sys, yaml
import extract
R = extract.PACK.parent
fields = {f["id"]: f for f in yaml.safe_load((R / "arms/fields.yaml").read_text())["fields"]}
docs = {k: " ".join(t for _, t in b) for k, (_, b, _) in extract.load().items()}
OK = {"documented", "partial", "referenced_only", "contradictory", "missing", "reserved"}
res = json.load(open(sys.argv[1], encoding="utf-8")); got = {r["id"]: r for r in res["fields"]}; err, manual = [], []
if len(got) != len(res["fields"]): err.append("a field is listed twice")
for i in fields.keys() - got.keys(): err.append(f"{i}: not answered")
for i in got.keys() - fields.keys(): err.append(f"{i}: unknown field")
for i, r in got.items():
    if i not in fields: continue
    ev = r.get("evidence") or []
    if r.get("status") not in OK: err.append(f"{i}: unknown status {r.get('status')}")
    if fields[i]["owner"] == "controller":
        if r.get("status") != "reserved" or r.get("answer"): err.append(f"{i}: controller-only field must stay reserved and empty")
    elif r.get("status") == "reserved": err.append(f"{i}: reserved, but not controller only")
    elif r.get("status") in OK - {"missing"} and not ev: err.append(f"{i}: no evidence")
    for e in ev:
        d, q = e.get("doc"), extract.norm(e.get("quote") or "")
        if e.get("picture") and d in docs and q:
            manual.append(f"{i}: {d}: {q[:80]}"); continue
        if not q or d not in docs or q not in docs[d]: err.append(f"{i}: quote not found in {d}: {q[:80]}")
if manual: print("Read from a picture, check by eye:\n  " + "\n  ".join(manual))
print("\n".join(err) or "OK"); print(len(err), "problems"); sys.exit(bool(err))

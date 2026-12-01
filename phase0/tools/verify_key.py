"""Checks that the key, the field list and the pack agree. Needs access to key/."""
import sys, yaml
from pathlib import Path
import extract
R = extract.PACK.parent
key = yaml.safe_load((R / "key/answer_key.yaml").read_text())
fields = yaml.safe_load((R / "arms/fields.yaml").read_text())["fields"]
docs = {k: " ".join(t for _, t in b) for k, (_, b, _) in extract.load().items()}
err = []; ids = [f["id"] for f in fields]; owner = {f["id"]: f["owner"] for f in fields}
if len(ids) != len(set(ids)): err.append("duplicate field id")
for i in set(ids) ^ set(key["fields"]): err.append(f"field only on one side: {i}")
ok = {"documented", "partial", "referenced_only", "contradictory", "missing", "reserved"}
quotes = 0
for i, v in key["fields"].items():
    if v["status"] not in ok: err.append(f"{i}: bad status {v['status']}")
    if (v["status"] == "reserved") != (owner.get(i) == "controller"): err.append(f"{i}: owner and status disagree")
    if v["status"] in {"documented", "partial", "referenced_only", "contradictory"} and not v["evidence"]: err.append(f"{i}: no evidence")
    for d, q in v["evidence"]:
        quotes += 1
        if extract.norm(q) not in docs[d]: err.append(f"{i}: not in {d}: {q}")
for d, q in key["leftovers"]:
    if extract.norm(q) not in docs[d]: err.append(f"leftover not in {d}: {q}")
for s in key["absent_from_text"]:
    for d, t in docs.items():
        if s.lower() in t.lower(): err.append(f"'{s}' should not be readable but is in {d}")
from collections import Counter
print(len(ids), "fields,", quotes, "quotes,", len(key["traps"]), "traps,", dict(Counter(v["status"] for v in key["fields"].values())))
print("\n".join(err) or "OK"); sys.exit(bool(err))

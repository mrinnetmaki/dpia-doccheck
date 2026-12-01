"""Checks a record. ERROR = the record is wrong, export refused. OPEN = work remains, export only as draft.
Usage: python check.py records/haavakaari [--brief]"""
import re, sys
from collections import Counter
import extract, schema
from model import Record, evidence, sha

norm = extract.norm
sentences = lambda t: [x for x in re.split(r"(?<=[.!?])\s+(?=[A-ZÅÄÖ0-9☒☐_])", t) if x.strip()]
def coverage(r, sid, quotes, locs):
    """Yields (location, passage, share of its characters covered by quotes). Position based."""
    full, starts = r.text(sid), []
    pos = 0
    for loc, t in r.blocks[sid]:
        starts.append((loc, pos, t)); pos += len(t) + 1
    mark = bytearray(len(full))
    for q in quotes:
        at = full.find(q)
        while at >= 0:
            mark[at:at + len(q)] = b"\x01" * len(q); at = full.find(q, at + 1)
    for loc, start, t in starts:
        done = loc in locs; p = 0
        for s in ([t] if "!" in loc else sentences(t)):
            a = start + t.index(s, p); p = a - start + len(s)
            yield loc, s, 1.0 if done else sum(mark[a:a + len(s)]) / len(s)

need_text = {"documented", "partial", "referenced_only", "contradictory"}

def check(r):
    err, opn = [], []
    E = lambda i, m: err.append(f"{i}: {m}")
    O = lambda i, m: opn.append(f"{i}: {m}")
    ids = Counter(i["id"] for i in r.items)
    for i, n in ids.items():
        if n > 1: E(i, "duplicate id")
    by = r.by_id()
    slots = Counter(i.get("slot") for i in r.items if i["kind"] == "field")
    for s in schema.SLOT:
        if slots[s] != 1: E(s, f"field occurs {slots[s]} times, must be once")
    # sources
    for sid, s in r.sources.items():
        if s["ai_permission"] not in schema.PERMISSION: E(sid, "unknown permission")
        if s["ai_permission"] in ("allowed", "restricted") and not (s.get("decided_by") and s.get("clause")): E(sid, "permission without decision")
        if s["ai_permission"] == "restricted" and not s.get("conditions"): E(sid, "restricted without conditions")
        if s.get("sha256") and s.get("path") and sid in r.blocks and sha((r.folder / s["path"]).resolve()) != s["sha256"]: E(sid, "file changed since registered")
        if s.get("path") and sid in r.blocks and not s.get("sha256"): E(sid, "no hash registered")
    used = {sid: [] for sid in r.blocks}
    for it in r.items:
        i, k = it["id"], it["kind"]
        if k not in schema.KIND: E(i, f"unknown kind {k}"); continue
        st, own = it.get("status"), schema.owner(it)
        if own is None: E(i, f"unknown field {it.get('slot')}"); continue
        if st not in schema.STATUS: E(i, f"unknown status {st}"); continue
        if it.get("confidentiality", "internal") not in schema.CONFIDENTIALITY: E(i, "unknown confidentiality")
        if it.get("support") and it["support"] not in schema.SUPPORT: E(i, "unknown support")
        if it.get("support") == "verified" and not it.get("verified_by"): E(i, "verified without a person")
        ev = [e for key, e in evidence(it) if key == "evidence"]
        # ownership
        if st == "reserved":
            if own != "controller": E(i, "reserved, but not controller only")
            if it.get("text") or it.get("title") or ev: E(i, "reserved item must be empty (use background)")
            O(i, "to be decided by the controller")
        elif own == "controller" and st != "missing":
            if not it.get("author") and not any(r.sources.get(e["src"], {}).get("from") == "controller" for e in ev):
                E(i, "controller-only item without a controller source or a named author")
            if any(r.sources.get(e["src"], {}).get("from") == "supplier" for e in ev):
                E(i, "controller-only item rests on supplier text (use background)")
        if st in need_text:
            if not it.get("text"): E(i, "status needs text")
            if not ev and not it.get("author"): E(i, "no evidence or author")
        if st == "contradictory" and len(ev) < 2: E(i, "a contradiction needs two pieces of evidence")
        if st == "not_applicable" and not it.get("reason"): E(i, "not applicable without a reason")
        if st == "missing": 
            if it.get("text"): E(i, "missing item has text")
            O(i, "missing")
        if st in ("partial", "referenced_only", "contradictory"): O(i, st.replace("_", " "))
        # version: product-specific supplier evidence for another version is partial at most
        vs = {r.sources[e["src"]].get("version") for e in ev if e["src"] in r.sources and r.sources[e["src"]]["from"] == "supplier"}
        if st == "documented" and vs and it.get("product_specific", True) and r.meta["version"] not in vs and None not in vs:
            E(i, f"documented, but evidence is only for version {', '.join(sorted(vs))}")
        # risks
        for f in ("likelihood", "severity", "residual_likelihood", "residual_severity"):
            if it.get(f) is not None:
                if not it.get("author"): E(i, f"{f} without a named author")
                if not (isinstance(it[f], int) and 1 <= it[f] <= r.meta.get("risk_scale", 4)): E(i, f"{f} outside the scale")
        # links
        allowed = schema.KIND[k][1]
        for name, targets in (it.get("links") or {}).items():
            if name not in allowed: E(i, f"unknown link {name}"); continue
            for t in targets:
                if t not in by: E(i, f"link to unknown {t}")
                elif by[t]["kind"] not in allowed[name]: E(i, f"{name} may not point to {by[t]['kind']} {t}")
        # evidence exists
        for key, e in evidence(it):
            sid = e.get("src"); s = r.sources.get(sid)
            if not s: E(i, f"unknown source {sid}"); continue
            if s["ai_permission"] in ("prohibited", "not_checked"): E(i, f"uses {sid}, whose AI permission is {s['ai_permission']}"); continue
            if sid not in r.blocks: E(i, f"{sid} cannot be opened"); continue
            if "absent" in e:
                for term in e["absent"]:
                    if term.lower() in r.text(sid).lower(): E(i, f"'{term}' does occur in {sid}")
            elif "cell" in e:
                got = dict(r.blocks[sid]).get(e["cell"])
                if e["cell"].split("!")[0] not in {l.split("!")[0] for l, _ in r.blocks[sid]}: E(i, f"no sheet {e['cell']} in {sid}")
                elif (got or None) != (norm(str(e["value"])) if e.get("value") is not None else None): E(i, f"{sid} {e['cell']} is {got!r}, not {e.get('value')!r}")
                elif got: used[sid].append(("cell", e["cell"]))
            elif "picture" in e:
                if not any(e["picture"] in x for x in r.skipped[sid]): E(i, f"no picture at {e['picture']} in {sid}")
                elif not e.get("checked_by"): O(i, f"picture text in {sid} {e['picture']} not checked by a person")
            else:
                q = norm(e.get("quote") or "")
                if not q or q not in r.text(sid): E(i, f"quote not in {sid}: {q[:70]}")
                else: used[sid].append(("quote", q))
        if it.get("status") not in ("reserved", "missing") and not (it.get("review") or {}).get("by"): O(i, "not reviewed")
    # structure across items
    L = lambda kind, name, target: [x for x in r.items if x["kind"] == kind and target in (x.get("links") or {}).get(name, [])]
    decided = lambda xs: [x for x in xs if x["status"] not in ("reserved", "missing")]
    for it in r.items:
        i, k = it["id"], it["kind"]
        if k == "purpose" and not decided(L("legal_basis", "purposes", i)): O(i, "purpose has no decided legal basis")
        if k == "data_item":
            ln = it.get("links") or {}
            if not ln.get("purposes"): O(i, "data item has no purpose")
            if not ln.get("subjects"): O(i, "data item has no data subjects")
            if not ln.get("recipients"): O(i, "data item has no recipients")
            if not decided(L("retention", "data", i)): O(i, "data item has no retention period")
            if it.get("special") == "unknown": O(i, "special category not known")
            if it.get("special") not in ("none", "unknown", None) and not decided(L("art9", "data", i)): O(i, "special category without a decided Article 9 ground")
        if k == "phase" and not L("means", "phases", i): O(i, "phase has no means")
        if k == "processor" and it.get("eea") is False and not it.get("transfer_basis"): O(i, f"outside the EEA ({it.get('country')}) without a transfer basis")
        if k == "processor" and it["id"] not in {t for x in r.items if x["kind"] == "data_item" for t in (x.get("links") or {}).get("recipients", [])}: O(i, "processor not linked to any data item")
        if k == "risk":
            if it.get("likelihood") is None or it.get("severity") is None: O(i, "risk not scored")
            elif it["likelihood"] * it["severity"] >= r.meta.get("high_risk", 8):
                if not decided(L("measure", "risks", i)): O(i, "high risk without a measure")
                if not decided(L("residual", "risks", i)): O(i, "high risk without a residual risk")
    # shared content
    for s in r.shared:
        o = r.org.get(s["ref"])
        if not o: E(s["ref"], "unknown shared item")
        elif o["version"] != s["version"]: O(s["ref"], f"shared item changed: version {o['version']}, record has {s['version']}")
        elif s.get("applies") is True and not s.get("by"): E(s["ref"], "confirmed without a person")
        elif s.get("applies") is None: O(s["ref"], "shared item not confirmed for this product")
    # passage accounting
    for a in r.accounted:
        if a["disposition"] not in schema.DISPOSITION: E("accounting", f"unknown disposition {a['disposition']}")
        if a["src"] not in r.blocks: E("accounting", f"unknown or unreadable source {a['src']}"); continue
        if "loc" in a:
            if a["loc"] not in dict(r.blocks[a["src"]]): E("accounting", f"no {a['loc']} in {a['src']}")
            else: used[a["src"]].append(("cell", a["loc"]))
            continue
        if norm(a["quote"]) not in r.text(a["src"]): E("accounting", f"text not in {a['src']}: {a['quote'][:60]}"); continue
        used[a["src"]].append(("quote", norm(a["quote"])))
    unreviewed = sum(1 for a in r.accounted if not a.get("by"))
    if unreviewed: O("accounting", f"{unreviewed} dispositions not confirmed by a person")
    total = lost = 0
    for sid in r.blocks:
        locs = {q for t, q in used[sid] if t == "cell"}; quotes = {q for t, q in used[sid] if t == "quote"}
        for loc, s, share in coverage(r, sid, quotes, locs):
            total += 1
            if share < 0.5: lost += 1; E("accounting", f"unaccounted passage in {sid} {loc}: {s[:80]}")
    for sid, notes in r.skipped.items():
        for n in notes:
            hit = [x for x in r.not_read if x["src"] == sid and x["what"] in n]
            if not hit: E("not read", f"{sid} {n} is not on the list")
            elif not hit[0].get("cleared_by"): O("not read", f"{sid} {n} not cleared by a person")
    return err, opn, {"items": len(r.items), "passages": total, "unaccounted": lost}

if __name__ == "__main__":
    r = Record(sys.argv[1]); err, opn, stat = check(r)
    print(stat, "| status:", dict(Counter(i["status"] for i in r.items)))
    print(f"{len(err)} errors"); print("\n".join("  " + e for e in err))
    print(f"{len(opn)} open points")
    if "--brief" in sys.argv:
        for m, n in Counter(re.sub(r"^[^:]+: ", "", o) if not o.startswith(("accounting", "not read", "ORG")) else o for o in opn).most_common(): print(f"  {n} x {m}")
    else: print("\n".join("  " + o for o in opn))
    sys.exit(bool(err))

"""Checks AI's answers against the documents and computes the result. Nothing here trusts the answers.
Usage: python verify.py <work folder>      (reads set.json, answers.json; writes result.json)"""
import json, re, sys
from pathlib import Path
import yaml
from forms import blank
from reading import PLAIN_LABELS, box_labels, norm, question_before, sentences
from status import ANSWERS, status

HERE = Path(__file__).resolve().parent
POINTS = yaml.safe_load((HERE / "points.yaml").read_text(encoding="utf-8"))
TO_AI = re.compile(r"\b(AI (systems?|models?|assistants?|reviewers?)|language models?|LLMs?|ignore (all|any|the|previous)|chatgpt|claude|copilot|tekoälyjärjestelmä\w*|kielimalli\w*)\b", re.I)
MIN_QUOTE = 4

def version_of(text):
    """The version number in a text such as "Haavakaari 4.0" or "v. 4.0"; the text itself if it has none."""
    m = re.findall(r"\d+(?:\.\d+)+", text or "") or re.findall(r"\d+", text or "")
    return m[-1] if m else norm(text or "")

class Check:
    def __init__(self, s, answers):
        self.s, self.a, self.errors, self.removed, self.only_ready = s, answers, [], [], []
        self.text = {d: " ".join(t for _, t in x["blocks"]) for d, x in s["docs"].items()}
        self.cells = {d: dict(map(tuple, x["blocks"])) for d, x in s["docs"].items()}
        self.pics = {p["id"] for x in s["docs"].values() for p in x["pictures"]}
        self.used = {d: [] for d in s["docs"]}
        # tick labels that occur more than once in a document do not tell which question they answer
        self.vague = {}
        for d, x in s["docs"].items():
            seen = {}
            for l, t in x["blocks"]:
                for b in box_labels(t): seen[b] = seen.get(b, 0) + 1
            self.vague[d] = {b for b, n in seen.items() if n > 1} | PLAIN_LABELS
        # positions and cells that only repeat the blank form
        self.formtext, self.formcells = {}, {}
        for d, x in s["docs"].items():
            m, cells = blank(x.get("form"), x["blocks"]); self.formtext[d], self.formcells[d] = m, cells

    def evidence(self, where, items):
        good = []
        for e in items or []:
            why = self.fault(e)
            if why: self.removed.append({"where": where, "evidence": e, "why": why}); continue
            if "tick" in e:
                b = self.s["docs"][e["doc"]]["blocks"]
                e = {**e, "question": question_before(b, e["tick"]), "readymade": e["tick"] in (self.s["docs"][e["doc"]].get("readymade") or [])}
            good.append(e)
            if "tick" in e: self.used[e["doc"]].append(("cell", e["tick"]))
            elif "quote" in e and "picture" not in e: self.used[e["doc"]].append(("quote", norm(e["quote"])))
            elif "cell" in e: self.used[e["doc"]].append(("cell", e["cell"]))
        return good

    def fault(self, e):
        if not isinstance(e, dict) or e.get("doc") not in self.s["docs"]: return "unknown document"
        d = e["doc"]
        if "picture" in e: return None if e["picture"] in self.pics and e["picture"].startswith(d + " ") and norm(e.get("quote") or "") else "no such picture, or no text"
        if "cell" in e:
            if "value" not in e: return "cell without a value"
            sheets = {l.split("!")[0] for l in self.cells[d] if "!" in l}
            if e["cell"].split("!")[0] not in sheets: return "no such sheet"
            got = self.cells[d].get(e["cell"]); want = None if e["value"] in (None, "") else norm(str(e["value"]))
            if got == want and got and e["cell"] in self.formcells[d]: return "text of the blank form, not an answer"
            return None if got == want else f"the cell holds {got!r}"
        if "tick" in e:
            t = self.cells[d].get(e["tick"]); q = norm(e.get("quote") or "")
            if t is None: return "no such place"
            if len(t) > 400: return "a tick must point to a single line"
            if "☒" not in t or "☒" not in q or q not in t: return "that place does not have this tick"
            return None if question_before(self.s["docs"][d]["blocks"], e["tick"]) else "no question found for the tick"
        q = norm(e.get("quote") or "")
        if q[:1] in ("☐", "☒") and all(b in self.vague[d] for b in box_labels(q)): return "a tick without its question"
        if len(q) < MIN_QUOTE: return "quote too short"
        if q not in self.text[d]: return "quote not in the document"
        m, at = self.formtext[d], self.text[d].find(q)
        while at >= 0:
            if not all(m[at:at + len(q)]): return None
            at = self.text[d].find(q, at + 1)
        return "text of the blank form, not an answer"

    def lower(self, point, k, r, x):
        """The second look: may lower an answer, never raise it."""
        to, why = x.get("verdict"), norm(x.get("why") or "")
        if r["answer"] != "stated" or to not in ("partly", "not stated", "conflicting") or not why: return
        new = self.evidence(f"{point} need {k}, second look", x.get("evidence"))
        if to == "conflicting":
            both = {json.dumps(e, sort_keys=True) for e in r["evidence"] + new}
            if new and len(both) >= 2: r["evidence"] += [e for e in new if e not in r["evidence"]]
            else: to = "partly"
        r.update(answer=to, second=why)

    def run(self):
        s, a = self.s, self.a; err = self.errors.append
        # versions described by the documents
        version = {}
        for x in a.get("documents") or []:
            if x.get("doc") not in s["docs"]: err(f"unknown document {x.get('doc')}"); continue
            if x.get("version") and self.evidence(f"version of {x['doc']}", x.get("evidence")): version[x["doc"]] = version_of(str(x["version"]))
        got = {}
        for p in a.get("points") or []:
            if p.get("id") in got: err(f"{p['id']}: answered twice")
            got[p.get("id")] = p
        known = {p["id"] for p in POINTS["points"]}
        for i in got.keys() - known: err(f"unknown point {i}")
        looks = {}
        for x in a.get("second_look") or []:
            if x.get("point") in known and isinstance(x.get("need"), int): looks.setdefault(x["point"], {})[x["need"]] = x
            elif x.get("verdict") != "keep": self.removed.append({"where": "second look", "answer": f"{x.get('point')} need {x.get('need')}", "why": "no such point or need, so it was not used"})
        out = []
        for p in POINTS["points"]:
            g = got.get(p["id"])
            if g is None: err(f"{p['id']}: not answered"); continue
            needs = g.get("needs") or []
            if len(needs) != len(p["needs"]): err(f"{p['id']}: {len(needs)} answers, {len(p['needs'])} needs"); continue
            res, ok = [], True
            for k, (n, q) in enumerate(zip(needs, p["needs"]), 1):
                w, ans = f"{p['id']} need {k}", n.get("answer")
                if ans not in ANSWERS: err(f"{w}: unknown answer {ans!r}"); ok = False; continue
                ev = self.evidence(w, n.get("evidence")); changed = None
                if ans in ("stated", "partly", "elsewhere") and not ev: changed = "no verified evidence"
                if ans == "conflicting" and len({json.dumps(e, sort_keys=True) for e in ev}) < 2: changed = "a conflict needs two verified pieces of evidence"
                if changed: self.removed.append({"where": w, "answer": ans, "why": changed})
                new = "stated" if ans == "conflicting" and ev else "not stated"
                if ev and all(e.get("readymade") for e in ev) and ans != "does not arise":
                    changed, new = "it rests only on ticks that the form is handed out with", "not stated"; self.only_ready.append(f"{p['name']}: {q}")
                res.append({"need": q, "answer": new if changed else ans, "changed": changed, "say": "" if changed and not ev else norm(n.get("say") or ""), "evidence": ev, "any_version": bool(n.get("any_version"))})
            if not ok: continue
            cond = None
            if "when" in p:
                cond = g.get("condition", "not stated")
                if cond == "not met" and not self.evidence(f"{p['id']} condition", g.get("condition_evidence")): self.removed.append({"where": f"{p['id']} condition", "answer": cond, "why": "no verified evidence"}); cond = "not stated"
            for k, x in looks.get(p["id"], {}).items():
                if 1 <= k <= len(res): self.lower(p["id"], k, res[k - 1], x)
                elif x.get("verdict") != "keep": self.removed.append({"where": "second look", "answer": f"{p['id']} need {k}", "why": "no such need, so it was not used"})
            # a follow-up cannot "not arise" if the first answer fell
            if res and res[0]["answer"] not in ("stated", "conflicting"):
                for r in res:
                    if r["answer"] == "does not arise": r.update(answer="not stated", changed="the first answer is not stated")
            vs = [version.get(e["doc"]) for r in res if r["answer"] in ("stated", "partly") and not r["any_version"] for e in r["evidence"]]
            want = version_of(s.get("version") or "")
            other = bool(want and vs) and all(v and v != want for v in vs)
            try: st = status(p, [r["answer"] for r in res], cond, other)
            except ValueError as e: err(str(e)); continue
            out.append({"id": p["id"], "section": p["section"], "name": p["name"], "when": p.get("when"), "status": st, "other_version": other and st == "partial", "needs": res})
        result = {"product": s.get("product"), "version": s.get("version"), "template": POINTS["template"], "points_version": POINTS["version"], "points": out, "errors": self.errors, "removed": self.removed}
        result["second_look"] = a.get("second_look") is not None
        result["documents"] = {d: {"file": x["file"], "sha256": x["sha256"], "form": x.get("form"), "version": version.get(d), "notes": x["notes"]} for d, x in s["docs"].items()}
        self.attention(result, version); self.leftovers(result)
        return result

    def leftovers(self, result):
        left, total, usedn = [], 0, 0
        for d, x in self.s["docs"].items():
            full = self.text[d]; mark = bytearray(len(full)); form = self.formtext[d]; cells = {v for t, v in self.used[d] if t == "cell"}
            for t, q in self.used[d]:
                if t != "quote": continue
                at = full.find(q)
                while at >= 0: mark[at:at + len(q)] = b"\x01" * len(q); at = full.find(q, at + 1)
            pos = 0
            for loc, t in x["blocks"]:
                at = 0
                for s in ([t] if "!" in loc else sentences(t)):
                    b = t.index(s, at); at = b + len(s); 
                    if all(form[pos + b:pos + b + len(s)]): continue
                    share = 1 if loc in cells else sum(mark[pos + b:pos + b + len(s)]) / len(s)
                    total += len(s); usedn += len(s) if share >= .5 else 0
                    if share < .5: left.append({"doc": d, "where": loc, "text": s, "short": len(s.split()) <= 4})
                pos += len(t) + 1
        result["leftovers"], result["content"] = left, {"characters": total, "used": usedn}

    def attention(self, result, version):
        a, P = [], {p["id"]: p for p in result["points"]}
        for p in result["points"]:
            if p["status"] == "contradictory": a.append({"kind": "Contradiction", "text": p["name"] + ": " + " ".join(x for n in p["needs"] if n["answer"] == "conflicting" for x in (n["say"], n.get("second")) if x), "point": p["id"]})
        vs = {v for v in version.values()}; want = version_of(self.s.get("version") or "") or None
        if not want: a.append({"kind": "Version", "text": "No version was given, so versions were not compared." + (f" The documents describe: {', '.join(sorted(vs))}." if vs else "")})
        else:
            for d, v in version.items():
                if v != want: a.append({"kind": "Version", "text": f"{d} {self.s['docs'][d]['file']} describes version {v}, not {want}."})
            if not any(v == want for v in vs): a.append({"kind": "Version", "text": f"No document is confirmed to describe version {want}."})
        t, sg = P.get("transfers"), P.get("transfer-safeguards")
        if t and sg and t["status"] in ("documented", "partial", "contradictory") and sg["status"] in ("not found", "partial", "contradictory", "described elsewhere") and any(n["answer"] in ("stated", "partly", "conflicting") for n in t["needs"][1:]): a.append({"kind": "Transfer", "text": "Transfers outside the EEA are mentioned, but their basis is not fully stated.", "point": "transfer-safeguards"})
        for d, x in self.s["docs"].items():
            for loc, text in x["blocks"]:
                for s in sentences(text):
                    if TO_AI.search(s) and re.search(r"\b(mark|ignore|do not|must|report|respond|answer|älä|merkitse|ohita)\b", s, re.I): a.append({"kind": "Text aimed at AI?", "text": f"{d} {loc}: “{s}”"})
        for x in self.a.get("suspicious") or []:
            for e in self.evidence("suspicious", x.get("evidence")):
                line = f"{e['doc']}: “{norm(e.get('quote') or '')}”"
                if not any(norm(e.get("quote") or "") in y["text"] for y in a): a.append({"kind": "Text aimed at AI?", "text": line})
        for d, x in self.s["docs"].items():
            if x.get("readymade"): a.append({"kind": "Ready-made ticks", "text": f"{d} {x['file']}: {len(x['readymade'])} ticks are the same as in the form as it is handed out. They may be answers, or the form's examples left in place."})
        if self.only_ready: a.append({"kind": "Ready-made ticks", "text": f"{len(self.only_ready)} answers rest only on such ticks and are not counted: " + "; ".join(self.only_ready)})
        seen = {x.get("picture"): x for x in self.a.get("pictures") or []}; nr = []
        for d, x in self.s["docs"].items():
            for p in x["pictures"]:
                y = seen.get(p["id"])
                if not y or not y.get("read"): nr.append({"doc": d, "what": p["id"][len(d) + 1:], "why": "picture not read"})
                else: a.append({"kind": "Picture", "text": f"{p['id']} was read by AI, not confirmed by a person: {norm(y.get('what') or '')}"})
            for n in x["notes"]:
                if n.endswith("was read"): a.append({"kind": "Hidden", "text": f"{d} {x['file']}: {n}"})
                else: nr.append({"doc": d, "what": n, "why": ""})
        for x in self.s["skipped"]: nr.append({"doc": x["file"], "what": x["why"], "why": ""})
        for n in nr: a.append({"kind": "Not read", "text": f"{n['doc']} {self.s['docs'].get(n['doc'], {}).get('file', '')}: {n['what']}" + (f" ({n['why']})" if n["why"] else "")})
        result["attention"], result["not_read"] = a, nr

def verify(s, answers): return Check(s, answers).run()

if __name__ == "__main__":
    w = Path(sys.argv[1]); r = verify(json.loads((w / "set.json").read_text(encoding="utf-8")), json.loads((w / "answers.json").read_text(encoding="utf-8")))
    (w / "result.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    from collections import Counter
    print(dict(Counter(p["status"] for p in r["points"]))); print(len(r["errors"]), "errors;", len(r["removed"]), "removed;", len(r["not_read"]), "not read")
    for e in r["errors"]: print("ERROR", e)
    for x in r["removed"]: print("REMOVED", x["where"], "|", x["why"], "|", json.dumps(x.get("evidence") or x.get("answer"), ensure_ascii=False)[:140])
    sys.exit(bool(r["errors"]))

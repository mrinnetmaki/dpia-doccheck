"""Recognises known blank forms, so that their own text is not taken for answers or content.
Only fingerprints are stored, not the forms' text. To add a form:
    python forms.py add "Name of the form" blank-file [copy-with-examples]"""
import hashlib, json, re, sys
from pathlib import Path
from reading import norm, read, sentences

FILE = Path(__file__).resolve().parent / "forms.json"
fp = lambda t: hashlib.sha256(norm(t).encode()).hexdigest()[:12]

def prints(blocks):
    """Cells count with their place, running text without."""
    out = set()
    for l, t in blocks:
        if "!" in l: out.add(fp(l + "\n" + t))
        else: out.update(fp(x) for x in sentences(t))
    return out

def ticks(blocks, base):
    """Places of ticked passages, with a fingerprint of the tick and the form's own text before them.
    base: fingerprints of the blank form without examples, so that answers and examples in between do not matter."""
    out, before = {}, ""
    for l, t in blocks:
        if "!" in l: continue
        if "☒" in t: out[l] = fp(before + "\n" + re.sub(r"\s+", "", t))
        elif "☐" not in t and all(fp(x) in base for x in sentences(t)): before = t
    return out

def readymade(form, blocks):
    """Places where a tick of a filled form is the same as the form is handed out with."""
    v = json.loads(FILE.read_text()).get(form, {}) if form and FILE.exists() else {}
    known_ = set(v.get("ticks", [])); return [l for l, x in ticks(blocks, set(v.get("prints", [])) - set(v.get("examples", []))).items() if x in known_]

def own(form, pics, notes):
    """Pictures and notes of a filled form, without those that the blank form has too."""
    v = json.loads(FILE.read_text()).get(form, {}) if form and FILE.exists() else {}
    return [x for x in pics if hashlib.sha256(x[2]).hexdigest()[:16] not in v.get("pictures", [])], [n for n in notes if n not in v.get("notes", [])]

_known = None
def known():
    global _known
    if _known is None: _known = {k: (v["type"], set(v["prints"])) for k, v in json.loads(FILE.read_text()).items()} if FILE.exists() else {}
    return _known

def recognise(ext, blocks):
    have = prints(blocks); best = (0, None)
    for name, (typ, p) in known().items():
        share = len(p & have) / len(p)
        if typ == ext and len(p) >= 10 and share >= .5: best = max(best, (share, name))
    return best[1]

def blank(form, blocks):
    """-> (mask over the joined text, set of cells) that only repeat the blank form."""
    mask, cells = bytearray(len(" ".join(t for _, t in blocks))), set()
    if form not in known(): return mask, cells
    p, pos = known()[form][1], 0
    for l, t in blocks:
        if "!" in l:
            if fp(l + "\n" + t) in p: cells.add(l); mask[pos:pos + len(t)] = b"\x01" * len(t)
        else:
            at = 0
            for s in sentences(t):
                b = t.index(s, at); at = b + len(s)
                if fp(s) in p: mask[pos + b:pos + at] = b"\x01" * len(s)
        pos += len(t) + 1
    # the spaces between two pieces of form text are form text too
    for k in range(1, len(mask) - 1):
        if not mask[k] and mask[k - 1] and mask[k + 1]: mask[k] = 1
    return mask, cells

if __name__ == "__main__":
    if sys.argv[1:2] != ["add"] or len(sys.argv) < 4: raise SystemExit(__doc__)
    name, path = sys.argv[2], Path(sys.argv[3]); blocks, pics, notes = read(path)
    if not blocks: raise SystemExit(f"nothing to read: {notes}")
    data = json.loads(FILE.read_text()) if FILE.exists() else {}
    data[name] = {"type": path.suffix.lower(), "prints": sorted(prints(blocks)), "pictures": sorted({hashlib.sha256(b).hexdigest()[:16] for _, _, b in pics}), "notes": notes}
    if len(sys.argv) > 4:   # a copy with example content: its examples are form text, its ticks are ready-made
        eb, ep, _ = read(Path(sys.argv[4])); v = data[name]; base = set(v["prints"])
        ex = prints([(l, t) for l, t in eb if "☒" not in t]) - base
        v["prints"], v["examples"], v["ticks"] = sorted(base | ex), sorted(ex), sorted(set(ticks(eb, base).values()))
        v["pictures"] = sorted(set(v["pictures"]) | {hashlib.sha256(b).hexdigest()[:16] for _, _, b in ep})
    FILE.write_text(json.dumps(data, ensure_ascii=False)); print(name, len(data[name]["prints"]), "fingerprints")

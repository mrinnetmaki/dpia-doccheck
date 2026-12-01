"""Reads a folder of documents for checking.
Usage: python prepare.py <folder> <work folder> [--product NAME] [--version 4.0]"""
import argparse, hashlib, json, shutil
from pathlib import Path
from reading import read

def build(folder, work=None, product=None, version=None):
    folder = Path(folder).resolve(); docs = {}; skipped = []
    files = sorted((p for p in folder.rglob("*") if p.is_file() or p.is_symlink()), key=lambda p: str(p.relative_to(folder)).lower())
    if work:
        work = Path(work).resolve()
        if work == folder or folder in work.parents: raise SystemExit("The work folder must be outside the document folder.")
        (work / "pictures").mkdir(parents=True, exist_ok=True)
    n = 0
    for p in files:
        name = str(p.relative_to(folder))
        if p.name.startswith((".", "~$")): continue
        if p.is_symlink(): skipped.append({"file": name, "why": "link, not followed"}); continue
        n += 1; d = f"D{n}"; blocks, pics, notes = read(p); plist = []
        for k, (where, ext, data) in enumerate(pics, 1):
            f = f"{d}_{k}{ext}"; plist.append({"id": f"{d} {where}", "file": f})
            if work: (work / "pictures" / f).write_bytes(data)
        if not blocks and not pics and not notes: notes.append("no content found")
        ids = [x["id"] for x in plist]
        for i, x in enumerate(plist):
            if ids.count(x["id"]) > 1: x["id"] += f" #{i + 1}"
        docs[d] = {"file": name, "sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "blocks": blocks, "pictures": plist, "notes": notes}
    return {"product": product, "version": version, "docs": docs, "skipped": skipped}

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("folder"); a.add_argument("work"); a.add_argument("--product"); a.add_argument("--version"); a = a.parse_args()
    s = build(a.folder, a.work, a.product, a.version); w = Path(a.work)
    (w / "set.json").write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
    for d, x in s["docs"].items():
        (w / f"{d}.txt").write_text(f"# {d} {x['file']}\n" + "".join(f"[{l}] {t}\n" for l, t in x["blocks"]), encoding="utf-8")
        print(f"{d} {x['file']}: {len(x['blocks'])} blocks, {len(x['pictures'])} pictures" + ("; " + "; ".join(x["notes"]) if x["notes"] else ""))
    for x in s["skipped"]: print("skipped", x["file"], x["why"])

"""Loads a product record, its sources and the organisation record."""
import hashlib
from pathlib import Path
import yaml
import extract

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

class Record:
    def __init__(self, folder):
        self.folder = Path(folder).resolve()
        y = lambda n: yaml.safe_load((self.folder / n).read_text(encoding="utf-8"))
        self.meta, self.sources = y("record.yaml")["meta"], y("sources.yaml")["sources"]
        self.items = y("record.yaml")["items"]
        acc = y("accounting.yaml"); self.accounted, self.not_read = acc["accounted"], acc["not_read"]
        org = self.folder.parent / "organisation" / "organisation.yaml"
        self.org = {i["id"]: i for i in yaml.safe_load(org.read_text(encoding="utf-8"))["items"]} if org.exists() else {}
        self.shared = y("record.yaml").get("shared") or []
        self.blocks, self.skipped = {}, {}
        for sid, s in self.sources.items():
            # only sources that AI and scripts may read are opened
            if s.get("path") and s["ai_permission"] in ("allowed", "restricted"):
                self.blocks[sid], self.skipped[sid] = extract.read((self.folder / s["path"]).resolve())
    def by_id(self): return {i["id"]: i for i in self.items}
    def text(self, sid): return " ".join(t for _, t in self.blocks.get(sid, []))

def evidence(item):
    """Uniform evidence dicts from `evidence` and `background`."""
    for key in ("evidence", "background"):
        for e in item.get(key) or []:
            yield key, ({"src": e[0], "quote": e[1]} if isinstance(e, list) else e)

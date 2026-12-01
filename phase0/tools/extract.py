"""Text of every pack document, plus a list of what could not be read."""
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
import importlib.util
_spec = importlib.util.spec_from_file_location("dpia_extract", ROOT.parent / "dpia" / "extract.py")
_m = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_m)
norm, read = _m.norm, _m.read
PACK = ROOT / "pack"

def load(pack=PACK):
    return {"D" + str(int(p.name[:2])): (p, *read(p)) for p in sorted(pack.iterdir()) if p.name[:2].isdigit()}

if __name__ == "__main__":
    for k, (p, blocks, skipped) in load().items():
        print(f"{k} {p.name}: {len(blocks)} blocks, not read: {skipped or 'nothing'}")

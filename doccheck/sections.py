"""EDPB section names, stored so that the template is not needed for a report."""
import json
from pathlib import Path
def heads(): return json.loads((Path(__file__).resolve().parent / "sections.json").read_text(encoding="utf-8"))

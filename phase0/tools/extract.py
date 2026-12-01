"""Text of every pack document, plus a list of what could not be read."""
import re
from pathlib import Path
import docx, openpyxl, pptx, pypdf
from docx.oxml.ns import qn

PACK = Path(__file__).resolve().parent.parent / "pack"
norm = lambda t: re.sub(r"\s+", " ", t).strip()

def read(path):
    """-> (list of (location, text), list of not-read notes)"""
    out, skipped, ext = [], [], path.suffix
    if ext == ".docx":
        d = docx.Document(path)
        for i, p in enumerate(d.element.body.iter(qn("w:p")), 1):
            t = "".join("\n" if e.tag != qn("w:t") else e.text or "" for e in p.iter(qn("w:t"), qn("w:br"), qn("w:tab")))
            if t.strip(): out.append((f"paragraph {i}", t))
        if d.element.body.findall(".//" + qn("w:drawing")): skipped.append("pictures")
    elif ext == ".xlsx":
        for ws in openpyxl.load_workbook(path):
            hidden = "" if ws.sheet_state == "visible" else " (hidden)"
            for row in ws.iter_rows():
                for c in row:
                    if c.value is not None: out.append((f"{ws.title}{hidden}!{c.coordinate}", str(c.value)))
    elif ext == ".pptx":
        for n, s in enumerate(pptx.Presentation(path).slides, 1):
            for sh in s.shapes:
                if sh.has_text_frame and sh.text_frame.text.strip(): out.append((f"slide {n}", sh.text_frame.text))
                if sh.shape_type == 13: skipped.append(f"slide {n}: picture")
            if s.has_notes_slide: out.append((f"slide {n} notes", s.notes_slide.notes_text_frame.text))
    elif ext == ".pdf":
        for n, p in enumerate(pypdf.PdfReader(path).pages, 1):
            t = p.extract_text() or ""
            if t.strip(): out.append((f"page {n}", t))
            if len(p.images): skipped.append(f"page {n}: {len(p.images)} picture(s)")
    else:
        out.append(("text", path.read_text(encoding="utf-8")))
    return [(l, norm(t)) for l, t in out], skipped

def load(pack=PACK):
    return {"D" + str(int(p.name[:2])): (p, *read(p)) for p in sorted(pack.iterdir()) if p.name[:2].isdigit()}

if __name__ == "__main__":
    for k, (p, blocks, skipped) in load().items():
        print(f"{k} {p.name}: {len(blocks)} blocks, not read: {skipped or 'nothing'}")

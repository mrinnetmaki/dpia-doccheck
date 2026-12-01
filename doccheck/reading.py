"""Reads a document into (location, text) blocks, pictures, and notes on what was not read."""
import re, zipfile
from pathlib import Path
import docx, openpyxl, pptx, pypdf
from docx.oxml.ns import qn

norm = lambda t: re.sub(r"\s+", " ", t).strip()
IMAGES = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp", ".tif", ".tiff"}
PLAIN = {".txt", ".md", ".csv"}

def read(path):
    """-> blocks, pictures [(where, extension, bytes)], notes [str]. Never raises for a bad file."""
    blocks, pics, notes, ext = [], [], [], path.suffix.lower()
    try:
        {".docx": _docx, ".xlsx": _xlsx, ".pptx": _pptx, ".pdf": _pdf}.get(ext, _other)(path, blocks, pics, notes)
    except Exception as e:
        blocks.clear(); pics.clear(); notes.append(f"could not be opened ({type(e).__name__})")
    return [(l, norm(t)) for l, t in blocks if norm(t)], pics, notes

def _other(path, blocks, pics, notes):
    ext = path.suffix.lower()
    if ext in PLAIN: blocks.append(("text", path.read_text(encoding="utf-8-sig")))
    elif ext in IMAGES: pics.append(("file", ext, path.read_bytes()))
    else: notes.append(f"file type {ext or 'unknown'} is not supported")

def _parts(path, notes, pattern, what):
    z = zipfile.ZipFile(path); n = 0
    for p in z.namelist():
        if re.search(pattern, p):
            n += bool("".join(re.findall(r"<(?:\w+:)?t(?: [^>]*)?>([^<]*)", z.read(p).decode("utf-8", "replace"))).strip())
    if n: notes.append(f"{what} with text: {n} part(s)")

def _embedded(path, notes):
    n = [p for p in zipfile.ZipFile(path).namelist() if re.search(r"/(embeddings|charts|diagrams/data)", p) and not p.endswith(".rels")]
    if n: notes.append(f"embedded objects, charts or diagrams: {len(n)} part(s)")

def _docx(path, blocks, pics, notes):
    d = docx.Document(path); body = d.element.body
    for i, p in enumerate(body.iter(qn("w:p")), 1):
        t = "".join(e.text or "" if e.tag == qn("w:t") else " " for e in p.iter(qn("w:t"), qn("w:br"), qn("w:tab"), qn("w:cr")))
        blocks.append((f"paragraph {i}", t))
    seen = set()
    for b in body.iter(qn("a:blip")):
        rid = b.get(qn("r:embed"))
        if rid and rid in d.part.rels and rid not in seen and not d.part.rels[rid].is_external:
            seen.add(rid); part = d.part.rels[rid].target_part; pics.append((f"picture {len(seen)}", Path(str(part.partname)).suffix, part.blob))
    if any(True for _ in body.iter(qn("w:del"))): notes.append("deleted text in tracked changes")
    for pat, what in ((r"word/(header|footer)\d*\.xml$", "headers or footers"), (r"word/(footnotes|endnotes)\.xml$", "footnotes or endnotes"), (r"word/comments.*\.xml$", "comments")): _parts(path, notes, pat, what)
    _embedded(path, notes)

def _xlsx(path, blocks, pics, notes):
    wb = openpyxl.load_workbook(path, data_only=True); raw = openpyxl.load_workbook(path)
    for ws in wb:
        hidden = "" if ws.sheet_state == "visible" else " (hidden)"
        if hidden: notes.append(f"hidden sheet '{ws.title}' was read")
        for row in ws.iter_rows():
            for c in row:
                if c.value is not None: blocks.append((f"{ws.title}{hidden}!{c.coordinate}", str(c.value)))
                elif raw[ws.title][c.coordinate].data_type == "f": notes.append(f"formula without a saved value: {ws.title}!{c.coordinate}")
        for n, im in enumerate(getattr(ws, "_images", []), 1): pics.append((f"{ws.title} picture {n}", "." + (im.format or "png"), im._data()))
    _parts(path, notes, r"xl/(drawings/drawing|comments|threadedComments/)", "text boxes or comments"); _embedded(path, notes)

def _pptx(path, blocks, pics, notes):
    def walk(shapes, n):
        for sh in shapes:
            if sh.shape_type == 6: walk(sh.shapes, n); continue
            if sh.has_text_frame: blocks.append((f"slide {n}", sh.text_frame.text))
            if getattr(sh, "has_table", False) and sh.has_table:
                for r in sh.table.rows:
                    for c in r.cells: blocks.append((f"slide {n} table", c.text))
            if hasattr(sh, "image"): pics.append((f"slide {n} picture", "." + sh.image.ext, sh.image.blob))
    for n, s in enumerate(pptx.Presentation(path).slides, 1):
        walk(s.shapes, n)
        if s._element.get("show") == "0": notes.append(f"hidden slide {n} was read")
        if s.has_notes_slide and s.notes_slide.notes_text_frame is not None: blocks.append((f"slide {n} notes", s.notes_slide.notes_text_frame.text))
    _parts(path, notes, r"ppt/comments/", "comments"); _embedded(path, notes)

def _pdf(path, blocks, pics, notes):
    r = pypdf.PdfReader(path)
    if r.is_encrypted and not r.decrypt(""): notes.append("encrypted"); return
    for n, p in enumerate(r.pages, 1):
        t = p.extract_text() or ""; blocks.append((f"page {n}", t))
        try: ims = list(p.images)
        except Exception: ims = []; notes.append(f"page {n}: pictures could not be opened")
        for k, im in enumerate(ims, 1): pics.append((f"page {n} picture {k}", Path(im.name).suffix or ".png", im.data))
        if not norm(t) and not ims: notes.append(f"page {n}: no readable text")
        if p.get("/Annots"): notes.append(f"page {n}: annotations or form fields")
    if r.attachments: notes.append(f"attached files: {len(r.attachments)}")

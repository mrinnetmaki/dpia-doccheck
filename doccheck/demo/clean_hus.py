"""Makes a blank copy of the HUS screening form: no names, metadata, tracked changes, ready-made ticks,
example answers, pictures or intranet links. What counts as an example answer is our reading of the form.
Usage: python clean_hus.py <original> <copy>"""
import re, sys, zipfile
from pathlib import Path
import docx
from docx.oxml.ns import qn
EXAMPLES = ("Tutkimushankkeen tietoja säilytetään", "Tietoturva- ja tietosuojavaatimukset on integroitu", "Kaikki palveluntuottajan henkilöstö, joka osallistuu")

def clean(src, out):
    d = docx.Document(src); body = d.element.body
    parts = [body] + [x._element for s in d.sections for x in (s.header, s.first_page_header, s.even_page_header, s.footer, s.first_page_footer, s.even_page_footer)]
    for root in parts:
        for x in list(root.iter(qn("w:del"))): x.getparent().remove(x)
        for x in list(root.iter(qn("w:ins"))):
            for k in list(x): x.addprevious(k)
            x.getparent().remove(x)
        for tag in ("w:drawing", "w:pict", "w:commentRangeStart", "w:commentRangeEnd", "w:commentReference"):
            for x in list(root.iter(qn(tag))): x.getparent().remove(x)
        for x in list(root.iter(qn("w:hyperlink"))):
            for k in list(x): x.addprevious(k)
            x.getparent().remove(x)
    for e in body.iter(qn("w:t")):
        if e.text and "sharepoint" in e.text: e.text = re.sub(r"\s*\(?[\w.]*sharepoint[\w.]*\)?", "", e.text)
    for rid, rel in list(d.part.rels.items()):
        if rel.is_external: del d.part.rels[rid]
    t = d.tables[0]._tbl
    for p in list(t.iter(qn("w:p"))):
        text = "".join(e.text or "" for e in p.iter(qn("w:t")))
        if text.strip().startswith(EXAMPLES): p.getparent().remove(p); continue
        ts = [e for e in p.iter(qn("w:t"))]
        new = text.replace("☒", "☐").replace("Automatisoitu päätöksenteko Ei (tukiäly)", "Automatisoitu päätöksenteko").replace("käsittely Ei? ", "käsittely").replace("(tekoäly) ☐", "(tekoäly)")
        if text.strip() == "Ei": new = "☐Ei"
        if new != text:
            if len(new) == len(text) and re.sub("[☐☒]", "", new) == re.sub("[☐☒]", "", text):
                for e in ts: e.text = (e.text or "").replace("☒", "☐")
            else:
                ts[0].text = new
                for e in ts[1:]: e.text = ""
    c = d.core_properties
    for k in ("author", "last_modified_by", "title", "subject", "keywords", "comments", "category"): setattr(c, k, "")
    tmp = Path(str(out) + ".tmp"); d.save(tmp)
    # SharePoint properties, and pictures that nothing shows any more
    z = zipfile.ZipFile(tmp); gone = {n for n in z.namelist() if n.startswith(("customXml/", "docProps/custom.xml", "word/media/", "word/fonts/"))}
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as o:
        for i in z.infolist():
            if i.filename in gone: continue
            b = z.read(i.filename)
            if i.filename.endswith(".rels"): b = re.sub(rb'<Relationship [^>]*Target="[^"]*(?:customXml/|docProps/custom\.xml|media/|fonts/)[^"]*"[^>]*/>', b"", b)
            if i.filename == "word/fontTable.xml": b = re.sub(rb"<w:embed\w+ [^>]*/>", b"", b)
            if i.filename == "word/settings.xml": b = re.sub(rb"<w:(embedTrueTypeFonts|saveSubsetFonts)\b[^>]*/>", b"", b)
            if i.filename == "[Content_Types].xml": b = re.sub(rb'<Override [^>]*PartName="/(?:customXml/[^"]*|docProps/custom\.xml)"[^>]*/>', b"", b)
            o.writestr(i.filename, b)
    z.close(); tmp.unlink()

if __name__ == "__main__": clean(sys.argv[1], sys.argv[2])

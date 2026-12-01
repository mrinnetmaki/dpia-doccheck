"""Fills copies of the blank forms. The forms themselves are not in git."""
import copy, io, re, zipfile
from pathlib import Path
import docx
from docx.oxml.ns import qn
from lxml import etree
from openpyxl.utils import column_index_from_string
M = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"; R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"

def xlsx(src, out, values):
    """values: {sheet: {cell: text or number}}. Only the given cells change; every other part stays as it is."""
    z = zipfile.ZipFile(src); wb = etree.fromstring(z.read("xl/workbook.xml")); rel = etree.fromstring(z.read("xl/_rels/workbook.xml.rels"))
    target = {r.get("Id"): r.get("Target").lstrip("/").removeprefix("xl/") for r in rel}; new = {}
    paths = {s.get("name"): "xl/" + target[s.get(f"{{{R}}}id")] for s in wb.iter(f"{{{M}}}sheet")}
    for sheet, cells in values.items():
        root = etree.fromstring(z.read(paths[sheet])); data = root.find(f"{{{M}}}sheetData"); rows = {int(r.get("r")): r for r in data}
        for ref, v in cells.items():
            col, n = re.fullmatch(r"([A-Z]+)(\d+)", ref).groups(); n = int(n); ci = column_index_from_string(col); row = rows.get(n)
            if row is None:
                row = etree.Element(f"{{{M}}}row", r=str(n)); after = [r for k, r in rows.items() if k < n]; rows[n] = row
                (after[-1].addnext(row) if after else data.insert(0, row))
            c = next((x for x in row if x.get("r") == ref), None)
            if c is None:
                c = etree.Element(f"{{{M}}}c", r=ref); before = [x for x in row if column_index_from_string(re.match(r"[A-Z]+", x.get("r")).group()) < ci]
                (before[-1].addnext(c) if before else row.insert(0, c))
            for k in list(c): c.remove(k)
            if isinstance(v, tuple):   # formula and its value
                c.attrib.pop("t", None); etree.SubElement(c, f"{{{M}}}f").text = v[0]; etree.SubElement(c, f"{{{M}}}v").text = str(v[1])
            elif isinstance(v, (int, float)):
                c.attrib.pop("t", None); etree.SubElement(c, f"{{{M}}}v").text = str(v)
            else:
                c.set("t", "inlineStr"); t = etree.SubElement(etree.SubElement(c, f"{{{M}}}is"), f"{{{M}}}t"); t.text = v; t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        new[paths[sheet]] = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
    calc = wb.find(f"{{{M}}}calcPr")
    if calc is None: calc = etree.SubElement(wb, f"{{{M}}}calcPr")
    calc.set("fullCalcOnLoad", "1"); new["xl/workbook.xml"] = etree.tostring(wb, xml_declaration=True, encoding="UTF-8", standalone=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as o:
        for i in z.infolist(): o.writestr(i, new.get(i.filename, z.read(i.filename)))

def after(doc, index, texts):
    """Adds paragraphs after paragraph number `index` of the blank form (give larger numbers first, or use one call)."""
    p = doc.paragraphs[index]
    for t in reversed([texts] if isinstance(texts, str) else texts):
        new = copy.deepcopy(p._p)
        for k in list(new):
            if k.tag != qn("w:pPr"): new.remove(k)
        p._p.addnext(new); docx.text.paragraph.Paragraph(new, p._parent).add_run(t)

def cell(c, text, start=True):
    empty = [p for p in c.paragraphs if not p.text.strip() and p._p.find(".//" + qn("w:sym")) is None]
    (empty[0] if empty and start else c.add_paragraph()).add_run(text)

def tick(c, *starts):
    for s in starts:
        hit = [p for p in c.paragraphs if p.text.strip().startswith(s) and p._p.find(".//" + qn("w:sym")) is not None]
        if not hit: raise SystemExit(f"no box: {s}")
        hit[0]._p.find(".//" + qn("w:sym")).set(qn("w:char"), "F052")

def unbrand(doc, gone, word, instead):
    """Removes pictures and the publisher's adoption details, so that an invented document does not look adopted."""
    sec = [h._element for s in doc.sections for h in (s.header, s.first_page_header, s.even_page_header, s.footer, s.first_page_footer, s.even_page_footer)]
    for el in [doc.element.body] + sec:
        for tag in ("w:drawing", "w:pict"):
            for x in list(el.iter(qn(tag))): x.getparent().remove(x)
    for p in list(doc.element.body.iter(qn("w:p"))):
        if "".join(e.text or "" for e in p.iter(qn("w:t"))).strip() in gone and p.getparent().tag != qn("w:tc"): p.getparent().remove(p)
    for el in sec:
        for t in el.iter(qn("w:t")):
            if t.text and word in t.text: t.text = t.text.replace(word, instead)
    first = doc.paragraphs[0].insert_paragraph_before("FICTIONAL EXAMPLE on a public form. Not a document of the form's publisher.")
    first.runs[0].bold = True

def anonymise(path):
    """Clears author names from the file properties: the forms' real authors did not write these examples."""
    z = zipfile.ZipFile(path); parts = {i.filename: z.read(i.filename) for i in z.infolist()}; z.close()
    if "docProps/core.xml" in parts:
        parts["docProps/core.xml"] = re.sub(rb"(<(dc:creator|cp:lastModifiedBy)>)[^<]*(</)", rb"\1Fictional example\3", parts["docProps/core.xml"])
    if "docProps/app.xml" in parts: parts["docProps/app.xml"] = re.sub(rb"(<(Company|Manager)>)[^<]*(</)", rb"\1\3", parts["docProps/app.xml"])
    for n in parts:
        if re.fullmatch(r"xl/comments\d*\.xml", n): parts[n] = re.sub(rb"<author>[^<]*</author>", b"<author>Form</author>", parts[n])
        if n == "xl/workbook.xml": parts[n] = re.sub(rb"<(?:\w+:)?absPath [^>]*/>", b"", parts[n])
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as o:
        for n, b in parts.items(): o.writestr(n, b)

def data_rows(table, rows, head=1):
    """One row per entry: list of cell texts; None leaves a cell as it is, a tuple ticks boxes."""
    trs = table._tbl.tr_lst; model = copy.deepcopy(trs[head])
    for t in trs[head:]: table._tbl.remove(t)
    for r in rows:
        table._tbl.append(copy.deepcopy(model)); cells = table.rows[-1].cells
        for c, v in zip(cells, r):
            if isinstance(v, tuple): tick(c, *v)
            elif v is not None:
                for p in c.paragraphs:
                    if p.text.strip() in ("1", "2", "N") and len(p.text.strip()) == 1:
                        for x in p.runs: x.text = ""
                cell(c, v)

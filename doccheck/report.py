"""Writes the report from a verified result.
Usage: python report.py <work folder> <report.html>"""
import base64, hashlib, json, sys
from collections import Counter
from html import escape as h
from pathlib import Path
import yaml
from sections import heads

ORDER = ["documented", "partial", "contradictory", "described elsewhere", "not found", "not applicable", "not raised"]
COUNTED = ORDER[:5]
CSS = """:root{--bg:#f6f7f7;--card:#fff;--ink:#1d2527;--dim:#566367;--line:#d7dddf;--a:#0b5c73;--c1:#2c6e80;--c2:#7fb0bd;--c3:#b3552e;--c4:#c9b27a;--c5:#c3cbcd}
@media(prefers-color-scheme:dark){:root{--bg:#14191b;--card:#1c2326;--ink:#e4eaeb;--dim:#9fadb1;--line:#344044;--a:#7cc6dc;--c1:#6fb9cd;--c2:#3f6f7c;--c3:#e08a5f;--c4:#8f7f4f;--c5:#465156}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,sans-serif}main{max-width:980px;margin:0 auto;padding:28px 22px 60px}
h1{font-size:24px;margin:0 0 4px}h2{font-size:19px;margin:34px 0 8px}h3{font-size:15px;margin:20px 0 4px}p{max-width:74ch;margin:6px 0}a{color:var(--a)}.dim{color:var(--dim);font-size:13px}
.note{border-left:3px solid var(--c3);padding:6px 12px;background:var(--card);max-width:80ch}nav{display:flex;gap:6px 16px;flex-wrap:wrap;margin:14px 0}
.wrap{overflow-x:auto;background:var(--card);border:1px solid var(--line);border-radius:6px;margin:10px 0}table{border-collapse:collapse;width:100%;font-size:14px}th,td{text-align:left;vertical-align:top;padding:6px 10px;border-top:1px solid var(--line)}th{border-top:0;color:var(--dim);font-size:13px}td.n{text-align:right;font-variant-numeric:tabular-nums}
.bar{display:flex;height:18px;border-radius:4px;overflow:hidden;margin:10px 0 6px;gap:2px}.bar i{display:block}.k1{background:var(--c1)}.k2{background:var(--c2)}.k3{background:var(--c3)}.k4{background:var(--c4)}.k5{background:var(--c5)}
.key{display:flex;gap:4px 18px;flex-wrap:wrap;font-size:14px}.key i{display:inline-block;width:12px;height:12px;border-radius:2px;margin-right:6px;vertical-align:-1px}
details{background:var(--card);border:1px solid var(--line);border-radius:6px;margin:5px 0;padding:6px 12px}summary{cursor:pointer}summary b{font-weight:600}.st{color:var(--dim);font-size:13px;margin-left:8px}.st.contradictory,.st.x{color:var(--c3);font-weight:600}
.point{background:var(--card);border:1px solid var(--line);border-radius:6px;margin:6px 0;padding:9px 14px}.point ul{margin:4px 0}.point details{border:0;padding:0;margin:2px 0 0;font-size:14px}.point summary{color:var(--dim);font-size:13px}.second{color:var(--c3)}.none{color:var(--dim);font-size:14px}
.need{margin:8px 0 8px 14px}blockquote{margin:3px 0 3px 14px;padding:1px 10px;border-left:3px solid var(--line);overflow-wrap:anywhere;font-size:14px}ol,ul{padding-left:24px;margin:6px 0}li{margin:3px 0}:focus-visible{outline:2px solid var(--a);outline-offset:2px}
@media print{nav{display:none}details{break-inside:avoid}}"""
ANS = {"stated": "stated", "partly": "partly stated", "not stated": "not stated", "conflicting": "documents disagree", "elsewhere": "described elsewhere", "does not arise": "does not arise"}
SAID = ("stated", "partly", "conflicting", "elsewhere")
WIDTH = "".join(f".w{n}{{width:{n}%}}" for n in range(1, 101))

def questions(r):
    """-> [(heading, text)]: the version question first, then one entry per point, in EDPB order."""
    out, other = [], [p["name"] for p in r["points"] if p["other_version"]]
    if other: out.append(("Version", f"Is the following still valid for version {r['version']}? It is described only for another version: {', '.join(other)}."))
    for p in r["points"]:
        if p["status"] not in ("partial", "contradictory", "described elsewhere", "not found"): continue
        qs, first = [], p["needs"][0]["answer"]
        for k, n in enumerate(p["needs"]):
            said = f": {n['say']}" if n["say"] else "."
            if n["answer"] == "not stated":
                # a follow-up is not worth asking before its first question is answered
                if not (k and n["need"].startswith("If ") and first == "not stated"): qs.append(n["need"])
            elif n["answer"] == "partly": qs.append(n["need"] + " Only partly stated" + said)
            elif n["answer"] == "conflicting": qs.append(n["need"] + " The documents disagree" + said)
            elif n["answer"] == "elsewhere": qs.append(n["need"] + " It is said to be described elsewhere; please provide it.")
        if qs: out.append((p["name"], " ".join(qs)))
    return out

def ev(e, r):
    d = r["documents"][e["doc"]]; where = f"{e['doc']} {d['file']}" + (f", version {d['version']}" if d["version"] else "")
    if "tick" in e:
        return f"<blockquote>{h(e['question'])} <b>{h(e['quote'])}</b><br><span class=dim>{h(where)}, {h(e['tick'])}{'. Same as the ready-made tick of the form: it may not be an answer' if e.get('readymade') else ''}</span></blockquote>"
    if "cell" in e: return f"<blockquote>{h(str(e['value'])) if e['value'] not in (None, '') else '<i>empty</i>'}<br><span class=dim>{h(where)}, cell {h(e['cell'])}</span></blockquote>"
    pic = f", {h(e['picture'][len(e['doc']) + 1:])}, read by AI, not confirmed" if "picture" in e else ""
    return f"<blockquote>{h(e['quote'])}<br><span class=dim>{h(where)}{pic}</span></blockquote>"

def bar(c):
    total = sum(c[s] for s in COUNTED) or 1
    return "<div class=bar role=img aria-label='" + h(", ".join(f"{s} {c[s]}" for s in COUNTED)) + "'>" + "".join(f"<i class='k{k} w{max(1, round(100 * c[s] / total))}'></i>" for k, s in enumerate(COUNTED, 1) if c[s]) + "</div>"

def html(r, home=None, notice=None):
    H = {**heads(), "X": "Additions beyond EDPB"}; c = Counter(p["status"] for p in r["points"]); counted = sum(c[s] for s in COUNTED); qs = questions(r); o = []
    long_ = [x for x in r["leftovers"] if not x["short"]]; short = [x for x in r["leftovers"] if x["short"]]
    w = o.append; name = " ".join(x for x in (r["product"], r["version"]) if x) or "document set"
    if home: w(f"<p><a href='{h(home)}'>All document sets</a></p>")
    w(f"<h1>Document check: {h(name)}</h1><p class=dim>{len(r['documents'])} documents against the EDPB DPIA template ({h(r['template'])}), point list version {r['points_version']}. AI-assisted draft; a person decides what to make of it.</p>")
    w("<p class=note><b>Documented means that the documents state it.</b> It does not mean that it is correct, sufficient or lawful. “Not found” does not mean that it has not been done. This is not a DPIA and not an approval.</p>")
    if notice: w(f"<p class=note>{h(notice)}</p>")
    w("<nav><a href='#attention'>Attention</a><a href='#points'>What the documents say</a><a href='#questions'>Open questions</a><a href='#coverage'>Counts</a><a href='#left'>Leftovers</a><a href='#docs'>Documents</a></nav>")
    w("<h2 id=attention>Attention</h2>"); order = ["Text aimed at AI?", "Contradiction", "Version", "Transfer", "Ready-made ticks", "Not read", "Hidden", "Picture"]
    rows = sorted(r["attention"], key=lambda a: order.index(a["kind"]))
    w("<div class=wrap><table><tbody>" + "".join(f"<tr><th scope=row>{h(a['kind'])}</th><td>{h(a['text'])}</td></tr>" for a in rows) + "</tbody></table></div>" if rows else "<p>Nothing to note.</p>")
    w("<h2 id=points>What the documents say</h2><p class=dim>In EDPB order. The sentences are AI's; open the evidence to see the documents' own words." + (" A second look has tried to disprove every point called documented." if r.get("second_look") else "") + "</p>")
    secs = list(dict.fromkeys(p["section"] for p in r["points"]))
    for s in secs:
        here = [p for p in r["points"] if p["section"] == s]; said = [p for p in here if any(n["evidence"] or n["answer"] in SAID for n in p["needs"])]; rest = [p for p in here if p not in said]
        w(f"<h3 id='s{h(s)}'>{h('' if s == 'X' else s)} {h(H[s])}</h3>")
        for p in said:
            w(f"<div class=point><b>{h(p['name'])}</b><span class='st {'contradictory' if p['status'] == 'contradictory' else ''}'>{p['status']}{' (other version)' if p['other_version'] else ''}</span>")
            lines = []
            for n in p["needs"]:
                if n["answer"] in SAID or n["evidence"]:
                    text = n["say"] or next((f"“{e['quote']}”" for e in n["evidence"] if e.get("quote")), "")
                    if not text: continue
                    lines.append(f"<li>{h(text)}" + (f" <span class='st x'>{h(ANS[n['answer']])}</span>" if n["answer"] in ("conflicting", "partly") else "") + (f"<br><span class=second>Second look: {h(n['second'])}</span>" if n.get("second") else "") + (f"<br><span class=dim>Not counted: {h(n['changed'])}.</span>" if n["changed"] else "") + "</li>")
            w("<ul>" + "".join(lines) + "</ul>" if lines else "")
            w("<details><summary>Evidence</summary>" + (f"<p class=dim>Only when {h(p['when'])}.</p>" if p["when"] else ""))
            for n in p["needs"]: w(f"<div class=need>{h(n['need'])} <span class='st {'x' if n['answer'] == 'conflicting' else ''}'>{ANS[n['answer']]}</span>" + (f"<div class=dim>Changed by the check: {h(n['changed'])}.</div>" if n["changed"] else "") + "".join(ev(e, r) for e in n["evidence"]) + "</div>")
            w("</details></div>")
        nf, nr_ = [p["name"] for p in rest if p["status"] != "not raised"], [p["name"] for p in rest if p["status"] == "not raised"]
        if nf: w(f"<p class=none>Nothing found: {h(', '.join(nf))}.</p>")
        if nr_: w(f"<p class=none>Depends on something not mentioned: {h(', '.join(nr_))}.</p>")
    w(f"<h2 id=questions>Open questions</h2><p class=dim>{len(qs)} entries, in EDPB order.</p><ol>" + "".join(f"<li><b>{h(n)}:</b> {h(q)}</li>" for n, q in qs) + "</ol>")
    w(f"<h2 id=coverage>Counts</h2><p class=note>Counts say how much is stated, not how good it is. Read the sentences first: labels are coarser than they are.</p><p>{counted} points apply or may apply. {c['documented']} documented, {c['partial']} partial, {c['contradictory']} contradictory, {c['described elsewhere']} described elsewhere, {c['not found']} not found."
      + (f" {c['not applicable']} not applicable." if c["not applicable"] else "") + (f" {c['not raised']} depend on something that the documents do not mention." if c["not raised"] else "") + "</p>" + bar(c))
    w("<div class=key>" + "".join(f"<span><i class=k{k}></i>{s} {c[s]}</span>" for k, s in enumerate(COUNTED, 1)) + "</div>")
    w("<details><summary>Counts by EDPB section</summary><div class=wrap><table><thead><tr><th scope=col>EDPB section</th>" + "".join(f"<th scope=col>{s}</th>" for s in COUNTED) + "</tr></thead><tbody>")
    for s in secs:
        x = Counter(p["status"] for p in r["points"] if p["section"] == s)
        w(f"<tr><td><a href='#s{h(s)}'>{h('' if s == 'X' else s)} {h(H[s])}</a></td>" + "".join(f"<td class=n>{x[k] or ''}</td>" for k in COUNTED) + "</tr>")
    used = r["content"]; w(f"</tbody></table></div></details><p>About {round(100 * used['used'] / (used['characters'] or 1))} % of the readable text supports some point. A low share is not bad in itself.</p>")
    li = lambda xs: "<ul>" + "".join(f"<li>{h(x['text'])} <span class=dim>{h(x['doc'])}, {h(x['where'])}</span></li>" for x in xs) + "</ul>"
    w(f"<h2 id=left>Leftovers</h2><p>Content that no point uses: {len(long_)} passages" + (f", and {len(short)} short fragments such as headings and labels" if short else "") + ".</p>" + (li(long_) if long_ else "") + (f"<details><summary>Short fragments ({len(short)})</summary>{li(short)}</details>" if short else ""))
    w("<h2 id=docs>Documents</h2><div class=wrap><table><thead><tr><th scope=col></th><th scope=col>File</th><th scope=col>Recognised form</th><th scope=col>Describes version</th><th scope=col>Notes</th></tr></thead><tbody>" + "".join(f"<tr><td>{d}</td><td>{h(x['file'])}</td><td>{h(x.get('form') or '')}</td><td>{h(x['version'] or 'not stated')}</td><td>{h('; '.join(x['notes']))}</td></tr>" for d, x in r["documents"].items()) + "</tbody></table></div>")
    if r["removed"]: w(f"<details><summary>Removed by the check ({len(r['removed'])})</summary><ul>" + "".join(f"<li>{h(x['where'])}: {h(x['why'])} <span class=dim>{h(json.dumps(x.get('evidence') or x.get('answer'), ensure_ascii=False)[:200])}</span></li>" for x in r["removed"]) + "</ul></details>")
    return page(f"Document check: {name}", "".join(o))

def page(title, body):
    css = CSS + WIDTH; sha = base64.b64encode(hashlib.sha256(css.encode()).digest()).decode()
    return f"<!doctype html><html lang=en><head><meta charset=utf-8><meta http-equiv='Content-Security-Policy' content=\"default-src 'none'; style-src 'sha256-{sha}'; base-uri 'none'; form-action 'none'\"><meta name=viewport content='width=device-width,initial-scale=1'><title>{h(title)}</title><style>{css}</style></head><body><main>{body}</main></body></html>"

if __name__ == "__main__":
    r = json.loads((Path(sys.argv[1]) / "result.json").read_text(encoding="utf-8"))
    if r["errors"]: raise SystemExit(f"Not written: {len(r['errors'])} errors. Run verify.py and correct the answers.")
    Path(sys.argv[2]).write_text(html(r), encoding="utf-8"); print(sys.argv[2], len(questions(r)), "entries of open questions")

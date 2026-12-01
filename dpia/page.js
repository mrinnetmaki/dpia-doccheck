"use strict";
(() => {
  const DB = JSON.parse(document.getElementById("data").textContent), main = document.getElementById("main"), top_ = document.getElementById("top");
  const LABEL = {documented: "Documented", partial: "Partial", referenced_only: "Described elsewhere", contradictory: "Contradictory", missing: "Missing", reserved: "Ours to decide", not_applicable: "Not applicable"};
  const SAY = {partial: "Answer is incomplete", contradictory: "Sources conflict", missing: "Nothing found", "referenced only": "Described elsewhere, not seen", "to be decided by the controller": "Decide and write"};
  // all text goes in as text nodes: source documents are untrusted
  const el = (tag, attrs, ...kids) => { const n = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) if (k === "on") n.addEventListener(v[0], v[1]); else if (v !== null && v !== undefined && v !== false) n.setAttribute(k, v);
    for (const c of kids.flat(9)) if (c !== null && c !== undefined && c !== false) n.append(c instanceof Node ? c : String(c)); return n; };
  const status = s => el("span", {class: "s " + s}, LABEL[s] || s);
  const P = () => DB.products[cur], item = id => P().items.find(i => i.id === id), by = k => P().items.filter(i => i.kind === k);
  let cur = 0;
  const link = id => { const i = item(id); return i ? el("a", {href: "#" + cur + "/item/" + encodeURIComponent(id)}, i.title) : el("span", {}, id); };
  const list = (ids, none) => ids.length ? ids.map((x, n) => [n ? ", " : "", link(x)]) : el("span", {class: "warn"}, none || "none");
  const table = (head, rows) => el("div", {class: "wrap"}, el("table", {}, el("thead", {}, el("tr", {}, head.map(h => el("th", {scope: "col"}, h)))), el("tbody", {}, rows.map(r => el("tr", {}, r.map(c => el("td", {}, c)))))));
  const back = (kind, name, id) => by(kind).filter(x => (x.links[name] || []).includes(id));
  const decided = x => x.status !== "reserved" && x.status !== "missing";
  const VIEWS = {overview: "Overview", todo: "Open points", data: "Data", parties: "Processors", items: "All items", sources: "Sources"};
  const pub = DB.audience === "public"; if (pub) { delete VIEWS.todo; delete VIEWS.sources; }

  const overview = () => {
    const n = {}; P().items.forEach(i => n[i.status] = (n[i.status] || 0) + 1);
    const conflicts = P().items.filter(i => i.status === "contradictory");
    const non = by("processor").filter(x => x.eea === false), dec = P().items.find(i => i.slot === "decision");
    if (!P().items.length) return [el("h2", {}, P().name + " " + P().version), el("p", {}, "No items are marked for this audience.")];
    return [el("h2", {}, P().name + " " + P().version),
      el("p", {}, !dec ? "The decision is not shown to this audience." : decided(dec) ? dec.text : "The controller has not decided on this processing."),
      el("h3", {}, "Items by status"), table(["Status", "Items"], Object.keys(LABEL).filter(s => n[s]).map(s => [el("a", {href: "#" + cur + "/items/" + s}, status(s)), n[s]])),
      el("p", {class: "dim"}, "“Missing” means not found in the sources, not that it has not been done. “Documented” does not mean compliant."),
      !pub && [el("h3", {}, "Who should act"), table(["Who", "Items", "Open points"], Object.entries(DB.actors).map(([a, t]) => [el("a", {href: "#" + cur + "/todo/" + a}, t), P().groups[a].length, P().groups[a].reduce((s, g) => s + g.points.length, 0)]))],
      el("h3", {}, "Contradictions"), conflicts.length ? table(["Item", "What conflicts"], conflicts.map(i => [link(i.id), i.text])) : el("p", {}, "None shown."),
      el("h3", {}, "Processors outside the EEA"), non.length ? table(["Processor", "Country", "Transfer basis"], non.map(i => [link(i.id), i.country, i.basis || el("span", {class: "warn"}, "not stated")])) : el("p", {}, "None shown.")];
  };
  const todo = a => {
    a = DB.actors[a] ? a : "supplier"; const g = P().groups[a], rows = g.map(x => { const i = item(x.id); return [i ? link(x.id) : x.id, i ? status(i.status) : "", [i && i.question ? el("p", {}, el("strong", {}, "Ask: "), i.question.text) : null, el("ul", {}, x.points.map(p => el("li", {}, SAY[p] || p)))]]; });
    return [el("h2", {}, "Open points"), el("div", {class: "tools", role: "group", "aria-label": "Who should act"}, Object.entries(DB.actors).map(([k, t]) => el("a", {href: "#" + cur + "/todo/" + k, "aria-current": k === a ? "true" : null}, t + " (" + P().groups[k].length + ")"))),
      el("p", {class: "dim"}, "The division of work is a proposal. One row per item."), rows.length ? table([DB.actors[a], "Status", "What is open"], rows) : el("p", {}, "Nothing open.")];
  };
  const loose = () => by("processor").filter(x => !by("data_item").some(d => (d.links.recipients || []).includes(x.id)));
  const data = () => [el("h2", {}, "Data"), loose().length > 0 && el("p", {}, el("span", {class: "warn"}, "Not linked to any data, so missing from this table: "), loose().map((x, n) => [n ? ", " : "", link(x.id), x.eea === false ? " (" + x.country + ", outside the EEA)" : ""])), el("p", {class: "dim"}, "Each data item with what is linked to it. Red means that nothing is linked."),
    table(["Data", "Whose", "Purposes", "Recipients", "Outside EEA", "Retention", "Article 9 ground"], by("data_item").map(d => {
      const rec = d.links.recipients || [], out = rec.filter(x => (item(x) || {}).eea === false), ret = back("retention", "data", d.id), a9 = back("art9", "data", d.id);
      return [link(d.id), list(d.links.subjects || []), list(d.links.purposes || []), list(rec), out.length ? list(out) : "none linked", ret.length ? ret.map(x => [el("div", {}, link(x.id), " ", status(x.status))]) : el("span", {class: "warn"}, "none"),
        d.special === "none" ? "not a special category" : d.special === "unknown" ? el("span", {class: "warn"}, "category unknown") : a9.length ? a9.map(x => el("div", {}, link(x.id), " ", status(x.status))) : el("span", {class: "warn"}, "none")]; }))];
  const parties = () => { const rows = []; DB.products.forEach((p, n) => p.items.filter(i => i.kind === "processor").forEach(i => { const d = p.items.filter(x => x.kind === "data_item" && (x.links.recipients || []).includes(i.id));
      rows.push([p.name + " " + p.version, el("a", {href: "#" + n + "/item/" + encodeURIComponent(i.id)}, i.title), i.country || "", i.eea === false ? [el("span", {class: "warn"}, "outside EEA"), i.basis ? ": " + i.basis : ", no transfer basis stated"] : i.eea ? "EEA" : "", d.length ? d.map(x => x.title).join(", ") : el("span", {class: "warn"}, "no data linked"), status(i.status)]); }));
    return [el("h2", {}, "Processors"), el("p", {class: "dim"}, "Across all products on this page."), table(["Product", "Processor", "Country", "Transfer", "Data", "Status"], rows)]; };
  const items = st => {
    const q = el("input", {type: "search", "aria-label": "Search items", placeholder: "Search text, titles, quotes"}), s = el("select", {"aria-label": "Status"}, el("option", {value: ""}, "All statuses"), Object.entries(LABEL).map(([k, t]) => el("option", {value: k}, t))),
      o = el("select", {"aria-label": "Owner"}, el("option", {value: ""}, "All owners"), ["supplier", "joint", "controller"].map(k => el("option", {value: k}, k))), out = el("div", {"aria-live": "polite"});
    if (LABEL[st]) s.value = st;
    const draw = () => { const t = q.value.trim().toLowerCase(); const hit = P().items.filter(i => (!s.value || i.status === s.value) && (!o.value || i.owner === o.value) && (!t || JSON.stringify([i.id, i.title, i.text, i.evidence, i.background, i.note, i.question]).toLowerCase().includes(t)));
      out.replaceChildren(el("p", {class: "dim"}, hit.length + " of " + P().items.length + " items"), ...DB.sections.flatMap(sec => { const h = hit.filter(i => i.section === sec); return h.length ? [el("h3", {}, sec), table(["Item", "Status", "Text"], h.map(i => [link(i.id), status(i.status), i.text]))] : []; })); };
    [q, s, o].forEach(x => x.addEventListener("input", draw)); draw();
    return [el("h2", {}, "All items"), el("div", {class: "tools"}, q, s, o), out];
  };
  const evid = (e, cls) => el("div", {class: cls}, e.map(x => el("div", {}, el("span", {class: "dim"}, x.src + " " + ((P().sources[x.src] || {}).title || "") + (P().sources[x.src] && P().sources[x.src].version ? ", version " + P().sources[x.src].version : "") + (x.where ? ", " + x.where : "") + {quote: "", cell: " (cell)", absent: ": these words were not found", picture: x.checked ? " (picture)" : " (picture, not checked by a person)"}[x.kind]), el("blockquote", {}, x.text))));
  const one = id => { const i = item(id); if (!i) return [el("h2", {}, "Not available"), el("p", {}, "No such item on this page, or it is withheld for this audience.")];
    const inn = P().items.flatMap(x => Object.entries(x.links).filter(([, t]) => t.includes(id)).map(([n]) => [x.id, n])), g = pub ? [] : Object.entries(P().groups).flatMap(([a, l]) => l.filter(x => x.id === id).map(x => [a, x.points]));
    return [el("p", {class: "dim"}, i.section + " · " + i.kind.replace("_", " ") + " · ", el("code", {}, i.id)), el("h2", {}, i.title), el("p", {}, status(i.status), el("span", {class: "dim"}, " · owner: " + i.owner + (i.support ? " · support: " + i.support : "") + (i.reviewed ? " · reviewed" : decided(i) ? " · not reviewed" : ""))),
      i.text && el("p", {}, i.text), i.note && el("p", {class: "dim"}, "Note: " + i.note), i.country && el("p", {}, "Country: " + i.country + (i.eea === false ? " (outside the EEA), transfer basis: " + (i.basis || "not stated") : "")),
      i.question && [el("h3", {}, "Question to " + i.question.to), el("p", {}, i.question.text)], g.length > 0 && [el("h3", {}, "Open"), el("ul", {}, g.map(([a, p]) => el("li", {}, DB.actors[a] + ": " + p.map(x => SAY[x] || x).join("; "))))],
      i.evidence && i.evidence.length > 0 && [el("h3", {}, "Evidence"), evid(i.evidence, "")], i.background && i.background.length > 0 && [el("h3", {}, "Background from sources. Not our answer."), evid(i.background, "bg")],
      Object.values(i.links).some(x => x.length) && [el("h3", {}, "Refers to"), el("ul", {}, Object.entries(i.links).filter(([, t]) => t.length).map(([n, t]) => el("li", {}, n + ": ", list(t))))],
      inn.length > 0 && [el("h3", {}, "Referred to by"), el("ul", {}, inn.map(([x]) => el("li", {}, link(x), " ", el("span", {class: "dim"}, item(x).kind.replace("_", " ")))))]]; };
  const sources = () => [el("h2", {}, "Sources"), table(["Source", "From", "Describes version", "Date", "AI permission", "Used by items"], Object.entries(P().sources).map(([k, v]) => [k + " " + v.title, v.from, v.version ? [v.version, v.from === "supplier" && v.version !== P().version ? el("span", {class: "warn"}, " not " + P().version) : ""] : "not stated", v.date || "not stated", v.ai_permission.replace("_", " ") + (v.clause ? " (" + v.clause + ")" : ""), P().items.filter(i => [...(i.evidence || []), ...(i.background || [])].some(e => e.src === k)).length])),
    el("p", {class: "dim"}, P().passages + " passages of readable text are accounted for. Pictures, headers and footers, comments and footnotes are not part of that count.")];

  const route = () => { const [p, v, ...rest] = location.hash.slice(1).split("/"); cur = DB.products[Number(p)] ? Number(p) : 0; let arg = ""; try { arg = decodeURIComponent(rest.join("/")); } catch (e) { arg = ""; }
    const view = VIEWS[v] || v === "item" ? v : "overview", f = {overview, todo, data, parties, items, sources, item: one}[view];
    const sel = DB.products.length > 1 ? el("select", {"aria-label": "Product", on: ["change", e => { location.hash = e.target.value + "/" + (view === "item" ? "overview" : view); }]}, DB.products.map((x, n) => el("option", {value: n, selected: n === cur ? "" : null}, x.name + " " + x.version))) : null;
    top_.replaceChildren(el("div", {class: "row"}, el("h1", {}, "DPIA record: " + P().name + " " + P().version), sel, P().draft && el("span", {class: "warn"}, "Draft, not approved"), P().fictional && el("span", {class: "warn"}, "Fictional example"), el("span", {class: "dim"}, "Record version " + P().record + ", " + P().date + " · audience: " + DB.audience + (P().withheld ? " · " + P().withheld + " items withheld" : ""))),
      el("nav", {"aria-label": "Views"}, Object.entries(VIEWS).map(([k, t]) => el("a", {href: "#" + cur + "/" + k, "aria-current": k === view ? "page" : null}, t))));
    main.replaceChildren(...f(arg).flat(9).filter(x => x)); window.scrollTo(0, 0); };
  window.addEventListener("hashchange", () => { route(); main.focus({preventScroll: true}); }); route();
})();

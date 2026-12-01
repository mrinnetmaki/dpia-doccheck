# DPIA transfer tool: plan for discussion

Status: draft 4, 2026-12-01. Main user decided: the **controller**, receiving supplier material. AI policy decided: **approved AI by default, limited per document by supplier terms**. Input decided: **any format, none dominant**; the templates in the folder are examples. Nothing is implemented. Based only on the files in `06_työtiedostot`, plus the web sources listed at the end.

Labels: **[checked]** = I tested it or read it in the files. **[source]** = from a cited page. **[judgement]** = my opinion.

## 1. Summary

1. **The tool is viable as a transfer-and-gap assistant with human review.** It is not viable as an unattended converter. The templates differ in what they ask, how finely they ask it, and how they score risk. [judgement]
2. **Make the reference mode the default.** Of the TVA tool's 77 narrative answer fields, 64 have a ready-made column, "Viittaus dokumentaatioon muualla". "Refer to the original" and "copy the content" can therefore be one pipeline with a per-field choice. [checked]
3. **Define targets precisely, accept any source.** A target template needs an exact definition. Sources are read generically, because no supplier format is more usual than another. Between them is a neutral field catalogue, so the primary target can change. I suggest basing it on the EDPB DPIA template (section 4).
4. **Treat "where does the source content not fit" as a first-class result.** It is the hardest check for a person to do by hand, and silently losing content is the worst failure of a tool like this.
5. **Separate what the supplier can state from what the controller must decide.** This is the central rule now that the user is a controller (section 3).
6. **Prove the idea on one case first:** a deliberately mixed synthetic supplier pack → TVA.

## 2. What is in the folder

| File | What it really is | Role in the tool |
|---|---|---|
| `LIITE I TVA työkalu.xlsx` | The Finnish DPA's DPIA workbook, 11 sheets | **Primary target**, also a source |
| `i2X Template … DPIA (v.1)_v.002.docx` | Full DPIA form based on the EDPB template. FRIA/AI Act parts announced but mostly not written yet | Example source, later a target |
| `HUS- … tarvekartoitus.docx` | *Screening* form of about 19 questions, mostly checkboxes, **filled in** | Example source; mostly status, small content yield |
| `Digi-HTA Preliminary Questionnaire….docx` | Security and data protection questionnaire, 4 topics | Example source, partial overlap |
| `3h_…THL-M5_liite-v03….xlsx` | Requirement catalogue, about 470 ID-coded rows (95 + 183 + 127 + 62), marked by profile 3h1–3h4 | Not a DPIA form. Later: evidence for security measures |
| `GDPR_DOC_2.4.docm` | DPIA *procedure* with a risk matrix. The form it refers to (REC 4.4) is not here | Scale definition only |
| `GDPRContentsList2.0.docx` | Table of contents of a commercial toolkit | Out of scope |
| `ohjeet/*.pdf` | Digi-HTA instructions and an EU-project DPIA whitepaper | Help text, not templates |

### Findings that shape the design

- **Saving the TVA workbook with openpyxl damages it.** [checked] On a scratch copy, load and save lost all 133 drawing shapes (navigation tabs, guidance links) and all three images. The chart file is rewritten.
  *Solution, also tested:* edit only the target cells in the sheet XML. One test write changed exactly one part of the package, and the remaining parts stayed byte-identical. It still needs a check in real Excel.
- **Template text looks like answers.** [checked] The TVA tool ships with "Esimerkki 1–4" risks with scores and an example statute. The i2X form ships with suggested sentences in some answer cells and marks hints by colour or italics, though not consistently. Counting filled cells would therefore overstate completeness. For the target, the blank template is known and can be subtracted. For unknown supplier forms it usually is not, so the tool can only *suspect* boilerplate (question wording, placeholders, hint styling, identical text in several packs) and ask a person.
- **"Documented" is not the same as "content available".** [checked] The HUS form often says only ☒Kuvattu. This proves that a description exists *somewhere*. The correct transfer is "reference missing, please add", not an answer.
- **Filled forms contradict themselves.** [checked] In the HUS file, automated decision-making is ticked but annotated "Ei (tukiäly)", large-scale processing is ticked with "Ei?", and one row has neither Kyllä nor Ei ticked. The tool must show these, not resolve them.
- **Risk scales differ.** [checked] TVA uses 4 × 4. GDPR DOC 2.4 uses likelihood 1–3 and impact 0–3. i2X leaves the scale to the author. Converting numbers would invent precision, so the original score is kept as evidence and a person scores again.
- **Risks have fixed capacity.** [checked] The TVA risk table has 60 pre-built rows, and the summary sheet links to 60. More rows must be reported, not cut.

### Known structural gaps (first pass, i2X ↔ TVA)

| In i2X, no dedicated field in TVA | In TVA, no dedicated field in i2X |
|---|---|
| DPO advice (GDPR Art. 35(2)) | Grounds for processing personal identity codes |
| Views of data subjects (Art. 35(9)) | Grounds for criminal-offence data |
| Reasons for doing the DPIA; scope and exclusions | How a data subject is identified |
| Implementation status of each measure (planned / partial / done) | Handling of rectification disputes |
| Secondary or compatible uses, listed per purpose | Threat matrix: 8 life-cycle stages × 8 principles |
| Data quality metrics per data item | Informing when a restriction is lifted |
| Publication and version log | Follow-up action table with owner and deadline (i2X has free text, 4.2.c) |
| Planned dates of the processing | |

Some of these could be placed in free-text fields ("Muut huomiot"), but that is a person's choice. The table needs a data protection expert's review.

## 3. What the tool does

1. **Read** each document in the pack, whatever its format, into text blocks with an exact location (file, hash, heading path, table cell, slide or page). Whatever cannot be read is listed, not skipped.
2. **Match**, starting from the target: for each field, search the whole pack for relevant passages. One passage may serve several fields.
3. **Report** three views:
   - *Coverage:* every target field with a status.
   - *Gaps:* what is missing, with the guidance question to answer.
   - *Leftovers:* every source block that did not land anywhere.
4. **Review:** a person accepts, edits, rejects or moves each proposal.
5. **Write** the target document in one of three modes, chosen per document and overridable per field:
   - **Reference** (default): short pointer, e.g. "i2X DPIA v1.0, 2.2.a, row 3".
   - **Copy**: original text plus pointer.
   - **Summary**: drafted text plus pointer, always marked as a draft.

### Field status

| Status | Meaning |
|---|---|
| Documented | Specific content exists; a source passage is linked |
| Partial | Some required parts are present, others missing |
| Referenced only | Source says it is documented elsewhere, content not seen |
| Contradictory / uncertain | Passages disagree, or the author marked doubt |
| Not applicable, justified | The source says so *and* gives a reason |
| Not applicable, unjustified | "N/A" or "Ei" alone |
| Template text only | Unchanged example or boilerplate |
| Missing | Nothing found |
| Reserved for a person | Approval, prior consultation decision, DPO opinion, risk scores |

"Missing" means *not found in the documents supplied*. It must never be worded as *not done*. "Documented" must never be worded as *compliant*.

### Who can answer: the controller's rule

Each catalogue field has an owner type. It decides what the tool may do with supplier text.

| Owner type | Examples | What the tool does with supplier text |
|---|---|---|
| **Supplier fact** | Technical implementation, sub-processors, processing locations, logging, access control | Proposes it as the answer, labelled "supplier states" with source and date |
| **Joint** | Data categories, retention, data subject request handling, breach process, transfers | Proposes the supplier part; asks the controller for its own part; stays "partial" until both exist |
| **Controller only** | Purpose, legal basis, necessity and proportionality, risk scores, informing data subjects, approval | Never fills. Shows supplier text beside the empty field as background only |

- **A supplier statement is a claim, not evidence.** A "documented" field also shows its support: *stated only*, *evidence attached* (certificate, contract, test report) or *verified by the controller*. Only a person sets "verified".
- **Scope check.** The controller confirms that the supplier's version, modules and hosting match what it is actually buying.
- **Questions back to the supplier** are an output: a list of gaps, unclear points and missing evidence, grouped for the supplier, the internal IT owner, the process owner and the DPO.
- **Several sources per assessment.** Conflicts between the supplier's documents, or with the controller's own, are shown side by side.

### Completeness guarantee for leftovers

Every source block ends in at least one field, or in exactly one of: leftover, template text, dismissed by a named reviewer. The tool checks that the counts add up and refuses to export otherwise. This is plain code and does not depend on AI.

Two limits that follow from arbitrary input:

- **The guarantee covers only what was read.** Scanned pages, diagrams, embedded files, hidden sheets and protected files go to a separate *not read* list that a person must clear (open it, transcribe it, or mark it irrelevant). Fields are not called "missing" without a warning while that list is open.
- **Long documents create many leftovers.** A 100-page security whitepaper would drown the list. Leftovers are grouped by section and can be dismissed a section at a time, with personal-data terms, locations, subcontractors and retention periods highlighted first. Dismissing is logged, so nothing disappears unseen.

## 4. Architecture

```
supplier pack (any formats) → generic reader → blocks + locations ─┐
                                   └→ "not read" list              │
                                                                   ↓
target definition → catalogue fields → search per field → proposals (rules, AI)
                                                                   ↓
                     assessment.json  ←→  review screen (person decides)
                                                                   ↓
         coverage / gaps / leftovers / questions   +   writer → target file
```

**Generic reader.** Word, Excel, text PDF and plain text first; PowerPoint, HTML and OCR in phase 5. Until then those files appear on the *not read* list. It recognises structure rather than templates: headings, question–answer pairs, two-column tables, checkbox groups, label–value cells. Its confidence is kept, and the original location can always be opened. OCR runs locally and its output is marked as such.

**Search without AI.** Each catalogue field carries Finnish and English terms, synonyms and article numbers. A local text search ranks passages per field. This makes manual assignment practical for documents where AI is not permitted: the reviewer picks from a ranked list instead of reading from page 1.

**Optional source profiles.** If one format does recur, a small profile (question → catalogue field) raises accuracy. Profiles are an accelerator and never a requirement.

**Catalogue (hub).** About 100–130 small fields with stable IDs, e.g. `retention.period`, `rights.access.delivery`. Each has Finnish and English labels, a GDPR article and a description of what a sufficient answer contains. Relations to template fields are `exact`, `broader`, `narrower` or `partial`. For example, i2X combines access and portability, which TVA separates, so one source passage feeds several targets and is flagged for splitting.

**Why EDPB as the base.** The EDPB template went to consultation from 14 April to 9 June 2026. Once it is finalised, national authorities are to adopt it as their only template or as a "meta-template" with which national templates are compatible [source]. The TVA file's download address suggests it was uploaded in December 2021, so it may well be replaced [judgement]. I found no final EDPB version, and the Finnish DPA's page does not mention one. The hub must therefore be versioned.

**Target definitions** are data files (YAML), one per target template version. They hold field locations, catalogue links, the guidance question, the reference column, capacity, reserved fields and the blank fingerprint. A *target* file that does not match its known version is refused with an explanation. Sources are never refused for their format.

**Suggested technology:** Python; `python-docx`, `openpyxl` and a PDF text library for *reading*; direct XML editing for *writing*; a local web page for review. The state is one JSON file, which is easy to diff and archive. No database in the first version.

### Where AI is used, and how it is limited

| Task | Method |
|---|---|
| Finding candidate passages | Local search by field. No AI needed |
| Format with a source profile | Rules. No AI needed |
| Supplier's own free-form document | AI proposes, person confirms; manual assignment without AI |
| Free text → catalogue fields | AI proposes, person confirms |
| Is the answer sufficient? | AI compares with the field's criteria and lists what is missing |
| Summaries, fi↔en translation | AI drafts, marked as draft |
| Legal conclusions, risk scores, approval, DPO opinion | **Never AI** |

- Every proposal must quote the source. Code checks that the quote exists word for word at that location, and unverified proposals are dropped. This proves the quote is real, not that it is relevant, so people still review.
- Abstaining is a valid answer and is shown as such.
- Source documents are untrusted data: text inside them must not be able to instruct the AI.
- The rules-only mode must be useful by itself, so the tool works where AI is not allowed. Without AI, it offers ranked passages and manual assignment, which is slower and will miss differently worded content.

### Data protection of the tool itself

- DPIAs contain names, system architecture and security weaknesses, and often confidential supplier information. Processing is local by default.
- AI use follows the permission of each source document (below). The service itself must be approved by the controller, with agreed retention and no training on the content.
- The HUS file is filled in and carries author names and tracked-change metadata. Do not use it as test data or share it before that is cleared. Use a synthetic copy.
- Check licences before distributing templates with the tool, particularly the commercial GDPR toolkit files and the internal-review i2X draft.

### AI permission per source document

An approved AI service is the normal route, but a supplier's terms may restrict it. Permission therefore belongs to each document, not to the tool.

| Permission | Meaning | What the tool does |
|---|---|---|
| **Allowed** | Terms checked, no restriction | Full AI proposals with the approved service |
| **Restricted** | Allowed with conditions (e.g. a named service, EU only, local model only) | Uses only routes that meet the conditions, otherwise rules only |
| **Prohibited** | Terms forbid it | Rules and manual assignment only |
| **Not checked** (starting value) | Nobody has looked | Same as prohibited until a person decides |

- Recorded with each decision: who decided, when, and on which clause or agreement. AI may not decide this, since reading the terms with AI may itself be what they forbid.
- A standing decision per supplier or framework agreement can prefill new documents, so the check is not repeated for every file.
- **Permission follows the content.** Quotes, summaries and reviewer-edited text keep their source's permission. A task combining several documents (e.g. the contradiction check) follows the strictest one, or leaves out restricted content and says so in the result.
- File names and metadata of a restricted document are not sent either.
- All AI calls go through one gateway in the code, which refuses content lacking permission and logs what was sent where. The log stores block IDs and hashes, not the text.
- The report shows which fields were reviewed without AI, so that "no proposal" is not read as "nothing found".
- Changing to a stricter permission stops further use, but cannot recall what was already sent. The log shows what that was.
- Further option: a locally run model for restricted documents. It is useful only where terms limit *external* processing rather than AI in general. Suppliers can also be asked for permission, ideally as a standard term in procurement.

## 5. Work plan

Effort figures are rough guesses for one developer, excluding expert review.

| Phase | Content | Done when | Effort |
|---|---|---|---|
| 0. Decide | Answer section 8; make a synthetic **mixed pack** of 4–5 documents; hand-map it → TVA; assign owner types | A reference answer exists that an expert agrees with | 3–4 d |
| 1. Safe writing | TVA definition; XML writer; blank fingerprint | A filled TVA opens in Excel with tabs, chart and formulas intact | 2–3 d |
| 2. Read anything, lose nothing | Generic reader (Word, Excel, text PDF); *not read* list; leftover accounting | Every block and unreadable item in the mixed pack is accounted for | 5–7 d |
| 3. Assisted manual mapping | Catalogue v0 with owner types; search per field; review screen; reports; supplier questions; reference mode | An expert completes the case without AI or the developer | 7–10 d |
| 4. AI proposals | Permission gateway and log first; then matching, sufficiency, quote check, abstaining | Beats phase 3 on the measures below; a mixed pack with one prohibited document leaks nothing | 4–6 d |
| 5. Robustness | **Unseen formats**, PowerPoint, HTML, OCR, source profiles where a format recurs | Measures hold on documents not used in development | 4–6 d |
| 6. More targets and upkeep | TVA successor or EDPB final; document diff; re-review of changed fields; THL 3h links | New target needs a definition, not code | later |

**Two checkpoints.** After phase 3: stop or rethink if the reports do not help an expert find gaps that they miss by hand, even if it is not yet faster. After phase 4: stop or narrow if an expert is still not faster overall.

**Mixed pack (synthetic):** a Digi-HTA form, a DPIA in i2X form, a free-form security whitepaper (PDF, English), an Excel list of subcontractors, and a slide deck with a data-flow diagram. The documents disagree on purpose, e.g. on retention. A second pack in other formats is kept unseen until phase 5.

### Measures

- **Lost content: zero** source blocks unaccounted for.
- **False "documented": the most harmful error.** Track separately and keep close to zero, even at the cost of more "partial".
- Share of relevant passages found per field (recall), **reported separately for seen and unseen formats**.
- Share of proposals accepted unchanged; precision and recall against the hand-mapped case.
- Expert time per document, with and without the tool.
- **Controller-only fields filled from supplier text: zero.**
- **Content sent to AI without permission: zero**, including through quotes, summaries and multi-document tasks.
- Must-pass traps: a supplier's legal basis offered as the controller's, boilerplate left in, a bare "N/A", a contradiction, a missing retention period, more than 60 risks, an instruction to the AI hidden in the text.

## 6. Viability

**Strong points.** Overlap between full DPIA forms is large, because Article 35(7) sets the same core content. Finding gaps and leftovers is tedious and well suited to software. The result can be checked against its source.

**Weak points.**
- *Accuracy varies with input.* With no dominant format, quality cannot be promised per document. It must be measured on unseen formats, and "nothing found" will sometimes be wrong.
- *Maintenance.* Each target version needs a definition. Sources do not, which is the main benefit of reading generically.
- *Looking finished.* A fully populated form can hide a shallow assessment. Coverage percentages encourage this, so I would show counts by status instead of one score.
- *Context does not transfer.* Another organisation's DPIA describes its own role, legal basis and environment. A supplier's text moved into a controller's DPIA can be wrong while reading well. Legal basis, necessity and proportionality should default to "reassess" when the controller changes.
- *The screening and requirement files transfer little.* HUS, THL 3h and DOC 2.4 are not alternative DPIA forms.
- *Standardisation.* If national templates converge on EDPB, demand for pure conversion shrinks. Gap analysis, reuse and upkeep keep their value.

**Conclusion.** I would build it, narrowly, and position it as *coverage and traceability* rather than *conversion*.

## 7. Other ways software could help

| Idea | Value | Effort | Comment |
|---|---|---|---|
| **A. Reference document / cross-walk** with no transfer | High | Low | Your second option. Phases 1–3 deliver it. Best starting point |
| **B. Assess a DPIA against the catalogue**, no target template | High | Low | Same engine: "what is missing here?" |
| **C. One master record, many outputs** | Highest long term | High | Structured facts filled once, all forms generated. Where the hub leads if people accept a new way of working |
| **D. Change monitoring** | High | Medium | DPIAs go stale. Show which fields a new version, processor or data type affects |
| **E. Supplier pack → controller DPIA** | High | Medium | Extract facts from supplier documents, such as Digi-HTA answers; leave the judgement to the controller |
| **F. Interview assistant** | Medium | Low | Turn gaps into questions per role: supplier, IT, DPO, clinical owner |
| **G. Contradiction check across documents** | Medium–high | Medium | Retention or processors differing between DPIA, agreement and privacy notice |
| **H. Risk and measure library** | Medium | Medium | Useful prompts, but encourages copy-paste risks |
| **I. Screening assistant** | Medium | Low | HUS form or EDPB criteria. Person decides |
| **J. Extend CNIL's PIA tool** | Uncertain | Medium | Open source (GPL-3.0), JSON import/export, custom questionnaire structures [source]. Alternative to a review screen of our own; I found nothing about arbitrary Word/Excel forms. Evaluate for half a day in phase 0, before building the review screen |
| **K. Claude skill instead of an app** | Medium–high | Low | Suits mixed formats and is the quickest trial. Weaker guarantees unless the counting and quote checks run as code |
| **L. Structured intake form for suppliers** | High where accepted | Low | One short form generated from the catalogue, sent with the tender. Reduces variety at the source; suppliers may answer "see attachment", so it complements reading |

**Recommendation:** A + B + E + L form the core, with F as the natural output (questions back to the supplier). Transfer is the next layer, then D and G. Keep C as the direction, without committing to it now.

## 8. Questions to settle

1. **Main user: decided.** The controller, receiving supplier material.
2. **AI policy: decided.** Approved AI by default, limited per document. Still open: which service is approved, and who checks supplier terms (procurement, legal or the DPO)?
3. **EDPB-based hub** or TVA as the hub? *Recommendation: EDPB.*
4. **Input: decided.** Any format, none dominant. Still open: can a few real supplier packs be used (or rewritten as synthetic copies), so that the test packs reflect reality?
5. **Default mode:** reference, copy or summary? *Recommendation: reference, plus a short summary written or accepted by the controller, so that the DPIA can be read on its own.*
6. **References:** the controller holds the supplier's files, so references work if the cited version is archived (the tool records its hash). Can everyone who reads or approves the DPIA open that archive? Do supplier confidentiality terms limit copying, or sharing with an authority or the public?
7. **Language:** i2X is English, TVA Finnish. Keep the source language, or draft translations? *Recommendation: keep the source, offer marked drafts.*
8. **Is the HUS file real or an example?** It decides how it may be used.
9. **Form of the tool:** command line plus local web page, or a Claude skill first?

## Sources

- EDPB, Template for DPIA, public consultation: https://www.edpb.europa.eu/public-consultations/template-for-data-protection-impact-assessment_en
- Finnish DPA, vaikutustenarviointi: https://tietosuoja.fi/vaikutustenarviointi
- CNIL PIA tool: https://github.com/LINCnil/pia

Not verified: whether a final EDPB template has been published elsewhere; whether the XML-edited workbook opens cleanly in Excel (checked with openpyxl only); the legal references and the gap table, which are a first pass by software and not legal advice.

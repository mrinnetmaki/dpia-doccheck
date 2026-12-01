# DPIA records: plan for discussion

Status: draft 10, 2026-12-01. First slice of the record, checks, EDPB Word output and web page built (`dpia/README.md`) with a fictional product. Phase 0 dry-run once (not a result). Section structure now checked against the official EDPB file. Nothing is implemented. Replaces the transfer-tool plan (drafts 1–4, see git history).

Labels: **[checked]** = tested or read in the files of `06_työtiedostot`. **[source]** = from a cited page. **[judgement]** = opinion. Effort figures are guesses and exclude expert review.

## 1. Goal and decisions

**Goal.** Keep the controller's own DPIA documentation always in EDPB form, so that the DPIA of any product is easy to explore and to explain to others.

| Topic | Decision | Status |
|---|---|---|
| Main user | Controller, receiving supplier material | Decided (draft 2) |
| AI | Approved AI by default, limited per document by supplier terms | Decided (draft 3) |
| Input | Any format; the templates in the folder are examples | Decided (draft 4) |
| Master template | EDPB DPIA template | Decided (draft 5) |
| Master form | Structured records; Word and Excel are generated | **Proposed** |
| Tool | AI skill + scripts + read-only web page; no custom application yet | **Proposed** |

TVA changes from primary target to one generated output.

## 2. Why this and not a custom application

- With any input format, AI does the hard part (finding and matching content) in every alternative. A custom reader would add little.
- AI on demand is weak in five places, and small scripts cover them: exact quotes, proof that nothing was skipped, safe Excel writing, consistent results over time, and an audit trail.
- What lasts is the **record**. Exploring, comparing and explaining products all depend on it, whichever tool or AI service is used.
- An application estimated at 25–36 days would need roughly 50–70 DPIAs to pay back, if it saved half a day each over this lighter version.

**Alternatives kept in view**

| Alternative | When it is better |
|---|---|
| EDPB Word files and AI on demand only | Few products, no need to compare or track changes. Cheapest; the baseline in section 8 |
| CNIL PIA tool (GPL-3.0, JSON import/export, custom structures [source]) | If it can hold the linked tables of section 3. Not checked |
| Commercial privacy software | Enforced approvals and access rights, many editors. Not surveyed |
| Custom application | Section 10 |

## 3. The record

The EDPB template is a small database laid out as a document. Its tables refer to each other [checked in the official file]:

```
purpose (1.1.b) ──── legal basis (2.1.a)
   │
data item (1.1.a) ── special category ground (2.1.b)
   │             └── need, recipients, retention (2.2.a) ── quality (2.2.b)
phase (1.2) ──────── means and assets (1.3)
threat (3.1, 4.1.a) ─ inherent risk (4.1.c) ─ measure (4.2.a) ─ residual risk (4.2.b) ─ plan (4.2.c)
```

In Word these links break unnoticed. As data they can be checked.

### Contents

- **Product record:** one folder per product, as readable text files. Each item has a permanent ID.
- **Organisation record:** shared content such as rights procedures, breach process, DPO and common processors. A product refers to a given version and must **confirm that it applies**. A changed shared item reopens the confirmation, so shared text cannot silently hide product differences.
- **Extensions:** Finnish or TVA points without a dedicated EDPB field, such as grounds for processing personal identity codes. Marked as extensions, so that the EDPB part stays pure.
- **Source register:** each source document's hash, version, date, archive location and AI permission.

### Properties of every item

| Property | Values |
|---|---|
| Status | Documented, partial, referenced only, contradictory, not applicable (with reason), missing, reserved for a person |
| Owner type | Supplier fact, joint, controller only |
| Support | Stated only, evidence attached, verified by the controller |
| Origin | Source document and location, or the person who wrote it |
| Confidentiality | Public, internal, restricted |
| Review | Draft, reviewed by whom and when |

Rules that follow:

- "Missing" means *not found*, never *not done*. "Documented" never means *compliant*.
- A bare "N/A" is not a reason. It counts as missing.
- Purpose, legal basis, necessity, proportionality, risk scores and approval are **controller only** and never filled from supplier text.
- A supplier statement is a claim. Only a person marks it verified.
- The supplier's version, modules and hosting must match what is being used.

### THL forms as sources

Some products have their information in these [checked in the blank forms]. They are sources, not master formats.

| Form | Whose | What it gives the record | Caution |
|---|---|---|---|
| Järjestelmälomake (määräys 5/2024 liite 4, v32) | Supplier | Product, version, intended use, class, risk level, Kanta connections (basic sheet, about 35 rows); about 480 ID-coded requirements (191 functions, 130 data contents, 66 security, 97 digital service) | Answers are **codes**, not text: X met, M changed, U through another system, es not applicable, empty not met. M, U and es require an explanation; U may reveal another processor |
| Profile 3h (liite 3h) | THL | Which requirements apply to a profile | A requirement is not evidence that it is met |
| Riskiarviotyökalu (2024, v09) | Supplier | System risk level: points 8.3–35.5, limit 22.0 | Measures system risk, **not** risk to data subjects. Never carried to DPIA scores |
| Tietoturvasuunnitelma (määräys 3/2024 liite 1) | **Our own organisation** | Training, access management, incidents, continuity, environments | Belongs in the organisation record; product-specific parts need confirming |

Design consequences:

- **A quote check is meaningless for a cell that contains "X".** Evidence must be able to point to a cell (sheet, requirement ID, column) and carry the requirement's title, its form version and the code's meaning. The check then compares the cell.
- **Empty is an answer** in the system form: the requirement is not implemented. In other documents empty means unknown. The form's own legend must be applied.
- These forms have stable IDs, so a **source profile** (requirement ID → EDPB field) is worthwhile here, unlike for free-form documents. Draft it with AI, review by an expert, then read it by code. The versions differ (3h is based on classification version 293, the system form on 403), so the profile must state its version.
- A requirement met supports security or rights fields as "stated" or, where an external assessment exists, "evidence attached". It never settles them alone.

### Version of the EDPB template

The consultation ran 14 April – 9 June 2026. After finalisation, authorities are to adopt the template as their only one or as a "meta-template" that national ones are compatible with [source]. I found no final version. So: build from the **official file**, record the template version in each record, and expect one migration.

Base file: `edpb_dpia_template_2026_v1_en.docx`, version 1.0, adopted 10 March 2026 for consultation. 124 825 bytes, SHA-256 `dd63eb8ef24db25639961a50e320e6c5fe674114d1478efce8f84be0ea269720`. Not tracked in git.

Checked in the official file:

- Sections 0–6 and their numbering are the same as in i2X. A paragraph comparison found **no substantive field missing from i2X**. The only differences are front matter, fill-in lines, and "Optionally, justify the decision made", which i2X reworded to "Additional justifications".
- i2X adds about 170 paragraphs of hints and suggested text. A filled i2X document therefore fits the record directly, once unchanged suggested text has been recognised.
- **Data subject categories have no column of their own.** They are in free text (1.1.a "Explanation", 1.1.d "Context"). The record should make them separate items, because exploring and TVA both need them.
- **Retention is per data item and recipients are per data item** (2.2.a), but processors are a separate list (0.2) with no link. The record adds that link.
- **Rights are combined** (access with portability, rectification with erasure, objection with restriction). The record keeps them separate and combines them in the Word output, since TVA asks for them separately.
- **No field** for personal identity codes or AI. Criminal-offence data appears only in the reasons for doing the DPIA, with no field for its legal ground. These become extensions.
- There are three lists of risks or threats (3.1 for the design working as intended, 4.1.a for abnormal events, 4.1.c for the assessment), and 4.1.c is to include the scenarios from the other two. One linked risk item with a "normal / abnormal" mark avoids writing them twice.
- The decision has four parts: rejected, consultation, approved, conditionally approved. It refers to a section 6.2 that does not exist in v1.
- Checkboxes are not form controls, so the Word writer has to handle them as text. No macros, comments or protection.

## 4. Components

| Part | Role | Who or what does it |
|---|---|---|
| Records | Single source of truth, with version history | Files in git |
| **AI skill** | Reads sources, proposes items, interviews people, drafts explanations, answers questions | AI proposes, person decides |
| **Scripts** | Link and completeness checks, quote check, passage accounting, version comparison, output | Plain code |
| **Web page** | Browse and filter products, read-only | Generated |

### Skill tasks

1. **Take in material:** propose items from supplier documents, with exact quotes.
2. **Interview:** turn gaps into questions for the supplier, IT, the process owner or the DPO.
3. **Update:** given a new supplier version, propose only the changed items.
4. **Answer:** reply to questions from the records, citing item IDs, or say "not documented".
5. **Explain:** draft a version for an audience.

### Checks done by code

- Every purpose has a legal basis. Every special-category item has an Article 9 ground. Every data item has retention and recipients. Every phase has means.
- Every high inherent risk has a measure, and every measure leads to a residual risk.
- Every quote exists word for word at the stated place. This proves that it is real, not that it is relevant.
- Every passage read from a source is used, left over, or dismissed by a named person. Unreadable parts (scans, diagrams, embedded files, hidden sheets) are on a *not read* list that a person clears.
- A record with failing checks can be exported only as a marked draft.

### Never done by AI

Legal conclusions, risk scores, DPO opinion, approval, deciding AI permission, marking evidence as verified.

## 5. Exploring

| Question | Answered by |
|---|---|
| Which products transfer data outside the EEA? Which use processor X? | Filter (exact) |
| Which approved DPIAs rest only on supplier statements? | Filter (exact) |
| What changed since approval? What reopens if the processor changes? | Comparison and links (exact) |
| Which retention periods differ from our policy? | AI proposes, person checks |
| Why is this processing considered proportionate? | AI answers, citing items |

Exact questions go to code, open questions to AI. Answers built on unreviewed items say so.

## 6. Explaining

One record, several generated versions:

| Audience | Content |
|---|---|
| DPO, authority | Full EDPB document |
| Management | One page: purpose, main risks, decisions needed |
| IT and security | Phases, assets, measures, status |
| Staff | What is processed, what to do and avoid |
| Data subjects, public | Plain-language summary |
| Parties asking for TVA | TVA workbook |

- Confidentiality marks filter items by code **before** AI drafts anything for a wider audience.
- A person approves everything that leaves the organisation.
- An approved version is frozen as a file with its record version and the approver.

### TVA output

- 64 of the 77 narrative fields have a "Viittaus dokumentaatioon muualla" column, so a short answer plus an EDPB item ID fits well. [checked]
- EDPB has no counterpart for the threat matrix (8 stages × 8 principles); a person fills it in.
- Risk scores carry over only if the method section (4.1.b) adopts the TVA 4 × 4 scale. Otherwise a person scores again. TVA holds 60 risks; more are reported, not cut. [checked]
- DPO advice and data subjects' views have no dedicated TVA field and appear on a *no place in target* list.
- Saving the workbook with openpyxl lost all 133 shapes and three images. Editing only the target cells' XML changed one part and kept the rest byte-identical. Not yet opened in Excel. [checked]

## 7. Data protection and AI permission

- Each source document is **allowed**, **restricted** (with conditions), **prohibited** or **not checked**. Not checked is the starting value and is treated as prohibited. A standing decision per supplier can prefill it.
- A person records who decided, when and on which clause.
- **Permission follows the content** into quotes, record items and generated text. Cross-product questions leave restricted items out and say so.
- The skill gets its content through a script that filters by permission and logs item IDs. A skill cannot fully enforce this if the AI can open the files itself, so prohibited sources are stored **outside the folder the AI can reach**. If this is not strong enough, it is a reason for section 10.
- Text in sources is data and must not instruct the AI.
- Records describe security weaknesses. Git keeps everything, including deleted text, so access, remote hosting and retention of the repository need a decision before real content goes in. Keep records of real products in a repository separate from the tool.
- The HUS file is filled in and carries author names; do not use it as test data before clearing it.

## 8. Work plan

| Phase | Content | Done when | Effort |
|---|---|---|---|
| 0. Compare | One synthetic product with a mixed supplier pack and an expert's answer key. Compare **A** AI with a simple prompt, **B** AI with a draft field list and sufficiency criteria, **C** by hand | We know what structure adds over A | 2–4 d |
| 1. Record | Structure and checks from the official EDPB file; extensions; organisation record | The synthetic product fits, with no forced fields | 3–4 d |
| 2. Skill and Word | Intake, interview, quote and passage checks; EDPB Word output | A DPIA expert completes the case without the developer | 3–5 d |
| 3. Second product | A quite different product, unseen formats, shared content | Structure holds; shared content needs little change | 2–3 d |
| 4. Explore and explain | Web page, filters, comparison, audience versions | Three people from different audiences find answers unaided | 3–4 d |
| 5. TVA | TVA definition and safe writer | Opens in Excel with tabs, chart and formulas intact | 2–3 d |
| 6. Upkeep | Supplier version updates; migration to the final EDPB version | Only affected items reopen | later |

Phases 0–5: roughly 15–23 days. Useful from phase 2.

**Dry run (not a result):** both AI arms passed all 17 traps, so the first pack is too easy to separate them. This weakly supports the light option for *finding* problems. It says nothing about keeping, comparing or exporting records. A harder pack, with THL forms, is needed before deciding.

**First slice (phase 1 and part of 2), done early to test the record idea:** 101 items, 195 source passages all accounted for, no errors, 194 open points. Word output fills all 35 tables, and the template's text is kept apart from the adoption details. Findings:

- The linked structure fits the template. Items the template does not hold (data subject categories, extensions) go to annexes.
- Open points are many and repetitive (55 are "not reviewed"). A person needs them **grouped by who should act**, not as a list.
- The web page groups open points by supplier, process owner, DPO, IT and reviewer, one row per item. The process owner's list is still the longest (59 items); most are decisions only they can make.
- Links show what prose hides, e.g. a processor with production access that is linked to no data.
- Writing the record by hand or by AI in YAML works; **editing by non-technical people is still untested** and remains the main risk.
- Position-based accounting caught risk scores that a simpler text search missed. Headers, footers and comments of sources are still not read.
- The official file carries the EDPB logo, "Adopted" and a signature. A filled copy must not, and the export removes them.

**Stop or change course**

- After phase 0: if A is about as good as B, keep EDPB Word files and a good prompt, unless exploring across products justifies records by itself.
- After phase 3: if people avoid editing through the skill, reconsider the editing method (section 9) before building more.

**Measures:** lost content zero; controller-only fields filled from supplier text zero; content sent to AI without permission zero; false "documented" close to zero; missed gaps and expert time against A and C; answers in section 5 checked against a key, including ones where "not documented" is right.

**Test traps:** left-in template text, bare "N/A", contradictory retention, ticked box with a doubting note, "described elsewhere" with no reference, supplier's legal basis offered as ours, diagram-only content, hidden instruction to the AI, restricted item in a public summary.

## 9. Risks

| Risk | Response |
|---|---|
| **Editing is the weak point:** non-technical people do not edit text files, and Word edits do not reliably flow back | Edit through the skill; use Word for comments and approval. Test in phase 2 |
| A complete-looking record hides shallow assessment | Show counts by status, not one score; expert reviews controller-only items |
| Shared text hides product differences | Confirmation per product and version |
| AI answers sound certain | Cite items; exact questions go to code; "not documented" is a normal answer |
| EDPB template changes | Versioned structure; one planned migration |
| A national requirement beyond EDPB appears | Extensions |
| Records go stale | Review dates; supplier version changes reopen items |
| One person understands the tool | Plain files, generated Word copy always readable without the tool |

## 10. When to build an application

When at least one of these is real: several people edit at once; access differs by product or section; approvals must be enforced by software; AI permission must be technically enforced; or editing through the skill is rejected in use. The records would be its data, so the work so far is kept. Check commercial tools and CNIL's first.

## 11. Open questions

1. How many products, and how many people write or read DPIAs?
2. Which AI service is approved, and can it run skills, scripts and read files? If it is chat only, people run the scripts themselves.
3. Who checks supplier terms: procurement, legal or the DPO?
4. Where may records live, and who may see them?
5. Working language of records: Finnish, English or both? *Proposal: one language per record, generated translations marked as drafts.*
6. Adopt the 4 × 4 risk scale? *Proposal: yes, if TVA output matters.*
7. Who approves, and is a signed Word or PDF enough?
8. Are there one or two products whose material may be used, or rewritten, for tests?
9. Must AI Act and fundamental rights assessment be covered? i2X announces them, but they are mostly unwritten. *Proposal: later, as an extension.*

## Sources

- EDPB, Template for DPIA, public consultation: https://www.edpb.europa.eu/public-consultations/template-for-data-protection-impact-assessment_en
- EDPB template file, downloaded 2026-12-01: https://www.edpb.europa.eu/system/files/2026-05/edpb_dpia_template_2026_v1_en.docx
- Finnish DPA, vaikutustenarviointi (TVA workbook): https://tietosuoja.fi/vaikutustenarviointi
- CNIL PIA tool: https://github.com/LINCnil/pia

Not verified: whether a final version exists elsewhere; the XML-edited workbook in Excel; CNIL's support for linked tables. Legal references and field comparisons are a first pass, not legal advice. Analysis of the individual example files is in draft 4, in git history.

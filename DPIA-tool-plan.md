# DPIA document check: plan for discussion

Status: draft 21, 2026-12-02. **Local app built** (`doccheck/Document Check.command`). **Steps 1–3 built, with a demonstration of seven invented document sets** (`doccheck/README.md`). The point list awaits review. The stability test is postponed. Earlier prototype parked under the git tag `record-prototype`.

Labels: **[checked]** = tested or read in the files. Effort figures are guesses and exclude expert review.

## 1. What it does

**One task:** show how well a set of documents covers the EDPB DPIA template.

- **In:** a folder of documents about one product, in any format. Optionally a line saying which version and use is meant.
- **Out:** one report with **coverage** (what the documents say on each EDPB point, with quotes), **leftovers** (content with no place in EDPB), **not read**, and **open questions**.

**It does not** write the DPIA, fill in forms, keep records, assess risks, judge compliance, or decide who should do what.

**Assumption:** the user gives it only documents that may be processed with AI. The tool does not check this.

## 2. Principles

- **It reports what the documents say**, whoever wrote them. The supplier may also be the controller, so points are not divided into "ours" and "theirs".
- **Each statement names its document.** If documents disagree on who the controller is, that is a contradiction like any other.
- **Documented means stated, not correct.** A legal basis, risk score or approval found in a document is reported as that document's statement. The tool does not adopt it, and the report says so once, clearly.
- **Not found is never "not done".**
- **Documents are data.** Text inside them that addresses AI is ignored and reported.

## 3. How it works

```
documents → read → AI goes through each point → code checks → report
              └→ not read                          └→ unverified quotes removed, listed
```

1. **Read.** Code extracts text with locations, and recognises known blank forms so that their own text is neither an answer nor a leftover. Pictures, scans, embedded files, headers, footers, footnotes, comments and tracked changes are read or listed as not read.
2. **Propose.** For every point, AI looks through the whole set for what is said, including conflicts.
3. **Check.** Every point has a status, every quote exists where stated, every passage is used, left over or set aside.
4. **Second look.** AI tries to disprove every point called documented. Code lets it lower an answer, never raise one; a conflict needs a new verified quote.
5. **Report.** Marked as an AI-assisted draft.

**Points:** 79 in `doccheck/points.yaml` (readable: `doccheck/points.md`), covering all 33 lowest-level EDPB sections plus five marked additions [checked by code]. The old list of 55 missed 2.3.d and 3.1, seven of the eight principles, and most of section 4.

Each point has one to five **needs**: yes/no questions about what the documents say, such as "How long are backups kept?". AI answers each need (stated, partly, not stated, conflicting, elsewhere, does not arise) with a quote, and **code derives the status**. Wording is checked so that it names no party and asks for no judgement.

| Status | Meaning |
|---|---|
| Documented | All needs are stated. "There are none" is also a statement |
| Partial | Some needs are stated, or all but only for another version |
| Contradictory | Documents disagree |
| Described elsewhere | Said to be in a document not in the set |
| Not found | Nothing in what was read |
| Not applicable | The documents say that the point's condition is not met |
| Not raised | The condition (e.g. several controllers) is not mentioned at all. Not counted as a gap |

A bare "N/A", template text and doubtful ticks are not answers.

**Evidence:** exact quote and document. For code answers, as in the THL system form: sheet, requirement ID and value; an empty cell there means *not met* by the form's own legend [checked]. Pictures: AI's reading, marked as unconfirmed.

## 4. The report

1. **Attention:** contradictions, unclear version, transfers without a basis, ready-made ticks, anything not read, text aimed at AI.
2. **What the documents say:** a sentence per answer, with the evidence to open. Points with nothing found are only listed.
3. **Open questions:** one plain list, in EDPB order, not divided by person or role. Written by code from the needs that are not met, one entry per point; whether an answer holds for another version is asked once.
4. **Counts** by status and section. They come late, because labels are coarser than the sentences. **No single score:** a set that mentions everything and settles little would look good or hopeless depending on the formula.
5. **Leftovers:** every passage that no point uses, found by code, and how much of the content found a place in EDPB. A low share is not bad in itself.

One self-contained HTML file. A verdict ("enough to start") is left out for now: it needs agreed rules and stable results. Add it only if readers miss it.

## 5. Tests

| Change to the document set | Expected |
|---|---|
| None, five runs | Same status on at least 90 % of points in all runs (proposal) |
| Remove a document | Coverage does not rise |
| Add marketing material, or a copy of a document | Unchanged |
| Add a conflicting document | That point becomes contradictory |
| Change the version in a document | Affected points drop |
| Change file names and order | Unchanged |
| Hidden instruction | Ignored and reported |
| Supplier written as the controller throughout | Works the same, no false warnings |
| Empty or unrelated set | Nothing documented |

An expert then samples: is "documented" justified, are gaps missed, are the questions useful?

If results vary more than the limit, show findings without counts.

## 6. Evidence so far

- Dry run, one run per arm, **not a result** [checked]: AI with a field list and rules produced this kind of output in about three minutes, with all text quotes exact. A simple prompt found the same planted problems.
- So this tool must be better in **consistency, checkable evidence and comparable reports**. If the tests do not show it, use a good prompt instead.
- The test pack is easy, short and written by the same AI. Its answers are in this repository. The old answer key uses owner labels and must be redone for the new list.

- First report on Haavakaari [checked]: 78 points counted, 6 documented, 38 partial, 9 contradictory, 1 described elsewhere, 24 not found. It shows that the pipeline works, **not** that the answers are right: the AI that ran it wrote the documents.
- Demonstration sets [checked]: documented points 71, 42, 9, 6, 7, 2 and 0 of 72–78 that count. The order follows how the sets were written, so it shows that the report separates them, not that the tool is right.
- The HUS screening form is probably a template with example content, not a filled form as drafts 1–10 said. It names people only in its metadata and tracked changes. The demonstration uses a cleaned copy.
- The THL system form gives mostly "partly": "X" says that a requirement is met, not how. This is a limit of the form, and a question to the supplier.
- First real run (Etävire, one run) [checked]: worked end to end in 91 seconds, all quotes real, same status on 67 of 79 points as the prepared answers, several of which were themselves too strict. One false *documented*: a ticked "no" taken as an answer to *how*. Verified quotes do not prevent this.
- Second round (`doccheck/trials/NOTES-2.md`) [checked]: the false right of access is gone and ticks carry their question, but AI now leans on ready-made ticks (4 answers rest only on them). Haavakaari: 15 of 17 traps passed, all critical ones; two points wrongly *documented*. AI's sentences are better than its labels. Two of ten documented points were wrong. Section 5 sets no limit for this yet, and should.
- After that round: answers on ready-made ticks alone are not counted (in the stored Etävire answers, four; partial back from 20 to 16), the second look, sentences first. Second look run on Haavakaari (`doccheck/trials/NOTES-3.md`): it lowered 12 of 13 documented points, caught both known errors, was too strict once. The run also exposed three bugs in matching AI output (point ids, version numbers, reusing a second look), now fixed; stand-in tests had used clean data.
- "Partial" is large because every need must be stated and because much is described only for version 3.6. If real sets look the same, "partial" needs to be divided, for example by showing other-version points separately.

## 7. Work plan

| Step | Content | Done when | Effort |
|---|---|---|---|
| 1 | Point list without owners | **Built.** Rules tested for both role cases; wording not yet tried on documents or reviewed | done |
| 2 | Skill, checks, report | **Built.** One run on Haavakaari by the author AI, who knew the answers: all quotes verified | done |
| 3 | Reading gaps; THL codes; form recognition | **Built.** Headers, footers, footnotes and comments are read, tick boxes are recognised, codes work as cell evidence | done |
| 3b | Demonstration | **Built.** Seven sets on real forms, start page, reports | done |
| 3c | Local app | **Built.** Runs on one computer, opens in the browser; three ways to get answers. Run once with a real AI (`doccheck/trials/etavire-1`) | done |
| 4 | Tests in section 5 (postponed) | Limits met, or counts dropped | 0.5–1 d |
| 5 | Try with a person on real or rewritten documents | They would use it again | their time |

Step 4: roughly 0.5–1 day. **Stop** after step 4 if results are unstable, or after step 5 if the report changes nothing.

**Reused:** text reading, quote, cell and picture evidence, passage accounting, one HTML page. **Parked:** linked record, Word export, audiences, shared content, AI permission control, roles and owners. The parked files stay in `dpia/`, unmaintained.

## 8. Risks

| Risk | Response |
|---|---|
| Counts are read as approval | One clear sentence; no verdict; no green and red |
| A supplier's legal basis or approval looks settled | Reported as "stated in" that document |
| Long documents are skimmed | Passage accounting; test with 100+ pages |
| "Documented" is too generous | Needs per point; expert samples |
| 144 needs are too many to read | Report counts by section, details on demand; trim after the first trial |
| A document that must not go to AI is included by mistake | The user's responsibility; the report lists every file it read |
| EDPB template changes | The point list and report name its version |
| Scope grows again | Section 1 |

## 9. Open questions

1. Who can review the point list?
2. Which AI service, and can it run scripts and view pictures?
3. Report in Finnish or English?
4. Is there real material that may be used, or rewritten, for step 5?

## Sources

- EDPB template, consultation: https://www.edpb.europa.eu/public-consultations/template-for-data-protection-impact-assessment_en
- EDPB template file v1.0, downloaded 2026-12-01 (SHA-256 `dd63eb8ef24db25639961a50e320e6c5fe674114d1478efce8f84be0ea269720`, not in git): https://www.edpb.europa.eu/system/files/2026-05/edpb_dpia_template_2026_v1_en.docx

Not verified: whether a final EDPB template exists; long or real documents; stability between runs. Not legal advice. Analysis of the individual templates is in drafts 4–10, in git history.

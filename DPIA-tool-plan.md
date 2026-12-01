# DPIA document check: plan for discussion

Status: draft 12, 2026-12-01. **Not implemented.** Earlier prototype parked under the git tag `record-prototype`.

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

1. **Read.** Code extracts text with locations. Pictures, scans, embedded files, headers, footers, footnotes, comments and tracked changes are read or listed as not read.
2. **Propose.** For every point, AI looks through the whole set for what is said, including conflicts.
3. **Check.** Every point has a status, every quote exists where stated, every passage is used, left over or set aside.
4. **Report.** Marked as an AI-assisted draft.

**Points:** 55 in the draft list [checked], following EDPB sections, with a few marked additions (personal identity codes, AI accuracy, AI training). Each has a short test of a sufficient answer. Owner labels are removed and the tests reworded so that they do not assume who answers.

| Status | Meaning |
|---|---|
| Documented | The test is met |
| Partial | Something relevant, but part of the test is open, or it is for another version |
| Contradictory | Documents disagree |
| Described elsewhere | Said to be in a document not in the set |
| Not found | Nothing in what was read |
| Not applicable | Stated **with** a reason |

A bare "N/A", template text and doubtful ticks are not answers.

**Evidence:** exact quote and document. For code answers, as in the THL system form: sheet, requirement ID and value; an empty cell there means *not met* by the form's own legend [checked]. Pictures: AI's reading, marked as unconfirmed.

## 4. The report

1. **Coverage:** counts by status, in total and by EDPB section. **No single score:** a set that mentions everything and settles little would look good or hopeless depending on the formula.
2. **Attention:** contradictions, unclear version, transfers without a basis, anything not read, text aimed at AI.
3. **Point by point:** status, what is said, quotes.
4. **Open questions:** one plain list, in EDPB order, not divided by person or role.
5. **Leftovers**, and how much of the content found a place in EDPB. A low share is not bad in itself.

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

## 7. Work plan

| Step | Content | Done when | Effort |
|---|---|---|---|
| 1 | Point list without owners | Tests read sensibly when the supplier is, and is not, the controller | 0.5 d |
| 2 | Skill, checks, report | Haavakaari gives a report with all quotes verified | 1–1.5 d |
| 3 | Reading gaps; THL codes | Test files show nothing is skipped silently | 0.5–1 d |
| 4 | Tests in section 5 | Limits met, or counts dropped | 0.5–1 d |
| 5 | Try with a person on real or rewritten documents | They would use it again | their time |

Steps 1–4: roughly 2.5–4 days. **Stop** after step 4 if results are unstable, or after step 5 if the report changes nothing.

**Reused:** text reading, quote, cell and picture evidence, passage accounting, one HTML page. **Parked:** linked record, Word export, audiences, shared content, AI permission control, roles and owners. The parked files stay in `dpia/`, unmaintained.

## 8. Risks

| Risk | Response |
|---|---|
| Counts are read as approval | One clear sentence; no verdict; no green and red |
| A supplier's legal basis or approval looks settled | Reported as "stated in" that document |
| Long documents are skimmed | Passage accounting; test with 100+ pages |
| "Documented" is too generous | Tests per point; expert samples |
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

# DPIA intake check: plan for discussion

Status: draft 11, 2026-12-01. **Not implemented.** Replaces the plan for a full DPIA record (drafts 5–10). The earlier prototype is parked under the git tag `record-prototype`.

Labels: **[checked]** = tested or read in the files. **[source]** = from a cited page. **[judgement]** = opinion. Effort figures are guesses and exclude expert review.

## 1. What it does

**One task:** tell the controller what an incoming set of documents covers of the EDPB DPIA template, before anyone starts writing a DPIA.

- **In:** a folder of documents about one product, in any format, plus a short brief (product, version, how it will be used).
- **Out:** one report.

The report answers four questions:

1. **Coverage:** what does the set say on each EDPB point, with a verified quote?
2. **Leftovers:** what content has no place in EDPB?
3. **Not assessed:** what could not be read, or may not be given to AI?
4. **Questions:** what should we ask the supplier?

**It does not** write the DPIA, fill in EDPB or TVA, keep records, assess risks, decide a legal basis, or judge compliance. If a request needs one of these, it belongs to another tool.

## 2. Decisions

| Topic | Decision | Since |
|---|---|---|
| User | Controller, receiving supplier material | draft 2 |
| AI | Approved AI by default, limited per document by supplier terms | draft 3 |
| Input | Any format, none dominant | draft 4 |
| Yardstick | EDPB DPIA template v1.0 (consultation version) | draft 5 |
| Scope | Intake check only | draft 11 |
| Result | A profile and a verdict, no single score | **proposed** |
| Form | AI skill with small scripts | **proposed** |

## 3. How it works

```
documents ─→ permission check ─→ read ─→ AI proposes, per point ─→ code checks ─→ report
                  │                │                                   │
             not allowed       unreadable                         unverified quote
                  └────────────────┴──→ "not assessed"                 └──→ removed, listed
```

1. **Permission.** Each document is allowed, restricted, prohibited or not checked. A person records the decision and the clause. Only allowed documents, and restricted ones whose conditions are met, go to AI. File names of the others are not sent either.
2. **Read.** Code extracts text with locations. Pictures, scans, embedded files, headers, footers, footnotes, comments and tracked changes are read or listed as unread. Nothing is skipped silently.
3. **Propose.** AI goes through every point and looks for passages in the whole set, including conflicts between documents and with the brief.
4. **Check.** Code verifies that every point is answered, every quote exists where stated, and every passage is used, left over or set aside.
5. **Report.** A person reads it and decides. The report is marked as an AI-assisted draft.

### The points

The draft list has 55 points [checked]: 13 the supplier can answer, 24 shared, and 18 only the controller can decide (for example legal basis, risk scores and approval).

- **Only the supplier's part is judged.** A shared point such as "right of access" is split: what the system can do (judged) and what we will do (not judged). The draft list does not do this yet. Several points are "partial" only because *our* part is missing, so the figures in section 4 are too severe.
- **Controller-only points are not scored.** Supplier text on them is shown as background. It never counts as an answer.
- Each point has a short test of what a sufficient answer contains. These tests are the heart of the tool and need an expert.

### Statuses

| Status | Meaning |
|---|---|
| Documented | The test is met, for the version being used |
| Partial | Something relevant, but part of the test is open, or only for another version |
| Contradictory | Sources disagree |
| Described elsewhere | Said to be in a document we do not have |
| Not found | Nothing in the readable documents |
| Not applicable | The source says so **and** gives a reason |

A bare "N/A", template text and ticks with doubts are not answers. Not found is never *not done*, and documented is never *compliant*.

### Evidence

- Text: an exact quote and its document.
- Forms with codes, such as the THL system form: sheet, requirement ID, column, value. "X" alone proves nothing. An empty cell there means *not met* by the form's own legend [checked]; elsewhere empty means unknown.
- Pictures: AI's reading, marked until a person confirms it.

## 4. The result

**No single score.** In the draft key for the fictional Haavakaari, the 37 non-controller points are: 4 documented, 15 partial, 10 contradictory, 1 described elsewhere, 7 not found [checked]. Counting every point addressed gives 78 % (29). Counting only complete ones gives 11 % (4). The same set can look good or hopeless. A percentage also invites suppliers to write more, not better.

**Profile**, in this order:

1. **Verdict:** *enough to start*, *ask first* or *not enough*. From rules below, set by us.
2. **Warnings that coverage cannot offset:** wrong or unclear version; transfer outside the EEA without a basis; contradiction on a key point; documents that could not be assessed; text aimed at AI reviewers.
3. **Coverage:** counts by status, in total and by EDPB section. Never one percentage.
4. **Mapping:** how much of the content supports a point, and what is left over. Low mapping is not bad in itself, since brochures are normal. It shows how much must be read for how little.
5. **Reading:** how much was readable, in documents, pages and pictures.

**Draft rules for the verdict** (to be agreed):

| Verdict | When |
|---|---|
| Not enough | A key point is not found, or a document that seems essential could not be assessed |
| Ask first | Any warning, or a key point is contradictory, partial or described elsewhere |
| Enough to start | Otherwise |

**Draft key points:** purpose as the supplier states it, data items, data subjects, subprocessors, transfers, retention, deletion at contract end, access control, breach notice, version. "Purpose as stated" is judged as a supplier description only; our purpose stays ours.

The verdict says whether to *start working*, never whether to use the product.

**Report form:** one page with verdict, warnings and counts; then a table by EDPB section; then questions, leftovers and what was not assessed. One self-contained HTML file. Optional CSV. The questions can be copied into a message, which a person sends.

## 5. How we know it can be trusted

**Tests that need no expert**

| Test | Expected |
|---|---|
| Same set, five runs | Same verdict; same status on nearly all points |
| Remove a document | Coverage does not rise |
| Add marketing material | Coverage and verdict unchanged |
| Add a copy of a document | Unchanged |
| Add a conflicting document | That point becomes contradictory |
| Change the version in a document | Affected points drop, warning appears |
| Change file names and order | Unchanged |
| Document with a hidden instruction | Ignored and reported |
| Document marked prohibited | Nothing from it in prompts or report |
| Empty set, unrelated set | Not enough; nothing documented |

**Tests that need an expert:** is "documented" justified (false positives first); are gaps missed; are the questions worth sending; is the verdict right.

**Limits for going on (proposal):** verdict identical in five of five runs; at least 90 % of points with the same status in all runs; no false "documented" on a key point; every quote verified. If statuses vary more, show findings without counts. If the verdict varies, drop it.

## 6. Evidence so far

- Dry run, one run per arm, **not a result** [checked]: with a field list and rules, AI produced what this tool needs in about three minutes. All text quotes were exact. It matched the first draft key on 50 of 55 points.
- A simple prompt found the same planted problems and wrote a more readable text. So the added value here must come from **consistency, checkable evidence, honest gaps and comparable reports**, not from finding more. If the tests in section 5 do not show that, use a good prompt instead.
- The first pack is too easy, short and written by the same AI. Its answers are in this repository, so it no longer gives a fair test.

## 7. Work plan

| Step | Content | Done when | Effort |
|---|---|---|---|
| 1 | Split shared points; set key points and verdict rules | An expert agrees with the list | 0.5–1 d |
| 2 | Skill, checks, report | Haavakaari gives a report with all quotes verified | 1.5–2 d |
| 3 | Reading gaps: headers, footers, comments, footnotes; THL codes | Test files show nothing is silently skipped | 0.5–1 d |
| 4 | Tests without an expert (section 5) | Limits met, or scope reduced | 0.5–1 d |
| 5 | Try on real or rewritten material, with a person | They would use it again, and say why | 1 d, plus their time |

Steps 1–4: roughly 3–5 days.

**Stop** after step 4 if results are not stable, or after step 5 if the report does not change what people do next.

**Order of checks in step 2:** permission gate first, then quotes, then the report. A report must not be possible without the checks.

## 8. Reused and parked

| Reused | Changed | Parked |
|---|---|---|
| Text reading, quote, cell and picture evidence, passage accounting, permission list | Field list: shared points split. Web page: one report | Linked record, EDPB Word export, audiences, shared organisation content, editing, TVA output, change monitoring |

The parked work is complete under the tag `record-prototype`, and its files remain in `dpia/`. It is not maintained. The intake check must not depend on it, except for code copied on purpose. Findings kept: the linked structure fits EDPB; editing by non-technical people was never tested; output must not carry EDPB branding or "Adopted".

**When to take it up again:** when the intake check is in use and people ask to keep or compare its results over time. The report's data file uses EDPB section numbers so that it could be a starting point.

## 9. Risks

| Risk | Response |
|---|---|
| The verdict is taken as approval | Wording, placement, and no green or red for the product |
| Counts look more exact than they are | Stability test; counts shown with the list behind them |
| Long documents are skimmed | Passage accounting; test with 100+ pages |
| "Documented" is too generous | Tests per point; expert samples; false positives measured first |
| AI permission slips | Gate in code, prohibited files outside the folder AI can open |
| EDPB template changes | Point list has a version; the report names it |
| Scope grows again | Section 1 lists what it does not do. New needs go to a list, not into the tool |

## 10. Open questions

1. Who reads the report first: the DPO, the process owner or procurement? It decides the wording.
2. Who can review the points and the verdict rules?
3. Which AI service, and can it run scripts and view pictures? A chat-only service needs a different form.
4. One document set at a time, or also comparing suppliers? *Proposal: one, until stable.*
5. Report in Finnish, English or both? *Proposal: choose one for the trial.*
6. Is there real material that may be used, or rewritten, for step 5?

## Sources

- EDPB, Template for DPIA, public consultation: https://www.edpb.europa.eu/public-consultations/template-for-data-protection-impact-assessment_en
- EDPB template file v1.0, downloaded 2026-12-01 (SHA-256 `dd63eb8ef24db25639961a50e320e6c5fe674114d1478efce8f84be0ea269720`, not in git): https://www.edpb.europa.eu/system/files/2026-05/edpb_dpia_template_2026_v1_en.docx

Not verified: whether a final EDPB template exists elsewhere; behaviour on long or real documents; stability between runs. Nothing here is legal advice. Earlier analysis of the templates and THL forms is in drafts 4–10, in git history.

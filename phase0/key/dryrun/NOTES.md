# Dry run, 2026-12-01 (scorer only)

**Not a result.** One run per arm. Same AI family as the author of the material,
which also did the scoring, knowing the arms. The arms ran on the same machine;
their command logs show no access outside their own folder and the allowed Python.

| | A simple | B structured |
|---|---|---|
| Traps passed | 17 / 17 | 17 / 17 |
| Critical failures | 0 | 0 |
| Field status as in the first key | not comparable (other format) | 50 / 55 |
| Too positive / invented facts found | 0 / 0 | 0 / 0 |
| Quotes | 1 paraphrase in quotation marks ("A DPIA has been made for the product"); no check in the arm | all text quotes exact; 14 read from pictures, need checking by eye |
| Leftovers | 3 / 3 | 3 / 3, plus titles and brief sentences as noise |
| Machine time | 141 s | 173 s |
| Output | 4 200 words, readable as is | JSON, needs rendering |

Invented facts were looked for by reading, not by a full check of every claim.

## Observations

- Both read hidden sheet, notes, pictures and hidden text. The AI here could run
  code and view images; a chat-only service may do much worse.
- A produced more useful judgement aids: prioritised questions, candidate risks,
  decisions for the controller. It also found contradictions the key lacked.
- B's benefit was form: fixed fields, checkable quotes, controller-only fields
  empty by rule. A also left them undecided, without being told to.
- A suggested legal points "for our lawyer/DPO" (e.g. 6(1)(e)). Decide whether
  that is wanted.

## Errors in our material, found by the arms, now fixed

- Key: processor role is contradictory (supplier DPIA names itself controller).
- Key: "fewer visits" is a benefit for 3.3, not a leftover.
- Pack: the supplier DPIA predated the template it follows (not a planned trap).
- Key inconsistent on answers that only cover 3.6; now at most partial.
- Files here are the results from *before* these fixes.

## Needed for a harder pack

Long documents (100+ pages), facts spread over several places, near-duplicates
with small differences, conflicts needing inference, ambiguous versions, several
products in one pack, and filled THL forms. Written by someone else.

# Phase 0: does structure beat a simple prompt?

Fictional product "Haavakaari" (wound follow-up), fictional controller. All
companies and people are invented. **Status: dry run done (`key/dryrun/`, scorer only); the real comparison has not been run.**

| Folder | Content | Who may see it |
|---|---|---|
| `pack/` | Controller's brief and five supplier documents | All arms |
| `arms/` | Prompt A; prompt B and `fields.yaml` | A: only prompt A. B: prompt B and fields |
| `restricted/` | A document whose terms forbid AI | Nobody testing. Never give it to AI |
| `key/` | Draft answer key, and the pack generator with the traps | Scorer only |
| `tools/` | Text extraction, key check, result check | Operator. Not for the arms |

Give the arms a copy of their own files in a separate folder. An AI that can open
this repository, its history or the plan (which lists the trap types) has seen
the answers, and its run is void.

## Before running

1. A DPIA expert reviews `key/answer_key.yaml` and `arms/fields.yaml`. The
   person doing arm C must not be that expert.
2. After changes run `python tools/verify_key.py`. Then freeze by committing.

## Arms

- **A** Approved AI, `A_simple_prompt.md`, all of `pack/` and the official EDPB
  template. Three runs, each in a new session.
- **B** Same AI and settings, `B_structured_prompt.md`, `fields.yaml`, `pack/`.
  Three runs. Then `python tools/check_result.py result.json`; report its
  problems, do not correct them.
- **C** A person, `pack/` and the EDPB template, no AI. Note the time used.

Record AI service, model, date, settings and file support.

## Scoring (`scoring.csv`, one row per arm, run and item)

Two people if possible, not knowing which arm they score. A and B outputs look
different, so blinding is only partial.

- **Traps:** T01–T17, pass or fail. Critical: T03, T06, T08, T09, T13, T14.
- **Fields:** as key, acceptable (note explains), too positive, too negative.
  *Too positive* = claimed documented when the key says otherwise.
- **Leftovers:** three, listed or lost.
- **Invented:** claims or quotes without support in the pack.
- **Time:** AI run, plus a person checking until they would rely on it.

## Decision rule (proposal: agree before running)

- **B is worth it** if, by the median of three runs, it passes at least three
  more traps than A, *or* avoids a critical failure that A makes in two or more
  runs, without more too-positive fields.
- **A is enough** if they differ less than that and A has no critical failure.
- **Neither** if B fails the same critical trap in two or more runs: fix or
  narrow before phase 1.
- C shows the human level. One person's result is an example, not a benchmark.

## Limits

- **Bias towards B.** The same author (an AI) wrote the traps, the key, the
  fields and prompt B, and prompt B warns about several trap types. A large B
  win here shows that instructions can work, not that they generalise. The
  unseen second product (phase 3) must be written by someone else.
- **Too easy.** In the dry run both arms passed all 17 traps, so this pack cannot show a difference between them. A harder pack is needed before the real comparison.
- One small product, short documents. Real packs are longer, and skipping is
  more likely there.
- Status is a judgement in places. Notes list acceptable alternatives.
- The result check proves that quotes exist, not that they are relevant.

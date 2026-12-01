# Document check

Shows how well a set of documents covers the EDPB DPIA template. AI answers small
questions with quotes; code verifies the quotes, derives the statuses, and writes
the report. See `../DPIA-tool-plan.md` for the plan and limits.

`SKILL.md` is the instruction for the AI. `points.md` is the point list for people.

```
python prepare.py <documents> <work> --product NAME --version 4.0
#   AI reads <work> and writes <work>/answers.json, following SKILL.md
python verify.py <work>
python report.py <work> report.html
```

## Demonstration

```
python demo/build_demo.py      # writes out/demo/index.html and seven reports
```

Seven invented sets, from nearly complete to almost empty, on the EDPB form, the
TVA workbook, Digi-HTA, three THL forms and free-form documents. Needs the blank
forms in the parent folder and `phase0/pack`. **The answers were written by the AI
that wrote the documents**: the demonstration shows the report, not accuracy.

## Forms

`forms.py` recognises known blank forms by fingerprints, so that their own text is
neither an answer nor a leftover. Add one: `python forms.py add "Name" blank-file`.

Tests: `check_points.py` (needs the EDPB template in the parent folder),
`test_status.py`, `test_verify.py`, `test_forms.py`. Python packages: `requirements.txt`.
`out/` is not tracked. Only documents that may be processed with AI belong here.

Known limits

- Quotes are proven to exist, not to support the answer.
- PDF annotations, threaded comments, deleted tracked text and embedded objects are
  listed as not read. Word macro files (.docm) and old formats are not supported.
- A verified answer may still be wrong; a missed passage shows only as a leftover.
- In a recognised form, an answer equal to the form's own example (such as the same
  risk score in the same cell) is taken for the form's text.
- A form changed a lot, or not known, is read as an ordinary document: its
  questions then appear among leftovers.
- Text aimed at AI is recognised by a short word list and by the AI itself.

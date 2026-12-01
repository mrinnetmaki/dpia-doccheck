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

Tests: `check_points.py` (needs the EDPB template in the parent folder),
`test_status.py`, `test_verify.py`. Python packages: `requirements.txt`.
`out/` is not tracked. Only documents that may be processed with AI belong here.

Known limits

- Quotes are proven to exist, not to support the answer.
- Headers, footers, footnotes, comments, annotations and embedded objects are
  listed as not read. Word macro files (.docm) and old formats are not supported.
- A verified answer may still be wrong; a missed passage shows only as a leftover.
- Text aimed at AI is recognised by a short word list and by the AI itself.

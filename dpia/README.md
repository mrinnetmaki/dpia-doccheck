# DPIA record prototype

Keeps a DPIA as linked items in EDPB structure, checks it and fills the official
EDPB Word template. No AI is called by this code. The example product is fictional.

| File | Purpose |
|---|---|
| `records/<product>/record.yaml` | Items: status, text, evidence, links, questions |
| `records/<product>/sources.yaml` | Sources: hash, version, AI permission and who decided |
| `records/<product>/accounting.yaml` | Passages that support no item; parts code could not read |
| `records/organisation/` | Shared content with versions, confirmed per product |
| `schema.py` | Kinds, fields and **who owns them**. A record cannot change ownership |
| `check.py` | ERROR = record is wrong, export refused. OPEN = work remains, draft only |
| `export_word.py` | EDPB Word file for an audience: public, internal or restricted |
| `tests/` | Changes that must make the checks fail; checks of the Word output |

```
uv venv .venv && uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python check.py records/haavakaari --brief
.venv/bin/python export_word.py records/haavakaari out/haavakaari.docx --audience internal
.venv/bin/python tests/test_check.py
.venv/bin/python tests/test_export.py
```

The EDPB template must lie in the parent folder (not in git; address in the plan).
`out/` is not tracked.

## Evidence

- `[D1, "exact quote"]`: must occur word for word.
- `{src, cell, value}`: the cell must hold the value; `null` = must be empty. For
  forms such as the THL system form, where the answer is a code.
- `{src, picture, quote, checked_by}`: open until a person has checked it.
- `{src, absent: [terms]}`: the terms must not occur in the readable text.

## Known limits

- Quotes are proven to exist, not to be relevant or to support the text.
- Accounting counts a passage as used when half of its characters are quoted.
  Text in headers, footers, footnotes, comments and tracked deletions of source
  documents is **not read yet** and not listed as unread.
- `absent` finds only the given words, and nothing in pictures.
- Permissions stop the scripts, not an AI that can open files itself.
- One processing per record. Item types and link rules are a first version.
- Confidentiality hides items marked so. Free text in a shown item is not scanned.
- Tables of contents are not refreshed: in Word, right-click, Update Field.
- Not opened in Microsoft Word by the author; checked by code and macOS preview.

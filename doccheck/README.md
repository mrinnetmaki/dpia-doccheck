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

## App

Double-click `Document Check.command` (macOS). It opens in the browser, runs only on
this computer, and stops when its Terminal window is closed. On other systems:
`python app/server.py`.

| Who answers | Needs |
|---|---|
| Claude, signed in on this computer | The `claude` command, signed in (`claude auth login`) and new enough for the model (`claude update`) |
| Anthropic API | `ANTHROPIC_API_KEY` set before starting, and `requirements-api.txt` installed in `.venv` |
| Another AI service | Nothing: copy the prompt, paste the answer. Pictures are not included |

The documents go to the chosen AI service after you confirm it; nothing else leaves
the computer. Documents, answers and reports are kept, unencrypted, in `data/` (not in git) until you
delete the check. The AI is asked in four parts, and then once more to disprove every
point called documented (the second look). That can lower an answer, never raise it.
Copy and paste has no second look, and its report says so. After a stop or failure the
check continues where it was, if nothing has changed. Change the model with `DOCCHECK_MODEL`. The API
route lets the service use a fallback model if the first one declines; the report
names the model that answered.

It is for one person on one computer. Anyone who can use your account on the computer
can read `data/`. It is not a service for several users: it has no accounts and no encryption.

## Demonstration

```
python demo/build_demo.py      # writes out/demo/index.html and seven reports
```

Seven invented sets, from nearly complete to almost empty, on the EDPB form, the
TVA workbook, Digi-HTA, three THL forms, the HUS screening form (cleaned) and
free-form documents. Needs the blank
forms in the parent folder and `phase0/pack`. **The answers were written by the AI
that wrote the documents**: the demonstration shows the report, not accuracy.

## Forms

`forms.py` recognises known blank forms by fingerprints, so that their own text is
neither an answer nor a leftover. Add one:
`python forms.py add "Name" blank-file [copy-with-examples]`. A form handed out with
example content (such as the HUS screening form) needs both: its examples count as
form text. Ticks equal to its ready-made ticks cannot be told from real answers: they are
pointed out, and an answer that rests only on them is not counted.

`demo/clean_hus.py` makes the blank copy: no names, metadata, tracked changes,
ticks, examples, pictures or intranet link. **What is an example is our reading.**

Tests: `check_points.py` (needs the EDPB template in the parent folder),
`test_status.py`, `test_verify.py`, `test_forms.py`, `test_app.py`, and `test_api.py`
(needs the package anthropic). Python packages: `requirements.txt`.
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

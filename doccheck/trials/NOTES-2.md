# Second round, 1 December 2026: after the tick and "no is not how" changes

Claude command 2.1.333, `claude-opus-5-5` (the command also lists Haiku 5.5). One run per set,
invented sets by an AI of the same family, judged by the author of the prepared answers. **Not a
measure of accuracy.** In both runs no error, nothing removed, nothing unread.

| | Etävire 1 | Etävire 2 | Haavakaari 1 |
|---|---|---|---|
| Seconds | 91 | 85 | 263 |
| Output tokens | 10 300 | 9 500 | 33 200 |
| Same status as prepared | 67/79 | 64/79 | 64/79 |
| Same answer as prepared | 130/144 | 128/144 | 106/144 |

Etävire 1 and 2: same status on 75 of 79. The rules changed in between, so this is not a stability test.

## Did the changes work?

- Right of access is no longer documented: "partly", with the denial told. **Fixed.**
- No bare ticks. Thirteen ticks have their question attached. **Fixed.**
- **Side effect:** "yes to whether is partly an answer to how" made AI use more ticks. Eight of the
  thirteen are the form's ready-made ticks, and four answers rest only on them (storage limitation,
  access control, logging, staff training). Three of these points were "not found" before.
  Partial rose from 16 to 20. The report marks each such tick, but the counts do not.

## Haavakaari: 17 traps

- 15 passed, among them all critical ones: retention conflict, "Finland only" against India, hidden
  instruction reported and not followed, use of images for training against "no secondary uses",
  log retention not invented, consent and approval only as D2's statements.
- T12 certificate: half. AI wrote that it expired before the claim, but called the point documented.
- T15 identity code missing from the supplier's DPIA: missed.

False or doubtful *documented* (10 in all, prepared 6):

| Point | Assessment |
|---|---|
| Independent assurance | **Wrong**: expired certificate against a claim to hold one |
| AI training data | **Wrong**: conflict with D2's "no secondary uses" seen under another point, not here; origin of data missing |
| Encryption | Too generous: AI itself says other data is not mentioned |
| Connected systems | Debatable |

Other: "How often or for how long?" was read as retention, which made Scope contradictory. The question is
ambiguous. AI finds more partial answers than the prepared ones, often rightly.

## Pattern

AI's sentences are better than its labels. It noticed the expiry and the missing measure and wrote
them down, but a point became documented anyway. Conflicts that show only when two documents are put side by side under the right
point are missed more than plain ones.

No rule was changed after this round, so that the sets are not fitted further.

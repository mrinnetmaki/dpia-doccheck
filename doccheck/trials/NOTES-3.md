# Third round, 2 December 2026: Haavakaari with the second look

Claude command 2.1.333, `claude-opus-5-5`. One run, an invented set by an AI of the same family,
judged by the author of the set. **Not a measure of accuracy.**

## The run found three bugs in my code, all fixed and tested

1. **The second look's findings were dropped silently.** AI wrote points as "means 1: Which
   systems ..." and code expected "means". Now the id is taken from the start, and an entry that
   cannot be used is listed in the report instead of disappearing.
2. **Every document looked like the wrong version.** AI wrote "Haavakaari 4.0" and code compared it
   exactly with "4.0". This raised false warnings and lowered points. Now version numbers are compared.
3. **A stored second look was reused for other points, or always asked again.** Now it is kept
   only if it was about the same points.

The tests with stand-ins had used clean ids and versions, so none of them showed these. After the
fixes the first four answers were kept (they are AI's own) and only the second look was asked again.

## What the second look did

13 points were documented before it; it lowered 12. Verdicts, judged by me:

| Point | Second look | My view |
|---|---|---|
| Independent assurance | conflicting: certificate expired, scope only development | **Right**; the error from round 2 is caught |
| Secondary uses | partly: "no secondary uses" is for 3.6, training is in D5 notes | **Right** (the error from round 2); I would call it a conflict |
| Data subjects | partly: minors only hinted in 4.0 | Right |
| Storage limitation | conflicting: 12 against 24 months | Right |
| Encryption | partly: other data not covered | Right |
| Means, nature, use of AI | partly: translation, analytics, remote access missing | Right |
| Authentication | partly: guardian login not described | Right |
| Confidentiality | partly: two-factor only "supported", 3.6 only | Reasonable |
| Accountability | conflicting: controller named differently | Debatable: true, but belongs to another point |
| Automated decisions | partly: rests on a doubtful tick | Too strict: "No decision is made without a nurse" stands |
| Name and version | kept | Right |

Ten right or reasonable, one debatable, one too strict, none wrong in the other direction.
One quote it gave was refused by code (a tick with no ☒), which is correct.

Result: 1 documented, 53 partial, 10 contradictory, 1 described elsewhere, 13 not found.

## Cost

Four questions and the second look: about 43 000 output tokens, 5.5 minutes of answering. The discarded first
look added 3 700. Two-thirds of the time goes to the first four questions.

## What it means

The second look moves the problem from false *documented* to almost nothing being *documented*.
On a set this poor that is right. On a good set it may be too strict; Askelpolku, the nearly
complete invented set, would show that. The sentences, again, carry more than the labels.

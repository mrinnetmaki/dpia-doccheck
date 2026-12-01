"""Status of a point from the answers to its needs. Code decides, so that the same answers always give the same status."""
ANSWERS = ("stated", "partly", "not stated", "conflicting", "elsewhere", "does not arise")
STATUS = ("documented", "partial", "contradictory", "described elsewhere", "not found", "not applicable", "not raised")
said = ("stated", "partly", "conflicting", "elsewhere")

def status(point, answers, condition=None, other_version=False):
    """answers: one per need. condition: met | not met | not stated, only for points with `when`.
    other_version: all evidence is for another version than the one meant."""
    needs, bad = point["needs"], lambda m: ValueError(f"{point['id']}: {m}")
    if len(answers) != len(needs) or any(a not in ANSWERS for a in answers): raise bad("one known answer per need")
    if ("when" in point) != (condition in ("met", "not met", "not stated")): raise bad("condition missing or not expected")
    for n, a in zip(needs, answers):
        if a == "does not arise" and not n.startswith("If "): raise bad(f"cannot be 'does not arise': {n}")
    if "does not arise" in answers and answers[0] not in ("stated", "conflicting"): raise bad("'does not arise' needs a stated first answer")
    if condition == "not met": return "contradictory" if any(a in said for a in answers) else "not applicable"
    if condition == "not stated" and not any(a in said for a in answers): return "not raised"
    live = [a for a in answers if a != "does not arise"]
    if "conflicting" in live: return "contradictory"
    if all(a == "stated" for a in live): return "partial" if other_version else "documented"
    if "stated" in live or "partly" in live: return "partial"
    if "elsewhere" in live: return "described elsewhere"
    return "not found"

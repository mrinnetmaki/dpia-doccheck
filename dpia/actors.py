"""Groups open points by who should act. The division is a proposal: change it here."""
import re
import schema
ACTORS = {"supplier": "Supplier", "owner": "Process owner", "dpo": "DPO", "it": "IT and security", "reviewer": "Reviewer of the record"}
DPO_SLOTS = {"dpo.advice", "ctl.dpo", "dpia.reasons", "req.consent", "req.transfers", "right.objection", "right.restriction", "right.automated"}
DPO_KINDS = {"legal_basis", "art9"}
IT_KINDS = {"security", "design", "means"}
REVIEW = ("not reviewed", "not checked by a person", "not cleared by a person", "not confirmed by a person")

def actor(item, message):
    if any(x in message for x in REVIEW): return "reviewer"
    if item is None: return "owner" if "shared item" in message else "reviewer"
    to = (item.get("question") or {}).get("to")
    if to: return {"supplier": "supplier", "IT": "it", "DPO": "dpo", "process owner": "owner"}.get(to, "owner")
    if item.get("slot") in DPO_SLOTS or item["kind"] in DPO_KINDS: return "dpo"
    if "Article 9" in message or "legal basis" in message: return "dpo"
    own = schema.owner(item)
    if own == "supplier": return "supplier"
    if item["kind"] in IT_KINDS: return "it"
    return "owner"

def grouped(record, opn):
    """-> {actor: {item id or topic: [messages]}}; one entry per item and actor."""
    by, out = record.by_id(), {a: {} for a in ACTORS}
    for line in opn:
        i, m = line.split(": ", 1)
        out[actor(by.get(i), m)].setdefault(i, []).append(m)
    return out

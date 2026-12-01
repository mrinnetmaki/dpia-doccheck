"""What a record may contain. Ownership is fixed here, so a record cannot loosen it."""
STATUS = {"documented", "partial", "referenced_only", "contradictory", "not_applicable", "missing", "reserved"}
SUPPORT = {"stated", "evidence", "verified"}
CONFIDENTIALITY = ["public", "internal", "restricted"]
PERMISSION = {"allowed", "restricted", "prohibited", "not_checked"}
DISPOSITION = {"leftover", "template_text", "heading", "context", "suspicious"}

# kind -> (owner, {link name: kinds it may point to})
KIND = {
    "processor":    ("supplier",   {}),
    "data_subject": ("joint",      {}),
    "data_item":    ("joint",      {"subjects": {"data_subject"}, "recipients": {"processor", "data_subject"}, "purposes": {"purpose"}}),
    "purpose":      ("controller", {}),
    "secondary":    ("controller", {"data": {"data_item"}}),
    "phase":        ("supplier",   {"data": {"data_item"}}),
    "means":        ("supplier",   {"phases": {"phase"}, "processors": {"processor"}}),
    "code":         ("joint",      {}),
    "legal_basis":  ("controller", {"purposes": {"purpose"}}),
    "art9":         ("controller", {"data": {"data_item"}}),
    "retention":    ("joint",      {"data": {"data_item"}}),
    "need":         ("joint",      {"data": {"data_item"}}),
    "quality":      ("joint",      {"data": {"data_item"}}),
    "security":     ("supplier",   {"data": {"data_item"}}),
    "design":       ("joint",      {}),
    "risk":         ("controller", {"data": {"data_item"}}),
    "measure":      ("controller", {"risks": {"risk"}}),
    "residual":     ("controller", {"risks": {"risk"}, "measures": {"measure"}}),
    "extension":    ("joint",      {"data": {"data_item"}}),
    "field":        (None,         {}),   # owner comes from SLOT
}
# single fields: slot -> owner
SLOT = {
    "ctl.name": "controller", "ctl.units": "controller", "ctl.contact": "controller", "ctl.dpo": "controller",
    "processing.name": "controller", "processing.version": "joint", "plan.start": "controller", "plan.end": "controller",
    "dpia.version": "controller", "dpia.team": "controller", "dpia.references": "controller", "dpia.reasons": "controller",
    "dpia.scope": "controller", "dpia.completed": "controller", "dpia.validated": "controller", "dpia.publication": "controller",
    "nature": "joint", "scope": "controller", "context": "joint", "crossborder": "controller", "transfer": "joint",
    "principle.fairness": "controller", "principle.transparency": "controller", "principle.purpose": "joint",
    "principle.minimisation": "joint", "principle.accuracy": "joint", "principle.storage": "joint",
    "principle.integrity": "joint", "principle.accountability": "joint",
    "right.information": "controller", "right.access": "joint", "right.portability": "joint",
    "right.rectification": "joint", "right.erasure": "joint", "right.objection": "joint",
    "right.restriction": "joint", "right.automated": "joint",
    "req.consent": "controller", "req.processors": "joint", "req.transfers": "joint",
    "necessity": "controller", "proportionality": "controller", "risk.method": "controller", "plan.actions": "controller",
    "dpo.advice": "controller", "subjects.views": "controller", "decision": "controller", "decision.reason": "controller",
}
def owner(item):
    return SLOT.get(item.get("slot")) if item["kind"] == "field" else KIND[item["kind"]][0]

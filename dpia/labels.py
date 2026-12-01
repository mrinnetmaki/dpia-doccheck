"""Readable names for fields and for items without a title of their own."""
SLOT = {
    "ctl.name": "Controller", "ctl.units": "Responsible units", "ctl.contact": "Contact point", "ctl.dpo": "DPO",
    "processing.name": "Name of the processing", "processing.version": "Version of the processing", "plan.start": "Launch date", "plan.end": "End date or conditions",
    "dpia.version": "DPIA version", "dpia.team": "DPIA team", "dpia.references": "Reference materials", "dpia.reasons": "Reasons for the DPIA", "dpia.scope": "Scope of the DPIA",
    "dpia.completed": "Completion date", "dpia.validated": "Validation date", "dpia.publication": "Publication of the DPIA",
    "nature": "Nature of the processing", "scope": "Scope of the processing", "context": "Context of the processing", "crossborder": "Cross-border processing", "transfer": "Transfers outside the EEA",
    "principle.fairness": "Fairness", "principle.transparency": "Transparency", "principle.purpose": "Purpose limitation", "principle.minimisation": "Data minimisation", "principle.accuracy": "Accuracy",
    "principle.storage": "Storage limitation", "principle.integrity": "Integrity and confidentiality", "principle.accountability": "Accountability",
    "right.information": "Information to data subjects", "right.access": "Right of access", "right.portability": "Right to portability", "right.rectification": "Right to rectification", "right.erasure": "Right to erasure",
    "right.objection": "Right to object", "right.restriction": "Right to restriction", "right.automated": "Automated decisions",
    "req.consent": "Consent requirements", "req.processors": "Relationship with processors", "req.transfers": "Transfer safeguards", "necessity": "Necessity", "proportionality": "Proportionality",
    "risk.method": "Risk method", "plan.actions": "Action plan", "dpo.advice": "DPO advice", "subjects.views": "Views of data subjects", "decision": "Decision", "decision.reason": "Reasons for the decision",
}
KIND = {"purpose": "Purpose", "secondary": "Secondary use", "legal_basis": "Legal basis", "art9": "Article 9 ground", "need": "Need for data", "retention": "Retention", "quality": "Data quality",
        "risk": "Risk", "measure": "Measure", "residual": "Residual risk", "design": "Data protection by design", "security": "Security"}

def label(item, record, seen):
    """A neutral name: built from links, never from supplier background."""
    if item.get("title"): return item["title"]
    if item.get("slot"): return SLOT[item["slot"]]
    by = record.by_id(); same = [x["id"] for x in record.items if x["kind"] == item["kind"]]
    name = KIND.get(item["kind"], item["kind"]); targets = [t for ts in (item.get("links") or {}).values() for t in ts if t in seen]
    if item["kind"] in ("purpose", "risk", "measure", "residual", "secondary"): return f"{name} {same.index(item['id']) + 1} (not yet worded)" if not item.get("text") else f"{name} {same.index(item['id']) + 1}"
    if not targets: return name + (": all data" if item["kind"] == "retention" else "")
    first = [label(by[t], record, seen) for t in targets[:2]]
    return f"{name}: {', '.join(first)}" + (f" and {len(targets) - 2} more" if len(targets) > 2 else "")

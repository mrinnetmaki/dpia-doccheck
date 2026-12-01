"""Each change must make the check fail. Run: python tests/test_check.py"""
import copy, sys
from pathlib import Path
D = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(D))
from model import Record
from check import check
base = Record(D / "records/haavakaari")
def it(r, i): return r.by_id()[i]
def up(i, **k): return lambda r: it(r, i).update(k)
def src(i, **k): return lambda r: r.sources[i].update(k)
ERR = {
 "invented quote": (up("RT-backup", evidence=[["D1", "Backups are kept for 90 days."]]), "quote not in"),
 "quote from the wrong document": (up("RT-backup", evidence=[["D0", "Backups are kept for 35 days."]]), "quote not in"),
 "wrong cell value": (up("PR-saarni", evidence=[{"src": "D4", "cell": "Alihankkijat!C6", "value": "Suomi"}]), "is 'Intia'"),
 "non-empty cell claimed empty": (up("PR-saarni", evidence=[{"src": "D4", "cell": "Alihankkijat!C6", "value": None}]), "is 'Intia'"),
 "cell on a sheet that does not exist": (up("PR-saarni", evidence=[{"src": "D4", "cell": "Puuttuu!C6", "value": None}]), "no sheet"),
 "false absence": (up("DI-hetu", evidence=[["D1", "henkilötunnus"], {"src": "D2", "absent": ["photograph"]}]), "does occur"),
 "picture where there is none": (up("PR-pulsegraph", evidence=[{"src": "D5", "picture": "slide 1", "quote": "x"}]), "no picture"),
 "legal basis from the supplier": (up("LB-followup", status="documented", text="Consent", evidence=[["D2", "The legal basis is the consent of the patient (Article 6(1)(a) GDPR)."]]), "rests on supplier"),
 "legal basis without an author": (up("LB-followup", status="documented", text="Public task"), "without a controller source"),
 "text in a reserved item": (up("F-decision", text="Approved"), "must be empty"),
 "reserved on a supplier fact": (up("SC-log", status="reserved", text=None, title=None, evidence=[]), "not controller only"),
 "documented for another version": (up("SC-avail", status="documented"), "only for version 3.6"),
 "one-sided contradiction": (up("RT-photo", evidence=[["D2", "Photographs are kept for 12 months after the treatment ends and are then deleted automatically."]]), "two pieces"),
 "not applicable without reason": (up("F-r-obj", status="not_applicable"), "without a reason"),
 "verified by nobody": (up("SC-log", support="verified"), "without a person"),
 "risk score without an author": (up("RI-1", likelihood=2), "without a named author"),
 "risk score outside the scale": (up("RI-1", likelihood=9, author="N"), "outside the scale"),
 "broken link": (lambda r: it(r, "DI-photo")["links"].update(recipients=["PR-nobody"]), "link to unknown"),
 "link to the wrong kind": (lambda r: it(r, "RT-photo")["links"].update(data=["PR-saarni"]), "may not point"),
 "prohibited source used": (up("RT-log", status="partial", text="x", evidence=[["P1", "x"]]), "AI permission is prohibited"),
 "permission withdrawn": (src("D3", ai_permission="prohibited"), "AI permission is prohibited"),
 "permission not checked": (src("D3", ai_permission="not_checked"), "AI permission is not_checked"),
 "permission without a decision": (src("D3", decided_by=None), "without decision"),
 "source file changed": (src("D3", sha256="0"), "file changed"),
 "duplicate id": (lambda r: r.items.append(copy.deepcopy(r.items[0])), "duplicate id"),
 "field removed": (lambda r: r.items.remove(it(r, "F-decision")), "must be once"),
 "passage lost": (lambda r: r.accounted.pop(0), "unaccounted"),
 "unused evidence lost": (lambda r: r.items.remove(it(r, "SC-update")), "unaccounted"),
 "picture missing from the list": (lambda r: r.not_read.clear(), "not on the list"),
 "shared item confirmed by nobody": (lambda r: r.shared[0].update(applies=True), "without a person"),
}
OPEN = {
 "shared item changed": (lambda r: r.org["ORG-breach"].update(version=3), "shared item changed"),
 "high risk without a measure": (up("RI-1", likelihood=3, severity=4, author="N"), "high risk without a measure"),
}
e0, o0, _ = check(base); bad = 0
print("PASS" if not e0 else "FAIL", "unchanged record has no errors"); bad += bool(e0)
for kind, cases in (("ERROR", ERR), ("OPEN", OPEN)):
    for name, (f, want) in cases.items():
        r = copy.deepcopy(base); f(r); err, opn, _ = check(r)
        got = [x for x in (err if kind == "ERROR" else opn) if want in x and x not in (e0 + o0)]
        bad += not got; print("PASS" if got else "FAIL", name, "|", (got or ["nothing"])[0][:90])
print(bad, "failures of", 1 + len(ERR) + len(OPEN)); sys.exit(bool(bad))

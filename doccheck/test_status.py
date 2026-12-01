"""Run: python test_status.py"""
import sys, yaml
from pathlib import Path
from status import status
P = {p["id"]: p for p in yaml.safe_load((Path(__file__).resolve().parent / "points.yaml").read_text(encoding="utf-8"))["points"]}
S, N, C, E, D = "stated", "not stated", "conflicting", "elsewhere", "does not arise"
CASES = [  # point, answers, condition, other version, expected, why
 ("controller", [S, S], None, False, "documented", "any party as controller"),
 ("controller", [C, N], None, False, "contradictory", "documents name different controllers"),
 ("processors", [S, D, D], None, False, "documented", "supplier is the controller and has no processors"),
 ("processors", [S, S, N], None, False, "partial", "obligations missing"),
 ("subprocessors", [N, N, N], None, False, "not found", "nothing said"),
 ("joint", [N, N], "not stated", False, "not raised", "silence is not a gap"),
 ("joint", [N, N], "not met", False, "not applicable", "said to be one controller"),
 ("joint", [S, N], "not stated", False, "partial", "joint controllers named without saying how many"),
 ("joint", [S, N], "not met", False, "contradictory", "said not to apply, yet described"),
 ("consent", [N, N], "met", False, "not found", "consent used, process not described"),
 ("consent", [N, N], "not met", False, "not applicable", "another basis is stated"),
 ("legal-basis", [S, N, N], None, False, "partial", "basis named only"),
 ("decision", [S, S], None, False, "documented", "approval by whoever approved"),
 ("transfers", [S, D], None, False, "documented", "said: none"),
 ("transfers", [C, S], None, False, "contradictory", "Finland only, and India"),
 ("transfer-safeguards", [N, N], "met", False, "not found", "transfer without a basis"),
 ("contract-end", [E, N], None, False, "described elsewhere", "in documentation not in the set"),
 ("contract-end", [E, S], None, False, "partial", "time stated, way elsewhere"),
 ("sec-continuity", [S, S], None, True, "partial", "only for another version"),
 ("retention-other", [N, S], None, False, "partial", "backups but not logs"),
 ("processor-contracts", ["partly"], "met", False, "partial", "agreement with some"),
 ("joint", ["partly", N], "not stated", False, "partial", "partly stated"),
]
BAD = [("controller", [S], None), ("controller", [S, "maybe"], None), ("controller", [S, D], None), ("joint", [S, S], None), ("controller", [S, S], "met"), ("processors", [N, D, D], None)]
fail = 0
for i, a, c, v, want, why in CASES:
    got = status(P[i], a, c, v); fail += got != want; print("PASS" if got == want else "FAIL", i, "->", got, "|", why)
for i, a, c in BAD:
    try: status(P[i], a, c); fail += 1; print("FAIL accepted", i, a, c)
    except ValueError as e: print("PASS refused |", e)
print(fail, "failures of", len(CASES) + len(BAD)); sys.exit(bool(fail))

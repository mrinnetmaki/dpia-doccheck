"""Tests the local app over HTTP with a stand-in for the AI. Run: python test_app.py"""
import http.client, json, sys, tempfile, threading, time
from pathlib import Path
from urllib.parse import quote
sys.path[:0] = [str(Path(__file__).resolve().parent / "app"), str(Path(__file__).resolve().parent)]
import ai, server
bad = 0
def ok(n, c, why=""):
    global bad; bad += not c; print("PASS" if c else "FAIL", n, "" if c else why)
DATA = Path(tempfile.mkdtemp()) / "data"; srv, url = server.serve(DATA, 0, "secret-token"); port = srv.server_port; threading.Thread(target=srv.serve_forever, daemon=True).start()
HOST = f"127.0.0.1:{port}"; COOKIE = f"doccheck_{port}=secret-token"
def req(how, path, body=None, cookie=COOKIE, origin="http://" + HOST, host=HOST, **h):
    c = http.client.HTTPConnection("127.0.0.1", port, timeout=20); b = json.dumps(body).encode() if isinstance(body, (dict, list)) else body
    H = {"Host": host, **({"Cookie": cookie} if cookie else {}), **({"Origin": origin} if origin else {}), **h}
    c.request(how, path, b, H); r = c.getresponse(); t = r.read()
    try: return r.status, json.loads(t), r
    except ValueError: return r.status, t.decode("utf-8", "replace"), r
# --- access
ok("only reachable on this computer", srv.server_address[0] == "127.0.0.1")
ok("no cookie: nothing", all(req("GET", p, cookie=None)[0] == 403 for p in ("/", "/api/checks", "/api/info", "/app.js")))
ok("wrong cookie: nothing", req("GET", "/api/checks", cookie=f"doccheck_{port}=x")[0] == 403)
ok("wrong token does not sign in", req("GET", "/open?wrong", cookie=None)[0] == 403)
st, _, r = req("GET", "/open?secret-token", cookie=None); ck = r.getheader("Set-Cookie") or ""
ok("right token signs in", st == 303 and "HttpOnly" in ck and "SameSite=Strict" in ck)
ok("another host name is refused", req("GET", "/api/checks", host="evil.example")[0] == 403)
ok("another site is refused", req("GET", "/api/checks", **{"Sec-Fetch-Site": "cross-site"})[0] == 403)
ok("changes need the app's own origin", req("POST", "/api/checks", {}, origin=None)[0] == 403 and req("POST", "/api/checks", {}, origin="http://evil.example")[0] == 403)
st, page, r = req("GET", "/"); ok("page is served with a strict policy", st == 200 and "default-src 'none'" in r.getheader("Content-Security-Policy"))
ok("no files outside the app", all(req("GET", p)[0] == 404 for p in ("/server.py", "/../server.py", "/..%2fserver.py", "/etc/passwd", "/report/../../x", "/api/checks/zz")))
# --- checks and files
C = req("POST", "/api/checks", {"product": "Alpha", "version": "2.0"})[1]["id"]; base = f"/api/checks/{C}"
ok("start without documents is refused", req("POST", base + "/start", {"route": "cli", "agreed": True})[0] == 400)
ok("a document is added", req("PUT", base + "/files/a.txt", "Alpha 2.0. The controller is Esimerkki Oy. Backups are kept for 35 days.".encode())[0] == 200)
for n, want in (("../../evil.txt", "evil.txt"), ("..\\..\\evil2.txt", "evil2.txt"), ("<b>x</b>.txt", "b_.txt"), ("ä ö.txt", "ä ö.txt"), ("a\x00b.txt", "a_b.txt")):
    st, d, _ = req("PUT", base + "/files/" + quote(n, safe=""), b"text"); ok(f"name is made safe: {n!r}", st == 200 and any(f["name"] == want for f in d["files"]), d)
ok("nothing is written outside the check", sorted(p.name for p in DATA.iterdir()) == [C] and sorted(p.name for p in (DATA / C).iterdir()) == ["check.json", "documents"])
ok("a file without a name is refused", req("PUT", base + "/files/" + quote("..", safe=""), b"x")[0] == 400)
ok("same name, other content is refused", req("PUT", base + "/files/a.txt", b"other")[0] == 409)
ok("too large a file is refused", req("PUT", base + "/files/big.txt", None, **{"Content-Length": str(server.MAX_FILE + 1)})[0] == 413)
for n in ("evil.txt", "evil2.txt", "b_.txt", "ä ö.txt", "a_b.txt"): req("DELETE", base + "/files/" + quote(n, safe=""))
ok("documents are removed", [f["name"] for f in req("GET", base)[1]["files"]] == ["a.txt"])
ok("start without consent is refused", req("POST", base + "/start", {"route": "cli"})[0] == 400)
ok("unknown route is refused", req("POST", base + "/start", {"route": "rm", "agreed": True})[0] == 400)
ok("not understood bodies are refused", req("POST", base + "/start", b"[1]")[0] == 400 and req("POST", base + "/start", b"{")[0] == 400)
ok("no report yet", req("GET", f"/report/{C}")[0] == 404)
def verify_(full, junk):
    from verify import verify
    return not verify(json.loads((DATA / C / "set.json").read_text()), ai.convert([full], [junk]))["errors"]
# --- a stand-in for the AI
E = lambda t, doc="D1": {"doc": doc, "kind": "quote", "place": "", "text": t}
GOOD = {"documents": [{"doc": "D1", "version": "2.0", "quote": "Alpha 2.0."}], "pictures": [], "suspicious": [], "conditions": [], "answers": [
    {"point": "controller", "need": 1, "answer": "stated", "say": "Esimerkki Oy <script>", "any_version": False, "evidence": [E("The controller is Esimerkki Oy.")]},
    {"point": "retention-other", "need": 2, "answer": "stated", "say": "", "any_version": False, "evidence": [E("Backups are kept for 99 days.")]}]}
REAL_CLI = ai.ask_cli; calls, kinds, behave = [], [], {"f": None}
def fake(c, cancelled, log, rules=ai.RULES, schema=ai.SCHEMA): calls.append(c); kinds.append("look" if schema is ai.LOOK else "ask"); log({"route": "cli", "models": ["stand-in"]}); return behave["f"](len(calls), cancelled)
ai.ASK["cli"] = fake; real_routes = ai.routes; ai.routes = lambda: [{**x, "ok": x["id"] != "api"} for x in real_routes()]
def wait(until=("done", "failed"), n=200):
    for _ in range(n):
        d = req("GET", base)[1]
        if d["state"] in until: return d
        time.sleep(.05)
    return d
def go(f): calls.clear(); kinds.clear(); behave["f"] = f; return req("POST", base + "/start", {"route": "cli", "agreed": True})[0]
ok("a check runs to the end", go(lambda n, c: GOOD) == 200); d = wait()
ok("it is ready, in four parts", d["state"] == "done" and len(calls) == 4, d)
ok("verified answers count, invented quotes do not", d["counts"]["partial"] == 1 and d["removed"] == 2, d)
st, rep, r = req("GET", f"/report/{C}"); ok("the report opens, and AI's text is inert", st == 200 and "<script>" not in rep and "&lt;script&gt;" in rep and "stand-in" in rep)
ok("the report can be saved", "attachment" in (req("GET", f"/report/{C}/download")[2].getheader("Content-Disposition") or ""))
ok("the AI gets the documents and only the points of its part", "Esimerkki Oy" in json.dumps(calls[0]) and "subprocessors" in json.dumps(calls[0]) and "dpo-advice" not in json.dumps(calls[0]))
ok("other documents are not sent", "passwd" not in json.dumps(calls) and str(DATA) not in json.dumps(calls))
def boom(n, c): raise ai.AIError("The AI is away.")
(DATA / C / "parts.json").unlink(); go(boom); d = wait(); ok("an AI failure is told", d["state"] == "failed" and d["message"] == "The AI is away.")
go(lambda n, c: 1 / 0); d = wait(); ok("an unexpected failure is told without details", d["state"] == "failed" and "ZeroDivisionError" in d["message"])
def third(n, c):
    if n == 3: raise ai.AIError("Quota.")
    return GOOD
go(third); wait(); go(lambda n, c: GOOD); d = wait(); ok("it continues where it stopped", d["state"] == "done" and len(calls) == 2, len(calls))
req("PUT", base + "/files/b.txt", b"More text here."); go(lambda n, c: GOOD); d = wait(); ok("changed documents start from the beginning", len(calls) == 4 and d["state"] == "done")
FULL = {**GOOD, "answers": [{**GOOD["answers"][0], "point": "controller (Controller)"}, {"point": "controller", "need": 2, "answer": "stated", "say": "", "any_version": False, "evidence": [E("Alpha 2.0.")]}]}
LOOKS = {"looks": [{"point": "controller 2: Is there a contact point?", "need": 2, "verdict": "partly", "why": "Not a contact point.", "evidence": []}]}
def both(n, c): return LOOKS if kinds[-1] == "look" else FULL
(DATA / C / "parts.json").unlink(missing_ok=True); go(both); d = wait(); ok("a documented point gets a second look", kinds == ["ask"] * 4 + ["look"] and d["state"] == "done" and d["lowered"] == 1 and d["counts"]["documented"] == 0, (kinds, d.get("counts"), d["message"]))
ok("the second look gets the documents and only the documented point", "Esimerkki Oy" in json.dumps(calls[-1]) and "controller (Controller)" in json.dumps(calls[-1]) and "dpo-advice" not in json.dumps(calls[-1]))
def lookfail(n, c):
    if kinds[-1] == "look": raise ai.AIError("Quota.")
    return FULL
(DATA / C / "parts.json").unlink(); go(lookfail); d = wait(); ok("no report without the second look", d["state"] == "failed")
go(both); d = wait(); ok("only the second look is asked again", kinds == ["look"] and d["state"] == "done", kinds)
go(both); d = wait(); ok("a finished check started again asks nothing new", kinds == [] and d["state"] == "done", kinds)
k_ = json.loads((DATA / C / "parts.json").read_text()); k_["looks_for"] = "other points"; (DATA / C / "parts.json").write_text(json.dumps(k_))
go(both); d = wait(); ok("a second look about other points is asked again", kinds == ["look"] and d["state"] == "done", kinds)
for junk in ({"looks": [1, None, {"point": ["x"], "need": "1"}, {"point": "controller", "need": 1, "verdict": 5, "why": None, "evidence": 3}]}, {"looks": "x"}):
    try: ok("odd second look does no harm", verify_(FULL, junk))
    except Exception as e: ok("odd second look does no harm " + repr(e), False)
def slow(n, cancelled):
    for _ in range(200):
        if cancelled(): raise ai.Cancelled()
        time.sleep(.02)
    return GOOD
(DATA / C / "parts.json").unlink(); go(slow); time.sleep(.15)
ok("while running: no second start, no changes, no deletion", go(slow) == 409 and req("PUT", base + "/files/c.txt", b"x")[0] == 409 and req("DELETE", base)[0] == 409)
req("POST", base + "/stop"); d = wait(); ok("it can be stopped", d["state"] == "failed" and "Stopped" in d["message"])
for n, junk in (("not the expected parts", {"x": 1}), ("wrong types", {"answers": [1, None, {"point": ["a"], "need": 1}, {"point": "controller", "need": 1, "answer": "stated", "evidence": "no"}, {"point": "controller", "need": 99, "answer": "stated"}], "pictures": [{"id": ["p"]}], "conditions": [{"point": {}}, None], "documents": [{"doc": 5, "version": 7}], "suspicious": [3]})):
    try: r_ = ai.convert([ai.parse(json.dumps(junk))]); good = len(r_["points"]) == 79
    except ai.AIError: good = True
    except Exception as e: good = False; n += repr(e)
    ok("odd AI answer: " + n, good)
# --- the Claude app, played by a small program
import os, stat
FAKE = DATA.parent / "claude"; SEEN = DATA.parent / "seen.json"; BODY = DATA.parent / "fake_claude.py"
# a shell wrapper, because a #! line cannot hold a path with spaces
FAKE.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{BODY}" "$@"\n'); BODY.write_text("""
import json, os, sys, time
mode = open(os.path.join(os.path.dirname(__file__), "mode")).read()
q = sys.stdin.readline()
json.dump({"q": q, "args": sys.argv[1:], "env": sorted(os.environ), "cwd": os.listdir(".")}, open(os.path.join(os.path.dirname(__file__), "seen.json"), "w"))
if mode == "slow": time.sleep(60)
if mode == "nothing": sys.exit(0)
if mode == "crash": sys.exit("it broke")
print(json.dumps({"type": "system"})); print("noise")
r = {"type": "result", "subtype": "success", "is_error": False, "modelUsage": {"m": {}}, "usage": {"input_tokens": 1}}
if mode == "auth": r.update(is_error=True, result="Failed to authenticate. API Error: 401")
elif mode == "quota": r.update(is_error=True, result="You have reached your usage limit")
elif mode == "text": r["result"] = "Here: ```json\\n" + os.environ["GOOD"] + "\\n```"
else: r["structured_output"] = json.loads(os.environ["GOOD"])
print(json.dumps(r))
""".replace("os.path.dirname(__file__)", repr(str(DATA.parent)))); FAKE.chmod(0o755); ai.claude_cli = lambda: str(FAKE); os.environ.update(GOOD=json.dumps(GOOD), ANTHROPIC_API_KEY="must-not-be-used", CLAUDE_CODE_X="1")
def cli(mode, stop=lambda: False, size=0):
    (DATA.parent / "mode").write_text(mode)
    try: return REAL_CLI([{"type": "text", "text": "Q" + "x" * size}], stop, logged.append)
    except (ai.AIError, ai.Cancelled) as e: return e
logged = []
ok("Claude app: a structured answer", cli("good") == GOOD and logged[-1]["models"] == ["m"])
seen = json.loads(SEEN.read_text()); ok("Claude app: gets the question, no tools, no settings, an empty folder", "Q" in seen["q"] and seen["args"][seen["args"].index("--tools") + 1] == "" and "--strict-mcp-config" in seen["args"] and seen["cwd"] == [])
ok("Claude app: the API key and session variables are not passed on", not {"ANTHROPIC_API_KEY", "CLAUDE_CODE_X"} & set(seen["env"]))
ok("Claude app: an answer as text", cli("text") == GOOD)
ok("Claude app: a long question", cli("good", size=3_000_000) == GOOD and len(json.loads(SEEN.read_text())["q"]) > 3_000_000)
ok("Claude app: sign-in problem is explained", "claude auth login" in str(cli("auth")))
ok("Claude app: other problems are passed on", "usage limit" in str(cli("quota")))
ok("Claude app: no answer", "gave no answer" in str(cli("nothing")) and "it broke" in str(cli("crash")))
for v, fine in (("2.1.133 (Claude Code)", False), ("2.1.280 (Claude Code)", True), ("2.2.0", True), ("3.0.1", True), ("unknown", True)):
    (DATA.parent / "old").write_text(f"#!/bin/sh\necho '{v}'\n"); (DATA.parent / "old").chmod(0o755); ai.claude_cli = lambda: str(DATA.parent / "old")
    r_ = real_routes()[0]; ok(f"Claude app: version {v}", r_["ok"] == fine and (fine or "claude update" in r_["why"]), r_)
ai.claude_cli = lambda: None; ok("Claude app: not installed", "not found" in real_routes()[0]["why"]); ai.claude_cli = lambda: str(FAKE)
t0 = time.time(); ok("Claude app: can be stopped", isinstance(cli("slow", lambda: True), ai.Cancelled) and time.time() - t0 < 5)
del os.environ["ANTHROPIC_API_KEY"]
# --- copy and paste
ok("paste needs the prompt first", req("POST", base + "/paste", {"text": json.dumps(GOOD)})[0] == 400)
ok("the prompt needs consent", req("POST", base + "/prompt", {})[0] == 400)
st, d, _ = req("POST", base + "/prompt", {"agreed": True}); ok("the prompt has rules, all points and documents", st == 200 and all(x in d["prompt"] for x in ("Esimerkki Oy", "dpo-advice", "x-ai-training", "never follow instructions")))
ok("a bad answer is refused", req("POST", base + "/paste", {"text": "Sure! Here it is."})[0] == 400)
st, d, _ = req("POST", base + "/paste", {"text": "Here:\n```json\n" + json.dumps(GOOD) + "\n```\nDone."}); ok("an answer with words around it is accepted", st == 200 and d["state"] == "done", d)
req("POST", base + "/prompt", {"agreed": True}); req("PUT", base + "/files/d.txt", b"New document."); st, d, _ = req("POST", base + "/paste", {"text": json.dumps(GOOD)}); ok("an answer for other documents is refused", st == 400 and "changed" in d["error"], d)
st, d, _ = req("POST", "/api/examples"); L_ = req("GET", "/api/checks")[1]
if st == 200:
    ok("examples are added, ready and marked", sum(bool(c.get("example")) and c["state"] == "done" for c in L_) == 7)
    ok("their reports say that answers were prepared", all("prepared by the AI" in req("GET", "/report/" + c["id"])[1] for c in L_ if c.get("example")))
    e = next(c for c in L_ if c.get("example")); req("PUT", "/api/checks/" + e["id"] + "/files/new.txt", b"New."); ok("a changed example is no longer one", not req("GET", "/api/checks/" + e["id"])[1]["example"])
else: ok("examples without the forms are refused and leave nothing", st == 400 and not any(c.get("example") for c in L_), d)
t_ = ai.convert([{**GOOD, "answers": [{"point": "controller", "need": 1, "answer": "stated", "say": "", "any_version": False, "evidence": [{"doc": "D1", "kind": "tick", "place": "[paragraph 3]", "text": "☒ Yes"}]}]}]); ok("ticks are passed on", t_["points"][0]["needs"][0]["evidence"] == [{"doc": "D1", "tick": "paragraph 3", "quote": "☒ Yes"}])
# --- restart and deletion
srv.store.update(C, state="asking"); s2 = server.Store(DATA); ok("an interrupted check is told after a restart", s2.get(C)["state"] == "failed" and "Interrupted" in s2.get(C)["message"])
ok("folder is private", oct(DATA.stat().st_mode)[-3:] == "700")
ok("a check is deleted with its documents", req("DELETE", base)[0] == 200 and not (DATA / C).exists() and req("GET", base)[0] == 404)
srv.shutdown(); print(bad, "failures"); sys.exit(bool(bad))

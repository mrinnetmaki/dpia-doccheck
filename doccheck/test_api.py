"""Tests the API route against a fake local server. Needs the package anthropic. Run: python test_api.py"""
import json, os, sys, threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent / "app"), str(Path(__file__).resolve().parent)]
os.environ.update(ANTHROPIC_API_KEY="test-key-not-real")
import ai
try: import anthropic
except ImportError: print("SKIPPED: the package anthropic is not installed (requirements-api.txt)."); sys.exit(0)
GOOD = {"documents": [], "pictures": [], "suspicious": [], "conditions": [], "answers": []}; mode, seen = {}, {}
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_POST(self):
        seen.update(body=json.loads(self.rfile.read(int(self.headers["Content-Length"]))), beta=self.headers.get("anthropic-beta"), path=self.path)
        if mode["m"] != 200:
            b = json.dumps({"type": "error", "error": {"type": "x", "message": "fake"}}).encode(); self.send_response(mode["m"]); self.send_header("content-type", "application/json"); self.send_header("x-should-retry", "false"); self.send_header("content-length", str(len(b))); self.end_headers(); self.wfile.write(b); return
        self.send_response(200); self.send_header("content-type", "text/event-stream"); self.end_headers()
        def ev(t, **k): self.wfile.write(f"event: {t}\ndata: {json.dumps({'type': t, **k})}\n\n".encode())
        ev("message_start", message={"id": "m", "type": "message", "role": "assistant", "model": "fake-model", "content": [], "stop_reason": None, "stop_sequence": None, "usage": {"input_tokens": 1, "output_tokens": 1}})
        ev("content_block_start", index=0, content_block={"type": "text", "text": ""}); ev("content_block_delta", index=0, delta={"type": "text_delta", "text": json.dumps(GOOD)}); ev("content_block_stop", index=0)
        ev("message_delta", delta={"stop_reason": mode["stop"], "stop_sequence": None}, usage={"output_tokens": 5}); ev("message_stop")
s = HTTPServer(("127.0.0.1", 0), H); threading.Thread(target=s.serve_forever, daemon=True).start(); os.environ["ANTHROPIC_BASE_URL"] = f"http://127.0.0.1:{s.server_port}"
bad, logged = 0, []
def ok(n, c, why=""):
    global bad; bad += not c; print("PASS" if c else "FAIL", n, why if not c else "")
def ask(m=200, stop="end_turn", cancel=lambda: False):
    mode.update(m=m, stop=stop)
    try: return ai.ask_api([{"type": "text", "text": "documents"}, {"type": "text", "text": "task"}], cancel, logged.append)
    except (ai.AIError, ai.Cancelled) as e: return e
r = ask(); ok("an answer", r == GOOD, r); b = seen.get("body", {})
ok("request: model, schema, effort, fallback, cached documents, no tools", b.get("model") == ai.MODEL and b["output_config"]["format"]["schema"] == ai.SCHEMA and b["output_config"]["effort"] == "high" and b["fallbacks"] == "default" and "server-side-fallback-2026-07-01" in seen["beta"] and "cache_control" in b["messages"][0]["content"][0] and "tools" not in b and b["stream"] is True, b)
ok("the model is noted", logged and logged[-1]["models"] == ["fake-model"])
for code, words in ((401, "key was not accepted"), (403, "permission"), (404, "not available"), (429, "rate limit"), (400, "did not accept"), (500, "reported an error")): r = ask(code); ok(f"error {code} is explained", words in str(r), r)
ok("refusal is explained", "declined" in str(ask(stop="refusal"))); ok("a cut-off answer is not used", "cut off" in str(ask(stop="max_tokens"))); ok("can be stopped", isinstance(ask(cancel=lambda: True), ai.Cancelled))
s.shutdown(); r = None; s.server_close(); ok("no network is explained", "could not be reached" in str(ask()))
print(bad, "failures"); sys.exit(bool(bad))

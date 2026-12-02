"""Document check as a local app. Runs on this computer only and opens in the browser.
Usage: python app/server.py [--port 8770] [--data folder] [--no-browser]"""
import argparse, json, os, re, secrets, shutil, sys, threading, time, unicodedata, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit
HERE = Path(__file__).resolve().parent; TOOL = HERE.parent; sys.path[:0] = [str(HERE), str(TOOL)]
import ai
from prepare import build
from report import COUNTED, html as report_html
from verify import verify

MAX_FILE, MAX_FILES, MAX_JSON = 60_000_000, 100, 8_000_000
RUNNING = ("reading", "asking", "checking")
STATIC = {"/app.js": ("app.js", "text/javascript; charset=utf-8"), "/app.css": ("app.css", "text/css; charset=utf-8")}
ID = re.compile(r"[0-9a-f]{16}")

class Problem(Exception):
    def __init__(self, text, code=400): super().__init__(text); self.code = code

def safe_name(raw):
    n = unicodedata.normalize("NFC", raw).replace("\\", "/").split("/")[-1]
    n = re.sub(r"[\x00-\x1f\x7f<>:\"|?*]", "_", n).strip(" .")
    if not n: raise Problem("The file has no usable name.")
    stem, dot, ext = n.rpartition(".")
    return (stem[:100] + dot + ext[:10]) if dot else n[:100]

class Store:
    """One folder per check. Nothing is kept anywhere else."""
    def __init__(self, root):
        self.root = Path(root); self.root.mkdir(parents=True, exist_ok=True); os.chmod(self.root, 0o700)
        self.lock = threading.RLock(); self.cancel = set(); self.active = set()
        for c in self.list():
            if c["state"] in RUNNING: self.update(c["id"], state="failed", message="Interrupted when the app was closed. Start again to continue.")
    def dir(self, i):
        if not ID.fullmatch(i) or not (self.root / i / "check.json").is_file(): raise Problem("No such check.", 404)
        return self.root / i
    def get(self, i): return json.loads((self.dir(i) / "check.json").read_text(encoding="utf-8"))
    def write(self, path, data):
        tmp = path.with_suffix(path.suffix + ".tmp"); tmp.write_text(data if isinstance(data, str) else json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8"); os.replace(tmp, path)
    def update(self, i, **k):
        with self.lock: c = self.get(i); c.update(k); self.write(self.root / i / "check.json", c); return c
    def list(self):
        out = []
        for p in self.root.iterdir():
            if ID.fullmatch(p.name) and (p / "check.json").is_file():
                try: out.append(self.get(p.name))
                except ValueError: continue
        return sorted(out, key=lambda c: c["created"], reverse=True)
    def create(self, product, version):
        i = secrets.token_hex(8); (self.root / i / "documents").mkdir(parents=True)
        c = {"id": i, "product": product, "version": version, "state": "new", "message": "", "step": 0, "steps": len(ai.BATCHES), "created": time.time(), "route": None}
        self.write(self.root / i / "check.json", c); return c
    def files(self, i): return sorted(({"name": p.name, "size": p.stat().st_size} for p in (self.dir(i) / "documents").iterdir() if p.is_file()), key=lambda f: f["name"].lower())
    def view(self, i):
        c = self.get(i); c["files"] = self.files(i); d = self.dir(i)
        if c["state"] == "done" and (d / "result.json").is_file():
            r = json.loads((d / "result.json").read_text(encoding="utf-8")); c["counts"] = {s: sum(p["status"] == s for p in r["points"]) for s in COUNTED}; c["removed"], c["not_read"] = len(r["removed"]), len(r["not_read"]); c["attention"] = [{"kind": a["kind"], "text": a["text"]} for a in r["attention"] if a["kind"] in ("Text aimed at AI?", "Contradiction", "Transfer", "Version")]; c["lowered"] = sum(bool(n.get("second")) for p in r["points"] for n in p["needs"])
        return c
    def idle(self, i):
        if self.get(i)["state"] in RUNNING or i in self.active: raise Problem("This check is running.", 409)
    def delete(self, i): self.idle(i); shutil.rmtree(self.dir(i))

    # ---- the work
    def prepare(self, i):
        d = self.dir(i)
        if not self.files(i): raise Problem("Add at least one document first.")
        c = self.get(i); w = d / "work"; shutil.rmtree(w, ignore_errors=True)
        s = build(d / "documents", w, c["product"] or None, c["version"] or None); self.write(d / "set.json", s); return s
    def finish(self, i, parts, looks=None):
        d = self.dir(i); s = json.loads((d / "set.json").read_text(encoding="utf-8")); answers = ai.convert(parts, looks)
        for p, why in ai.pictures(s, d / "work")[1]: answers["pictures"] = [x for x in answers["pictures"] if x["picture"] != p]
        r = verify(s, answers); self.write(d / "answers.json", answers); self.write(d / "result.json", r)
        if r["errors"]: raise ai.AIError("The answers could not be used: " + "; ".join(r["errors"][:3]))
        who = self.get(i)["route"]; names = {x["id"]: x["name"] for x in ai.routes()}; log = [json.loads(l) for l in (d / "log.jsonl").read_text().splitlines()] if (d / "log.jsonl").exists() else []
        models = sorted({m for x in log for m in x.get("models", [])})
        self.write(d / "report.html", report_html(r, None, f"Answers by AI: {names.get(who, 'unknown')}{' (' + ', '.join(models) + ')' if models else ''}. Code has checked that the quotes exist, not that they support the answers." + ("" if looks is not None else " No second look was made.")))
        self.update(i, state="done", message="", example=False)
    def start(self, i, route):
        if route not in ai.ASK or not next(x["ok"] for x in ai.routes() if x["id"] == route): raise Problem("This way of asking is not available.")
        with self.lock:
            self.idle(i)
            if not self.files(i): raise Problem("Add at least one document first.")
            self.active.add(i); self.cancel.discard(i); self.update(i, state="reading", route=route, message="", step=0)
        threading.Thread(target=self.work, args=(i, route), daemon=True).start()
    def work(self, i, route):
        d = self.dir(i)
        try:
            s = self.prepare(i); key = json.dumps([route, ai.MODEL, s["product"], s["version"], {k: x["sha256"] for k, x in s["docs"].items()}])
            part = d / "parts.json"; old = json.loads(part.read_text(encoding="utf-8")) if part.exists() else {}
            same = old.get("key") == key      # continue only if nothing has changed
            done, seen = (old.get("parts", []), old.get("looks", [])) if same else ([], [])
            if not done: (d / "log.jsonl").unlink(missing_ok=True)
            self.update(i, state="asking", step=len(done), steps=len(ai.BATCHES)); kept = {"key": key, "parts": done, "looks": seen, "looks_for": old.get("looks_for") if same else None}
            def progress(k, **new):
                self.update(i, step=k)
                if new: kept.update(new); self.write(part, kept)
            def log(x):
                with open(d / "log.jsonl", "a", encoding="utf-8") as f: f.write(json.dumps(x) + "\n")
            parts = ai.ask_all(route, s, d / "work", progress, lambda: i in self.cancel, log, done)
            first = verify(s, ai.convert(parts)); tasks = ai.look_tasks(s, first)
            asked = __import__("hashlib").sha256(json.dumps(tasks).encode()).hexdigest()
            if kept.get("looks_for") != asked: seen = []; kept.update(looks=[], looks_for=asked)   # a second look about other points is of no use
            self.update(i, steps=len(ai.BATCHES) + len(tasks), step=len(ai.BATCHES) + len(seen))
            looks = ai.second_look(route, s, d / "work", tasks, progress, lambda: i in self.cancel, log, seen)
            self.update(i, state="checking"); self.finish(i, parts, looks)
        except ai.Cancelled: self.update(i, state="failed", message="Stopped. Answers received so far are kept; start again to continue.")
        except (ai.AIError, Problem) as e: self.update(i, state="failed", message=str(e))
        except Exception as e: print("unexpected:", repr(e), file=sys.stderr); self.update(i, state="failed", message=f"Something went wrong ({type(e).__name__}).")
        finally: self.active.discard(i); self.cancel.discard(i)
    def prompt(self, i): self.idle(i); s = self.prepare(i); self.update(i, route="paste"); return ai.whole_prompt(s)
    def paste(self, i, text):
        self.idle(i); d = self.dir(i)
        if not (d / "set.json").exists() or self.get(i)["route"] != "paste": raise Problem("Copy the prompt first.")
        s = json.loads((d / "set.json").read_text(encoding="utf-8")); now = build(d / "documents", None, s["product"], s["version"])
        if {k: x["sha256"] for k, x in now["docs"].items()} != {k: x["sha256"] for k, x in s["docs"].items()}: raise Problem("The documents have changed since the prompt was copied. Copy it again.")
        (d / "log.jsonl").unlink(missing_ok=True)
        try: self.finish(i, [ai.parse(text)])
        except ai.AIError as e: raise Problem(str(e))

    def examples(self):
        """The seven invented sets with ready answers, so that the app can be shown without AI."""
        sys.path.insert(0, str(TOOL / "demo"))
        try: import answers, build_sets; from build_demo import NOTICE; from verify import POINTS
        except ImportError as e: raise Problem(f"The examples need the package {e.name}.")
        for f in reversed(build_sets.SETS):
            a = getattr(answers, f.__name__); i = self.create(a["product"], a["version"] or "")["id"]; d = self.root / i
            try:
                f(d / "documents")
                for p in (d / "documents").glob("*.*x"): build_sets.fill.anonymise(p)
                s = self.prepare(i); ready = answers.build(f.__name__, POINTS["points"]); r = verify(s, ready)
                if r["errors"] or r["removed"]: raise Problem("The examples do not match this version.")
                self.write(d / "answers.json", ready); self.write(d / "result.json", r); self.write(d / "report.html", report_html(r, None, NOTICE)); self.update(i, state="done", example=True)
            except StopIteration: shutil.rmtree(d); raise Problem("The examples need the blank forms in the templates folder next to the tool.")
            except BaseException: shutil.rmtree(d, ignore_errors=True); raise

def handler(store, token, port):
    hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
    class H(BaseHTTPRequestHandler):
        server_version, sys_version, protocol_version = "doccheck", "", "HTTP/1.1"
        def log_message(self, *a): pass
        def send(self, code, body, kind="application/json; charset=utf-8", extra=()):
            b = body if isinstance(body, bytes) else (body if isinstance(body, str) else json.dumps(body, ensure_ascii=False)).encode()
            self.send_response(code)
            for k, v in (("Content-Type", kind), ("Content-Length", str(len(b))), ("X-Content-Type-Options", "nosniff"), ("Cache-Control", "no-store"), ("Referrer-Policy", "no-referrer"), ("X-Frame-Options", "DENY"), *extra): self.send_header(k, v)
            if code >= 400: self.close_connection = True; self.send_header("Connection", "close")
            self.end_headers(); self.wfile.write(b)
        def body(self, limit):
            try: n = int(self.headers.get("Content-Length", ""))
            except ValueError: raise Problem("No length given.", 411)
            if n < 0 or n > limit: raise Problem("Too large.", 413)
            b = self.rfile.read(n)
            if len(b) != n: raise Problem("The upload was cut off.")
            return b
        def allowed(self):
            # other web pages, and names pointed at this computer, must not reach the app
            if self.headers.get("Host") not in hosts: raise Problem("Not allowed.", 403)
            if self.headers.get("Sec-Fetch-Site", "same-origin") not in ("same-origin", "none"): raise Problem("Not allowed.", 403)
        def signed_in(self):
            m = re.search(rf"(?:^|;\s*)doccheck_{port}=([^;]+)", self.headers.get("Cookie", ""))
            if not m or not secrets.compare_digest(m.group(1).encode(), token.encode()): raise Problem("Open the app from its own window or start it again.", 403)
        def run(self, f):
            try: self.allowed(); f()
            except Problem as e: self.send(e.code, {"error": str(e)})
            except (BrokenPipeError, ConnectionResetError): pass
            except Exception as e: print("unexpected:", repr(e), file=sys.stderr); self.send(500, {"error": f"Something went wrong ({type(e).__name__})."})
        def do_GET(self): self.run(self.get)
        def do_POST(self): self.run(self.change)
        def do_PUT(self): self.run(self.change)
        def do_DELETE(self): self.run(self.change)
        def get(self):
            u = urlsplit(self.path); p = u.path
            if p == "/open":
                if not secrets.compare_digest(u.query.encode(), token.encode()): raise Problem("Open the app from its own window or start it again.", 403)
                return self.send(303, "", extra=(("Location", "/"), ("Set-Cookie", f"doccheck_{port}={token}; HttpOnly; SameSite=Strict; Path=/")))
            self.signed_in()
            if p == "/": return self.send(200, (HERE / "index.html").read_bytes(), "text/html; charset=utf-8", (("Content-Security-Policy", "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"),))
            if p in STATIC: return self.send(200, (HERE / STATIC[p][0]).read_bytes(), STATIC[p][1])
            if p == "/api/info": return self.send(200, {"routes": ai.routes(), "model": ai.MODEL, "data": str(store.root), "max_file": MAX_FILE})
            if p == "/api/checks": return self.send(200, [store.view(c["id"]) for c in store.list()])
            m = re.fullmatch(r"/api/checks/([0-9a-f]{16})", p)
            if m: return self.send(200, store.view(m[1]))
            m = re.fullmatch(r"/report/([0-9a-f]{16})(/download)?", p)
            if m:
                f = store.dir(m[1]) / "report.html"
                if store.get(m[1])["state"] != "done" or not f.is_file(): raise Problem("There is no report yet.", 404)
                return self.send(200, f.read_bytes(), "text/html; charset=utf-8", (("Content-Disposition", "attachment; filename=document-check.html"),) if m[2] else (("Content-Security-Policy", "sandbox allow-same-origin; script-src 'none'"),))
            raise Problem("No such page.", 404)
        def change(self):
            self.signed_in(); p = urlsplit(self.path).path; how = self.command
            if self.headers.get("Origin") not in {f"http://{x}" for x in hosts}: raise Problem("Not allowed.", 403)
            data = lambda: self.json()
            if how == "POST" and p == "/api/checks":
                d = data(); return self.send(200, store.create(*(str(d.get(k) or "").strip()[:100] for k in ("product", "version"))))
            if how == "POST" and p == "/api/examples": store.examples(); return self.send(200, {})
            m = re.fullmatch(r"/api/checks/([0-9a-f]{16})(?:/(\w+))?(?:/([^/]+))?", p)
            if not m: raise Problem("No such page.", 404)
            i, what, name = m.groups(); store.dir(i)
            if what == "files" and name:
                store.idle(i); n = safe_name(unquote(name, errors="replace")); f = store.dir(i) / "documents" / n
                if how == "PUT":
                    if not f.exists() and len(store.files(i)) >= MAX_FILES: raise Problem(f"At most {MAX_FILES} documents.")
                    b = self.body(MAX_FILE)
                    if f.exists() and f.read_bytes() != b: raise Problem("There is already another document with this name. Rename or remove it first.", 409)
                    f.write_bytes(b)
                elif how == "DELETE": f.unlink(missing_ok=True)
                else: raise Problem("No such page.", 404)
                store.update(i, state="new", message="", example=False)
            elif how == "DELETE" and not what: store.delete(i); return self.send(200, {})
            elif how == "POST" and what == "start":
                d = data()
                if d.get("agreed") is not True: raise Problem("Confirm first that these documents may be given to the AI.")
                store.start(i, d.get("route"))
            elif how == "POST" and what == "stop": store.cancel.add(i) if i in store.active else None
            elif how == "POST" and what == "prompt":
                if data().get("agreed") is not True: raise Problem("Confirm first that these documents may be given to the AI.")
                return self.send(200, {"prompt": store.prompt(i)})
            elif how == "POST" and what == "paste": store.paste(i, str(data().get("text") or ""))
            else: raise Problem("No such page.", 404)
            self.send(200, store.view(i))
        def json(self):
            try: d = json.loads(self.body(MAX_JSON) or b"{}")
            except ValueError: raise Problem("Not understood.")
            if not isinstance(d, dict): raise Problem("Not understood.")
            return d
    return H

def serve(data, port=8770, token=None):
    """-> (server, address to open). Takes the next free port if this one is taken."""
    token = token or secrets.token_urlsafe(24); store = Store(data)
    for k in range(port, port + 20) if port else [0]:
        try: s = ThreadingHTTPServer(("127.0.0.1", k), BaseHTTPRequestHandler); break
        except OSError: continue
    else: raise SystemExit("No free port.")
    s.daemon_threads = True; s.store = store; s.RequestHandlerClass = handler(store, token, s.server_port)
    return s, f"http://127.0.0.1:{s.server_port}/open?{token}"

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--port", type=int, default=8770); a.add_argument("--data", default=str(TOOL / "data")); a.add_argument("--no-browser", action="store_true"); a = a.parse_args()
    s, url = serve(a.data, a.port)
    print("Document check is running on this computer. Address:\n  " + url + "\nClose this window or press Ctrl+C to stop.", flush=True)
    if not a.no_browser: threading.Timer(.5, webbrowser.open, [url]).start()
    try: s.serve_forever()
    except KeyboardInterrupt: print("\nStopped.")

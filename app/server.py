#!/usr/bin/env python3
"""StudyLab — local study app server for the active course.

Serves static/index.html and a small JSON API (see docs/PROTOCOL.md):
  GET  /api/content   course info, tracks and lessons (tests and solutions stripped)
  GET  /api/state     learner state (state.json)
  POST /api/state     replace learner state (written atomically)
  POST /api/run       run code against a challenge's hidden tests (flat, part or synthesis);
                      logs a code_run event with lesson_id + part_id
  POST /api/event     append one event to events.ndjson
  POST /api/outbox    write a message for the tutor into outbox/ (+ matching event)
  GET  /api/whoami    which course folder this server shows (used by `labctl open`)
  GET  /api/report    markdown activity report (?since=all|ISO|24h|7d)
Stdlib only. Binds 127.0.0.1, and only answers this app's own page: /api/run executes code, so a request from
another website (or a domain pointed at 127.0.0.1) is refused.
"""
from __future__ import annotations

import hashlib
import json
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import labcore as core
import labexam
import labreport

PORT = int(os.environ.get("STUDYLAB_PORT", "8765"))
# code_run is logged server-side; tutor events come from labctl; questions arrive via /api/outbox
CLIENT_EVENT_TYPES = core.EVENT_TYPES - {"code_run", "question"} - core.TUTOR_EVENT_TYPES
OUTBOX_KINDS = {"request_next", "question"}
APP = core.app_version()          # the code this process started with; `labctl` compares it after an update
LOCAL_HOSTS = {"127.0.0.1", "localhost", "::1"}
MAX_NOTE = 4000
STUCK_RUNS = 5                    # tries on one workshop step before the page offers a way through (also in index.html)


def handle_run(data: dict) -> tuple[int, dict]:
    challenge_id = str(data.get("challenge_id") or "")
    code = data.get("code")
    if not isinstance(code, str) or not code.strip():
        return 400, {"error": "code is required"}
    if len(code) > core.MAX_CODE:
        return 400, {"error": "code too long"}
    if not challenge_id:
        res = core.run_python(code, stdin=str(data.get("stdin") or ""))
        res["passed"] = None
        return 200, res
    mod, unit_key, ch = core.find_challenge(challenge_id)
    if ch is None:
        return 404, {"error": "unknown challenge"}
    if not ch.get("tests"):           # never run it unchecked and call it a failed try
        return 200, {"error": "This exercise can't be checked right now. It's not your code. Please tell your tutor."}
    res = core.run_challenge(code, ch)
    attempt = core.count_code_runs(challenge_id) + 1
    core.append_event({
        "type": "code_run", "lesson_id": mod.get("id"), "part_id": core.event_part_id(unit_key),
        "challenge_id": challenge_id,
        "passed": res["passed"], "attempt": attempt, "elapsed_ms": res["elapsed_ms"],
        "error": core.error_summary(res), **({"mode": "review"} if data.get("mode") == "review" else {}),
    })
    res["attempt"] = attempt
    if core.is_workshop(mod) and not res["passed"] and attempt >= STUCK_RUNS and ch.get("solution"):
        res["way"] = ch["solution"]      # the next step needs this one, so nobody gets stuck here for good
    return 200, res


def handle_event(data: dict) -> tuple[int, dict]:
    if data.get("type") not in CLIENT_EVENT_TYPES:
        return 400, {"error": f"type must be one of {sorted(CLIENT_EVENT_TYPES)}"}
    if data.get("type") == "feel" and data.get("rating") not in core.FEEL_RATINGS:
        return 400, {"error": f"feel needs rating {'|'.join(core.FEEL_RATINGS)}"}
    data.pop("ts", None)  # server clock is the single source of time
    try:
        ev = core.append_event(data)
    except ValueError as e:
        return 400, {"error": str(e)}
    return 200, {"ok": True, "event": ev}


def handle_outbox(data: dict) -> tuple[int, dict]:
    kind = data.get("kind")
    if kind not in OUTBOX_KINDS:
        return 400, {"error": f"kind must be one of {sorted(OUTBOX_KINDS)}"}
    if kind == "question" and not str(data.get("note") or "").strip():
        return 400, {"error": "a question needs a note"}
    msg = {k: data[k] for k in ("lesson_id", "part_id", "question_id", "challenge_id", "note")
           if data.get(k) is not None}
    if len(str(msg.get("note", ""))) > MAX_NOTE:
        return 400, {"error": "note too long"}
    path = core.write_outbox(kind, msg)
    core.append_event(dict(msg, type=kind))
    return 200, {"ok": True, "file": f"outbox/{path.name}"}


_state_lock = threading.Lock()


def state_rev() -> str:
    """Fingerprint of state.json, so a tab can tell that its copy is out of date."""
    try:
        return hashlib.sha256(core.STATE.read_bytes()).hexdigest()[:16]
    except OSError:
        return "none"


def handle_state_write(data: dict, base: str | None = None) -> tuple[int, dict]:
    """Replace the state. `base` (If-Match) is the revision the page started from; if the file has moved on since
    (another tab), refuse instead of overwriting that progress."""
    if not isinstance(data.get("modules"), dict):
        return 400, {"error": "refusing to write state without a modules object"}
    with _state_lock:
        if base is not None and base != state_rev():
            return 409, {"error": "progress was changed somewhere else (another tab?)"}
        core.write_json_atomic(core.STATE, data)
        return 200, {"ok": True, "rev": state_rev()}


def local_request(host: str | None, origin: str | None) -> bool:
    """True if the request is addressed to this machine and, when a page sent it, that page is ours."""
    try:
        ok = urlparse(f"//{host or ''}").hostname in LOCAL_HOSTS
    except ValueError:
        return False
    return ok and (origin is None or origin == f"http://{host}")


POST_ROUTES = {
    "/api/state": handle_state_write,
    "/api/run": handle_run,
    "/api/event": handle_event,
    "/api/outbox": handle_outbox,
}


class Handler(BaseHTTPRequestHandler):
    server_version = "StudyLab/1.0"

    def log_message(self, fmt, *args):
        pass

    def _send(self, status: int, body, content_type: str = "application/json", headers: dict | None = None):
        if isinstance(body, (dict, list)):
            raw = json.dumps(body).encode("utf-8")
        elif isinstance(body, str):
            raw = body.encode("utf-8")
        else:
            raw = body
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(raw)

    def _read_json(self) -> dict | None:
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            n = 0
        if n <= 0 or n > 5_000_000:
            return None
        try:
            data = json.loads(self.rfile.read(n).decode("utf-8"))
            return data if isinstance(data, dict) else None
        except Exception:
            return None

    def _is_ours(self) -> bool:
        if local_request(self.headers.get("Host"), self.headers.get("Origin")):
            return True
        self._send(403, {"error": "only this app's own page may use this server"})
        return False

    def do_GET(self):
        if not self._is_ours():
            return
        url = urlparse(self.path)
        path = url.path
        if path in ("/", "/index.html"):
            p = core.STATIC / "index.html"
            self._send(200, p.read_bytes(), "text/html; charset=utf-8")
        elif path in ("/math.js", "/exam.js"):
            self._send(200, (core.STATIC / path[1:]).read_bytes(), "text/javascript; charset=utf-8")
        elif path.startswith("/pictures/") and core.PICTURE_FILE.match(path[10:]) and (core.DATA / "pictures" / path[10:]).is_file():
            # a picture is only ever a picture: an .svg can hold scripts, and this stops them
            self._send(200, (core.DATA / "pictures" / path[10:]).read_bytes(), core.PICTURE_TYPES[path.rsplit(".", 1)[1]],
                       {"Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; sandbox", "X-Content-Type-Options": "nosniff"})
        elif path == "/api/bank":
            bank = labexam.load_bank()
            self._send(200, {**bank, "drills": labexam.drills_for_browser(bank["drills"])})
        elif path == "/api/content":
            self._send(200, {**core.load_client_content(), "app": APP})
        elif path == "/api/state":
            with _state_lock:
                state, rev = core.load_state(), state_rev()
            self._send(200, state, headers={"ETag": rev})
        elif path == "/api/whoami":
            self._send(200, {"data": str(core.DATA), "app": APP, "pid": os.getpid()})
        elif path == "/api/report":
            since = (parse_qs(url.query).get("since") or ["all"])[0]
            try:
                self._send(200, labreport.build_report(since), "text/markdown; charset=utf-8")
            except ValueError as e:
                self._send(400, {"error": f"bad since: {e}"})
        elif path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
        else:
            self._send(404, {"error": "not found"})

    def do_POST(self):
        path = urlparse(self.path).path
        route = POST_ROUTES.get(path)
        if route is None:
            self._send(404, {"error": "not found"})
            return
        data = self._read_json()
        if not self._is_ours():
            return
        if self.headers.get_content_type() != "application/json":
            self._send(415, {"error": "send application/json"})
            return
        if data is None:
            self._send(400, {"error": "body must be a JSON object"})
            return
        status, body = route(data, self.headers.get("If-Match")) if route is handle_state_write else route(data)
        self._send(status, body)


def main():
    if core.DATA is None or not core.DATA.exists():
        raise SystemExit("No course selected. Create one with:  python3 app/labctl.py init <name>\n"
                         "or pick one with:  python3 app/labctl.py use <name>")
    httpd = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    info = core.course_info()
    print(f"StudyLab · course '{info['name']}' on http://127.0.0.1:{PORT}\n"
          f"  runner: {core.PYTHON}\n  data:   {core.DATA}", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()

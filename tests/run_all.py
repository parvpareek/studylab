#!/usr/bin/env python3
"""End-to-end test of the tutor lifecycle. Stdlib only; needs Python 3.10+.

Plays both sides against a throwaway STUDYLAB_HOME: the tutor (labctl) and the learner (the app's HTTP
API). Never touches ~/.studylab.

    python3 tests/run_all.py
"""
from __future__ import annotations

import argparse
import contextlib
import copy
import io
import json
import re
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TEMPLATES = REPO / "teacher" / "templates"
HOME = Path(tempfile.mkdtemp(prefix="studylab-test-"))
ENV = dict(os.environ, STUDYLAB_HOME=str(HOME), STUDYLAB_PYTHON=sys.executable)
for k in ("STUDYLAB_COURSE", "STUDYLAB_DATA"):
    ENV.pop(k, None)
RESULTS: list = []


def check(cond, msg):
    RESULTS.append((bool(cond), msg))
    print(("PASS " if cond else "FAIL ") + msg)


def labctl(*args, ok=True) -> subprocess.CompletedProcess:
    r = subprocess.run([sys.executable, str(REPO / "app" / "labctl.py"), *args], env=ENV, cwd=REPO,
                       capture_output=True, text=True, timeout=300)
    if ok and r.returncode != 0:
        print(r.stdout, r.stderr)
    return r


def next_step() -> dict:
    return json.loads(labctl("next", "--json").stdout)


def course() -> Path:
    return HOME / "courses" / "py"


def write(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def api(method: str, path: str, body=None):
    req = urllib.request.Request(BASE + path, method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            raw = r.read().decode()
            return r.status, (json.loads(raw) if r.headers.get_content_type() == "application/json" else raw)
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode() or "{}")


def raw_post(path: str, body: dict, **headers) -> int:
    req = urllib.request.Request(BASE + path, method="POST", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", **{k.replace("_", "-"): v for k, v in headers.items()}})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code


def server_guards():
    """The server runs code, so only its own page may talk to it; and one tab can't overwrite another's progress."""
    run = {"code": "print(1)"}
    check(raw_post("/api/run", run, Origin="https://evil.example") == 403, "server refuses a request from another website")
    check(raw_post("/api/run", run, Host="evil.example") == 403, "server refuses a foreign Host (DNS rebinding)")
    check(raw_post("/api/run", run, Origin="null") == 403, "server refuses an opaque origin (sandboxed page, file://)")
    check(raw_post("/api/run", run, Content_Type="text/plain") == 415, "server refuses non-JSON posts (no-preflight forms)")
    check(raw_post("/api/run", run, Origin=BASE) == 200, "the app's own page can run code")
    check(api("POST", "/api/outbox", {"kind": "feedback", "signal": "harder"})[0] == 400, "the old harder/easier message is gone")
    with urllib.request.urlopen(BASE + "/api/state", timeout=10) as r:
        rev, state = r.headers["ETag"], json.loads(r.read())
    state.setdefault("modules", {})
    check(raw_post("/api/state", dict(state, tab="one"), If_Match=rev) == 200, "saving from the current revision works")
    check(raw_post("/api/state", dict(state, tab="two"), If_Match=rev) == 409, "a tab with an old copy can't overwrite newer progress")
    check(api("GET", "/api/state")[1].get("tab") == "one", "the newer progress is kept")
    check(raw_post("/api/state", state) == 200, "saving without a revision still works")


def event(ev: dict):
    status, body = api("POST", "/api/event", ev)
    assert status == 200, (status, body)


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def has_secret(node) -> bool:
    if isinstance(node, dict):
        return any(k in ("tests", "solution") for k in node) or any(has_secret(v) for v in node.values())
    if isinstance(node, list):
        return any(has_secret(v) for v in node)
    return False


# A small tutor-written parts lesson tagged with curriculum concepts.
LESSON = {
    "id": "PY1", "track": "PY", "order": 1, "title": "Names and references", "subtitle": "test lesson",
    "concepts": ["py.basics.references"],
    "intro": {"title": "Why your list changed", "brief": "A list changed behind your back.", "goals": ["Predict aliasing"]},
    "parts": [
        {"id": "PY1-p1", "title": "Two names, one list", "brief": "`b = a` adds a name.", "concepts": ["py.basics.references"],
         "quiz": [{"id": f"PY1-p1-q{i}", "type": "mcq", "prompt": f"Q{i}", "options": ["a", "b"], "answer": 0,
                   "explanation": "because"} for i in range(1, 4)],
         "challenges": [{"id": "PY1-p1-c1", "kind": "fix", "title": "Copy it", "prompt": "Return a copy.",
                         "template": "def dup(xs):\n    return xs\n", "solution": "def dup(xs):\n    return list(xs)\n",
                         "tests": "a = [1]\nb = dup(a)\nassert b == [1] and b is not a, 'must be a new list'\nprint('TESTS PASSED')\n"}]},
        {"id": "PY1-p2", "title": "Default arguments", "brief": "Defaults are evaluated once.", "concepts": ["py.functions.defaults"],
         "quiz": [{"id": "PY1-p2-q1", "type": "short", "prompt": "When are defaults evaluated?", "accept": ["once", "at def time"],
                   "explanation": "When def runs."}]},
    ],
    "synthesis": {"quiz": [{"id": "PY1-S-q1", "type": "mcq", "prompt": "S1", "options": ["x", "y"], "answer": 1, "explanation": "y"}],
                  "explain_prompt": "Explain aliasing."},
    "source": {"generated_by": "test", "created_at": "2026-01-07T00:00:00Z", "reason": "next in plan"},
}


def lifecycle():
    global BASE
    check(next_step()["step"] == "init", "no course → next = init")
    r = labctl("init", "py", "--title", "Python", "--subject", "Python")
    check(r.returncode == 0 and (course() / "course.json").exists(), "init creates the course and makes it active")
    check(labctl("init", "py", ok=False).returncode == 1, "init refuses an existing course")
    check(labctl("init", "Bad Name!", ok=False).returncode == 2, "init rejects a bad course name")
    check(next_step()["step"] == "onboard", "fresh course → onboard")

    profile = json.loads((TEMPLATES / "profile.json").read_text())
    write(course() / "learner" / "profile.json", profile)
    check(next_step()["step"] == "onboard", "draft profile → still onboard")
    profile["status"] = "complete"
    write(course() / "learner" / "profile.json", profile)
    check(all((course() / f).exists() for f in ("plan/target.md", "learner/notes.md", "learner/mistakes.md")),
          "init writes target, notes and mistakes templates")
    st = next_step()
    check(st["step"] == "onboard" and any("target.md is draft" in p for p in st["problems"]),
          "complete profile but draft target → still onboard")
    target = (course() / "plan" / "target.md").read_text()
    (course() / "plan" / "target.md").write_text("\n".join(l for l in target.splitlines() if "<!-- draft:" not in l)
                                                 .replace("<one line in the learner's words>", "Read team Python code"))
    check(next_step()["step"] == "diagnose", "complete profile + agreed target → diagnose")
    b = labctl("brief").stdout
    check("## Target" in b and "Read team Python code" in b and "## Worth a look" in b and "next step: diagnose" in b,
          "brief shows the target, flags and the next step")

    r = labctl("push", str(TEMPLATES / "diagnostic-lesson.md"))
    check(r.returncode == 0, "diagnostic template pushes (validates with real code-free predict questions)")
    st = next_step()
    check(st["step"] == "wait" and "placement" in st["reason"], "placement pushed, not taken → wait")

    port = free_port()
    BASE = f"http://127.0.0.1:{port}"
    srv = subprocess.Popen([sys.executable, str(REPO / "app" / "server.py")], env=dict(ENV, STUDYLAB_PORT=str(port)),
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    try:
        for _ in range(50):
            try:
                urllib.request.urlopen(BASE + "/api/state", timeout=1)
                break
            except Exception:
                time.sleep(0.1)
        server_guards()
        learner_and_tutor()
    finally:
        srv.terminate()
        out = srv.communicate(timeout=10)[0]
        check("Traceback" not in out, "server logged no tracebacks")


def learner_and_tutor():
    status, content = api("GET", "/api/content")
    check(status == 200 and content["course"]["title"] == "Python", "/api/content carries the course title")
    diag = next(m for m in content["modules"] if m["id"] == "PY0-placement")
    check(diag.get("role") == "diagnostic" and not has_secret(content), "diagnostic served with role; no tests/solutions leak")
    check(api("POST", "/api/event", {"type": "tutor_note", "action": "plan", "text": "x"})[0] == 400,
          "browser can't post tutor events")

    # learner takes the placement check
    for q in diag["quiz"]:
        event({"type": "answer", "lesson_id": diag["id"], "question_id": q["id"], "correct": q["id"] in ("PY0-q1", "PY0-q4"),
               "given": "x" if q["id"] != "PY0-q2" else "I don't know", "mode": "module", "seconds": 40 if q["id"] == "PY0-q4" else 8})
    event({"type": "quiz_finished", "lesson_id": diag["id"], "score": 2, "total": len(diag["quiz"]), "mode": "module"})
    st = next_step()
    check(st["step"] == "plan", "placement taken → plan")
    took = {a["question"]: a for a in st["placement"]["answers"]}
    check(st["placement"]["usual_seconds_when_right"] == 24 and took["PY0-q4"]["seconds"] == 40 and took["PY0-q2"]["said"] == "I don't know",
          "the plan step shows what was right, how long it took, and what they said they don't know")

    cur = json.loads((TEMPLATES / "curriculum.json").read_text())
    write(course() / "plan" / "curriculum.json", cur)
    check(next_step()["step"] == "plan", "draft curriculum → still plan")
    bad = copy.deepcopy(cur)
    bad["concepts"][1]["prereqs"] = ["py.functions.closures"]       # listed later → order error
    bad["concepts"][2]["track"] = "NOPE"
    write(course() / "plan" / "curriculum.json", bad)
    out = labctl("check", ok=False).stdout
    check("must be listed earlier" in out and "is not in tracks" in out, "check catches prereq order and unknown track")
    cur.update(status="approved", approved_at="2026-01-06T19:00:00Z")
    write(course() / "plan" / "curriculum.json", cur)
    check(labctl("check").returncode == 0, "approved templates pass check")
    labctl("journal", "plan", "approved 10 concepts")
    st = next_step()
    check(st["step"] == "break_down" and st["skill"]["id"] == "py.basics.references" and "tree-splitter" in st["playbook"], "approved plan → look closely at the next skill first")
    steps = HOME / "steps.json"
    write(steps, {"change": [{"id": "py.basics.references", "steps": [str(i) for i in range(9)]}]})
    check("split it" in labctl("tree", "--apply", str(steps), "--because", "x", ok=False).stdout, "nine steps is more than one skill")
    write(steps, {"change": [{"id": "py.basics.references", "steps": ["a name points at a value", "two names, one list", "copying"]}]})
    labctl("tree", "--apply", str(steps), "--because", "looked closely")
    st = next_step()
    check(st["concepts"][0].get("steps", [None])[0] == "a name points at a value", "its steps reach the lesson's writer")
    check(st["step"] == "author" and st["concepts"][0]["id"] == "py.basics.references"
          and st["concepts"][0]["teach_at"].startswith("understand how it works"), "approved plan → author; first concept skips tested_out, teaches at its area's chosen depth")
    check("PY" in [t["id"] for t in api("GET", "/api/content")[1]["tracks"]], "curriculum tracks show up as app tracks")

    # tutor writes a lesson
    draft = HOME / "PY1.json"
    bad_tags = copy.deepcopy(LESSON)
    bad_tags["parts"][0]["concepts"] = ["py.nope"]
    write(draft, bad_tags)
    check("concept ids not in plan/curriculum.json: ['py.nope']" in labctl("validate", str(draft)).stdout,
          "validate warns on concept ids missing from the curriculum")
    write(draft, LESSON)
    r = labctl("push", str(draft), ok=False)
    check(r.returncode == 1 and "--because" in r.stdout and "PY1-p1:" in r.stdout, "push refuses a new part that breaks the house rules, and says which")
    r = labctl("push", str(draft), "--because", "a tiny test lesson")
    check(r.returncode == 0 and "a tiny test lesson" in (course() / "plan" / "journal.md").read_text(), "tagged parts lesson pushes with a reason, which is journaled")
    check(labctl("push", str(draft), "--replace").returncode == 0, "parts already in the course aren't held to the new rules")
    tagged = [c for c in json.loads((course() / "plan" / "curriculum.json").read_text())["concepts"]
              if "PY1" in (c.get("modules") or [])]
    check(tagged and all(c["status"] in ("active", "mastered", "tested_out", "skipped") for c in tagged),
          "push links tagged concepts to the lesson and marks todo ones active (no hand-editing)")
    cid = tagged[0]["id"]
    check(labctl("concept", cid, "--status", "mastered").returncode == 0 and
          next(c for c in json.loads((course() / "plan" / "curriculum.json").read_text())["concepts"] if c["id"] == cid)["status"] == "mastered",
          "labctl concept sets a status")
    labctl("concept", cid, "--status", "active")
    check(labctl("concept", "py.nope", "--status", "mastered", ok=False).returncode == 2, "labctl concept rejects unknown ids")
    check(next_step()["step"] == "wait", "lesson queued → wait")

    # learner asks a question
    s, body = api("POST", "/api/outbox", {"kind": "question", "note": "Why is b changed too?", "lesson_id": "PY1",
                                          "part_id": "PY1-p1", "question_id": "PY1-p1-q2"})
    check(s == 200 and api("POST", "/api/outbox", {"kind": "question", "note": " "})[0] == 400,
          "Ask tutor accepted with context; empty question refused")
    st = next_step()
    check(st["step"] == "answer" and st["messages"][0]["question_id"] == "PY1-p1-q2", "question waiting → answer (with context)")
    labctl("outbox", "--done", st["messages"][0]["file"])
    check(next_step()["step"] == "wait" and (course() / "outbox" / "done" / st["messages"][0]["file"]).exists(),
          "outbox --done archives it → back to wait")

    # learner does part 1: all right first try, challenge in 1 run
    for i in range(1, 4):
        event({"type": "answer", "lesson_id": "PY1", "part_id": "PY1-p1", "question_id": f"PY1-p1-q{i}", "correct": True,
               "given": "A. a", "mode": "module"})
    s, run = api("POST", "/api/run", {"challenge_id": "PY1-p1-c1", "code": "def dup(xs):\n    return xs[:]\n"})
    check(s == 200 and run["passed"], "learner's challenge run passes through the server")
    event({"type": "part_finished", "lesson_id": "PY1", "part_id": "PY1-p1"})
    st = next_step()
    check(st["step"] == "adapt" and st["recent_units"][-1]["part_id"] == "PY1-p1" and st["recent_units"][-1]["first_try"] == 1.0,
          "part finished → adapt, with the recent units as facts")
    mastery = json.loads(labctl("mastery", "--json").stdout)
    ref = mastery["concepts"]["py.basics.references"]
    check(ref["first_ok"] == ref["first_try"] >= 3 and ref["challenges"]["PY1-p1-c1"]["passed_on"] == 1
          and "status" not in ref, "mastery gives facts (all right first try, passed on run 1), no verdict label")
    labctl("journal", "adapt", "references solid; pace unchanged")
    check(next_step()["step"] == "wait", "journaled adapt → wait")

    # a course from before an update catches up once, and nothing else changes
    cf = course() / "course.json"
    info = json.loads(cf.read_text())
    check(info["method"] >= 2, "a new course starts with today's way of teaching")
    cf.write_text(json.dumps({k: v for k, v in info.items() if k != "method"}))
    st = next_step()
    check(st["step"] == "update" and "unopened" in st and "not_solid" in st, "an older course gets the update step first")
    before = (course() / "state.json").read_text()
    labctl("journal", "update", "rewrote unopened parts")
    check(next_step()["step"] == "wait" and json.loads(cf.read_text())["title"] == info["title"]
          and (course() / "state.json").read_text() == before, "journal update: the step goes away, progress untouched")

    # explain-back is gone: old ones stay readable, and never hold the tutor up
    event({"type": "explain", "lesson_id": "PY1", "text": "Two names can point to one list."})
    check(next_step()["step"] == "wait", "an old explain-back holds nothing up")

    # an exercise with no way to check it is never run and never counted as a failed try
    old = course() / "lessons" / "OLD1.json"
    old.write_text(json.dumps({"id": "OLD1", "title": "Old", "track": "PY", "brief": "x", "quiz": [], "challenges": [{"id": "OLD1-c1", "title": "t", "prompt": "p", "template": ""}]}))
    log = course() / "events.ndjson"
    n = len(log.read_text().splitlines())
    res = api("POST", "/api/run", {"challenge_id": "OLD1-c1", "code": "print(1)"})
    check("not your code" in json.dumps(res) and len(log.read_text().splitlines()) == n, "an exercise that can't be checked says so, and isn't counted")
    old.unlink()
    with open(log, "a", encoding="utf-8") as f:
        f.write(json.dumps({"ts": "2026-12-25T00:00:00Z", "type": "code_run", "lesson_id": "PY1", "part_id": "PY1-p1", "challenge_id": "PY1-p1-c1", "passed": False, "attempt": 9, "error": "Exited 0 but did not print TESTS PASSED"}) + "\n")
    check(json.loads(labctl("mastery", "--json").stdout)["concepts"]["py.basics.references"]["challenges"]["PY1-p1-c1"]["runs"] == ref["challenges"]["PY1-p1-c1"]["runs"],
          "runs an old app never checked don't count against the learner")

    # request next → adapt; report sections
    api("POST", "/api/outbox", {"kind": "request_next", "note": "more on defaults"})
    check(next_step()["step"] == "adapt", "Request next → adapt")
    labctl("outbox", "--done-all")
    labctl("journal", "adapt", "handled request")
    report = labctl("report").stdout
    check(all(h in report for h in ("# StudyLab report · Python", "## Concepts (facts)", "## Worth a look",
                                    "## Questions the learner asked", "## Explain-backs")),
          "report has course title, concept facts, flags, questions")
    check("[tutor]" in report and "diagnostic" in report, "report lists lesson origin and role")
    status = json.loads(labctl("status", "--json").stdout)
    check(status["curriculum"]["by_status"].get("tested_out") == 1 and status["profile"]["pace"] == "slow",
          "status --json summarizes profile and curriculum")
    check("[plan] approved 10 concepts" in (course() / "plan" / "journal.md").read_text(), "journal.md records decisions")

    # feel ratings and the mistakes step
    check(api("POST", "/api/event", {"type": "feel", "lesson_id": "PY1", "rating": "meh"})[0] == 400,
          "server rejects an unknown feel rating")
    event({"type": "feel", "lesson_id": "PY1", "part_id": "PY1-p1", "rating": "just_right"})
    check("Felt **just_right** (PY1-p1)" in labctl("report").stdout, "report shows feel ratings")
    check("no wrong answers" in labctl("mistakes").stdout, "mistakes: nothing since the last adapt")
    event({"type": "answer", "lesson_id": "PY1", "part_id": "PY1-p1", "question_id": "PY1-p1-q1", "correct": False,
           "given": "B. b", "mode": "review"})
    out = labctl("mistakes").stdout
    check("PY1-p1-q1 (1x wrong, review)" in out and "answered: B. b" in out and "## py." in out,
          "mistakes groups a wrong answer by concept with what they answered")

    # chat understanding checks
    check(labctl("assess", "py.nope", "--note", "x", ok=False).returncode == 2, "assess rejects a concept not in the curriculum")
    check(labctl("assess", "py.basics.references", ok=False).returncode == 2, "assess needs a note")
    r = labctl("assess", "py.basics.references", "--by", "examiner", "--note", "used it well; couldn't say why the copy matters")
    check(r.returncode == 0 and "by examiner" in r.stdout, "assess records a chat check as a note")
    out = labctl("mastery").stdout
    check("last chat check: used it well" in out and "worth a look" in out, "mastery shows the last chat check and flags")
    check("## Understanding checks (chat)" in labctl("report").stdout, "report lists understanding checks")


def mastery_rules():
    sys.path.insert(0, str(REPO / "app"))
    os.environ["STUDYLAB_HOME"] = str(HOME)
    import labplan  # noqa: E402

    mods = [{"id": "M", "track": "T", "concepts": ["k"],
             "quiz": [{"id": f"q{i}", "type": "mcq", "prompt": "p", "options": ["a", "b"], "answer": 0} for i in range(6)]}]
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    ans = lambda q, ok, mode="module", ts=now: {"type": "answer", "lesson_id": "M", "question_id": q, "correct": ok, "mode": mode, "ts": ts}
    first = [ans(f"q{i}", i == 0) for i in range(4)]                       # 1/4 first try
    k = labplan.concept_mastery(mods, first)["k"]
    check(k["first_ok"] == 1 and k["first_try"] == 4 and "status" not in k, "concept facts: 1/4 first try, no label")
    recovered = first + [ans(q, True, "review") for q in ["q1", "q2", "q3"] * 2]
    k = labplan.concept_mastery(mods, recovered)["k"]
    check(k["recent"] == [True] * 6 and k["review_ok"] == 6, "latest answers reflect recovery (recent window)")
    old = "2020-01-01T00:00:00Z"
    lapses_old = [ans(f"q{i}", True) for i in range(3)] + [ans("q0", False, "review", old), ans("q1", False, "review", old)]
    check(labplan.concept_mastery(mods, lapses_old)["k"]["lapses"] == 0, "review misses older than 14 days don't count")
    lapses_new = [ans(f"q{i}", True) for i in range(3)] + [ans("q0", False, "review"), ans("q1", False, "review")]
    check(any("k: 2 review misses" in f for f in labplan.attention_flags(mods, lapses_new, {}, None)),
          "2 recent review misses → flagged")
    feel = [{"type": "feel", "lesson_id": "M", "rating": "too_easy", "ts": now}]
    units = labplan.recent_units([ans(f"q{i}", i < 4) for i in range(5)] + feel
                                 + [{"type": "lesson_finished", "lesson_id": "M", "ts": now}])
    check(units == [{"lesson_id": "M", "part_id": None, "first_try": 0.8, "max_runs": 0, "felt": "too_easy"}],
          "recent units: first-try accuracy, runs and feel per finished unit")

    mods2 = mods + [{"id": "N", "track": "T", "concepts": ["j"],
                     "quiz": [{"id": "n1", "type": "mcq", "prompt": "p", "options": ["a", "b"], "answer": 0}]}]
    srs = {"srs": {"q0": {"due": "2020-01-01"}, "q1": {"due": "2020-01-01"}, "n1": {"due": "2020-01-01"}}}
    nq = lambda ok: {"type": "answer", "lesson_id": "N", "question_id": "n1", "correct": ok, "mode": "review", "ts": now}
    check(labplan.review_candidates(mods2, [], srs) == [("k", 2), ("j", 1)], "review candidates: concepts with reviews due")
    check(labplan.review_candidates(mods2, [nq(True)], srs) == [("k", 2)],
          "review candidates skip concepts already exercised in the last few days")
    cmods = [{"id": "C", "track": "T", "concepts": ["h"], "challenges": [{"id": "c1", "title": "t", "prompt": "p", "template": "x", "tests": "y"}]}]
    hm = labplan.concept_mastery(cmods, [{"type": "hint_opened", "lesson_id": "C", "challenge_id": "c1", "ts": now},
                                         {"type": "code_run", "lesson_id": "C", "challenge_id": "c1", "passed": True, "ts": now}])
    check(hm["h"]["challenges"]["c1"] == {"runs": 1, "passed_on": 1, "last": now, "hints": True},
          "mastery facts record that the hints were opened")
    since = labplan._since_last_session([ans("q0", False), ans("q0", True), ans("q1", True)], mods, {})
    check(since["answers_module"] == [1, 2], "brief counts only the first attempt at each question (retakes aren't new)")
    check("rusty" in labplan.LEVELS, "background level 'rusty' exists")
    qf = lambda score: {"type": "quiz_finished", "lesson_id": "M", "score": score, "total": 6, "mode": "module", "ts": now}
    check(any("M: quiz failed 2 times (3/6, 4/6)" in f for f in labplan.attention_flags(mods, [qf(3), qf(4)], {}, None)),
          "flag: a quiz failed twice and not complete (switch, come back, then prerequisites)")
    check(not any("quiz failed" in f for f in labplan.attention_flags(
        mods, [qf(3), qf(4), {"type": "lesson_finished", "lesson_id": "M", "ts": now}], {}, None)),
          "no failed-twice flag once the unit is complete")

    check(any("too fast" in f for f in labplan.attention_flags(mods, first + [{"type": "feel", "rating": "too_fast", "ts": now}], {}, None)), "\"too fast\" is heard the first time")
    flags = labplan.attention_flags(mods, first + [{"type": "feel", "rating": "too_hard", "ts": now}] * 2, {}, None)
    check(any("k: 3 of the last 4 answers wrong" in f for f in flags) and "the last two parts both felt too hard" in flags,
          "attention flags: wrong answers on a concept, two parts felt too hard")
    old_only = labplan.attention_flags(mods, [ans("q0", True, ts="2020-01-01T00:00:00Z")], {}, None)
    check(any(f.startswith("no activity for") for f in old_only), "attention flags: no activity for days")
    check(labplan.concept_depth({"track": "T"}, None, {"tracks": [{"id": "T", "depth": "get things done"}]}) == "get things done"
          and labplan.concept_depth({"track": "T", "depth_note": "deeper here"}, None, {"tracks": []}) == "deeper here",
          "depth comes from the area unless the concept has its own note")


def opening():
    """`labctl open`: one server per course, side by side, each on a port it keeps."""
    pids = []
    try:
        labctl("init", "writing", "--title", "Better writing")
        def url(*a):
            r = labctl("open", *a)
            assert r.returncode == 0, r.stdout + r.stderr
            return next(w for w in r.stdout.split() if w.startswith("http"))
        def info(name):
            i = json.loads((HOME / "courses" / name / "server.json").read_text())
            pids.append(i["pid"])
            return i
        w = url(); wi = info("writing")
        p = url("py"); pi = info("py")
        title = lambda u: json.loads(urllib.request.urlopen(u + "/api/content", timeout=5).read())["course"]["name"]
        check(w != p and (title(w), title(p)) == ("writing", "py"), "open: two courses run side by side, each showing its own")
        check(url("writing") == w and info("writing")["pid"] == wi["pid"], "open again: reuses the running app")
        check("* writing" in labctl("courses").stdout, "open <name> also makes it the active course")
        check(url("py", "--restart") == p and info("py")["pid"] != pi["pid"], "open --restart: new process, same address")
        probe = REPO / "app" / "static" / "update-probe.tmp"      # stands for a git pull that changed the app
        for cmd in (("open", "py"), ("next",)):
            pi = info("py")
            try:
                probe.write_text(cmd[0])
                r = labctl(*cmd)
                check("reload" in r.stdout + r.stderr and info("py")["pid"] != pi["pid"], f"after an update, `{cmd[0]}` restarts the old app by itself")
                new = info("py")["pid"]
                check(labctl(*cmd).returncode == 0 and info("py")["pid"] == new and url("py") == p, "same address, and only once")
            finally:
                probe.unlink(missing_ok=True)
                labctl("open", "py")
                info("py")               # so it's stopped at the end, too
        check(labctl("open", "nope", ok=False).returncode == 1, "open rejects an unknown course")
        out = labctl("courses").stdout
        check("(Better writing; not started)" in out and "last studied 20" in out, "courses shows titles and when each was last studied")
    finally:
        for pid in set(pids):
            try:
                os.kill(pid, 15)
            except OSError:
                pass


def finishing():
    """`complete` means every concept held up, not just that everything was taught."""
    import labcore as core  # noqa: E402
    import labplan  # noqa: E402
    core.configure(course())
    cur = labplan.load_curriculum()
    state = core.load_state()
    saved = labplan._lesson_rows, labplan.pending_outbox
    labplan._lesson_rows = lambda mods, st: [{"id": "PY1", "role": "", "status": "finished", "pct": 100}]
    labplan.pending_outbox = lambda: []
    try:
        core.append_event({"type": "tutor_note", "action": "adapt", "text": "x"})
        for status, want in (("active", "author"), ("mastered", "complete")):
            for k in cur["concepts"]:
                k["status"] = status
            write(core.CURRICULUM, cur)
            st = labplan.next_step()
            check(st["step"] == want, f"all concepts {status}, nothing queued → {want}")
    finally:
        labplan._lesson_rows, labplan.pending_outbox = saved


def runner_input():
    sys.path.insert(0, str(REPO / "app"))
    import labcore as core  # noqa: E402
    (HOME / "runner-test" / "tmp").mkdir(parents=True, exist_ok=True)
    core.configure(HOME / "runner-test")
    t0 = time.time()
    res = core.run_python("x = input('Name? ')\nprint('hi', x)", timeout=5)
    check(time.time() - t0 < 4 and "EOFError" in res["stderr"],
          "a program calling input() with nothing to read fails fast with EOFError (never hangs)")
    res = core.run_python('print("Hello)', timeout=5)
    check(res["stderr"].lstrip().startswith('File "main.py", line 1'), "an error names main.py, not a temporary folder")
    ch = {"stdin": "Sam\n"}
    ch["tests"] = f"assert greeting == 'Hi Sam'\nprint({core.PASS_MARKER!r})"
    res = core.run_challenge("name = input('Name? ')\ngreeting = 'Hi ' + name", ch)
    check(res["passed"], "a challenge's stdin is fed to input()")
    errs, _ = [], []
    core._check_challenge({"id": "c", "title": "t", "prompt": "p", "template": "x", "tests": core.PASS_MARKER, "stdin": 3},
                          0, errs, [])
    check(any("stdin must be a string" in e for e in errs), "validation: stdin must be a string")
    m = {"id": "W1", "track": "T", "title": "t", "brief": "b",
         "quiz": [{"id": f"W1-q{i}", "type": "mcq", "prompt": "p", "options": ["a", "b"], "answer": 0, "explanation": "e"}
                  for i in range(4)]}
    _, warns = core.validate_module(m, run_code=False)
    check(any("every MCQ answer is option A" in w for w in warns), "validate warns when every MCQ answer is in the same position")
    core.configure(None)
    check(core.run_python("print(1)", timeout=5)["stdout"].strip() == "1", "code runs without a course (validate before init)")


def templates():
    r = labctl("validate", "--strict", str(REPO / "teacher" / "templates" / "first-lesson.md"))
    check(r.returncode == 0, "teacher/templates/first-lesson.md validates and its challenges run")
    first = template("first-lesson.md")
    texts = [re.sub(r"```.*?```", "", p["brief"], flags=re.S) for p in first["parts"]]
    longest = max(len(s.split()) for t in texts for s in re.split(r"(?<=[.!?:])\s+|\n+", t))
    check(max(len(t.split()) for t in texts) <= 230 and longest <= 20, f"the first lesson stays short and simple (longest sentence {longest} words)")
    import labcore as core  # noqa: E402
    ada = {"id": "SC-c1", "title": "t", "prompt": "Say hi.", "template": 'name = "Ada"\n', "solution": 'name = "Ada"\nprint(f"Hi {name}!")',
           "cases": [{"output": "Hi Ada!"}, {"set": {"name": "Leo"}, "output": "Hi Leo!"}], "must_use": ["{name}"]}
    age = {"id": "SC-c2", "title": "t", "prompt": "Add one.", "template": "#", "solution": "print(int(input('Age? ')) + 1)",
           "cases": [{"stdin": "7", "output": "8"}, {"stdin": "20", "output": "21"}]}
    simple = {"id": "SC", "track": "SC", "track_meta": {"name": "SC"}, "title": "t", "brief": "b", "challenges": [ada, age]}
    errs, _ = core.validate_module(simple, require_solution=True)
    check(not errs and "tests" not in ada, f"exercises with output/cases need no hand-written tests {errs or ''}")
    core.expand_checks(simple)
    says = lambda ch, code: (lambda r: "pass" if r["passed"] else core.error_summary(r))(core.run_challenge(code, ch))
    check(says(ada, "name = 'Ada'\nprint(f'Hi {name}!')") == "pass" and says(age, "n = input()\nn = int(n)\nprint(n + 1)") == "pass",
          "simple checks accept other correct solutions")
    check("when name is 'Leo'" in says(ada, 'name = "Ada!"\nprint(f"Hi {name}")') and "types 20" in says(age, "print(8)"),
          "typing the answer in, or changing the given value, doesn't pass")
    check("```output\nHi Ada!" in ada["prompt"] and "types `7`" in age["prompt"], "the expected output is added to the prompt")
    check(not {"cases", "output", "must_use", "solution", "tests"} & set(core.client_module(simple)["challenges"][0]), "the page never gets the answers")
    check(any("needs 'output'" in e for e in core.validate_module({**simple, "challenges": [{k: v for k, v in ada.items() if k not in ("cases", "tests")}]})[0]),
          "an exercise with nothing to check it is refused")
    import labplan  # noqa: E402
    err = {"word": "ValueError", "means": "a value Python can't use", "later": "catching it", "later_in": "py.exceptions"}
    simple_then = [{"id": "W", "parts": [{"id": "W-p1", "brief": "x", "words": [err]}, {"id": "W-p2", "brief": "a ValueError again"}]}]
    met = labplan.words_met(simple_then)
    check([(w["part"], w["used_again"], w["later"]) for w in met] == [("W-p1", ["W-p2"], "catching it")], "words list where each word came back, and what was left for later")
    up = labplan._to_teach([{"id": "py.exceptions"}, {"id": "py.files"}], {}, {}, simple_then, [])
    check([w["word"] for w in up[0]["already_met"]] == ["ValueError"] and up[1]["already_met"] == [],
          "the lesson that goes deeper is told the simple version they already know")
    deeper = simple_then + [{"id": "X", "source": {"created_at": "2030"}, "parts": [{"id": "X-p1", "brief": "x", "words": [{"word": "ValueError", "means": "an error you can catch"}]}]}]
    met = labplan.words_met(deeper)
    check(len(met) == 1 and met[0]["deeper_in"] == "X-p1" and not met[0]["later"], "taught again deeper: nothing is left waiting")
    trapped = json.loads(json.dumps(first)); trapped["parts"][6]["trap"] = {"wrong": "print(Hello)"}
    check(any("trap must be" in e for e in core.validate_module(trapped, run_code=False)[0]), "a trap needs wrong, why and right")
    bare = json.loads(json.dumps(first).replace("```output", "```"))
    count = lambda m: sum("without a label" in w for w in core.validate_module(m, run_code=False)[1])
    check(count(first) == 0 and count(bare) == 1, "code blocks without a label (python/output/error) get a warning")
    example = template("example-lesson.md")
    r = labctl("validate", "--strict", str(REPO / "teacher" / "templates" / "example-lesson.md"))
    core.configure(None)
    _, warns = core.validate_module(example, run_code=False)
    check(r.returncode == 0 and not warns, f"teacher/templates/example-lesson.md validates cleanly {warns or ''}")
    for q in (q for _, _, _, q in core.iter_questions(example) if q["type"] == "predict"):
        got = " ".join(core.run_python(q["code"])["stdout"].split())
        if got not in q["accept"]:
            check(False, f"{q['id']}: the code prints {got!r}, which isn't accepted")
    # "What does this print?" with no code can't be answered: refused when written, and never asked if it's already saved
    blind = json.loads(json.dumps(example)); asked = blind["parts"][0]["quiz"]
    asked[0] = {"id": "DICT-blind", "type": "short", "prompt": "What does this print?", "accept": ["4"], "explanation": "x"}
    errs, _ = core.validate_module(blind, run_code=False)
    check([e for e in errs if "shows none" in e and "DICT-blind" in e] == errs and errs, "a question about code that shows no code is refused")
    fine = [{"prompt": "What does `print([])` show?"}, {"prompt": "What does this print?", "code": "print(4)"}, {"prompt": "What does this print?\n```python\nprint(4)\n```"},
            {"prompt": "`n = 4 + 1`. What does this print?"}, {"prompt": "What does the thermometer show?"}, {"prompt": "When does a program stop?"}]
    check(not any(map(core.code_is_missing, fine)) and core.code_is_missing({"prompt": "The person types `7`. What does this print?"}),
          "questions that show their code, or aren't about code, are left alone")
    write(HOME / "blind" / "DICT.json", blind)
    kept = core._load_dir(HOME / "blind", "inbox")[0]
    page = core.client_module(kept)
    check(kept["_broken"] == ["DICT-blind"] and "_broken" not in page and len(page["parts"][0]["quiz"]) == len(asked) - 1
          and "DICT-blind" not in json.dumps(page), "a saved question without its code is set aside: not asked, not counted, listed for the tutor")
    # "If something isn't clear, add a part": in between, without losing what's done
    pids = [p["id"] for p in example["parts"]]
    done = {"completedAt": "2026-12-23", "briefRead": True}
    state = {"modules": {example["id"]: {"introRead": True, "parts": {p: dict(done) for p in pids[:4]}, "synthesis": {}}}}
    example["parts"].append(dict(example["parts"][2], id="DICT-p3b", order=3.5))
    prog = core.module_progress(example, state)
    open_now = [p["id"] for p in prog["parts"] if p["unlocked"] and not p["complete"]]
    check([p["id"] for p in prog["parts"]][2:5] == ["DICT-p3", "DICT-p3b", "DICT-p4"] and prog["parts_done"] == 4
          and open_now[0] == "DICT-p3b", "a part added in between is offered first and finished parts stay finished")
    # list all parts, write a few
    course_dir = course()
    def ready_lesson(n):
        d = template("example-lesson.md")
        full = {p["id"]: p for p in d["parts"]}
        d["parts"] = [p if i < n else {"id": p["id"], "title": p["title"], "planned": True} for i, p in enumerate(d["parts"])]
        return d, full, d.pop("synthesis")
    lesson, full, synth = ready_lesson(4)
    write(HOME / "planned.json", lesson)
    r = labctl("push", str(HOME / "planned.json"))
    check("4 of 10 parts written" in r.stdout, "a lesson pushes with 4 parts written and 6 planned")
    core.configure(course_dir)
    import labplan  # noqa: E402
    def after(k):
        st = {"modules": {"PY-DICTS": {"introRead": True, "synthesis": {},
              "parts": {p: {"completedAt": "2026-12-23", "briefRead": True} for p in list(full)[:k]}}}}
        m = next(x for x in core.load_raw_modules() if x["id"] == "PY-DICTS")
        return core.module_progress(m, st), labplan._running_low([m], st)
    check(after(1)[1] is None and after(2)[1]["ready"] == 2 and len(after(2)[1]["planned"]) == 6,
          "next asks for more parts when two written ones are left")
    saved = core.load_state, labplan.pending_outbox
    core.load_state = lambda: {"modules": {"PY-DICTS": {"introRead": True, "synthesis": {},
                               "parts": {p: {"completedAt": "2026-12-23"} for p in list(full)[:3]}}}}
    labplan.pending_outbox = lambda: []
    try:
        core.append_event({"type": "tutor_note", "action": "adapt", "text": "x"})
        st = labplan.next_step()
    finally:
        core.load_state, labplan.pending_outbox = saved
    check(st["step"] == "author" and st.get("lesson_id") == "PY-DICTS" and st["planned"][0]["id"] == "DICT-p5",
          f"next says which planned parts to write ({st['step']}: {st['reason'][:60]})")
    prog, _ = after(4)
    check(not any(p["unlocked"] and not p["complete"] for p in prog["parts"]) and not prog["synthesis"]["unlocked"]
          and not prog["synthesis"]["complete"] and prog["pct"] == 36 and not prog["complete"], "a planned part can't be opened and keeps the synthesis locked")
    write(HOME / "more.json", {"parts": [full["DICT-p5"], full["DICT-p6"], dict(full["DICT-p3"], id="DICT-p3b", order=3.5,
          quiz=[dict(q, id=q["id"].replace("p3", "p3b")) for q in full["DICT-p3"]["quiz"]], challenges=[])], "remove": ["DICT-p7"]})
    r = labctl("parts", "PY-DICTS", str(HOME / "more.json"))
    ids = [p["id"] for p in core.ordered_parts(core.read_json(core.LESSONS / "PY-DICTS.json"))]
    check(ids[2:7] == ["DICT-p3", "DICT-p3b", "DICT-p4", "DICT-p5", "DICT-p6"] and "DICT-p7" not in ids
          and "7 of 10 parts written" in r.stdout, "labctl parts fills in, inserts and removes parts")
    write(HOME / "rest.json", {"parts": [full[f"DICT-p{i}"] for i in (8, 9, 10)]})
    check(labctl("parts", "PY-DICTS", str(HOME / "rest.json"), ok=False).returncode == 1,
          "the last planned parts need the synthesis with them")
    write(HOME / "rest.json", {"parts": [full[f"DICT-p{i}"] for i in (8, 9, 10)], "synthesis": synth})
    check("10 parts + synthesis" in labctl("parts", "PY-DICTS", str(HOME / "rest.json")).stdout, "the lesson completes with its synthesis")
    check(not list(core.LESSONS.glob(".*tmp")), "labctl parts leaves no temporary files")
    core.configure(None)
    strict = dict(example["parts"][0], passMark=0.8)
    warns = []
    core._check_part(strict, 0, [], warns)
    check(any("one wrong answer fails" in w for w in warns), "validate warns when a small quiz allows no miss")
    import labplan  # noqa: E402
    for name in ("curriculum.json", "curriculum-beginner-python.json"):
        errs, _ = labplan.check_curriculum(template(name))
        check(not errs, f"teacher/templates/{name} passes check_curriculum {errs or ''}")
    tree = template("curriculum-beginner-python.json")
    check(not labplan.check_curriculum(tree)[1] and all(k["can"] and (k["words"] or labplan.is_mix(k)) for k in tree["concepts"]), "every skill in the beginner plan says what they can do and which words it brings")
    bad = json.loads(json.dumps(tree)); bad["concepts"][3]["words"] = "file"; bad["concepts"][4].pop("can")
    errs, warns = labplan.check_curriculum(bad)
    check(any("words must be" in e for e in errs) and any("py.variables" in w for w in warns), "a plan without words as a list or without 'can' is reported")
    chs = [{"id": "a"}, {"id": "b"}, {"id": "c", "repeat": True}, {"id": "d"}]
    win, slow = {"passed": True, "attempts": 1}, {"passed": True, "attempts": 3}
    done = lambda **st: core.code_done(chs, st)
    check(done(a=win, b=win, d=slow) and not done(a=win, b=slow, d=slow) and not done(a=win, b={**win, "hint": True}, d=slow), "repeats are optional only after two clean wins")
    check(done(a=slow, b={"later": True}, c=slow, d=slow) and not done(a={"later": True}, b={"later": True}, c=slow, d=slow) and not done(a=win, b=win), "one stuck exercise can wait, two can't, and the rest is still required")
    mods = [{"id": "L", "parts": [{"id": "L-p1", "concepts": ["py.variables"], "quiz": [], "challenges": [{"id": x} for x in "abc"]}]}]
    run = lambda c, ok, day, **kw: {"type": "code_run", "challenge_id": c, "passed": ok, "ts": f"2026-12-0{day}T00:00:00Z", **kw}
    hard = [run(c, i == 4, 1) for c in "ab" for i in range(5)]
    shaky = lambda ev: [s["concept"] for s in labplan.shaky_under({"prereqs": ["py.f-strings"]}, tree, labplan.concept_mastery(mods, ev))]
    check(shaky(hard) == ["py.variables"] and shaky(hard[:5]) == [], "the plan names a shaky skill further down the tree")
    check(shaky(hard + [run("a", True, 3, mode="review")]) == [], "writing it again cleanly in Reviews clears it")
    up2 = [{"id": "x", "prereqs": ["py.f-strings"]}, {"id": "y", "prereqs": ["py.variables"]}]
    known = json.loads(json.dumps(tree))
    for k in known["concepts"]:
        k["status"] = "active" if k["id"] in ("py.variables", "py.f-strings") else k["status"]
    back = labplan.revisit(up2, known, mods, hard)
    check(back and back["skill"]["id"] == "py.variables" and back["holds_up"] == ["x", "y"] and back["times_before"] == 0, "a shaky skill that others stand on is the next lesson")
    check(labplan.revisit(up2, known, mods, hard[:5]) is None and labplan.revisit([{"id": "z", "prereqs": []}], known, mods, hard) is None, "no going back for one bad exercise, or for a skill nothing next needs")
    both = [{"id": "M", "parts": [{"id": "M-p1", "concepts": ["py.f-strings"], "quiz": [], "challenges": [{"id": x} for x in "de"]}]}]
    worse = hard + [run(c, i == 4, 2) for c in "de" for i in range(5)]
    check(labplan.revisit(up2, known, mods + both, worse)["skill"]["id"] == "py.variables", "two shaky skills: the one underneath comes first")
    redo = {"id": "R", "role": "review", "parts": [{"id": "R-p1", "concepts": ["py.variables"], "quiz": [], "challenges": [{"id": x} for x in "mnopqr"]}]}
    fin = {"type": "lesson_finished", "lesson_id": "R"}
    check(labplan.revisit(up2, known, mods + [redo], hard + [run(x, True, 3) for x in "mnopqr"] + [fin]) is None, "good work in the revisit moves them on")
    check(labplan.revisit(up2, known, mods + [redo], hard + [fin])["times_before"] == 1, "still shaky after a revisit is noticed")
    end = {"type": "lesson_finished", "lesson_id": "L"}
    note = lambda a: {"type": "tutor_note", "action": a}
    due = labplan.tree_check(mods, hard + [end], tree)
    check(due["after"] == "L" and len(due["ahead"]) == 5, "a finished lesson asks once whether the path is still right, looking five skills ahead")
    check(labplan.tree_check(mods, hard, tree) is None and labplan.tree_check(mods, [end, note("tree")], tree) is None
          and labplan.tree_check(mods, [end, note("adapt")], tree) and labplan.tree_check([{"id": "L", "role": "diagnostic"}], [end], tree) is None,
          "no tree check for a single part, a placement test, or once it's answered")
    tpl = lambda n: template(n)
    broken = {p["id"]: core.house_rules(p) for n in ("first-lesson.md", "example-lesson.md") for p in tpl(n)["parts"] if core.house_rules(p)}
    check(not broken, f"the sample lessons follow the house rules {broken or ''}")
    sample = {**tpl("example-part.md")["parts"][0], "order": 4}
    check(sample == next(p for p in example["parts"] if p["id"] == sample["id"]), "example-part.md is still a part of example-lesson.md")
    themap = tpl("example-map.md")
    check(not core.validate_module({**themap, "track_meta": {"id": "PY", "name": "Python", "color": "#1d4ed8"}}, others=[])[0] and not core.house_rules(themap["parts"][0]), "the sample map lesson follows the rules")
    check(any("map must be a list" in e for e in core.validate_module({**themap, "parts": [{**themap["parts"][0], "map": [{"name": "x"}]}]}, others=[])[0]), "a map row says what goes in and what comes out")
    maths = tpl("example-lesson-maths.md")
    errs, _ = core.validate_module(maths, others=[])
    miss = {p["id"]: core.house_rules(p) for p in maths["parts"] if not p.get("planned") and core.house_rules(p)}
    check(not errs and not miss, f"the maths sample follows the rules {errs or miss}")
    check(len(core.house_rules({**maths["parts"][0], "examples": [], "trap": None})) == 2, "a maths part needs worked examples and a trap")
    chk = next(p for p in maths["parts"] if p.get("check"))
    bad = lambda **kw: core.validate_module({**maths, **kw}, others=[])[0]
    check(bad(skills=maths["skills"][::-1]) and bad(skills=maths["skills"][:2]) and bad(parts=[{**p, "quiz": [{**q, "step": "nope"} for q in p["quiz"]]} if p is chk else p for p in maths["parts"]]),
          "skills out of order, a part without a skill and a check pointing nowhere are refused")
    check(core.house_rules({**chk, "quiz": chk["quiz"][:6]}) and core.unit_progress(chk, {"quizBest": 5, "briefRead": True}, 0.8, True)["complete"], "a check needs spare questions, and one round is enough to pass it")
    slow = [{"type": "quiz_finished", "check": "s", "passed": True, "quick": False, "score": 6, "total": 6, "missed": [], "ts": core.now_iso()}]
    check(any("right but slow" in f for f in labplan.attention_flags(mods, slow, {}, None)) and not any("skill check" in f for f in labplan.attention_flags(mods, slow + [{**slow[0], "quick": True}], {}, None)), "the tutor hears about a slow check until it's quick")
    check({p["drill"] for p in maths["parts"] if p.get("drill")} <= {d["id"] for d in tpl("drills-ratios.json")["drills"]}, "the sample's drills exist")
    thin = {**sample, "brief": "word " * 400, "trap": None, "challenges": [{"id": "x", "kind": "fix", "cases": [{"output": "5"}]}],
            "quiz": [q for q in sample["quiz"] if q["type"] == "mcq"]}
    check(len(core.house_rules(thin)) == 7, f"a thin part breaks every checkable rule {core.house_rules(thin)}")
    mix_tree = json.loads(json.dumps(tree))
    for k in mix_tree["concepts"]:
        k["status"] = "active" if k["id"] in ("py.variables", "py.strings", "py.sums") else "todo"
    old_mods = mods + [{"id": "M", "parts": [{"id": f"M-{c}", "concepts": [c], "quiz": [], "challenges": [{"id": c + "-x"}]} for c in ("py.strings", "py.sums")]}]
    old_ev = hard + [run("py.strings-x", True, 5), run("py.sums-x", True, 2)]
    check([g["concept"] for g in labplan.mix_in([], [], {}, mix_tree)] == ["py.variables", "py.strings", "py.sums"], "skills they came with can be mixed in too, before any practice here")
    got = labplan.mix_in(old_mods, old_ev, {}, mix_tree)
    check([g["concept"] for g in got] == ["py.variables", "py.sums", "py.strings"], "skills to mix in: shaky first, then the longest unused")
    check([g["concept"] for g in labplan.mix_in(old_mods, old_ev, {}, mix_tree, ["py.variables"])] == ["py.sums", "py.strings"], "the lesson's own skill isn't mixed into itself")
    tree["concepts"][4]["status"] = "active"
    up = labplan._to_teach([tree["concepts"][6]], {}, tree, mods, hard)[0]
    check(up["shaky"] and up["words_missed"] == ["variable", "assign", "value"], "the next lesson is told what is shaky and which planned words were never taught")


def exams():
    tpl = lambda n: template(n)
    labctl("init", "exam-test", "--title", "Exam")
    home = HOME / "courses" / "exam-test"
    lab = lambda *a, **k: labctl("--course", "exam-test", *a, **k)
    import labcore as core
    import labexam
    import labplan
    profile = {**tpl("profile.json"), "status": "complete", "exam": "Example Aptitude Test 2027", "skip_diagnostic": True}
    write(home / "learner" / "profile.json", profile)
    target = home / "plan" / "target.md"
    target.write_text("\n".join(ln for ln in target.read_text().splitlines() if "<!-- draft:" not in ln))
    nxt = lambda: json.loads(lab("next", "--json").stdout)
    check(nxt()["step"] == "research", "an exam goal starts with research, before any plan")
    exam = tpl("exam.json")
    check(labexam.check_exam(exam) == ([], []), "teacher/templates/exam.json is valid")
    check(any("sources" in e for e in labexam.check_exam({**exam, "sources": []})[0]), "exam facts without a source are refused")
    typed = lambda v: labexam.check_exam({**exam, "sections": [{**exam["sections"][0], "types": v}]})[0]
    check(typed({"multi": {"marks": 4, "negative": 2, "partial": 1}}) == [] and typed({"multi": {"mark": 4}}) and typed({"essay": {"marks": 4}}), "a question type can have its own marks")
    r = lab("validate", "--all", ok=False)
    check(r.returncode == 0 and "no lessons yet" in r.stdout, "validate --all is fine before the first lesson")
    write(home / "plan" / "exam.json", exam)
    check(nxt()["step"] == "plan", "then comes the plan")
    con = lambda i, tr, st, w, pre=(): {"id": i, "title": i, "track": tr, "prereqs": list(pre), "status": st, "can": "do it", "words": [], "weight": w}
    tree = {"schema_version": 1, "status": "approved", "approved_at": "x", "goal": "g", "tracks": [{"id": t, "name": t} for t in ("NUM", "QA", "LR")],
            "concepts": [con("num.fractions-percent", "NUM", "active", 30), con("num.squares-cubes", "NUM", "todo", 5), con("num.tables", "NUM", "active", 5),
                         con("qa.percent-change", "QA", "active", 20, ["num.fractions-percent"]), con("qa.algebra-basics", "QA", "todo", 25), con("lr.tables", "LR", "active", 10)]}
    check(labplan.check_curriculum(tree) == ([], []), "a skill tree can carry exam weights")
    write(home / "plan" / "curriculum.json", tree)
    bank = tpl("bank.json")
    for name in ("bank.json", "drills-arithmetic.json"):
        r = lab("bank", "add", str(REPO / "teacher" / "templates" / name))
        check(r.returncode == 0, f"bank add takes templates/{name} {r.stdout if r.returncode else ''}")
    q = bank["questions"][0]
    def refused(why, **change):
        write(HOME / "one.json", {"questions": [{**q, "id": "NEW-1", "prompt": "Something new?", **change}]})
        r = lab("bank", "add", str(HOME / "one.json"), ok=False)
        check(r.returncode == 1 and why in r.stdout and not (home / "bank" / "one.json").exists(), f"bank refuses: {why}")
    refused("not only its letter", options=["(A)", "(B)", "(C)", "(D)"])
    quick = {"questions": [{**q, "id": f"QK-{i}", "prompt": f"Quick {i}?"} for i in range(12)]}
    check(any("looks quick" in w for w in labexam.check_bank(quick, {"questions": [], "drills": []}, None)[1]), "hasty matching is noticed")
    refused("source.url", source={"kind": "past", "exam": "CAT", "year": 2023})
    refused("already there as PCT-01", prompt=q["prompt"].upper())
    refused("used twice", id="PCT-01")
    refused("aren't in the curriculum", concepts=["qa.nope"])
    refused("worked solution", explanation="")
    refused("how you know the answer", checked="")
    core.configure(home)
    ans = lambda i, ok, s, mode="past": core.append_event({"type": "answer", "question_id": i, "correct": ok, "mode": mode, "seconds": s})
    for _ in range(5):
        ans("PCT-01", True, 100)
    r = labexam.report(exam, tree, core.read_events())
    by = {s["id"]: s for s in r["skills"]}
    check(by["qa.percent-change"]["to_gain"] == 0 and "2.5x the target time" in by["qa.percent-change"]["why"] and r["most_to_gain"][0]["id"] == "num.fractions-percent",
          "the report shows what is right but slow, and puts the heaviest untested skill first")
    check(labplan.concept_mastery([], core.read_events())["qa.percent-change"]["correct"] == 5, "past questions count as evidence for the skill")
    up = labplan._to_teach([tree["concepts"][4]], profile, tree, [], [])[0]
    check(up["past_questions"] == ["ALG-01"], "a lesson's writer is told which past questions exist")
    sent = core.load_client_content()["bank"]
    check(sent["exam"]["sections"] and sent["rev"] and [k["taught"] for k in sent["skills"]] == [True, False, True, True, False, True], "the app is told the sections and which skills are open")
    # the tree: what to look at, and safe changes to a big one
    import labtree
    k = lambda i, can, pre=(), **kw: {"id": i, "title": i, "track": "NUM", "prereqs": list(pre), "status": "todo", "modules": [], "can": can, **kw}
    small = {**tree, "concepts": [k("a", "Add two numbers", weight=1), k("b", "Understand fractions", ["a"], weight=9), k("c", "Turn a fraction into a percent", ["a", "b"], weight=2), k("z", "Say hello")]}
    seen_ = labtree.look(small, {"questions": [], "drills": []})
    check(seen_["look_at"]["no clear 'can'"] == ["b"] and seen_["look_at"]["stands on nothing"] == ["z"] and ["c", "a"] in seen_["look_at"]["link already there through another skill"] and seen_["longest_path"] == 3, "labctl tree points at vague skills, loose ends and doubled links")
    new, errs, n = labtree.apply(small, {"split": [{"id": "b", "can": "Add two fractions", "under": [{"id": "b1", "can": "Read a fraction"}, {"id": "b2", "can": "Find equal fractions"}]}], "remove": ["z"]})
    ids_ = {x["id"]: x for x in new["concepts"]} if new else {}
    check(not errs and [x["id"] for x in new["concepts"]] == ["a", "b1", "b2", "b", "c"] and ids_["b1"]["prereqs"] == ["a"] and ids_["b2"]["prereqs"] == ["b1"] and set(ids_["b"]["prereqs"]) == {"a", "b1", "b2"} and ids_["b1"]["weight"] == 9
          and labplan.check_curriculum(new)[0] == [], f"a split puts the small skills underneath and keeps the old id {errs}")
    dropped, _, _ = labtree.apply(small, {"remove": ["b"]})
    check([x for x in dropped["concepts"] if x["id"] == "c"][0]["prereqs"] == ["a"], "removing a skill joins what was above it to what was below")
    taught = {**small, "concepts": [{**x, "status": "active"} if x["id"] == "b" else x for x in small["concepts"]]}
    no = lambda ch, cur_=small, used=frozenset(): labtree.apply(cur_, ch, used)
    check(all(r[0] is None and r[1] for r in (no({"remove": ["b"]}, taught), no({"split": [{"id": "b", "can": "x", "under": [{"id": "q", "can": "y"}]}]}, {**small, "concepts": [{**x, "status": "mastered"} for x in small["concepts"]]}), no({"remove": ["b"]}, small, {"b"}), no({"change": [{"id": "b", "can": "Other"}]}, taught), no({"add": [k("a", "x")]}),
              no({"add": [k("n", "x", ["nope"])]}), no({"change": [{"id": "a", "prereqs": ["c"]}]}), no({"change": [{"id": "a", "status": "mastered"}]}), no([]), no({"oops": []}))), "changes to taught skills, unknown links, circles and lost questions are refused")
    deeper, errs, _ = labtree.apply(taught, {"split": [{"id": "b", "can": "x", "under": [{"id": "q", "can": "y"}]}]})
    check(not errs and {x["id"]: x["status"] for x in deeper["concepts"] if x["id"] in "qb"} == {"q": "todo", "b": "todo"}, "a skill can be broken down when its lesson has begun; what is left comes after its steps")
    moved, errs, _ = labtree.apply(taught, {"change": [{"id": "b", "prereqs": []}]})
    check(not errs and [x for x in moved["concepts"] if x["id"] == "b"][0]["prereqs"] == [], "a taught skill can still move in the tree")
    pq = lambda i, *cs, year=2025, **kw: {"id": f"P{i}", "concepts": list(cs), "level": 1, "seconds": 60, "source": {"kind": "past", "year": year}, **kw}
    many = {"questions": [pq(i, "c") for i in range(45)] + [pq(i, "b", "a") for i in range(45, 60)] + [pq(99, "z", year=2001), pq(98, "a", year=2001, missing=["Notice a symmetry"])], "drills": []}
    heavy, _ = labtree.weigh(small, many)
    check([x["weight"] for x in heavy["concepts"]] == [25.0, 25.0, 75.0, 0.2] and labtree.weigh(small, {"questions": many["questions"][:9], "drills": []})[0] is None, "weights are counted from recent papers, once there are enough")
    seen_ = labtree.look(small, many)
    check(seen_["look_at"]["real steps that no skill covers"] == [["P98#1", "Notice a symmetry"]] and [seen_["covered"], seen_["real_questions"]] == [61, 62], "the tree is measured against real questions")
    bankf = {"f": {"questions": [pq(1, "a", missing=["one", "two", "three"])]}}
    done_ = labtree.settle({"add": [{"id": "n", "covers": ["P1#1", "P1#3"]}], "drop": ["P1#2"]}, bankf)
    check(done_ == ([], ["f"], 3) and bankf["f"]["questions"][0]["concepts"] == ["a", "n"] and "missing" not in bankf["f"]["questions"][0] and labtree.settle({"drop": ["P1#1"]}, bankf)[0], "new skills settle the steps they cover in the bank")
    check(labexam.missing(many["questions"][-1], {}) == ["(not in the tree yet)"], "a question with an unknown step stays closed")
    write(HOME / "ch.json", {"add": [{"id": "num.new", "title": "New", "track": "NUM", "can": "Do a new thing", "prereqs": ["num.tables"]}]})
    before_ = (home / "plan" / "curriculum.json").read_text()
    write(HOME / "bad.json", {"add": [{"id": "num.odd", "can": "Do it", "track": "NOPE"}]})
    check(lab("tree", "--apply", str(HOME / "bad.json"), ok=False).returncode == 1 and (home / "plan" / "curriculum.json").read_text() == before_, "a change that breaks the plan changes nothing")
    check("6 → 7 skills" in lab("tree", "--apply", str(HOME / "ch.json"), "--because", "Q1 needs it").stdout and "Q1 needs it" in (home / "plan" / "journal.md").read_text() and "7 skills" in lab("tree").stdout, "labctl tree --apply works")
    write(home / "plan" / "curriculum.json", tree)
    page = '<a href="/p/2007_1.pdf">Paper 1</a> <a href="https://x.example/q 2.zip">Q</a> <a href="/about">About</a> <a href="http://x.example/no.pdf">old</a> <a href="/private/k.pdf">k</a>'
    import labctl as cli
    import io, urllib.request as ur
    real, ur.urlopen = ur.urlopen, lambda r, timeout=0: type("R", (io.BytesIO,), {"geturl": lambda s: "https://x.example/a"})(("User-agent: *\nDisallow: /private/" if "robots" in r.full_url else page).encode())
    try:
        links = [u for u, _ in cli._paper_links("https://x.example/a", None)]
    finally:
        ur.urlopen = real
    check(links == ["https://x.example/p/2007_1.pdf", "https://x.example/q%202.zip"], f"a page's papers are found; http and what robots.txt forbids are left alone {links}")
    # the gate: a question opens when every skill it needs is ready
    drills = tpl("drills-arithmetic.json")["drills"]
    check(not [e for d in tpl("drills-ratios.json")["drills"] for e in labexam.check_drill(d, None, set())], "the ratio drills work")
    qs = lambda *cs, level=1, i=0: {"id": f"Q{i}-{'-'.join(cs)}", "concepts": list(cs), "level": level, "seconds": 60, "source": {"kind": "past"}}
    F, P, A, T = "num.fractions-percent", "qa.percent-change", "qa.algebra-basics", "lr.tables"
    tiny = {"questions": [qs(P, F), qs(P), qs(P, T, level=3), qs(A)] + [qs(P, i=i) for i in range(1, 5)], "drills": [d for d in drills if d["id"] in ("percent-of", "squares")]}
    good = {"type": "drill_finished", "drill_id": "percent-of", "good": True, "automatic": False}
    right = [{"type": "answer", "mode": "past", "question_id": f"Q{i}-{P}", "correct": True} for i in range(1, 5)]
    shut = lambda ev: [labexam.missing(x, labexam.skill_states(tree, ev, [], {}, tiny)) for x in tiny["questions"][:4]]
    check(shut([]) == [[F], [], [P, T], [A]] or shut([]) == [[F], [], [P], [A]], f"a question stays closed until its foundation is quick and its lesson is done {shut([])}")
    check(shut([good])[0] == [] and P in shut([good])[2], "a quick foundation opens narrow questions, but wide ones still wait")
    check(shut([good] + right)[2] == [], "a wide question opens once its skills have held up")
    check(labexam.skill_states(tree, [good, *[{**good, "good": False}] * 3], [], {}, tiny)[F]["fluent"] is False, "three slow rounds in a row close it again")
    lesson = [{"id": "L", "parts": [{"id": "L-p1", "quiz": [], "challenges": [], "brief": "x"}], "synthesis": {}}]
    linked = json.loads(json.dumps(tree)); linked["concepts"][3]["modules"] = ["L"]
    check(labexam.skill_states(linked, [], lesson, {}, tiny)[P]["taught"] is False, "a lesson that is only pushed hasn't taught anything yet")
    cov = labexam.coverage(tree, labexam.skill_states(tree, [good], [], {}, tiny), tiny)
    check(cov["questions"] == 8 and cov["open_now"] == 6 and {r["id"]: r["opens_alone"] for r in cov["opens_most"]}[A] == 1, f"coverage says how much of the exam is open and what opens more {cov}")
    subj = json.loads(json.dumps(tree)); subj["tracks"] = [{"id": "NUM", "subject": "Maths"}, {"id": "QA", "subject": "Maths"}, {"id": "LR", "subject": "Reasoning"}]
    ups = [{"id": "a", "track": "QA", "prereqs": [F]}, {"id": "b", "track": "NUM", "prereqs": []}, {"id": "c", "track": "LR", "prereqs": []}, {"id": "d", "track": "LR", "prereqs": []}]
    check([k["id"] for k in labexam.frontier(subj, ups, labexam.skill_states(tree, [], [], {}, tiny))] == ["b", "c", "d"], "next offers a skill from each subject, and nothing on a shaky foundation first")
    val = labexam.worth({"concepts": [{"id": "a", "weight": 1}, {"id": "b", "weight": 5, "prereqs": ["a"]}, {"id": "c", "weight": 9, "prereqs": ["b"], "status": "mastered"}, {"id": "d", "weight": 3}]})
    check(val == {"a": 6.0, "b": 5.0, "c": 0.0, "d": 3.0}, "a skill is worth its own marks and those of everything it opens")
    pair = {"tracks": [{"id": "QA"}], "concepts": [{"id": "d", "track": "QA", "weight": 3}, {"id": "a", "track": "QA", "weight": 1}, {"id": "b", "track": "QA", "weight": 5, "prereqs": ["a"]}]}
    check([x["id"] for x in labexam.frontier(pair, pair["concepts"][:2], {})] == ["a", "d"], "next teaches first what opens the most marks")
    # generated practice
    made = labexam.make_items(next(d for d in drills if d["id"] == "percent-of")["make"], "x")
    ok_made = all(int(p.split("%")[0]) * int(p.split()[-1]) == 100 * int(a) for p, a in made)
    check(len(made) == 40 and ok_made and made != labexam.make_items(drills[-1]["make"], "y"), "generated exercises are right, and there are plenty")
    check(labexam._show(labexam.calc("3/4 + a", {"a": 1})) == "7/4" and labexam._show(labexam.calc("sin(30)", {})) == "0.5", "sums keep exact fractions")
    for evil in ("__import__('os')", "a.__class__", "9**9**9", "[1]*9", "open('x')"):
        try:
            labexam.calc(evil, {"a": 1}); safe = False
        except (ValueError, SyntaxError):
            safe = True
        check(safe, f"a drill can't run code: {evil}")
    check(any("make doesn't work" in e for e in labexam.check_drill({**drills[-1], "make": {"let": {}, "ask": "[[z]]", "answer": "1"}}, None, set())), "a broken generator is explained")
    check(lab("bank", "fetch", "http://example.org/x.pdf", ok=False).returncode == 1, "papers come over https only")
    # a site that blocks programs: the learner downloads it, the tutor keeps it with its link
    mine = HOME / "Paper 2024 (1).pdf"
    mine.write_bytes(b"%PDF-1.4 test")
    check(lab("bank", "fetch", str(mine), ok=False).returncode == 2, "a downloaded paper needs the link it came from")
    out = lab("bank", "fetch", str(mine), "--link", "https://example.org/papers").stdout
    kept = [p for p in (core.DATA / "papers").glob("Paper-2024*.pdf")]
    check(len(kept) == 1 and mine.exists() and json.loads((core.DATA / "papers" / "index.json").read_text())[kept[0].name] == "https://example.org/papers",
          "a paper the learner downloaded is copied in with its link; their file stays")
    check("already have" in lab("bank", "fetch", str(mine), "--link", "https://example.org/papers").stdout, "the same file isn't kept twice")
    mine.write_bytes(b"<html>are you human?</html>")
    check(lab("bank", "fetch", str(mine), "--link", "https://example.org/papers", ok=False).returncode == 1, "a saved web page isn't a paper")
    sys.path.insert(0, str(REPO / "app"))
    import labctl as cli
    http = lambda code: urllib.error.HTTPError("u", code, "x", {}, None)
    check(cli._blocked(http(403)) and cli._blocked(http(429)) and not cli._blocked(http(404)), "blocked: ask the learner; missing: don't")
    # stuck on a drill: the skill isn't solid, and the tutor sees which ones were slow
    rnd = lambda **k: {"type": "drill_finished", "drill_id": "f", "concept": "pct", "right": 13, "total": 15, "median_ms": 11200, "target_ms": 6000, "good": False, "automatic": False, "ts": core.now_iso(), **k}
    tree = {"concepts": [{"id": "pct", "status": "active"}, {"id": "profit", "status": "todo", "prereqs": ["pct"]}]}
    again = labplan.revisit([tree["concepts"][1]], tree, [], [rnd(stuck=True, hard=["7/12 as a %"])])
    check(again and again["skill"]["id"] == "pct" and "11.2 seconds each, goal 6" in again["why"] and "7/12" in again["why"], "stuck on a drill → that skill comes before anything new, with what was slow")
    check(labplan.revisit([tree["concepts"][1]], tree, [], [rnd(stuck=True), rnd(good=True, stuck=False)]) is None, "one good round clears it")
    # what happened: their words reach the tutor, and a lucky guess isn't knowledge
    qid = labexam.load_bank()["questions"][0]["id"]
    core.append_event({"type": "answer", "question_id": qid, "correct": True, "mode": "past", "seconds": 5})
    n = len(core.read_events())
    core.append_event({"type": "why", "question_id": qid, "mode": "past", "reason": "guessed", "note": ""})
    check(core.read_events()[n - 1]["correct"] is False, "a right answer they guessed counts as not known")
    core.append_event({"type": "why", "question_id": qid, "mode": "past", "reason": None, "note": "I didn't see the ratio"})
    evs = core.read_events()
    said = labplan.what_happened([], evs)[0]
    check(evs[n - 1]["correct"] is True and evs[n - 1]["note"] and said["in_their_words"] == "I didn't see the ratio" and said["skills"],
          "taking it back works, and their own words come with the skills the question needs")
    core.append_event({"type": "why", "question_id": qid, "mode": "past", "reason": None, "note": ""})
    check(labplan.what_happened([], core.read_events()) == [], "what they take back doesn't reach the tutor")
    # right but slow isn't solid
    qs = [{"id": f"SL{i}", "concepts": ["s"], "seconds": 60} for i in range(4)]
    said = lambda secs: [{"type": "answer", "mode": "past", "question_id": f"SL{i}", "correct": True, "seconds": secs, "ts": core.now_iso()} for i in range(4)]
    solid = lambda secs: labexam.skill_states({"concepts": [{"id": "s", "status": "active"}]}, said(secs), [], {}, {"questions": qs, "drills": []})["s"]["solid"]
    check(solid(50) and not solid(200), "four right and quick is solid; four right but slow isn't yet")
    check("Most marks to gain" in lab("exam").stdout, "labctl exam prints it")
    maths = {"id": "M-p1", "brief": "x\n\n?? Which one?\n\ny", "trap": {"wrong": "a", "why": "b", "right": "c"}, "examples": [{"ask": "a", "steps": ["b", "c"]}] * 3, "quiz": [{"type": "number"}] * 5 + [{"type": "mcq"}] * 3}
    check(core.house_rules(maths) == [] and core.house_rules({**maths, "quiz": [{"type": "mcq"}] * 8}), "in maths the questions are the exercises, mostly typed")
    if shutil.which("node"):
        out = subprocess.run(["node", str(REPO / "tests" / "math_test.js")], capture_output=True, text=True)
        check(out.stdout.strip() == "MATH OK", f"number answers and maths notation {'' if out.stdout.strip() == 'MATH OK' else out.stdout + out.stderr[-400:]}")
    core.configure(None)


def core_json(p):
    return json.loads(Path(p).read_text())


def template(name):
    """A template, as the app reads it (lessons are Markdown, the rest JSON)."""
    sys.path.insert(0, str(REPO / "app"))
    import labmd  # noqa: E402
    text = (TEMPLATES / name).read_text()
    return {k: v for k, v in labmd.to_lesson(text).items() if k != "_lines"} if name.endswith(".md") else json.loads(text)


GUIDE_WORDS = 1100       # a guide is one or two pages; details go in teacher/more/
LESSON_WORDS = 4500      # everything a tutor must read to write a lesson for a beginner


def markdown():
    """Lessons are written in Markdown: nothing is lost, mistakes are named with their line, and `next` starts the file."""
    sys.path.insert(0, str(REPO / "app"))
    import labmd  # noqa: E402
    lessons = [core_json(f) for f in (REPO / "packs").rglob("*.json")] + [template(f.name) for f in TEMPLATES.glob("*.md") if f.read_text().startswith("---")]
    lessons = [m for m in lessons if "track" in m]
    lost = [m["id"] for m in lessons if not labmd.same(m, labmd.to_lesson(labmd.to_md(m)))]
    check(len(lessons) > 12 and not lost, f"{len(lessons)} lessons go to Markdown and back with nothing lost {lost or ''}")
    good = (TEMPLATES / "example-part.md").read_text()

    def said(text):
        try:
            labmd.to_lesson(text)
        except labmd.MdError as e:
            return str(e)
        return ""
    check("never closed" in said(good + "\n```python\nx = 1\n"), "an open code block is named with its line")
    check("no right answer" in said(good.replace("- [x]", "- [ ]")), "a question without a right answer is named")
    check("isn't one of" in said(good.replace("title:", "titel:", 1)), "a wrong word in the facts is named")
    hidden = labmd.to_lesson("---\nid: A1\ntrack: A\ntitle: T\nwhy: w\n---\n\n# One\n\nHi\n\n## Quiz\n\n### What does this print?\n\n```python\nprint(2)\n```\n\nAnswer: 2\nWhy: It prints 2.\n")
    q = hidden["parts"][0]["quiz"][0]
    check(q["code"] == "print(2)" and q["type"] == "predict" and q["accept"] == ["2"] and q["id"] == "A1-p1-q1", "code under a question is shown with it, and ids come by themselves")
    import labcore as core  # noqa: E402
    part = template("example-part.md")["parts"][0]
    part["challenges"][0]["must_use"] = ["stock = stock - 1"]
    check(any("whole line" in x for x in core.house_rules(part)), "an exercise can't demand one exact line")
    brief = "```python\nx = 2\nprint(x)\n```\n```output\n2\n```\n```python\nprint(x + 1)\n```\n```output\n4\n```"
    wrong = core.wrong_outputs({"brief": brief})
    check(len(wrong) == 1 and "print(x + 1)" in wrong[0] and "'3'" in wrong[0], "a shown output that isn't what the code prints is found")


def starts_the_file():
    """In a course of its own: next gives a started file, push reads it, writes the journal and refuses what's left open."""
    home = HOME / "started"
    lab = lambda *a: subprocess.run([sys.executable, str(REPO / "app" / "labctl.py"), *a], env={**os.environ, "STUDYLAB_HOME": str(home), "STUDYLAB_COURSE": ""}, capture_output=True, text=True)
    lab("init", "py", "--subject", "Python")
    data = home / "courses" / "py"
    tree = template("curriculum-beginner-python.json")
    tree.update(status="approved", approved_at="2027-01-01T00:00:00Z")
    tree["concepts"][0]["steps"] = ["What happens when I run a program?", "Who does the work?"]
    (data / "plan" / "curriculum.json").write_text(json.dumps(tree))
    (data / "learner" / "profile.json").write_text(json.dumps({**template("profile.json"), "status": "complete", "subject": "Python", "goals": ["g"], "why": "w", "skip_diagnostic": True}))
    target = data / "plan" / "target.md"
    target.write_text("\n".join(x for x in target.read_text().splitlines() if "<!-- draft:" not in x))
    step = json.loads(lab("next", "--json").stdout)
    f = Path(step.get("write_here") or "/none")
    check(step["step"] == "author" and f.exists() and "# What happens when I run a program?" in f.read_text() and "# Who does the work? (planned)" in f.read_text(), f"next starts the file, with the skill's steps in it ({step['step']})")
    check(lab("next").stdout.rstrip().endswith(step["then"]), "what to do now is the last thing next prints")
    r = lab("push", str(f))
    check(r.returncode == 1 and "still to write" in r.stdout, "push names what's still open")
    f.write_text(f.read_text() + "\nmine\n")
    lab("next")
    check(f.read_text().endswith("mine\n"), "next never overwrites a draft")
    lab("push", str(TEMPLATES / "example-map.md"), "--because", "test")
    r = lab("edit", "MAP")
    e = data / "drafts" / "MAP.md"
    check(e.exists() and "Id: MAP-p1" in e.read_text() and lab("push", str(e), "--replace", "--because", "test").returncode == 0, "edit opens a lesson as a file, with its ids, and push takes it back")
    lesson = (TEMPLATES / "first-lesson.md").read_text()
    f.write_text(lesson)
    r = lab("push", str(f), "--because", "test")
    check(r.returncode == 0 and "written in the journal" in r.stdout and "[author]" in (data / "plan" / "journal.md").read_text(), f"push writes the journal line itself {r.stdout[-300:] if r.returncode else ''}")


def later():
    """A week on: solid skills meet a new task; news never piles up; pictures come only from the course."""
    import labctl as cli
    import labcore as core  # noqa: E402
    import labmd
    import labplan
    from datetime import datetime, timedelta, timezone
    ago = lambda d: (datetime.now(timezone.utc) - timedelta(days=d)).isoformat().replace("+00:00", "Z")
    q = lambda i, c: {"id": i, "type": "number", "prompt": "2+2?", "answer": 4, "concepts": [c]}
    mods = [{"id": "A", "track": "T", "quiz": [q("a1", "s.a"), q("a2", "s.a"), q("a3", "s.a"), q("b1", "s.b")]}]
    cur = {"concepts": [{"id": "s.a", "can": "Do A", "status": "mastered"}, {"id": "s.b", "can": "Do B", "status": "active"}]}
    said = lambda i, d, ok, mode="module": {"type": "answer", "ts": ago(d), "question_id": i, "mode": mode, "correct": ok}
    ids = lambda ev: [k["id"] for k in labplan.to_prove(mods, ev, cur)]
    check(ids([said("a1", 3, True)]) == [] and ids([said("a1", 20, True), said("b1", 20, True)]) == ["s.a"], "a solid skill is checked after a week, not before, and only when it's solid")
    check(ids([said("a1", 20, True), said("a1", 2, True, "review")]) == ["s.a"], "seeing an old question again doesn't prove it")
    check(ids([said("a1", 30, True), said("a2", 10, True)]) == [], "a new task that went well after a week does, and it isn't asked again")
    lost = [said("a1", 20, True), said("a2", 1, False)]
    check(labplan.did_not_hold(mods, lost, cur) == ["s.a"] and labplan.did_not_hold(mods, [said("a1", 20, True), said("a2", 1, True)], cur) == [], "one that went wrong is reported")
    check(labplan.can_now(cur) == ["Do A"], "the page only says what they've shown")
    for text in (labmd.check_file("CHECK1", [{"id": "s.a", "can": "Do A", "track": "T"}], True), labmd.news_file("NEWS1", "polity")):
        filled = re.sub(r"\[\[TODO: .*?\]\]", "4", text)
        filled = filled.replace("- [x] 4\n- [ ] 4\n- [ ] 4", "- [x] 4\n- [ ] 5\n- [ ] 6").replace("skills: 4", "skills: s.a")
        filled = re.sub(r"## Exercises.*", "", filled, flags=re.S)
        m = labmd.to_lesson(filled)
        errs, _ = core.validate_module({k: v for k, v in m.items() if not k.startswith("_")}, run_code=False, others=[])
        check(not [e for e in errs if "does not exist" not in e], f"the started {m['id']} file is accepted once it's filled in {errs}")
        check(len(m.get("quiz") or m["parts"][0]["quiz"]) >= 1 and not [k for k in m if k.startswith("TODO")], f"the started {m['id']} file has the right shape")
    news = lambda d: [{"id": "NEWS1", "source": {"created_at": ago(d)}}]
    row = lambda s: [{"id": "NEWS1", "status": s}]
    check(labplan.news_due({"news": "x"}, [], []) and labplan.news_due({"news": "x"}, news(1.5), row("finished")) and not labplan.news_due({"news": "x"}, news(5), row("new"))
          and not labplan.news_due({"news": "x"}, news(0.2), row("finished")) and not labplan.news_due({}, [], []), "news: once a day, never while one is unread, and only if they want it")
    old = core.DATA
    folder = HOME / "courses" / "py"
    core.configure(folder)
    png = b"\x89PNG\r\n\x1a\n" + b"0" * 20
    check([core.picture_type(x) for x in (png, b"<html>no</html>", b"<svg xmlns='x'></svg>")] == ["png", None, "svg"], "a picture is recognised by what it is, not by its name")
    pic = lambda s: core.picture_problems({"brief": s})
    check("get it first" in pic("![x](https://example.org/a.png)")[0] and "isn't in" in pic("![x](pictures/none.png)")[0] and not pic("Code: `![x](y)`"), "a lesson can't show a picture from elsewhere, or one that isn't there")
    file = HOME / "my drawing.svg"
    file.write_text("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 10 10'><circle r='4'/></svg>")
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = cli.cmd_picture(argparse.Namespace(src=str(file), shows="A circle", credit="Drawn for this lesson"))
    line = out.getvalue().strip().splitlines()[-1]
    check(code == 0 and line == '![A circle](pictures/my-drawing.svg "Drawn for this lesson")' and not pic(line), "a picture is kept in the course, and its line is printed")
    import server
    sent = []
    page = type("P", (server.Handler,), {"__init__": lambda self, path: setattr(self, "path", path), "_is_ours": lambda self: True, "_send": lambda self, *a: sent.append(a)})
    for path in ("/pictures/my-drawing.svg", "/pictures/../course.json", "/pictures/index.json", "/pictures/none.png"):
        page(path).do_GET()
    check([x[0] for x in sent] == [200, 404, 404, 404] and "sandbox" in sent[0][3]["Content-Security-Policy"], "the app gives out pictures and nothing else from the course, and an .svg can't run anything")
    core.configure(old)


def guides():
    """The guides stay short, have the same card at the top, and point to things that exist."""
    import labplan  # noqa: E402
    teacher, words = REPO / "teacher", lambda p: len(p.read_text().split())
    step_guides = {p for p in labplan.PLAYBOOKS.values() if p.startswith("teacher/")} | {"teacher/08-check.md", "teacher/beginners.md", "teacher/roles/reviewer.md", "teacher/more/books.md", "teacher/more/real-life.md", "teacher/more/pictures.md", "teacher/more/research.md"}
    cards = {p: labplan.guide_card(p) for p in step_guides}
    bad = [p for p, c in cards.items() if not (c["in_one_line"] and 2 <= len(c["do"]) <= 7 and 2 <= len(c["dont"]) <= 7 and c["done_when"])]
    check(not bad, f"every step's guide opens with its card: one line, do, don't, done when {bad or ''}")
    long = [f"{p.name}: {words(p)}" for p in teacher.glob("*.md") if words(p) > GUIDE_WORDS]
    need = sum(words(p) for p in [REPO / "AGENTS.md"] + [teacher / f"{n}.md" for n in ("principles", "04-author", "lesson-format", "beginners")])
    check(not long and need <= LESSON_WORDS, f"the guides stay short ({need} words to write a beginner's lesson) {long or ''}")
    lost = []
    for f in [REPO / "AGENTS.md", REPO / "README.md", REPO / "docs" / "PROTOCOL.md", *teacher.rglob("*.md")]:
        text = f.read_text()
        for ref in set(re.findall(r"`((?:teacher/)?(?:(?:more|roles|templates)/)?[a-z0-9-]+\.(?:md|json))`", text)):
            if ref.startswith(("teacher/", "more/", "roles/", "templates/")) or re.match(r"0\d-|principles|beginners|lesson-format|subjects|update", ref):
                if not (REPO / ref).exists() and not (teacher / ref).exists():
                    lost.append(f"{f.name} → {ref}")
        for ref, n in re.findall(r"`(?:teacher/)?([a-z0-9-]+\.md)` §(\d+)", text):
            if (teacher / ref).exists() and not re.search(rf"^## {n}\. ", (teacher / ref).read_text(), re.M):
                lost.append(f"{f.name} → {ref} §{n}")
    for f in (REPO / "app").glob("*.py"):
        for ref, n in re.findall(r"teacher/((?:roles/|more/|templates/)?[a-z0-9-]+\.(?:md|json))(?: §(\d+))?", f.read_text()):
            if not (teacher / ref).exists() or n and not re.search(rf"^## {n}\. ", (teacher / ref).read_text(), re.M):
                lost.append(f"{f.name} → {ref} {n}")
    check(not lost, f"every guide and section that is pointed to exists {sorted(set(lost)) or ''}")
    out = labctl("next").stdout
    check("in one line:" in out or "First run" in out, "next prints the card, so nobody has to open the guide to know what to do and what not")


def books():
    """Teaching from a book: the download survives a dropped line, and every question says which page it came from."""
    import http.server, ssl, threading  # noqa: E401
    sys.path.insert(0, str(REPO / "app"))
    import labctl as cli
    import labcore as core  # noqa: E402
    book, asked = b"%PDF-1.4 " + bytes(range(256)) * 900, []

    class Drops(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            start = int((self.headers.get("Range") or "bytes=0-")[6:-1])
            asked.append(start)
            self.send_response(206 if start else 200)
            self.send_header("Content-Type", "application/pdf")
            self.send_header("Content-Length", str(len(book) - start))
            self.end_headers()
            self.wfile.write(book[start:start + 100_000])          # then the line drops

        def log_message(self, *a):
            pass
    srv = http.server.HTTPServer(("127.0.0.1", 0), Drops)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    data, kind = cli._download(f"http://127.0.0.1:{srv.server_port}/a.pdf")
    srv.shutdown()
    check(data == book and kind == "application/pdf" and len(asked) == 3 and asked[1] > 0, "a download that drops halfway carries on from there")
    kept, used = cli.urllib.request.urlopen, []
    try:
        for why, want in ((ssl.SSLCertVerificationError("unable to get local issuer"), 1), (ConnectionRefusedError("no"), 0)):
            def fails(*a, why=why, **k):
                raise urllib.error.URLError(why)
            cli.urllib.request.urlopen, mine, cli._curl = fails, cli._curl, lambda u: used.append(u) or (b"%PDF-", "application/pdf")
            with contextlib.suppress(OSError):
                cli._download("https://example.org/a.pdf")
            cli._curl = mine
            check(len(used) == want if want else len(used) == 1, "a certificate this Python doesn't know: the computer's curl checks it" if want else "any other problem isn't retried with curl")
    finally:
        cli.urllib.request.urlopen = kept
    tpl = REPO / "teacher" / "templates" / "example-lesson-book.md"
    r = labctl("validate", "--strict", str(tpl))
    parts = [p for p in template(tpl.name)["parts"] if not p.get("planned")]
    check(r.returncode == 0 and not [x for p in parts for x in core.house_rules(p) + core.source_rules(p, True)], "the lesson from a book is valid and follows the rules " + (r.stdout if r.returncode else ""))
    p = json.loads(json.dumps(parts[0]))
    del p["from"], p["quiz"][0]["from"]
    check(len(core.source_rules(p, True)) == 2 and core.source_rules({"quiz": [{"id": "a"}]}, False) == [], "a part from a book needs its pages, and so does each question; others don't")


def workshops():
    """Several solid skills joined into one real thing: when it comes up, what a good one has, and what the results say."""
    import labcore as core  # noqa: E402
    import labplan  # noqa: E402
    import server  # noqa: E402
    shop = template("example-workshop.md")
    letter = template("example-workshop-writing.md")
    jobs = [subprocess.Popen([sys.executable, str(REPO / "app" / "labctl.py"), "validate", "--strict", str(TEMPLATES / f"{n}.md")], env=ENV, cwd=REPO, stdout=subprocess.DEVNULL)
            for n in ("example-workshop", "example-workshop-writing")]
    check(all(j.wait() == 0 for j in jobs), "both example workshops validate, and every step's solution runs")
    check(core.workshop_rules(shop) == [] and core.workshop_rules(letter) == [], "and they follow the workshop rules")
    page = copy.deepcopy(shop); core.expand_workshop(page); core.expand_checks(page); page = core.client_module(page)
    check(page["challenges"][4]["carries"] and not any(c["template"] for c in page["challenges"][1:]) and not has_secret(page), "the page never gets the last step's solution as a start")
    hand = copy.deepcopy(shop)
    for c in hand["challenges"]:
        c.pop("alone", None)
    check(any("fade" in x for x in core.workshop_rules(hand)) and any("taught" in x for x in core.workshop_rules(shop, {"py.if"})), "a workshop that helps to the end, or uses untaught skills, is refused")
    check(any("only work" in e for e in core.validate_module({**letter, "role": "lesson"}, run_code=False, others=[])[0]), "written steps belong in a workshop")

    skills = ["py.lists", "py.if", "py.sums", "py.input", "py.f-strings", "fnd.print", "py.numbers-types", "py.booleans"]
    cur = {"concepts": [{"id": i, "title": i, "can": i, "status": "active"} for i in skills]}
    lessons = [{"id": f"L{n}", "title": "t", "concepts": [skills[n]], "challenges": [{"id": f"L{n}-c{k}", "concepts": [skills[n]]} for k in (1, 2)]} for n in range(3)]
    done = lambda *ids: [{"type": "lesson_finished", "lesson_id": i, "ts": "2026-12-20"} for i in ids]
    run = lambda lid, cid, ok: {"type": "code_run", "lesson_id": lid, "challenge_id": cid, "passed": ok, "ts": "2026-12-21"}
    due = lambda ev, mods=lessons: labplan.workshop_due(mods, ev, cur)
    check(due(done("L0", "L1")) is None and len(due(done("L0", "L1", "L2"))["solid"]) == 8, "three finished lessons with solid skills: time to make something")
    check(due(done("L0", "L1", "L2") + [{"type": "tutor_note", "action": "workshop"}]) is None, "not now: it waits for three more lessons")
    check(due(done("L0", "L1", "L2") + done("CAFE"), lessons + [shop]) is None, "after a workshop it starts again")
    hard = [run("L1", f"L1-c{k}", ok) for k in (1, 2) for ok in (False, False, False, True)]
    got = due(done("L0", "L1", "L2") + hard)
    check("py.if" in got["not_ready"] and "py.if" not in [s["id"] for s in got["solid"]], "a shaky skill isn't offered for mixing")
    node = [{"id": "make.x", "kind": "workshop", "title": "x", "track": "T", "status": "todo", "prereqs": ["a"], "can": "x"}]
    base = {"status": "draft", "goal": "g", "tracks": [{"id": "T", "name": "T"}], "concepts": [{"id": "a", "title": "a", "track": "T", "status": "todo", "can": "a"}] + node}
    check(any("two or more prereqs" in e for e in labplan.check_curriculum(base)[0]), "a workshop in the tree mixes at least two skills")

    steps = [c["id"] for c in shop["challenges"] if c["kind"] != "own"]
    easy = [run("CAFE", i, True) for i in steps]
    res = labplan.workshop_results(lessons + [shop], easy)[0]
    check(res["can_combine"] and "hard_steps" not in res, "the steps they did alone went well: they can combine these skills")
    stuck = easy[:7] + [run("CAFE", "CAFE-s8", False)] * 4 + [run("CAFE", "CAFE-s8", True), run("CAFE", "CAFE-s9", True)]
    res = labplan.workshop_results(lessons + [shop], stuck)[0]
    check(not res["can_combine"] and res["hard_steps"][0]["skills"] == {"py.booleans": "fine by itself", "py.if": "fine by itself"}, "fine alone but hard together: the joining is what's new")
    res = labplan.workshop_results(lessons + [shop], hard + stuck)[0]
    check(res["hard_steps"][0]["skills"]["py.if"] == "also shaky by itself", "hard because a piece underneath is weak: it says which one")
    work = [{"type": "work", "lesson_id": "STREET", "challenge_id": "STREET-s1", "text": "Look at both sides.", "ticked": [0], "seconds": 30}]
    wrote = labplan.workshop_results([letter], work)[0]["read_and_answer"][0]
    check(wrote["text"] == "Look at both sides." and len(wrote["they_say_it_has"]) == 1 and len(wrote["they_say_it_lacks"]) == 1, "written work reaches the tutor, with what they think it has")

    saved = core.DATA
    labctl("init", "shop-test", "--title", "Shop")
    try:
        core.configure(HOME / "courses" / "shop-test")
        profile = {**json.loads((TEMPLATES / "profile.json").read_text()), "status": "complete", "skip_diagnostic": True}
        write(core.PROFILE, profile)
        core.TARGET.write_text("# Target\n## Goal\nprograms\n")
        ks = [{"id": i, "title": i, "track": "PY", "status": "active", "can": i, "prereqs": []} for i in ("py.if", "py.lists", "py.sums")]
        tree = {"schema_version": 1, "status": "approved", "approved_at": "2026-12-20T00:00:00Z", "goal": "g", "tracks": [{"id": "PY", "name": "Python"}],
                "concepts": ks + [{"id": "make.bill", "kind": "workshop", "title": "A bill", "track": "PY", "status": "todo", "can": "Make a bill", "prereqs": ["py.if", "py.lists"]},
                                  {"id": "py.for", "title": "for", "track": "PY", "status": "todo", "can": "loop", "prereqs": ["py.lists"]}]}
        write(core.CURRICULUM, tree)
        st = labplan.next_step()
        check(st["step"] == "workshop" and st["workshop"]["id"] == "make.bill" and len(st["solid"]) == 3 and st["student"]["used_for"] == profile["used_for"],
              f"the tree reaches a workshop: next says so, with the solid skills and what it's for ({st['step']})")
        tree["concepts"].pop(3); write(core.CURRICULUM, tree)
        check(labplan.next_step()["step"] == "break_down", "no workshop in the tree and too few lessons: on to the next skill")
        for n, k in enumerate(ks):
            write(core.LESSONS / f"D{n}.json", {"id": f"D{n}", "track": "PY", "title": "t", "brief": "b", "concepts": [k["id"]], "quiz": [{"id": f"D{n}-q1", "type": "mcq", "prompt": "a?", "options": ["a", "b"], "answer": 0}]})
            core.append_event({"type": "lesson_finished", "lesson_id": f"D{n}"})
        core.append_event({"type": "tutor_note", "action": "adapt", "text": "x"})
        core.write_json_atomic(core.STATE, {"modules": {f"D{n}": {"briefRead": True, "quizBest": 1, "finishedAt": "2026-12-20"} for n in range(3)}})
        st = labplan.next_step()
        check(st["step"] == "workshop" and st["finished_since_last"] == ["D0", "D1", "D2"], f"three lessons finished: next asks for a workshop even if the tree has none ({st['step']})")
        write(core.LESSONS / "CAFE.json", shop)
        out = [server.handle_run({"challenge_id": "CAFE-s1", "code": "print('Red Cup')"})[1] for _ in range(5)]
        check("way" not in out[3] and out[4].get("way") == shop["challenges"][0]["solution"], "after five tries the page can show a way, so nobody is stuck on a step for good")
        check(server.handle_run({"challenge_id": "CAFE-s10", "code": "print('mine')"})[1]["passed"], "in the last step anything that runs is right")
    finally:
        core.configure(saved)


def packs():
    r = labctl("init", "packs-test", "--pack", str(REPO / "packs" / "example"))
    check(r.returncode == 0 and "installed 1 lesson" in r.stdout, "init --pack installs the example pack")
    outside = HOME / "outside-pack"
    shutil.copytree(REPO / "packs" / "example", outside)
    r = labctl("--course", "packs-test", "pack", "install", str(outside), "--force", ok=False)
    check(r.returncode == 1 and "--trust" in r.stdout, "pack from outside the repo needs --trust")
    broken = HOME / "broken-pack"
    shutil.copytree(REPO / "packs" / "example", broken)
    data = json.loads((broken / "lessons" / "ex1.json").read_text())
    data["id"] = "EX2"
    for part in data["parts"]:
        part["id"] = part["id"].replace("EX1", "EX2")
    data["parts"][0]["quiz"][0]["answer"] = 9                               # invalid
    write(broken / "lessons" / "ex2.json", data)
    (broken / "lessons" / "ex1.json").unlink()
    write(broken / "lessons" / "a-good.json", json.loads((REPO / "docs" / "example-lesson.json").read_text()))
    write(broken / "tracks.json", [{"id": "ZZ", "name": "Should roll back"}])
    data_dir = HOME / "courses" / "packs-test"
    before = (data_dir / "tracks.json").read_text()
    r = labctl("--course", "packs-test", "pack", "install", str(broken), "--trust", ok=False)
    check(r.returncode == 1 and not (data_dir / "lessons" / "A2-drill-timeouts.json").exists()
          and (data_dir / "tracks.json").read_text() == before, "a bad lesson rejects the whole pack and rolls back tracks")
    check(labctl("--course", "packs-test", "validate", "--all", "--strict").returncode == 0, "installed pack lessons validate --strict")
    check("* py" in labctl("courses").stdout or "* packs-test" in labctl("courses").stdout, "courses marks the active one")


def main() -> int:
    try:
        lifecycle()
        mastery_rules()
        opening()
        finishing()
        runner_input()
        templates()
        exams()
        markdown()
        starts_the_file()
        later()
        guides()
        books()
        workshops()
        packs()
    finally:
        shutil.rmtree(HOME, ignore_errors=True)
    bad = [m for ok, m in RESULTS if not ok]
    print(f"\n{len(RESULTS) - len(bad)}/{len(RESULTS)} checks passed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

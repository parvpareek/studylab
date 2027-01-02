"""StudyLab core: course paths, content loading, code runner, validation, events, progress.

Shared by server.py (HTTP) and labctl.py (the CLI a tutor harness uses). Stdlib only.

Paths
- The app (this folder) never holds learner data, so `git pull` can't touch progress.
- Each course lives in STUDYLAB_HOME/courses/<name>/ (STUDYLAB_HOME defaults to ~/.studylab):
    course.json            name, title, subject
    lessons/*.json         every lesson (installed from a pack or pushed by the tutor)
    tracks.json            tracks installed from packs
    learner/profile.json   who the learner is (written by the tutor during onboarding)
    plan/curriculum.json   concepts, prerequisites, tracks, depth (written by the tutor)
    plan/journal.md        one line per tutor decision, so the next session knows why
    state.json events.ndjson outbox/ tmp/
- The active course: STUDYLAB_COURSE, else the name in STUDYLAB_HOME/current.
- STUDYLAB_DATA=<dir> points straight at a course folder (tests use this).
"""
from __future__ import annotations

import copy
import hashlib
import json
import math
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

APP = Path(__file__).resolve().parent
REPO = APP.parent
STATIC = APP / "static"
HOME = Path(os.environ.get("STUDYLAB_HOME") or (Path.home() / ".studylab")).expanduser().resolve()
COURSE_NAME_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,47}$")

# Course paths; set by configure(). DATA is None when no course is selected yet.
DATA: Path | None = None
STATE = EVENTS = LESSONS = OUTBOX = TMP = COURSE_FILE = TRACKS_FILE = None
PROFILE = CURRICULUM = JOURNAL = TARGET = NOTES = MISTAKES = None


def courses_dir() -> Path:
    return HOME / "courses"


def list_courses() -> list:
    d = courses_dir()
    return sorted(p.name for p in d.iterdir() if (p / "course.json").exists()) if d.exists() else []


def current_course() -> str | None:
    name = os.environ.get("STUDYLAB_COURSE")
    if not name:
        cur = HOME / "current"
        name = cur.read_text(encoding="utf-8").strip() if cur.exists() else ""
    return name or None


def configure(data: Path | None) -> None:
    """Point every course path at `data` (a course folder) and create its subfolders if it exists."""
    global DATA, STATE, EVENTS, LESSONS, OUTBOX, TMP, COURSE_FILE, TRACKS_FILE, PROFILE, CURRICULUM, JOURNAL
    global TARGET, NOTES, MISTAKES
    DATA = Path(data).resolve() if data else None
    if DATA is None:
        STATE = EVENTS = LESSONS = OUTBOX = TMP = COURSE_FILE = TRACKS_FILE = None
        PROFILE = CURRICULUM = JOURNAL = TARGET = NOTES = MISTAKES = None
        return
    STATE, EVENTS = DATA / "state.json", DATA / "events.ndjson"
    LESSONS, OUTBOX, TMP = DATA / "lessons", DATA / "outbox", DATA / "tmp"
    COURSE_FILE, TRACKS_FILE = DATA / "course.json", DATA / "tracks.json"
    PROFILE = DATA / "learner" / "profile.json"
    CURRICULUM, JOURNAL = DATA / "plan" / "curriculum.json", DATA / "plan" / "journal.md"
    TARGET = DATA / "plan" / "target.md"
    NOTES, MISTAKES = DATA / "learner" / "notes.md", DATA / "learner" / "mistakes.md"
    if DATA.exists():
        for d in (LESSONS, OUTBOX, OUTBOX / "done", TMP, PROFILE.parent, CURRICULUM.parent):
            d.mkdir(parents=True, exist_ok=True)


def _initial_data() -> Path | None:
    if os.environ.get("STUDYLAB_DATA"):
        return Path(os.environ["STUDYLAB_DATA"])
    name = current_course()
    return courses_dir() / name if name else None


configure(_initial_data())


METHOD = 6      # raise it when the way of teaching changes enough that running courses should catch up (teacher/update.md)


def course_method() -> int:
    """The way of teaching this course was last brought up to. Courses from before this existed count as 1."""
    try:
        return int(read_json(COURSE_FILE).get("method") or 1)
    except Exception:
        return 1


def set_course_method():
    write_json_atomic(COURSE_FILE, {**read_json(COURSE_FILE), "method": METHOD})


def app_version() -> str:
    """Changes whenever the app's own code does, so a running app from before an update can be noticed."""
    h = hashlib.sha256()
    for f in sorted([*(REPO / "app").glob("*.py"), *(REPO / "app" / "static").iterdir()]):
        if f.is_file() and not f.name.startswith("."):
            h.update(f.read_bytes())
    return h.hexdigest()[:12]


def course_info() -> dict:
    """course.json of the active course (name, title, subject), with safe defaults."""
    info = {}
    if COURSE_FILE and COURSE_FILE.exists():
        try:
            info = read_json(COURSE_FILE)
        except Exception:
            info = {}
    if not isinstance(info, dict):
        info = {}
    name = info.get("name") or (DATA.name if DATA else "")
    return {"name": name, "title": info.get("title") or name or "StudyLab", "subject": info.get("subject") or ""}

MAX_OUTPUT = 20_000
MAX_CODE = 200_000
DEFAULT_TIMEOUT = 5.0
MAX_TIMEOUT = 10.0
PASS_MARKER = "TESTS PASSED"
SECRET_CHALLENGE_KEYS = ("tests", "solution", "output", "cases", "must_use")


MIN_PYTHON = (3, 10)


def _pick_python() -> str:
    """Interpreter for learner code: STUDYLAB_PYTHON, else this one (3.10+), else the newest python3.x on PATH."""
    env = os.environ.get("STUDYLAB_PYTHON")
    if env and Path(env).exists():
        return env
    if sys.version_info[:2] >= MIN_PYTHON:
        return sys.executable
    for minor in range(20, MIN_PYTHON[1] - 1, -1):
        found = shutil.which(f"python3.{minor}")
        if found:
            return found
    return sys.executable


PYTHON = _pick_python()


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


# ---------------------------------------------------------------- content

def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _read_list(p: Path | None, key: str | None = None) -> list:
    if not p or not p.exists():
        return []
    try:
        data = read_json(p)
        if key is not None:
            data = data.get(key) if isinstance(data, dict) else None
        return [t for t in data if isinstance(t, dict) and t.get("id")] if isinstance(data, list) else []
    except Exception as e:
        print(f"bad {p.name}:", e, file=sys.stderr, flush=True)
        return []


def load_tracks_file() -> list:
    """Tracks from the course's tracks.json (packs) then plan/curriculum.json; first definition wins."""
    out, seen = [], set()
    for t in _read_list(TRACKS_FILE) + _read_list(CURRICULUM, "tracks"):
        if t["id"] not in seen:
            seen.add(t["id"])
            out.append({"id": str(t["id"]), "name": str(t.get("name") or t["id"]),
                        "color": str(t.get("color") or "#9aa7d0"), "blurb": str(t.get("blurb") or "")})
    return out


def _load_dir(folder: Path, origin: str) -> list:
    mods = []
    for p in sorted(folder.glob("*.json")):
        if p.name == "tracks.json" or p.name.startswith("."):
            continue
        try:
            m = read_json(p)
        except Exception as e:
            print(f"bad content file {p}: {e}", file=sys.stderr, flush=True)
            continue
        if isinstance(m, dict) and m.get("id"):
            expand_workshop(m)
            expand_checks(m)
            _set_aside_broken(m)
            m["_file"] = str(p)
            # "content" = installed from a pack (source.pack set); "inbox" = pushed by the tutor
            src = m.get("source") if isinstance(m.get("source"), dict) else {}
            m["_origin"] = "content" if src.get("pack") else origin
            mods.append(m)
    return mods


def load_raw_modules() -> list:
    """Every lesson in the course's lessons/ folder."""
    if LESSONS is None or not LESSONS.exists():
        return []
    by_id: dict = {}
    for m in _load_dir(LESSONS, "inbox"):
        by_id[str(m["id"])] = m
    mods = list(by_id.values())
    mods.sort(key=lambda m: (str(m.get("track", "")), m.get("order", 0) or 0, str(m.get("id"))))
    return mods


def merged_tracks(mods: list) -> list:
    """tracks.json plus any track created by a module's inline track_meta."""
    tracks = load_tracks_file()
    known = {t.get("id") for t in tracks}
    for m in mods:
        meta, tid = m.get("track_meta"), m.get("track")
        if tid and tid not in known and isinstance(meta, dict):
            tracks.append({
                "id": tid,
                "name": str(meta.get("name") or tid),
                "color": str(meta.get("color") or "#9aa7d0"),
                "blurb": str(meta.get("blurb") or ""),
            })
            known.add(tid)
    return tracks


# ---------------------------------------------------------------- units (flat module | part | synthesis)
#
# A "unit" is anything with its own quiz + challenges + progress state:
#   flat module  -> unit key None          state: state.modules[mid]
#   part         -> unit key "<part id>"   state: state.modules[mid].parts[pid]
#   synthesis    -> unit key "synthesis"   state: state.modules[mid].synthesis

SYNTHESIS = "synthesis"
FLAT_PASS = 0.7
PARTS_PASS = 0.8
FLAT_STATE_KEYS = ("briefRead", "quizBest", "quizLast", "quizTotal", "quizAt", "challenges",
                   "explain", "explainedAt", "finishedAt", "feedback", "feel")


def is_parts_module(m) -> bool:
    return isinstance(m, dict) and isinstance(m.get("parts"), list)


def is_planned(part) -> bool:
    """A part the learner can see in the list but the tutor hasn't written yet."""
    return isinstance(part, dict) and part.get("planned") is True


def merge_parts(m: dict, change: dict) -> dict:
    """A copy of lesson m with parts filled in or added (by id), planned parts removed, and optionally the synthesis."""
    out = {k: copy.deepcopy(v) for k, v in m.items() if not k.startswith("_")}
    parts = ordered_parts(out)
    if not any("order" in p for p in parts):       # make positions explicit, so a new part can go in between (3.5)
        for i, p in enumerate(parts, 1):
            p["order"] = i
    at = {p.get("id"): i for i, p in enumerate(parts)}
    for new in change.get("parts") or []:
        if new.get("id") in at:
            old = parts[at[new["id"]]]
            parts[at[new["id"]]] = {**({"order": old["order"]} if "order" in old else {}), **new}
        else:
            parts.append(new)
    out["parts"] = [p for p in parts if p.get("id") not in (change.get("remove") or [])]
    if "synthesis" in change:
        out["synthesis"] = change["synthesis"]
    out["source"] = {**(out.get("source") or {}), "created_at": now_iso()}
    return out


def _num(v, default):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else default


def ordered_parts(m: dict) -> list:
    """Parts sorted by `order`, falling back to array position."""
    parts = [(i, p) for i, p in enumerate(m.get("parts") or []) if isinstance(p, dict)]
    parts.sort(key=lambda ip: (_num(ip[1].get("order"), ip[0]), ip[0]))
    return [p for _, p in parts]


def units_of(m: dict):
    """Yield (path_prefix, unit_key, unit) for every unit of a module, in array order."""
    if not isinstance(m, dict):
        return
    if is_parts_module(m):
        for i, p in enumerate(m["parts"]):
            if isinstance(p, dict):
                yield f"parts[{i}].", p.get("id"), p
        if isinstance(m.get("synthesis"), dict):
            yield "synthesis.", SYNTHESIS, m["synthesis"]
    else:
        yield "", None, m


def _items(unit: dict, key: str):
    v = unit.get(key)
    return [x for x in v if isinstance(x, dict)] if isinstance(v, list) else []


ASKS_ABOUT_CODE = re.compile(r"\b(does|do|will|would|did) (this|it|the following) print\b"
                             r"|\b(does|will|would|did|is|in|of|about|with|run|runs|read) (this|the following) (code|program|snippet|script|loop|function)\b"
                             r"|\b(code|program|snippet|script) (above|below)\b", re.I)


def code_is_missing(q) -> bool:
    """A question about "this code" with no code to look at: nobody can answer it, so it is never asked and never counts."""
    if not isinstance(q, dict) or (isinstance(q.get("code"), str) and q["code"].strip()):
        return False
    prompt = str(q.get("prompt") or "")
    shown = "```" in prompt or any(re.search(r"[(=\[+*/<>%-]", c) for c in re.findall(r"`([^`]+)`", prompt))
    return bool(ASKS_ABOUT_CODE.search(prompt)) and not shown


def _set_aside_broken(m: dict):
    """Take questions nobody can answer out of a loaded lesson (the file keeps them) and list them in `_broken` for the tutor."""
    broken = [q.get("id") for _, _, _, q in iter_questions(m) if code_is_missing(q)]
    if broken:
        for _, _, unit in units_of(m):
            if isinstance(unit.get("quiz"), list):
                unit["quiz"] = [q for q in unit["quiz"] if not code_is_missing(q)]
        m["_broken"] = broken


def iter_questions(m: dict):
    """Yield (path, index, unit_key, question) for every quiz question in a module."""
    for path, ukey, unit in units_of(m):
        for i, q in enumerate(unit.get("quiz") or []):
            if isinstance(q, dict):
                yield path, i, ukey, q


def iter_challenges(m: dict):
    """Yield (path, index, unit_key, challenge) for every challenge in a module."""
    for path, ukey, unit in units_of(m):
        for i, c in enumerate(unit.get("challenges") or []):
            if isinstance(c, dict):
                yield path, i, ukey, c


def event_part_id(unit_key):
    """part_id as written to events: part id for parts, null for synthesis and flat."""
    return None if unit_key in (None, SYNTHESIS) else unit_key


# Hidden tests made from an exercise's `output` / `cases` / `must_use` (docs/PROTOCOL.md, "Simple checks").
_CHECKS = '''
# --- checks ---
import ast as _ast, contextlib as _cl, io as _io, tokenize as _tk
_src = open(__file__, encoding="utf-8").read().split("# --- checks ---")[0]
_code = "".join(_t.string for _t in _tk.generate_tokens(_io.StringIO(_src).readline) if _t.type != _tk.COMMENT).replace(" ", "").replace("'", '"')
def _run(_case):
    _tree, _typed = _ast.parse(_src), iter(_case.get("stdin", "").splitlines())
    for _name, _value in _case.get("set", {}).items():
        _line = next((_n for _n in _tree.body if isinstance(_n, _ast.Assign) and _ast.unparse(_n.targets[0]) == _name), None)
        assert _line, f"Keep the line that starts with {_name} = "
        _line.value = _ast.copy_location(_ast.parse(repr(_value), mode="eval").body, _line.value)
        _ast.fix_missing_locations(_tree)
    def _input(_message=""):
        try:
            return next(_typed)
        except StopIteration:
            raise EOFError("your program asks for more answers than the person typed") from None
    _buf = _io.StringIO()
    with _cl.redirect_stdout(_buf):
        exec(compile(_tree, "main.py", "exec"), {"__name__": "__main__", "input": _input})
    return [_l.rstrip() for _l in _buf.getvalue().rstrip().splitlines()]
def _check(_case, _first):
    _when = []
    if _case.get("stdin"):
        _when.append("the person types " + " then ".join(_case["stdin"].splitlines()))
    _when += [f"{_k} is {_v!r}" for _k, _v in _case.get("set", {}).items()]
    _pre = "" if _first or not _when else f"It works the first time. But when {' and '.join(_when)}: "
    try:
        _got = _run(_case)
    except AssertionError:
        raise
    except Exception as _e:
        raise AssertionError(f"{_pre}Python stopped with {type(_e).__name__}: {_e}") from None
    _want = [_l.rstrip() for _l in _case["output"].rstrip().splitlines()]
    for _i, (_g, _w) in enumerate(zip(_got, _want), 1):
        assert _g == _w, f"{_pre}Line {_i} should be {_w!r}, but it is {_g!r}"
    _n = f"{len(_want)} line" + "s" * (len(_want) != 1)
    assert len(_got) == len(_want), f"{_pre}Your program should print {_n}, but it printed {len(_got)}"
for _i, _case in enumerate(_CASES):
    _check(_case, _i == 0)
for _word in _MUST_USE:
    assert _word.replace(" ", "").replace("'", '"') in _code, f"The output is right! Now do it with {_word} in your code"
print("TESTS PASSED")
'''


def _cases(ch: dict) -> list:
    return ch["cases"] if ch.get("cases") else [{"output": ch["output"]}] if _is_str(ch.get("output")) else []


def is_workshop(m) -> bool:
    """Several solid skills used together to make one real thing, step by step (teacher/06-workshop.md)."""
    return isinstance(m, dict) and m.get("role") == "workshop"


def expand_workshop(m: dict) -> None:
    """One program grows through the steps: a code step without a `template` starts from the learner's own code so far
    (here, to check the lesson, from the solution of the step before)."""
    before = None
    for _, _, _, ch in iter_challenges(m) if is_workshop(m) else ():
        if ch.get("kind") == "text":
            continue
        if before and "template" not in ch:
            ch["template"], ch["carries"] = before, True
        if ch.get("kind") == "own":              # anything that runs is right
            ch.setdefault("tests", f'print("{PASS_MARKER}")')
            ch.setdefault("solution", ch.get("template"))
        before = ch.get("solution") or before


def expand_checks(m: dict) -> None:
    """Give every exercise with a plain expected output its hidden tests, its input, and the output shown in its prompt."""
    for _, _, _, ch in iter_challenges(m):
        if not isinstance(ch, dict) or ch.get("tests") or not (_cases(ch) and _bad_checks(ch) is None):
            continue
        cases, first = _cases(ch), _cases(ch)[0]
        ch["tests"] = _CHECKS.replace("# --- checks ---\n", f"# --- checks ---\n_CASES = {cases!r}\n_MUST_USE = {ch.get('must_use') or []!r}\n", 1)
        if first.get("stdin"):
            ch["stdin"] = first["stdin"]
        if _is_str(ch.get("prompt")) and "```output" not in ch["prompt"]:
            typed = " then ".join(f"`{line}`" for line in first.get("stdin", "").splitlines())
            ch["prompt"] += (f"\n\nWhen the person types {typed}, the screen shows:" if typed else "") \
                + f"\n\n```output\n{first['output'].rstrip()}\n```"
            if len(cases) > 1:
                names = sorted({k for c in cases for k in c.get("set", {})})
                ch["prompt"] += "\n\nIt must also work for other " + ("answers." if typed else f"values of {' and '.join(f'`{n}`' for n in names)}.")


def _bad_checks(ch: dict) -> str | None:
    """What's wrong with an exercise's `output` / `cases` / `must_use`, or None."""
    if "output" in ch and not _is_str(ch["output"]):
        return "output must be the exact text the program prints"
    if "cases" in ch:
        cs = ch["cases"]
        if "output" in ch:
            return "use output or cases, not both"
        if not (isinstance(cs, list) and cs and all(isinstance(c, dict) and _is_str(c.get("output")) for c in cs)):
            return "cases must be a list like [{\"stdin\": \"7\", \"output\": \"8\"}]"
        for c in cs:
            if set(c) - {"stdin", "set", "output"} or not isinstance(c.get("stdin", ""), str) or not isinstance(c.get("set", {}), dict):
                return "a case has only output, stdin (text) and set ({\"name\": value})"
        if cs[0].get("set"):
            return "the first case is the program as it stands; put 'set' in the later ones"
    mu = ch.get("must_use", [])
    return None if isinstance(mu, list) and all(_is_str(x) for x in mu) else "must_use must be a list of code pieces, like [\"int(\"]"


def _strip_secrets(node) -> None:
    """Remove tests/solution from every challenge, at any depth (flat, parts, synthesis)."""
    if isinstance(node, dict):
        for k, v in node.items():
            if k == "challenges" and isinstance(v, list):
                for c in v:
                    if isinstance(c, dict):
                        if c.get("carries"):
                            c["template"] = ""           # the page starts from their own code; this was the last step's solution
                        for s in SECRET_CHALLENGE_KEYS:
                            c.pop(s, None)
            _strip_secrets(v)
    elif isinstance(node, list):
        for v in node:
            _strip_secrets(v)


def client_module(m: dict) -> dict:
    """Copy of a module safe to send to the browser: no tests, no solutions."""
    out = copy.deepcopy(m)
    out["inbox"] = out.pop("_origin", "content") == "inbox"
    out.pop("_file", None)
    out.pop("_broken", None)
    _strip_secrets(out)
    return out


def load_client_content() -> dict:
    mods = load_raw_modules()
    import labexam
    import labplan
    return {"course": course_info(), "tracks": merged_tracks(mods), "modules": [client_module(m) for m in mods], "can_now": labplan.can_now(labplan.load_curriculum()),
            "bank": labexam.for_browser(labexam.load_exam(), labplan.load_curriculum(), read_events(), mods, load_state()) if labexam.bank_files() else {}}


def find_challenge(challenge_id: str):
    """-> (module, unit_key, challenge) for a challenge anywhere in any lesson, or (None, None, None)."""
    for m in load_raw_modules():
        for _, _, ukey, c in iter_challenges(m):
            if c.get("id") == challenge_id:
                return m, ukey, c
    return None, None, None


# ---------------------------------------------------------------- runner

def run_python(code: str, timeout: float = DEFAULT_TIMEOUT, stdin: str = "") -> dict:
    """Run code in a fresh isolated interpreter; kill the whole process group on timeout.
    stdin is what the program reads from input(); it never inherits the server's terminal (no hangs)."""
    tmpdir = tempfile.mkdtemp(prefix="run_", dir=str(TMP) if TMP else None)   # no course yet: system temp
    script = Path(tmpdir) / "main.py"
    script.write_text(code, encoding="utf-8")
    t0 = time.perf_counter()
    proc = subprocess.Popen(
        [PYTHON, "-I", "-u", str(script)],
        cwd=tmpdir, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        text=True, start_new_session=True,
    )
    timed_out = False
    try:
        out, err = proc.communicate(input=stdin or "", timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        out, err = proc.communicate()
    elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)
    for path in {os.path.realpath(script), str(script)}:          # the learner knows this file as main.py
        err = (err or "").replace(path, "main.py")
    shutil.rmtree(tmpdir, ignore_errors=True)
    return {
        "stdout": (out or "")[-MAX_OUTPUT:],
        "stderr": (err or "")[-MAX_OUTPUT:],
        "exit_code": proc.returncode if proc.returncode is not None else -1,
        "elapsed_ms": elapsed_ms,
        "timed_out": timed_out,
    }


def challenge_timeout(ch: dict) -> float:
    try:
        t = float(ch.get("timeout", DEFAULT_TIMEOUT))
    except (TypeError, ValueError):
        t = DEFAULT_TIMEOUT
    return max(0.5, min(MAX_TIMEOUT, t))


def run_challenge(code: str, ch: dict) -> dict:
    """User code + hidden tests. Passed = exit 0 and the pass marker printed."""
    tests = ch.get("tests") or ""
    res = run_python(code + "\n\n" + tests, timeout=challenge_timeout(ch), stdin=ch.get("stdin") or "")
    res["passed"] = bool(tests) and res["exit_code"] == 0 and PASS_MARKER in res["stdout"]
    return res


UNCHECKED = f"Exited 0 but did not print {PASS_MARKER}"      # the checks never ran: says nothing about the learner


def error_summary(res: dict) -> str | None:
    """One line describing why a run failed (for events and reports)."""
    if res.get("passed"):
        return None
    if res.get("timed_out"):
        return "Timeout: killed after the time limit"
    lines = [ln.strip() for ln in (res.get("stderr") or "").splitlines() if ln.strip()]
    if lines:
        return lines[-1][:300]
    if res.get("exit_code") == 0:
        return UNCHECKED
    return f"exit code {res.get('exit_code')}"


# ---------------------------------------------------------------- validation

ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$")
COLOR_RE = re.compile(r"^#[0-9a-fA-F]{3}([0-9a-fA-F]{3})?$")
QUIZ_TYPES = ("mcq", "short", "predict", "number", "multi")
TYPED = ("short", "predict", "number")
NUMBER_RE = re.compile(r"^-?\d[\d,]*(\.\d+)?(/\d+)?%?$|^-?\.\d+%?$")
CHALLENGE_KINDS = ("fill", "fix", "write", "text", "own")      # text: written work; own: change it any way you like (both only in a workshop)
KNOWN_MODULE_KEYS = {
    "id", "track", "order", "title", "subtitle", "minutes", "brief", "quiz", "challenges",
    "track_meta", "explain_prompt", "source", "passMark", "parts", "synthesis", "intro",
    "concepts", "role", "schema_version", "skills",
}
LESSON_ROLES = ("lesson", "diagnostic", "review", "workshop", "capstone")      # capstone: only in older courses; now a workshop
PART_KEYS = {"id", "order", "title", "subtitle", "minutes", "brief", "quiz", "challenges", "passMark", "connects",
             "concepts", "planned", "words", "trap", "map", "examples", "drill", "check", "ask", "from"}
INTRO_KEYS = {"title", "subtitle", "minutes", "brief", "goals"}
SYNTHESIS_KEYS = {"title", "subtitle", "minutes", "brief", "quiz", "challenges", "passMark", "explain_prompt"}
PART_QUIZ_RANGE = (3, 10)
PART_CHALLENGE_RANGE = (6, 10)   # once a part has code; many small ones, easy to hard
SYNTHESIS_QUIZ_RANGE = (5, 20)
SYNTHESIS_CHALLENGE_RANGE = (1, 4)


def _is_str(v) -> bool:
    return isinstance(v, str) and v.strip() != ""


def _is_num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _check_question(q, i: int, errs: list, warns: list, prefix: str = ""):
    where = f"{prefix}quiz[{i}]"
    if not isinstance(q, dict):
        errs.append(f"{where}: must be an object")
        return
    where = f"{prefix}quiz[{i}] ({q.get('id', '?')})"
    if not _is_str(q.get("id")):
        errs.append(f"{where}: missing id")
    if q.get("type") not in QUIZ_TYPES:
        errs.append(f"{where}: type must be one of {QUIZ_TYPES}, got {q.get('type')!r}")
    if not _is_str(q.get("prompt")):
        errs.append(f"{where}: missing prompt")
    if code_is_missing(q):
        errs.append(f"{where}: asks about code, but shows none. Put the code in 'code' (or in the prompt)")
    if q.get("type") == "number":
        if not (_is_num(q.get("answer")) or isinstance(q.get("answer"), str) and NUMBER_RE.match(q["answer"])):
            errs.append(f"{where}: number needs an 'answer' like 12.5, \"3/8\" or \"40%\"")
        if not (_is_num(q.get("tolerance", 0)) and q.get("tolerance", 0) >= 0):
            errs.append(f"{where}: tolerance must be a number (how far off still counts)")
    if q.get("type") == "multi":
        opts, ans = q.get("options"), q.get("answer")
        if not (isinstance(opts, list) and 2 <= len(opts) <= 6 and all(_is_str(o) for o in opts)
                and isinstance(ans, list) and ans and len(set(map(str, ans))) == len(ans)
                and all(isinstance(a, int) and not isinstance(a, bool) and 0 <= a < len(opts) for a in ans)):
            errs.append(f"{where}: multi needs 2-6 options and an 'answer' list with every right position, like [0, 2]")
    if q.get("type") == "mcq":
        opts = q.get("options")
        if not (isinstance(opts, list) and 2 <= len(opts) <= 6 and all(_is_str(o) for o in opts)):
            errs.append(f"{where}: mcq needs 2-6 non-empty string options")
            return
        ans = q.get("answer")
        if not (isinstance(ans, int) and not isinstance(ans, bool) and 0 <= ans < len(opts)):
            errs.append(f"{where}: answer must be an int index 0..{len(opts) - 1}, got {ans!r}")
    elif q.get("type") in ("short", "predict"):
        acc = q.get("accept")
        if not (isinstance(acc, list) and acc and all(_is_str(a) for a in acc)):
            errs.append(f"{where}: {q.get('type')} needs a non-empty 'accept' list of strings")
        if q.get("type") == "predict" and not _is_str(q.get("code")):
            warns.append(f"{where}: predict question has no 'code' to show")
    if not _is_str(q.get("explanation")):
        warns.append(f"{where}: no explanation (shown after answering)")


def _check_challenge(c, i: int, errs: list, warns: list, prefix: str = ""):
    where = f"{prefix}challenges[{i}]"
    if not isinstance(c, dict):
        errs.append(f"{where}: must be an object")
        return
    where = f"{prefix}challenges[{i}] ({c.get('id', '?')})"
    if c.get("kind") == "text":
        look = c.get("look_for")
        errs.extend(f"{where}: missing '{k}'" for k in ("id", "title", "prompt") if not _is_str(c.get(k)))
        if not (isinstance(look, list) and len(look) >= 2 and all(_is_str(x) for x in look)):
            errs.append(f"{where}: written work needs 'look_for': two or more things a good answer has, each one they can see for themselves")
        if "model" in c and not _is_str(c["model"]):
            errs.append(f"{where}: model (one good answer, shown after theirs) must be text")
        if "minutes" in c and not (_is_num(c["minutes"]) and c["minutes"] > 0):
            errs.append(f"{where}: minutes must be a number: only when the real thing has a clock")
        return
    bad = _bad_checks(c)
    if bad:
        errs.append(f"{where}: {bad}")
        return
    if "tests" not in c:
        errs.append(f"{where}: needs 'output', 'cases' or 'tests' to check it")
    for key in ("id", "title", "prompt", "template"):
        if not _is_str(c.get(key)):
            errs.append(f"{where}: missing '{key}'")
    if c.get("kind", "write") not in CHALLENGE_KINDS:
        errs.append(f"{where}: kind must be one of {CHALLENGE_KINDS}")
    if _is_str(c.get("tests")) and PASS_MARKER not in c["tests"]:
        errs.append(f"{where}: tests must print '{PASS_MARKER}' when they pass")
    if "solution" in c and not _is_str(c.get("solution")):
        errs.append(f"{where}: solution must be a non-empty string")
    hints = c.get("hints", [])
    if not (isinstance(hints, list) and all(isinstance(h, str) for h in hints)):
        errs.append(f"{where}: hints must be a list of strings")
    if not isinstance(c.get("repeat", False), bool):
        errs.append(f"{where}: repeat must be true or false")
    if "stdin" in c and not isinstance(c["stdin"], str):
        errs.append(f"{where}: stdin must be a string (what input() reads, lines separated by \\n)")
    t = c.get("timeout", DEFAULT_TIMEOUT)
    if not (_is_num(t) and 0 < t <= MAX_TIMEOUT):
        errs.append(f"{where}: timeout must be a number in (0, {MAX_TIMEOUT:g}]")


def _check_fields(obj: dict, prefix: str, errs: list, numbers=(), strings=()):
    for key in numbers:
        if key in obj and not _is_num(obj[key]):
            errs.append(f"{prefix}'{key}' must be a number")
    for key in strings:
        if key in obj and not isinstance(obj[key], str):
            errs.append(f"{prefix}'{key}' must be a string")
    if "passMark" in obj and not (_is_num(obj["passMark"]) and 0 < obj["passMark"] <= 1):
        errs.append(f"{prefix}passMark must be a number in (0, 1], got {obj['passMark']!r}")


def _check_unit_lists(unit: dict, prefix: str, errs: list, warns: list):
    for key, check in (("quiz", _check_question), ("challenges", _check_challenge)):
        items = unit.get(key, [])
        if not isinstance(items, list):
            errs.append(f"{prefix}{key} must be a list")
            continue
        for i, item in enumerate(items):
            check(item, i, errs, warns, prefix)


def _warn_range(n: int, rng: tuple, what: str, where: str, warns: list):
    if not rng[0] <= n <= rng[1]:
        warns.append(f"{where}: {n} {what} (recommended {rng[0]}-{rng[1]})")




WORKSHOP_STEPS = (5, 20)


def workshop_rules(m: dict, known: set | None = None) -> list:
    """What a new workshop is missing (teacher/06-workshop.md). `known`: skills they've been taught; None = can't tell."""
    out, steps = [], _items(m, "challenges")
    work = [c for c in steps if c.get("kind") != "own"]
    alone = [c for c in work if c.get("alone") is True]
    used = {t for c in work for t in c.get("concepts") or []}
    if not WORKSHOP_STEPS[0] <= len(steps) <= WORKSHOP_STEPS[1]:
        out.append(f"{len(steps)} steps (a workshop has {WORKSHOP_STEPS[0]}-{WORKSHOP_STEPS[1]}; something bigger is two workshops)")
    if "```" not in str(m.get("brief") or ""):
        out.append("the opening doesn't show the finished thing: put it in a block (a run of the program, the finished page), so they want it")
    if [c.get("id") for c in work if not c.get("concepts")]:
        out.append(f"steps without 'concepts': {[c.get('id') for c in work if not c.get('concepts')]}. Without them nobody can see which skill a hard step needs")
    if len(used) < 2:
        out.append("it uses fewer than two skills: that is practice, not a mix")
    if not alone or work[-1] not in alone:
        out.append("help must fade: the last step they're asked to do is theirs alone (\"alone\": true)")
    if alone and not any(len(set(c.get("concepts") or [])) > 1 for c in alone):
        out.append("no step they do alone needs two skills at once, so passing wouldn't show that they can combine them")
    if any(c.get("hints") for c in alone):
        out.append("a step they do alone has hints")
    new = sorted(used - known) if known is not None else []
    if new:
        out.append(f"uses skills they haven't been taught: {new}")
    return out


def wrong_outputs(p: dict) -> list:
    """Shown outputs that aren't what the code above them prints. So nobody has to copy each example out and try it."""
    blocks = re.findall(r"^```(\w*)[^\n]*\n(.*?)^```", str(p.get("brief") or ""), flags=re.S | re.M)
    out, before = [], []
    for (lang, code), (after, shown) in zip(blocks, blocks[1:] + [("", "")]):
        if lang != "python":
            continue
        if after == "output" and not re.search(r"\binput\(|\b(random|time|datetime)\b", "".join(before) + code):
            got = run_python(code)
            if got["exit_code"] != 0 and before:              # it may go on from the blocks before it (one of them may crash on purpose)
                got = run_python("import contextlib as _c, io as _io\nfor _b in " + repr(before) + ":\n    with _c.suppress(BaseException), _c.redirect_stdout(_io.StringIO()):\n        exec(_b, globals())\n" + code)
            squeeze = lambda s: "\n".join(x.rstrip() for x in s.strip().splitlines())
            if squeeze(got["stdout"]) != squeeze(shown):
                said = got["stdout"].strip() or (got["stderr"].strip().splitlines() or ["nothing"])[-1]
                out.append(f"the output shown under `{code.strip().splitlines()[0]}` isn't what it prints. It prints: {said[:200]!r}")
        before.append(code)
    return out


PICTURE = re.compile(r"!\[([^\]\n]*)\]\(([^)\s]+)(?:\s+\"([^\"\n]*)\")?\)")
PICTURE_FILE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]*\.(png|jpg|gif|webp|svg)$")
PICTURE_TYPES = {"png": "image/png", "jpg": "image/jpeg", "gif": "image/gif", "webp": "image/webp", "svg": "image/svg+xml"}


def picture_type(data: bytes) -> str | None:
    """What kind of picture this really is (not what its name says)."""
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "png"
    if data[:3] == b"\xff\xd8\xff":
        return "jpg"
    if data[:6] in (b"GIF87a", b"GIF89a"):
        return "gif"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "webp"
    return "svg" if re.search(rb"<svg[\s>]", data[:4000]) else None


def picture_problems(m: dict) -> list:
    """Pictures a lesson shows must be in the course's pictures/, and say in words what they show."""
    out = []

    def look(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k not in ("template", "solution", "tests", "code", "output", "stdin", "cases"):
                    look(v)
        elif isinstance(x, list):
            for v in x:
                look(v)
        elif isinstance(x, str):
            for alt, src, _ in PICTURE.findall(re.sub(r"```.*?```|`[^`\n]*`", "", x, flags=re.S)):
                name = src[len("pictures/"):] if src.startswith("pictures/") else ""
                if not PICTURE_FILE.match(name):
                    out.append(f"picture {src}: get it first with  ./labctl picture <link or file>, and use the line it prints")
                elif DATA and not (DATA / "pictures" / name).exists():
                    out.append(f"picture {src} isn't in this course's pictures/")
                elif not alt.strip():
                    out.append(f"picture {src}: say between the [ ] what it shows, for someone who can't see it")
    look(m)
    return out


def source_rules(p: dict, from_book: bool) -> list:
    """A part taught from a book or a news story says where, and so does every question: then anyone can check it. (teacher/more/books.md)"""
    if not (from_book or p.get("from")):
        return []
    bare = [q.get("id") for q in _items(p, "quiz") if not _is_str(q.get("from"))]
    return ([] if p.get("from") else ["taught from a book, but no `From:` (the book and the pages)"]) + (
        [f"questions without `From:` (the page that has the answer): {bare}"] if bare else [])


def house_rules(p: dict) -> list:
    """What a new part is missing (teacher/04-author.md, "The rules"). Checked by push, not on lessons already in a course."""
    out, brief = [], str(p.get("brief") or "")
    blocks = re.findall(r"^[ \t]*```(\w*)[^\n]*\n.*?^[ \t]*```", brief, flags=re.S | re.M)
    quiz, chs = _items(p, "quiz"), _items(p, "challenges")
    if p.get("check"):                           # a skill check teaches nothing: fresh, mixed questions, and more than one round of them
        ask = p.get("ask") or len(quiz)
        return [f"{len(quiz)} questions for a check that asks {ask} (at least {ask * 2}, so trying again isn't the same quiz)"] if not chs and len(quiz) < ask * 2 else []
    typed = sum(1 for q in quiz if q.get("type") in TYPED)
    if not re.search(r"^\?\? *\S", brief, flags=re.M):
        out.append("nothing to guess: open with a problem they'd want solved, then a line like \"?? Is it still the same colour?\" before the answer")
    if chs and len(quiz) > 5:
        out.append(f"{len(quiz)} questions (at most 5)")
    if not chs:                                  # maths and the like: solving the questions is the practice
        if len(quiz) > 10 or len(quiz) > 5 and typed * 2 < len(quiz):
            out.append(f"{len(quiz)} questions, {typed} typed (at most 10, and half typed when there are more than 5)")
        solving = sum(1 for q in quiz if q.get("type") == "number") * 2 >= max(1, len(quiz))      # they calculate, so they need to see it done
        if solving and len(_items(p, "examples")) < 3:
            out.append(f"{len(_items(p, 'examples'))} worked examples (at least 3, under ## Worked examples, one line per step)")
        if solving and not p.get("trap"):
            out.append("no trap (the mistake people really make here)")
        return out
    if not PART_CHALLENGE_RANGE[0] <= len(chs) <= PART_CHALLENGE_RANGE[1]:
        out.append(f"{len(chs)} exercise(s) (needs {PART_CHALLENGE_RANGE[0]}-{PART_CHALLENGE_RANGE[1]})")
    if chs[-1].get("kind", "write") != "write":
        out.append("the last exercise must be written alone (no `Kind:`)")
    if sum(1 for lang in blocks if lang not in ("output", "error")) < 2:
        out.append("fewer than 2 examples in the brief")
    if not typed:
        out.append("no typed question (short, predict or number)")
    if not p.get("trap"):
        out.append("no trap (the mistake people really make here)")
    strict = [c.get("id") for c in chs if any(re.search(r"\w\s*=\s*\w", str(x)) for x in c.get("must_use") or [])]
    if strict:
        out.append(f"`Must use` asks for a whole line, so other right ways fail: {strict}. Ask for one small piece, like `while`, or let the output decide")
    free = [c.get("id") for c in chs if len(c.get("cases") or []) > 0 and not c.get("must_use") and len({str(x.get("output")) for x in c["cases"]}) == 1]
    if free:
        out.append(f"passes by just printing the answer: {', '.join(map(str, free))} (add a case with another output)")
    return out


def _check_part(p, i: int, errs: list, warns: list):
    where = f"parts[{i}]"
    if not isinstance(p, dict):
        errs.append(f"{where}: must be an object")
        return
    prefix = f"{where}."
    label = f"{where} ({p.get('id', '?')})"
    pid = p.get("id")
    if not (isinstance(pid, str) and ID_RE.match(pid)):
        errs.append(f"{label}: id must match {ID_RE.pattern}, got {pid!r}")
    if "planned" in p and not isinstance(p["planned"], bool):
        errs.append(f"{label}: planned must be true or false")
    if is_planned(p):                       # listed for the learner, written later
        if not _is_str(p.get("title")):
            errs.append(f"{label}: missing 'title'")
        written = [k for k in ("brief", "quiz", "challenges") if p.get(k)]
        if written:
            errs.append(f"{label}: a planned part has no {', '.join(written)}; remove \"planned\" once it's written")
        _check_fields(p, prefix, errs, numbers=("order",), strings=("subtitle",))
        return
    for key in ("title", "brief"):
        if not _is_str(p.get(key)):
            errs.append(f"{label}: missing '{key}'")
    if not (isinstance(p.get("quiz"), list) and p["quiz"]):
        errs.append(f"{label}: a part needs a 'quiz' with at least 1 question")
    _check_fields(p, prefix, errs, numbers=("order", "minutes"), strings=("subtitle",))
    if "connects" in p and not (isinstance(p["connects"], list) and all(_is_str(x) for x in p["connects"])):
        errs.append(f"{label}: connects must be a list of short non-empty strings")
    _check_unit_lists(p, prefix, errs, warns)
    if isinstance(p.get("quiz"), list) and p["quiz"]:
        n = min(p["ask"], len(p["quiz"])) if _is_num(p.get("ask")) else len(p["quiz"])
        _warn_range(n, PART_QUIZ_RANGE, "quiz questions", label, warns)
        if n > 3 and pass_need(n, _num(p.get("passMark"), PARTS_PASS)) == n:
            warns.append(f"{label}: one wrong answer fails this {n}-question quiz; set \"passMark\": 0.75")
    chs, quiz = (p[k] if isinstance(p.get(k), list) else [] for k in ("challenges", "quiz"))
    if chs:
        _warn_range(len(chs), PART_CHALLENGE_RANGE, "exercises", label, warns)
        if len(quiz) > 2 and all(isinstance(q, dict) and q.get("type") == "mcq" for q in quiz):
            warns.append(f"{label}: every question is multiple choice; make one or two 'predict' or 'short', so they type the answer")
    words = p.get("words", [])
    if not (isinstance(words, list) and all(isinstance(w, dict) and _is_str(w.get("word")) and _is_str(w.get("means")) for w in words)):
        errs.append(f"{label}: words must be a list like [{{\"word\": \"operator\", \"means\": \"a sign that does a job, like +\"}}]")
    if any(isinstance(w, dict) and not (isinstance(w.get("also", []), list) and all(_is_str(a) for a in w.get("also", []))) for w in words if isinstance(words, list)):
        errs.append(f"{label}: a word's 'also' must be a list of other answers to accept")
    trap = p.get("trap")
    if trap is not None and not (isinstance(trap, dict) and all(_is_str(trap.get(k)) for k in ("wrong", "why", "right"))):
        errs.append(f"{label}: trap must be {{\"wrong\": code, \"why\": one plain sentence, \"right\": code}}")
    rows = p.get("map", [])
    if not (isinstance(rows, list) and all(isinstance(r, dict) and all(_is_str(r.get(k)) for k in ("name", "kind", "takes", "gives")) for r in rows)):
        errs.append(f"{label}: map must be a list like [{{\"kind\": \"Comparisons\", \"name\": \"`>=`\", \"takes\": \"two numbers\", \"gives\": \"True or False\"}}]")
    if "check" in p and not isinstance(p["check"], bool) or "ask" in p and not (isinstance(p["ask"], int) and p["ask"] >= 3):
        errs.append(f"{label}: check must be true, and ask (how many questions one round has) a number from 3")
    if p.get("check") and not all(_is_str(q.get("step")) and _is_num(q.get("seconds")) and q["seconds"] > 0 for q in _items(p, "quiz")):
        errs.append(f"{label}: every question in a skill check needs \"step\" (the part that taught it) and \"seconds\" (a good pace)")
    exs = p.get("examples", [])
    if not (isinstance(exs, list) and all(isinstance(x, dict) and _is_str(x.get("ask")) and isinstance(x.get("steps"), list) and len(x["steps"]) > 1 and all(_is_str(s) for s in x["steps"]) for x in exs)):
        errs.append(f"{label}: examples must be a list like [{{\"ask\": the question, \"steps\": [one line per step, two or more]}}]")
    if not all(_is_str(x.get("from", "-")) for x in [p, *_items(p, "quiz")]):
        errs.append(f"{label}: from must be text: where this comes from, like \"Indian Constitution at Work, page 3\"")
    if "drill" in p and not _is_str(p["drill"]):
        errs.append(f"{label}: drill must be the id of a drill in the bank")
    known = curriculum_concepts()
    for w in words if isinstance(words, list) else []:
        if isinstance(w, dict) and not all(isinstance(w.get(k, ""), str) for k in ("later", "later_in")):
            errs.append(f"{label}: 'later' (what you left out) and 'later_in' (the concept that goes deeper) must be text")
        elif isinstance(w, dict) and w.get("later_in") and known is not None and w["later_in"] not in known:
            warns.append(f"{label}: word {w.get('word')!r} says later_in {w['later_in']!r}, which isn't in the curriculum")
    unknown = sorted(set(p) - PART_KEYS)
    if unknown:
        warns.append(f"{label}: unknown keys (ignored by the app): {unknown}")


def _check_skills(m: dict, errs: list):
    """A topic: its skills in order, each with the parts (steps) that teach it and a check at the end."""
    sk = m["skills"]
    if not (isinstance(sk, list) and sk and all(isinstance(s, dict) and _is_str(s.get("id")) and _is_str(s.get("title")) for s in sk)):
        errs.append('skills must be a list like [{"id": a skill in the tree, "title": ..., "can": ..., "uses": [titles]}]')
        return
    ids, parts, seen = [s["id"] for s in sk], ordered_parts(m), []
    for p in parts:
        mine = (p.get("concepts") or [None])[0]
        if mine not in ids:
            errs.append(f"{p.get('id')}: its first concept must be one of the lesson's skills, got {mine!r}")
        elif not seen or seen[-1] != mine:
            seen.append(mine)
    if seen != [i for i in ids if i in seen] or len(seen) != len(ids):
        errs.append("skills: list them in the order they're taught, each with its steps together")
    steps = {p.get("id") for p in parts}
    for p in parts:
        for q in _items(p, "quiz") if p.get("check") else []:
            if q.get("step") not in steps:
                errs.append(f"{q.get('id')}: step {q.get('step')!r} isn't a part of this lesson")


def _check_synthesis(s, errs: list, warns: list):
    if not isinstance(s, dict):
        errs.append("synthesis must be an object")
        return
    _check_fields(s, "synthesis.", errs, numbers=("minutes",),
                  strings=("title", "subtitle", "brief", "explain_prompt"))
    _check_unit_lists(s, "synthesis.", errs, warns)
    quiz = s.get("quiz") if isinstance(s.get("quiz"), list) else []
    chs = s.get("challenges") if isinstance(s.get("challenges"), list) else []
    if not quiz and not chs:
        errs.append("synthesis: needs at least one quiz question or one challenge")
    _warn_range(len(quiz), SYNTHESIS_QUIZ_RANGE, "quiz questions", "synthesis", warns)
    _warn_range(len(chs), SYNTHESIS_CHALLENGE_RANGE, "challenges", "synthesis", warns)
    unknown = sorted(set(s) - SYNTHESIS_KEYS)
    if unknown:
        warns.append(f"synthesis: unknown keys (ignored by the app): {unknown}")


def _check_intro(intro, errs: list, warns: list):
    if not isinstance(intro, dict):
        errs.append("intro must be an object")
        return
    for key in ("title", "brief"):
        if not _is_str(intro.get(key)):
            errs.append(f"intro: missing '{key}'")
    _check_fields(intro, "intro.", errs, numbers=("minutes",), strings=("subtitle",))
    goals = intro.get("goals")
    if goals is None:
        warns.append("intro: no 'goals' (the \"What you'll learn\" list; 3-4 recommended)")
    elif not (isinstance(goals, list) and all(_is_str(g) for g in goals)):
        errs.append("intro: goals must be a list of non-empty strings")
    for key in ("quiz", "challenges"):
        if key in intro:
            errs.append(f"intro: '{key}' is not allowed (an intro has no quiz or code)")
    unknown = sorted(set(intro) - INTRO_KEYS - {"quiz", "challenges"})
    if unknown:
        warns.append(f"intro: unknown keys (ignored by the app): {unknown}")


def _check_parts_layout(m: dict, errs: list, warns: list):
    parts = m["parts"]
    if "intro" in m:
        _check_intro(m["intro"], errs, warns)
    else:
        warns.append("no 'intro' (recommended: a short scene-setting page with goals before Part 1)")
    if not parts:
        errs.append("parts must be a non-empty list")
    for key in ("brief", "quiz", "challenges"):
        if key in m:
            errs.append(f"top-level '{key}' is not allowed when 'parts' is present; put it in a part or in synthesis")
    if parts and all(is_planned(p) for p in parts):
        errs.append("at least one part must be written")
    if "synthesis" not in m:
        if not any(is_planned(p) for p in parts):
            errs.append("a module with 'parts' must include 'synthesis' (it can wait only while some parts are planned)")
    else:
        _check_synthesis(m["synthesis"], errs, warns)
    for i, p in enumerate(parts):
        _check_part(p, i, errs, warns)


def _check_flat_layout(m: dict, errs: list, warns: list):
    for key in ("synthesis", "intro"):
        if key in m:
            errs.append(f"'{key}' is only allowed together with 'parts'")
    if not _is_str(m.get("brief")):
        errs.append("missing 'brief'")
    _check_unit_lists(m, "", errs, warns)
    if not m.get("quiz") and not m.get("challenges"):
        errs.append("a lesson needs at least one quiz question or challenge")
    chs = _items(m, "challenges")
    if not is_workshop(m) and any(c.get("kind") in ("text", "own") for c in chs):
        errs.append("steps of kind 'text' or 'own' only work in a lesson with \"role\": \"workshop\"")


def _unlabelled_blocks(x) -> int:
    """Fenced blocks opened with a bare ``` anywhere in the lesson's text (the page then has to guess what they are)."""
    if isinstance(x, dict):
        return sum(_unlabelled_blocks(v) for k, v in x.items() if k not in ("template", "tests", "code"))
    if isinstance(x, list):
        return sum(map(_unlabelled_blocks, x))
    fences = [ln.strip() for ln in x.splitlines() if ln.strip().startswith("```")] if isinstance(x, str) else []
    return sum(f == "```" for f in fences[::2])


def _check_top(m: dict, errs: list, warns: list):
    mid = m.get("id")
    if not (isinstance(mid, str) and ID_RE.match(mid)):
        errs.append(f"id must match {ID_RE.pattern} (it becomes the inbox filename), got {mid!r}")
    for key in ("track", "title"):
        if not _is_str(m.get(key)):
            errs.append(f"missing '{key}'")
    _check_fields(m, "", errs, numbers=("order", "minutes"), strings=("subtitle", "explain_prompt"))
    meta = m.get("track_meta")
    if meta is not None:
        if not (isinstance(meta, dict) and _is_str(meta.get("name"))):
            errs.append("track_meta must be an object with a 'name'")
        elif "color" in meta and not (isinstance(meta["color"], str) and COLOR_RE.match(meta["color"])):
            errs.append("track_meta.color must be a hex color like #a78bfa")
    src = m.get("source")
    if src is not None and not isinstance(src, dict):
        errs.append("source must be an object")
    if "skills" in m:
        _check_skills(m, errs)
    unknown = sorted(set(k for k in m if not k.startswith("_")) - KNOWN_MODULE_KEYS)
    if unknown:
        warns.append(f"unknown top-level keys (ignored by the app): {unknown}")
    bare = _unlabelled_blocks(m)
    if bare:
        warns.append(f"{bare} code block(s) without a label: open with ```python for code, ```output for what the "
                     "program prints, ```error for an error message")
    if "parts" in m and not isinstance(m["parts"], list):
        errs.append("parts must be a list")
    elif is_parts_module(m):
        _check_parts_layout(m, errs, warns)
    else:
        _check_flat_layout(m, errs, warns)


def curriculum_concepts() -> set | None:
    """Concept ids declared in plan/curriculum.json, or None when there is no curriculum yet."""
    if not CURRICULUM or not CURRICULUM.exists():
        return None
    try:
        cur = read_json(CURRICULUM)
    except Exception:
        return None
    cs = cur.get("concepts") if isinstance(cur, dict) else None
    return {c["id"] for c in cs if isinstance(c, dict) and isinstance(c.get("id"), str)} if isinstance(cs, list) else None


def tagged_items(m: dict):
    """(path, concepts) for the module, each part, each question and each challenge that has a concepts list."""
    if "concepts" in m:
        yield "concepts", m.get("concepts")
    if is_parts_module(m):
        for i, part in enumerate(m.get("parts") or []):
            if isinstance(part, dict) and "concepts" in part:
                yield f"parts[{i}].concepts", part.get("concepts")
    for path, i, _, q in iter_questions(m):
        if isinstance(q, dict) and "concepts" in q:
            yield f"{path}quiz[{i}].concepts", q.get("concepts")
    for path, i, _, c in iter_challenges(m):
        if isinstance(c, dict) and "concepts" in c:
            yield f"{path}challenges[{i}].concepts", c.get("concepts")


def _check_concepts(m: dict, errs: list, warns: list):
    role = m.get("role")
    if role is not None and role not in LESSON_ROLES:
        errs.append(f"role must be one of {LESSON_ROLES}, got {role!r}")
    known = curriculum_concepts()
    unknown = set()
    for path, tags in tagged_items(m):
        if not (isinstance(tags, list) and all(_is_str(t) for t in tags)):
            errs.append(f"{path} must be a list of concept id strings")
        elif known is not None:
            unknown.update(t for t in tags if t not in known)
    if unknown:
        warns.append(f"concept ids not in plan/curriculum.json: {sorted(unknown)}")
    if known is not None and not any(True for _ in tagged_items(m)):
        warns.append("no 'concepts' tags: tag the lesson, parts or questions so mastery and pacing work")
    elif known is not None and isinstance(m.get("synthesis"), dict) and not m.get("concepts"):
        untagged = [q.get("id") for q in _items(m["synthesis"], "quiz") + _items(m["synthesis"], "challenges")
                    if not q.get("concepts")]
        if untagged:
            warns.append(f"synthesis items without 'concepts' (invisible to mastery): {untagged}")
    answers = [q.get("answer") for _, _, _, q in iter_questions(m) if q.get("type") == "mcq"]
    if len(answers) >= 4 and len(set(answers)) == 1:
        warns.append(f"every MCQ answer is option {'ABCDEFGH'[answers[0]] if isinstance(answers[0], int) and 0 <= answers[0] < 8 else answers[0]}: vary the position")


def _own_ids(m: dict):
    """(question ids with paths, challenge ids with paths, part ids) declared by a module."""
    qs = [(f"{path}quiz[{i}]", q.get("id")) for path, i, _, q in iter_questions(m) if q.get("id")]
    cs = [(f"{path}challenges[{i}]", c.get("id")) for path, i, _, c in iter_challenges(m) if c.get("id")]
    ps = [(f"parts[{i}]", p.get("id")) for i, p in enumerate(m.get("parts") or [])
          if is_parts_module(m) and isinstance(p, dict) and p.get("id")]
    return qs, cs, ps


def _check_ids_and_refs(m: dict, others: list, errs: list, warns: list):
    """IDs unique inside the module and across every other loaded lesson; track exists."""
    qs, cs, ps = _own_ids(m)
    for label, pairs in (("question", qs), ("challenge", cs), ("part", ps)):
        seen: dict = {}
        for path, i in pairs:
            seen.setdefault(i, []).append(path)
        for i, paths in sorted(seen.items()):
            if len(paths) > 1:
                errs.append(f"duplicate {label} id {i!r} at {', '.join(paths)}")
    taken: dict = {}
    for o in others:
        if not isinstance(o, dict) or o.get("id") == m.get("id"):
            continue
        oq, oc, op = _own_ids(o)
        for _, i in oq + oc + op:
            taken[i] = o.get("id")
    clashes = sorted({f"{i} at {path} (in {taken[i]})" for path, i in qs + cs + ps if i in taken})
    if clashes:
        errs.append(f"ids already used by another lesson: {clashes}")
    track_ids = {t.get("id") for t in merged_tracks([o for o in others if o.get("id") != m.get("id")])}
    tid = m.get("track")
    if tid and tid not in track_ids and not isinstance(m.get("track_meta"), dict):
        errs.append(f"track {tid!r} does not exist; known: {sorted(track_ids)}. Add track_meta to create it.")


def _run_one(path: str, c: dict, require_solution: bool, errs: list, warns: list, log=None):
    cid = c.get("id", "?")
    where = f"{path} ({cid})"
    res = run_challenge(c["template"], c)
    if c.get("kind") == "own":
        if not res["passed"]:
            errs.append(f"{where}: the program so far doesn't run here: {error_summary(res)} (does it need 'stdin'?)")
        return
    if log:
        log(f"  {cid}: template + tests -> {'PASS' if res['passed'] else 'fail'} ({res['elapsed_ms']} ms)")
    if res["passed"]:
        errs.append(f"{where}: template already passes the tests; the challenge teaches nothing")
    sol = c.get("solution")
    if not _is_str(sol):
        if require_solution:
            errs.append(f"{where}: 'solution' is required (push and --strict run it against the tests)")
        else:
            warns.append(f"{where}: no solution, so the tests are unverified")
        return
    res = run_challenge(sol, c)
    if log:
        log(f"  {cid}: solution + tests -> {'PASS' if res['passed'] else 'FAIL'} ({res['elapsed_ms']} ms)")
    if not res["passed"]:
        errs.append(f"{where}: solution fails the tests: {error_summary(res)}")


def _run_checks(m: dict, require_solution: bool, errs: list, warns: list, log=None):
    """Four at a time: a starter that loops for ever takes the whole time limit, and a lesson on loops has many."""
    todo = [(f"{path}challenges[{i}]", c) for path, i, _, c in iter_challenges(m) if _is_str(c.get("tests")) and _is_str(c.get("template"))]

    def one(job):
        e, w, said = [], [], []
        _run_one(job[0], job[1], require_solution, e, w, said.append)
        return e, w, said
    with ThreadPoolExecutor(max_workers=4) as pool:
        for e, w, said in pool.map(one, todo):           # in the lesson's own order
            errs += e
            warns += w
            for line in said if log else []:
                log(line)


def validate_module(m, require_solution: bool = False, run_code: bool = True, others=None, log=None):
    """Return (errors, warnings). others = lessons already loaded (for id/track checks)."""
    errs: list = []
    warns: list = []
    if not isinstance(m, dict):
        return ["lesson must be a JSON object"], warns
    m = copy.deepcopy(m)
    expand_workshop(m)
    expand_checks(m)
    _check_top(m, errs, warns)
    _check_concepts(m, errs, warns)
    _check_ids_and_refs(m, load_raw_modules() if others is None else others, errs, warns)
    if run_code and not errs:
        _run_checks(m, require_solution, errs, warns, log)
    elif require_solution:
        for path, i, _, c in iter_challenges(m):
            if not _is_str(c.get("solution")):
                errs.append(f"{path}challenges[{i}] ({c.get('id', '?')}): solution is required")
    return errs, warns


def module_counts(m: dict) -> str:
    """Human summary used by labctl: '2 parts + synthesis, 9 questions, 3 challenges'."""
    nq = sum(1 for _ in iter_questions(m))
    nc = sum(1 for _ in iter_challenges(m))
    head = ""
    if is_parts_module(m):
        n, later = len(m["parts"]), sum(1 for p in m["parts"] if is_planned(p))
        head = f"{n - later} of {n} parts written, " if later else f"{n} parts + synthesis, "
    return f"{head}{nq} questions, {nc} challenges"


# ---------------------------------------------------------------- events / state / outbox

EVENT_TYPES = {
    "lesson_started", "brief_read", "answer", "quiz_finished", "code_run",
    "explain", "request_next", "lesson_finished",
    "intro_read", "part_started", "part_finished", "synthesis_finished",
    "question",                                   # "Ask tutor" from the app (also an outbox message)
    "feel",                                       # one-tap "too easy / just right / too hard" after a quiz
    "why",                                       # what happened on a question, in one tap or their own words
    "test_finished", "drill_finished",            # a timed test; a round of a speed drill
    "word_answer",                                # typed a word on the My words page
    "set_aside",                                  # left an exercise for later; it comes back in Reviews
    "work",                                       # a written step of a workshop: their text, and what they think it has
    "hint_opened",                                # learner opened a challenge's hints
}
FEEL_RATINGS = ("too_easy", "just_right", "too_fast", "too_hard")
# Written by labctl on behalf of the tutor; the browser may not post these.
TUTOR_EVENT_TYPES = {"tutor_note", "understanding_checked", "outbox_handled", "lesson_pushed", "pack_installed"}
EVENT_TYPES = EVENT_TYPES | TUTOR_EVENT_TYPES
MAX_EVENT_BYTES = 20_000
_events_lock = threading.Lock()


def append_event(ev: dict) -> dict:
    if ev.get("type") not in EVENT_TYPES:
        raise ValueError(f"unknown event type {ev.get('type')!r}")
    ev = dict(ev)
    ev["ts"] = ev.get("ts") or now_iso()
    line = json.dumps(ev, ensure_ascii=False)
    if len(line) > MAX_EVENT_BYTES:
        raise ValueError("event too large")
    with _events_lock, open(EVENTS, "a", encoding="utf-8") as f:
        f.write(line + "\n")
    return ev


def read_events() -> list:
    """Every event, except runs that were never checked: those aren't tries the learner failed.
    What the learner said about an answer is put on that answer (`reason`, `note`); a right answer they guessed counts as not known.
    The file itself keeps what happened."""
    if not EVENTS.exists():
        return []
    out = []
    for line in EVENTS.read_text(encoding="utf-8").splitlines():
        try:
            ev = json.loads(line)
            if isinstance(ev, dict) and not (ev.get("type") == "code_run" and ev.get("error") == UNCHECKED):
                out.append(ev)
        except json.JSONDecodeError:
            continue
    asked = {}
    for ev in out:
        key = (ev.get("question_id"), ev.get("mode"))
        if ev.get("type") == "answer":
            asked[key] = ev
        elif ev.get("type") == "why" and key in asked:
            a = asked[key]
            a["reason"], a["note"] = ev.get("reason"), ev.get("note") or ""
            if a.get("correct") or a.get("lucky"):
                a["lucky"] = ev.get("reason") == "guessed"
                a["correct"] = not a["lucky"]
    return out


def count_code_runs(challenge_id: str) -> int:
    return sum(1 for e in read_events() if e.get("type") == "code_run" and e.get("challenge_id") == challenge_id)


def load_state() -> dict:
    try:
        s = read_json(STATE)
        return s if isinstance(s, dict) else {}
    except Exception:
        return {}


_WRITE_LOCK = threading.Lock()


def write_text_atomic(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def write_json_atomic(path: Path, data) -> None:
    """Write via a unique temp file + rename. The server is threaded: a shared temp
    name let two overlapping saves race (one rename stole the other's file)."""
    text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    with _WRITE_LOCK:
        fd, tmp = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(text)
            os.replace(tmp, path)
        except BaseException:
            Path(tmp).unlink(missing_ok=True)
            raise


def write_outbox(kind: str, payload: dict) -> Path:
    ts = now_iso()
    msg = dict(payload, kind=kind, ts=ts)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    path = OUTBOX / f"{stamp}-{kind}.json"
    write_json_atomic(path, msg)
    return path


# ---------------------------------------------------------------- progress

def pass_need(total: int, pass_mark: float) -> int:
    """Questions needed to pass: ceil(pass_mark * total), robust to float noise."""
    return math.ceil(total * pass_mark - 1e-9) if total else 0


def level_for(pct: int) -> int:
    return 4 if pct >= 100 else 3 if pct >= 67 else 2 if pct >= 34 else 1 if pct > 0 else 0


def _module_state(m: dict, state: dict) -> dict:
    p = (state.get("modules") or {}).get(m.get("id"))
    return p if isinstance(p, dict) else {}


def lesson_stats(m: dict, state: dict) -> dict:
    """Flat lessons only. Mirror of the app's stats(): pct/level from brief, quiz pass, challenges."""
    p = _module_state(m, state)
    qn = len(m.get("quiz") or [])
    quiz_pass = pass_need(qn, _num(m.get("passMark"), FLAT_PASS))
    best = p.get("quizBest") or 0
    chs = m.get("challenges") or []
    passed = sum(1 for c in chs if ((p.get("challenges") or {}).get(c.get("id")) or {}).get("passed"))
    steps = 1 + (1 if qn else 0) + len(chs)
    done = (1 if p.get("briefRead") else 0) + (1 if qn and best >= quiz_pass else 0) + passed
    pct = round(done / steps * 100) if steps else 0
    return {"pct": pct, "level": level_for(pct), "quiz_best": best, "quiz_total": qn, "quiz_pass": quiz_pass,
            "passed": passed, "challenges": len(chs), "brief_read": bool(p.get("briefRead")),
            "finished": bool(p.get("finishedAt"))}


CLEAN_WINS = 2   # this many exercises right on the first run, without a hint, and the part's `repeat` ones are optional


def code_done(chs: list, ch_state: dict) -> bool:
    """Is the code of a part done? Every exercise passed, except: repeats, once they clearly have it, and one they left for later.
    Mirrors codeState() in the app."""
    st = {c.get("id"): (ch_state or {}).get(c.get("id")) or {} for c in chs}
    clean = sum(1 for s in st.values() if s.get("passed") and s.get("attempts") == 1 and not s.get("hint"))
    todo = [c for c in chs if not st[c.get("id")].get("passed") and not (c.get("repeat") and clean >= CLEAN_WINS)]
    return not [c for c in todo if not st[c.get("id")].get("later")] and len(todo) <= 1


def unit_progress(unit: dict, ustate: dict, pass_mark: float, need_brief: bool) -> dict:
    """Completion of one part or synthesis.

    complete = (brief read, if required) + quiz best >= ceil(passMark * total) + the code done (code_done).
    Once completedAt is recorded it stays complete, even if the tutor later adds questions.
    """
    ustate = ustate if isinstance(ustate, dict) else {}
    quiz = _items(unit, "quiz")
    chs = _items(unit, "challenges")
    asked = min(unit["ask"], len(quiz)) if isinstance(unit.get("ask"), int) else len(quiz)      # one round of a skill check
    need = pass_need(asked, pass_mark)
    best = ustate.get("quizBest") or 0
    ch_state = ustate.get("challenges") or {}
    passed = sum(1 for c in chs if (ch_state.get(c.get("id")) or {}).get("passed"))
    quiz_ok = not quiz or best >= need
    rules = (not need_brief or bool(ustate.get("briefRead"))) and quiz_ok and code_done(chs, ch_state)
    return {
        "brief_read": bool(ustate.get("briefRead")), "quiz_best": best, "quiz_last": ustate.get("quizLast"),
        "quiz_total": asked, "quiz_pass": need, "quiz_ok": quiz_ok, "passed": passed,
        "challenges": len(chs), "completed_at": ustate.get("completedAt"),
        "complete": rules or bool(ustate.get("completedAt")),
    }


def legacy_state(m: dict, state: dict):
    """Flat-era progress for a module that now has parts (preserved under 'legacy'), else None."""
    p = _module_state(m, state)
    if isinstance(p.get("legacy"), dict):
        return p["legacy"]
    if is_parts_module(m) and "parts" not in p:
        old = {k: p[k] for k in FLAT_STATE_KEYS if k in p}
        return old or None
    return None


def module_progress(m: dict, state: dict) -> dict:
    """Parts modules: per-part progress with lock state, synthesis progress, module completion."""
    p = _module_state(m, state)
    migrated = "parts" in p or "synthesis" in p     # before migration, flat fields are not part progress
    pstate = p.get("parts") if isinstance(p.get("parts"), dict) else {}
    has_intro = isinstance(m.get("intro"), dict)
    intro_read = bool(p.get("introRead"))
    parts, prev_complete = [], intro_read or not has_intro
    for i, part in enumerate(ordered_parts(m)):
        pr = unit_progress(part, pstate.get(part.get("id")) or {}, _num(part.get("passMark"), PARTS_PASS), True)
        planned = is_planned(part)
        pr.update(id=part.get("id"), title=part.get("title"), index=i + 1, planned=planned,
                  unlocked=prev_complete and not planned)
        if planned:
            pr["complete"] = False
        prev_complete = pr["complete"]
        parts.append(pr)
    all_parts = all(x["complete"] for x in parts)
    synth = m.get("synthesis") if isinstance(m.get("synthesis"), dict) else {}
    sp = unit_progress(synth, p.get("synthesis") if migrated else {}, _num(synth.get("passMark"), PARTS_PASS), False)
    if not synth:                                   # not written yet (parts still planned): nothing to have passed
        sp["complete"] = bool(sp["completed_at"])
    sp["unlocked"] = all_parts
    done = sum(1 for x in parts if x["complete"]) + (1 if sp["complete"] else 0)
    pct = round(done / (len(parts) + 1) * 100)
    known = {x["id"] for x in parts}
    orphaned = sorted(k for k in pstate if k not in known)   # kept in state, ignored for progress
    return {"parts": parts, "synthesis": sp, "parts_done": sum(1 for x in parts if x["complete"]),
            "parts_total": len(parts), "complete": all_parts and sp["complete"], "pct": pct,
            "level": level_for(pct), "legacy": legacy_state(m, state),
            "has_intro": has_intro, "intro_read": intro_read, "orphaned_parts": orphaned}


def parse_since(spec: str | None):
    """'all' | ISO timestamp/date | '<n>h' | '<n>d' -> aware datetime or None (= all)."""
    if not spec or spec == "all":
        return None
    m = re.fullmatch(r"(\d+)([hd])", spec.strip())
    if m:
        n = int(m.group(1))
        delta = timedelta(hours=n) if m.group(2) == "h" else timedelta(days=n)
        return datetime.now(timezone.utc) - delta
    dt = datetime.fromisoformat(spec.strip().replace("Z", "+00:00"))
    return dt if dt.tzinfo else dt.astimezone()


def event_time(ev: dict):
    try:
        return datetime.fromisoformat(str(ev.get("ts")).replace("Z", "+00:00"))
    except ValueError:
        return None


def inbox_status(m: dict, state: dict) -> str:
    """new | started | finished. Parts modules: finished = synthesis complete; flat-era progress doesn't count."""
    p = _module_state(m, state)
    if is_parts_module(m):
        prog = module_progress(m, state)
        if prog["complete"]:
            return "finished"
        touched = (any(v for v in (p.get("parts") or {}).values()) or bool(p.get("synthesis"))
                   or bool(p.get("introRead")))
        return "started" if touched else "new"
    if p.get("finishedAt"):
        return "finished"
    if p:
        return "started"
    return "new"

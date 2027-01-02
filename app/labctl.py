#!/usr/bin/env python3
"""labctl: the one interface a tutor harness (Claude Code, Hermes, ...) uses to run StudyLab. Stdlib only.

Courses
  labctl init <name> [--title T] [--subject S] [--pack DIR]...   create a course and make it active
  labctl courses | use <name>                                     list / switch courses
  labctl open [name] [--browser] [--restart]                      make sure the app is running for a course; prints its URL
Where am I?
  labctl next [--json]          the one thing to do now, and which teacher/ playbook covers it
  labctl status [--json]        course, profile, curriculum, lessons, outbox, review due
  labctl check                  validate learner/profile.json and plan/curriculum.json
Lessons
  labctl validate <file>... [--strict] [--no-run] | --all
  labctl push <file> [--replace]
  labctl inbox                  every lesson and its progress
  labctl pack list | pack install <dir> [--force] [--trust]
Evidence and decisions
  labctl report [--since all|<ISO>|24h|7d]
  labctl mastery [--json]
  labctl outbox [--done FILE]... [--done-all]
  labctl journal <action> "<why>"

Global: --course NAME (else STUDYLAB_COURSE, else $STUDYLAB_HOME/current, default ~/.studylab). Exit codes: 0 ok, 1 failed check, 2 usage.
Protocol: docs/PROTOCOL.md. Tutor playbooks: teacher/.
"""
from __future__ import annotations

import argparse
import contextlib
import http.client
import io
import json
import os
import re
import shutil
import signal
import socket
import ssl
import subprocess
import sys
import tempfile
import time
import urllib.request
import webbrowser
from pathlib import Path

import labcore as core
import labexam
import labmd
import labplan
import labreport
import labtree


class UsageError(Exception):
    pass


def _need_course():
    if core.DATA is None or not core.DATA.exists():
        raise UsageError("no active course. Create one: labctl init <name>   (or: labctl use <name>)")


def _load_file(path: str):
    p = Path(path)
    if not p.exists():
        return None, f"{path}: file not found"
    if p.suffix.lower() == ".md":
        try:
            m = labmd.to_lesson(p.read_text(encoding="utf-8"))
        except labmd.MdError as e:
            return None, f"{path}: {e}"
        m["source"].setdefault("created_at", core.now_iso())
        return m, None
    try:
        return core.read_json(p), None
    except json.JSONDecodeError as e:
        return None, f"{path}: invalid JSON: {e}"


def _at(m, text: str) -> str:
    """Where in the .md file it is: the line of the exercise, question or part the message names."""
    lines = m.get("_lines") if isinstance(m, dict) else None
    hit = [i for i in lines or {} if re.search(rf"(?<![\w-]){re.escape(i)}(?![\w-])", text)]
    return f"line {lines[max(hit, key=len)]}: {text}" if hit else text


def _print_result(m, errs, warns, label: str) -> bool:
    print(f"• {label} ({m.get('id', '?') if isinstance(m, dict) else '?'})")
    for w in warns:
        print(f"  warning: {_at(m, w)}")
    for e in errs:
        print(f"  ERROR: {_at(m, e)}")
    if not errs and isinstance(m, dict):
        print(f"  ✓ valid: {core.module_counts(m)}")
    return not errs


def _check(path: str, require_solution: bool, run_code: bool) -> tuple[dict | None, bool]:
    m, err = _load_file(path)
    if err:
        print(f"✗ {err}")
        return None, False
    errs, warns = core.validate_module(m, require_solution=require_solution, run_code=run_code, log=print)
    errs += core.picture_problems(m) if isinstance(m, dict) else []
    if run_code and "_lines" in m:
        errs += [f"{p['id']}: {x}" for p in m.get("parts") or [] for x in core.wrong_outputs(p)]
    return m, _print_result(m, errs, warns, path)


# ---------------------------------------------------------------- courses

def _write_current(name: str):
    core.HOME.mkdir(parents=True, exist_ok=True)
    (core.HOME / "current").write_text(name + "\n", encoding="utf-8")


def cmd_init(args) -> int:
    name = args.name.strip().lower()
    if not core.COURSE_NAME_RE.match(name):
        raise UsageError(f"course name must match {core.COURSE_NAME_RE.pattern} (e.g. python, rust-async)")
    data = core.courses_dir() / name
    if (data / "course.json").exists():
        print(f"✗ course {name!r} already exists at {data}. Switch to it with: labctl use {name}")
        return 1
    data.mkdir(parents=True, exist_ok=True)
    core.configure(data)
    core.write_json_atomic(core.COURSE_FILE, {
        "schema_version": labplan.SCHEMA_VERSION, "name": name, "title": args.title or name.replace("-", " ").title(),
        "subject": args.subject or "", "created_at": core.now_iso(), "method": core.METHOD,
    })
    core.JOURNAL.write_text(labplan.JOURNAL_HEADER, encoding="utf-8")
    for src, dst in (("target.md", core.TARGET), ("notes.md", core.NOTES), ("mistakes.md", core.MISTAKES)):
        shutil.copyfile(core.REPO / "teacher" / "templates" / src, dst)
    _write_current(name)
    print(f"✓ created course {name!r} at {data} (now active)")
    for pack in args.pack or []:
        if _install_pack(Path(pack), force=False, trust=args.trust) != 0:
            return 1
    print("  Next: start the app (labctl open) and run `labctl next` for the tutor's first step.")
    return 0


def cmd_courses(args) -> int:
    cur = core.current_course()
    names = core.list_courses()
    if not names:
        print("no courses yet. Create one: labctl init <name>")
    for n in names:
        folder = core.courses_dir() / n
        try:
            title = core.read_json(folder / "course.json").get("title") or n
        except Exception:
            title = n
        print(f"{'*' if n == cur else ' '} {n}  ({title}; {_last_studied(folder)})")
    return 0


def _last_studied(folder: Path) -> str:
    """When the learner last did something in the app (tutor actions don't count)."""
    try:
        lines = (folder / "events.ndjson").read_text(encoding="utf-8").splitlines()
    except OSError:
        return "not started"
    for line in reversed(lines):
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        if ev.get("type") not in core.TUTOR_EVENT_TYPES:
            return f"last studied {str(ev.get('ts'))[:10]}"
    return "not started"


def cmd_use(args) -> int:
    if args.name not in core.list_courses():
        print(f"✗ no course {args.name!r}. Known: {core.list_courses()}")
        return 1
    _write_current(args.name)
    print(f"✓ active course: {args.name} (labctl open shows it in the app)")
    return 0


# ---------------------------------------------------------------- the app
# Each course gets its own server and keeps its own port, so several can be open at once and bookmarks keep working.

FIRST_PORT = 8765


def _serves(port: int, data: Path) -> dict | None:
    """What the app on this port says about itself, if it is showing this course."""
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/whoami", timeout=2) as r:
            who = json.loads(r.read())
            return who if who.get("data") == str(data) else None
    except Exception:
        return None


def _refresh_app():
    """StudyLab was updated while the app was running: restart it, so the learner never studies on the old one."""
    info = _server_file(core.DATA) if core.DATA else {}
    who = _serves(info["port"], core.DATA) if info.get("port") else None
    if who and who.get("app") != core.app_version():
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = cmd_open(argparse.Namespace(name=None, restart=False, browser=False))
        print("  The app was still running the old version: " + ("restarted. Ask the learner to reload the page." if code == 0 else out.getvalue().strip()), file=sys.stderr)


def _port_free(port: int) -> bool:
    with socket.socket() as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            s.bind(("127.0.0.1", port))
            return True
        except OSError:
            return False


def _server_file(folder: Path) -> dict:
    try:
        info = core.read_json(folder / "server.json")
        return info if isinstance(info, dict) and isinstance(info.get("port"), int) else {}
    except Exception:
        return {}


def cmd_open(args) -> int:
    if args.name:
        if args.name not in core.list_courses():
            print(f"✗ no course {args.name!r}. Known: {core.list_courses()}")
            return 1
        _write_current(args.name)
        core.configure(core.courses_dir() / args.name)
    _need_course()
    data, info = core.DATA, _server_file(core.DATA)
    port = info.get("port")
    who = _serves(port, data) if port else None
    running, pid = bool(who), (who or {}).get("pid") or info.get("pid")
    updated = running and who.get("app") != core.app_version()      # StudyLab was updated while the app was running
    if running and (args.restart or updated) and isinstance(pid, int):
        os.kill(pid, signal.SIGTERM)
        for _ in range(50):
            if _port_free(port):
                break
            time.sleep(0.1)
        running = False
    if not running:
        taken = {_server_file(core.courses_dir() / n).get("port") for n in core.list_courses() if core.courses_dir() / n != data}
        choices = ([port] if port else []) + [p for p in range(FIRST_PORT, FIRST_PORT + 100) if p not in taken]
        port = next((p for p in choices if _port_free(p)), None)
        if port is None:
            print("✗ no free port for the app")
            return 1
        log = open(data / "tmp" / "server.log", "w", encoding="utf-8")
        proc = subprocess.Popen([sys.executable, str(core.REPO / "app" / "server.py")], stdin=subprocess.DEVNULL, stdout=log,
                                stderr=log, start_new_session=True,      # keeps running after the tutor's session ends
                                env=dict(os.environ, STUDYLAB_DATA=str(data), STUDYLAB_PORT=str(port)))
        for _ in range(50):
            if _serves(port, data):
                break
            if proc.poll() is not None:
                break
            time.sleep(0.1)
        if not _serves(port, data):
            print(f"✗ the app didn't start. See {data / 'tmp' / 'server.log'}")
            return 1
        core.write_json_atomic(data / "server.json", {"port": port, "pid": proc.pid})
    url = f"http://127.0.0.1:{port}"
    print(f"✓ {core.course_info()['title']}: {url}" + ("" if running else " (restarted with the new version: reload the page if it was open)" if updated else " (just started)"))
    if args.browser:
        webbrowser.open(url)
    return 0


# ---------------------------------------------------------------- where am I

def _with_code() -> bool:
    return bool(re.search(r"python|program|cod(e|ing)", f"{(labplan.load_profile() or {}).get('subject')} {core.course_info().get('subject')}", re.I))


def _as_file(src: Path, f: Path) -> str:
    """A lesson in the course as a file to change. A newer draft is somebody's work, so it stays."""
    if not f.exists() or f.stat().st_mtime < src.stat().st_mtime:
        core.write_text_atomic(f, labmd.to_md(core.read_json(src)))
    return f"./labctl push {f} --replace"


def cmd_edit(args) -> int:
    _need_course()
    src = core.LESSONS / f"{args.lesson_id}.json"
    if not src.exists():
        print(f"✗ no lesson {args.lesson_id} in this course (./labctl inbox lists them)")
        return 1
    f = core.DATA / "drafts" / f"{args.lesson_id}.md"
    then = _as_file(src, f)
    print(f"WRITE HERE: {f}\n  Change what you need. Keep every Id that is there, so their answers stay with the right question.\nTHEN RUN:   {then}")
    return 0


def _start_file(step: dict):
    """Writing a lesson begins in a file that is already there, with everything we know filled in."""
    if step["step"] != "author":
        return
    drafts, low = core.DATA / "drafts", step.get("lesson_id")
    special = "CHECK" if step.get("still_solid") else "NEWS" if step.get("news") else ""
    if special:
        used = [int(x.group(1)) for p in [*core.LESSONS.glob(f"{special}*.json")] if (x := re.fullmatch(rf"{special}(\d+)", p.stem))]
        f = drafts / f"{special}{max(used, default=0) + 1}.md"
        if not f.exists():
            core.write_text_atomic(f, labmd.check_file(f.stem, step["still_solid"], _with_code()) if special == "CHECK" else labmd.news_file(f.stem, step["news"]))
        step["write_here"], step["how"], step["then"] = str(f), "It's started for you. Fill in every [[TODO: …]]", f"./labctl push {f}"
        return
    if low:                                      # the next parts of a lesson: the whole lesson again, with its planned parts to fill in
        src, f = core.LESSONS / f"{low}.json", drafts / f"{low}.md"
        if not src.exists():
            return
        then = _as_file(src, f)
        how = "Fill in the next 2-4 parts marked (planned): take the mark away and write them like the ones before. Keep the rest, and every Id, as it is"
    else:
        skills = step.get("concepts") or []
        if not skills or len(skills) > 3 and not step.get("revisit"):
            return
        k, who = skills[0], step.get("student") or {}
        f = next((p for p in sorted(drafts.glob("*.md")) if not (core.LESSONS / f"{p.stem}.json").exists()
                  and re.search(rf"^skills: {re.escape(k['id'])}\b", p.read_text(encoding="utf-8"), re.M)), None) if drafts.exists() else None
        if f is None:
            track = k.get("track") or "L"
            used = [int(x.group(1)) for m in core.load_raw_modules() if (x := re.fullmatch(rf"{re.escape(track)}(\d+)", str(m.get("id"))))]
            f = drafts / f"{track}{max(used, default=0) + 1}.md"
            core.write_text_atomic(f, labmd.starter(f.stem, k, who.get("mix_in") or [], [str(x) for x in who.get("mistakes") or []], _with_code(), "review" if step.get("revisit") else "", who.get("used_for") or ""))
        then, how = f"./labctl push {f}", "It's started for you. Fill in every [[TODO: …]], and add more exercises and parts like the ones there"
    step["write_here"], step["how"], step["then"] = str(f), how, then


def _print_value(key: str, val, pad: str = "  "):
    """One fact per line, and say so when something is cut: half a line of JSON sends the reader looking for the rest."""
    text = json.dumps(val, ensure_ascii=False, default=str)
    if len(text) <= 300 or not isinstance(val, (dict, list)):
        head = f"{pad}-" if key == "-" else f"{pad}{key}:"
        print(f"{head} {text}" if len(text) <= 1500 else f"{head} {text[:1500]} … (cut; whole: ./labctl next --json)")
        return
    print(f"{pad}-" if key == "-" else f"{pad}{key}:")
    items = list(val.items()) if isinstance(val, dict) else [("-", v) for v in val]
    for k, v in items[:20]:
        if isinstance(v, (dict, list)) and len(pad) < 6:
            _print_value(k, v, pad + "  ")
        else:
            line = json.dumps(v, ensure_ascii=False, default=str)
            print(f"{pad}  {k}{'' if k == '-' else ':'} {line[:1500]}{' … (cut; whole: ./labctl next --json)' if len(line) > 1500 else ''}")
    if len(items) > 20:
        print(f"{pad}  … and {len(items) - 20} more: ./labctl next --json")


def _print_step(step: dict):
    print(f"NEXT: {step['step']}  →  read {step['playbook']}")
    print(f"  why: {step['reason']}")
    if card := step.get("card"):
        print(f"  in one line: {card['in_one_line']}")
        for head, key in (("do", "do"), ("don't", "dont")):
            print(f"  {head}:" + "".join(f"\n    - {x}" for x in card[key]))
        print(f"  done when: {card['done_when']}")
    for key, val in step.items():
        if key in ("step", "playbook", "reason", "card", "write_here", "how", "then", "read"):
            continue
        _print_value(key, val)
    if step.get("write_here"):                   # last, because that's what they do now
        print("\nREAD THESE:\n" + "\n".join(f"  {x}" for x in step.get("read") or [])
              + "\n  Then you have enough: start writing. Open another guide only when you're stuck on something it explains, and never the code in app/: push tells you what's wrong, and where.")
        print(f"\nWRITE HERE: {step['write_here']}\n  {step['how']}.\nTHEN RUN:   {step['then']}")


def _reading(step: dict) -> list:
    """Exactly what to open for this step. Some models read for ever when nobody says what is enough."""
    if not step.get("write_here"):
        return []
    if step.get("still_solid"):
        files = ["teacher/more/real-life.md", "teacher/lesson-format.md"]
    elif step.get("news"):
        files = ["teacher/more/books.md", "teacher/lesson-format.md"]
    else:
        book = any(k.get("read") for k in step.get("concepts") or [])
        new = ((labplan.load_profile() or {}).get("background") or {}).get("level") in ("none", "some")
        files = ["teacher/04-author.md", f"teacher/templates/{'example-part' if _with_code() else 'example-lesson-book' if book else 'example-lesson-maths'}.md"]
        files += ["teacher/beginners.md"] * new + ["teacher/more/books.md"] * book
    return [*files, step["write_here"]]


def cmd_next(args) -> int:
    _refresh_app()
    step = labplan.next_step()
    _start_file(step)
    if read := _reading(step):
        step["read"] = read
    if args.json:
        print(json.dumps(step, indent=2, ensure_ascii=False, default=str))
    else:
        _print_step(step)
    return 0


def cmd_status(args) -> int:
    st = labplan.status()
    if args.json:
        print(json.dumps(st, indent=2, ensure_ascii=False, default=str))
        return 0
    if not st["course"]:
        _print_step(st["next"])
        return 0
    c, p, cur = st["course"], st["profile"], st["curriculum"]
    print(f"Course: {c['title']} ({c['name']})  data: {st['data']}")
    print(f"Profile: {p['status'] if p else 'missing'}" + (f" · {p.get('subject')} · pace {p.get('pace')}" if p else "")
          + f" · target {labplan.target_status()}")
    print(f"Curriculum: {cur['status'] + ' · ' + str(cur['concepts']) + ' concepts ' + json.dumps(cur['by_status']) if cur else 'missing'}")
    print(f"Lessons: {len(st['lessons'])} · review due today: {st['review_due']} · unread messages: {len(st['outbox'])}")
    for r in st["lessons"]:
        print(f"  {r['id']:<14} {r['status']:<9} {r['pct']:>3}%  {r['role']:<10} [{r['from']}] {r['title']}")
    print()
    _print_step(st["next"])
    return 0


def cmd_check(args) -> int:
    _need_course()
    bad = False
    for label, (errs, warns) in (("learner/profile.json", labplan.check_profile(labplan.load_profile())),
                                 ("plan/curriculum.json", labplan.check_curriculum(labplan.load_curriculum()))):
        print(f"• {label}")
        for w in warns:
            print(f"  warning: {w}")
        for e in errs:
            print(f"  ERROR: {e}")
        if not errs:
            print("  ✓ valid")
        bad = bad or bool(errs)
    return 1 if bad else 0


# ---------------------------------------------------------------- lessons

def cmd_validate(args) -> int:
    files = list(args.files)
    if args.all:
        _need_course()
        files += [str(p) for p in sorted(core.LESSONS.glob("*.json"))]
    if not files and args.all:
        print("no lessons yet, so nothing to validate (./labctl check looks at the plan)")
        return 0
    if not files:
        raise UsageError("validate <file>... | --all")
    results = [_check(f, args.strict, not args.no_run)[1] for f in files]
    bad = results.count(False)
    print(f"\n{len(results) - bad}/{len(results)} valid")
    return 1 if bad else 0


def _write_lesson(m: dict, dest: Path):
    tmp = dest.with_name(f".{dest.name}.{os.getpid()}.tmp")
    tmp.write_text(json.dumps(m, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, dest)


def _broken_rules(m: dict, dest: Path) -> list:
    """House rules for the parts this push adds or changes. Parts the learner has begun may still get small fixes."""
    if core.is_workshop(m) and not dest.exists():
        cur = labplan.load_curriculum()
        return core.workshop_rules(m, {k["id"] for k in labplan.learned(cur)} | {k["id"] for k in cur["concepts"] if labplan.is_mix(k)} if isinstance(cur, dict) and cur.get("concepts") else None)
    if not core.is_parts_module(m) or m.get("role") in ("capstone", "diagnostic"):
        return []
    old = {p.get("id"): p for p in core.read_json(dest).get("parts") or []} if dest.exists() else {}
    begun = ((core.load_state().get("modules") or {}).get(m["id"]) or {}).get("parts") or {}
    fresh = [p for p in m["parts"] if not core.is_planned(p) and p != old.get(p["id"]) and not begun.get(p["id"])]
    if fresh and len(labplan.learned(labplan.load_curriculum())) >= 3 and not any(
            set(c.get("concepts") or []) - set(p.get("concepts") or []) for p in fresh for c in p.get("challenges") or []):
        print("  note: no exercise is tagged with an older skill; mix in one or two from `mix_in` (labctl next --json)")
    unchecked = [s["id"] for s in m.get("skills") or [] if (mine := [p for p in m["parts"] if (p.get("concepts") or [None])[0] == s["id"]])
                 and not any(p.get("check") or core.is_planned(p) for p in mine)]
    cur = labplan.load_curriculum()
    booked = {k["id"] for k in cur.get("concepts") or [] if isinstance(k, dict) and k.get("read")} if isinstance(cur, dict) else set()
    return [f"{p['id']}: {x}" for p in fresh for x in core.house_rules(p) + core.source_rules(p, bool(booked & set(p.get("concepts") or [])))] + [f"{i}: no skill check at the end (a part with `Check: yes`)" for i in unchecked]


def cmd_push(args) -> int:
    _need_course()
    m, ok = _check(args.file, require_solution=True, run_code=True)
    if not ok:
        print("✗ push refused: fix the errors above (push requires a passing solution for every challenge)")
        return 1
    dest = core.LESSONS / f"{m['id']}.json"
    if dest.exists() and not args.replace:
        print(f"✗ push refused: {dest.name} already exists; pass --replace to overwrite (progress is kept)")
        return 1
    begun = ((core.load_state().get("modules") or {}).get(m["id"]) or {}).get("parts") or {}
    lost = [p["id"] for p in (core.read_json(dest).get("parts") or [] if dest.exists() else []) if begun.get(p["id"]) and p["id"] not in {x.get("id") for x in m.get("parts") or []}]
    if lost:
        print(f"✗ push refused: the learner already started {', '.join(lost)}; keep those parts in the file")
        return 1
    broken = _broken_rules(m, dest)
    if broken and not args.because:
        print(f"✗ push refused: the rules in teacher/{'06-workshop' if core.is_workshop(m) else '04-author'}.md\n  " + "\n  ".join(_at(m, b) for b in broken))
        print('  Fix them, or say why this lesson is different: --because "<reason>"')
        return 1
    tmp = core.LESSONS / f".{m['id']}.json.{os.getpid()}.tmp"
    tmp.write_bytes((json.dumps({k: v for k, v in m.items() if k != "_lines"}, indent=1, ensure_ascii=False) + "\n").encode() if "_lines" in m else Path(args.file).read_bytes())
    os.replace(tmp, dest)
    core.append_event({"type": "lesson_pushed", "lesson_id": m["id"], "replace": bool(args.replace)})
    if broken:
        labplan.journal("author", f"{m['id']} breaks a rule on purpose ({'; '.join(broken)}): {args.because}")
    print(f"✓ pushed {m['id']} ({core.module_counts(m)}) -> {dest}")
    if "_lines" in m:                            # the file already says why: nobody has to write it twice
        labplan.journal("workshop" if core.is_workshop(m) else "author", f"{m['id']} {m['title']}: {m['source']['reason']}")
        print("✓ written in the journal. Now: ./labctl next")
    _refresh_app()
    if core.CURRICULUM and core.CURRICULUM.exists() and m.get("role") != "diagnostic":
        tagged = labplan.lesson_concepts(m)
        activated = labplan.set_concepts(tagged, status="active", only_if=("todo",))
        labplan.set_concepts(tagged, lesson_id=m["id"])
        if tagged:
            print(f"  plan: {len(tagged)} tagged concept(s) linked to {m['id']}"
                  + (f"; now active: {', '.join(activated)}" if activated else ""))
    print("  The app picks it up within ~2s and shows a 'New lesson from your tutor' banner.")
    return 0


def cmd_parts(args) -> int:
    """Fill in planned parts, add or remove parts, or add the synthesis, without resending the rest of the lesson."""
    _need_course()
    dest = core.LESSONS / f"{args.lesson_id}.json"
    if not dest.exists():
        print(f"✗ no lesson {args.lesson_id} in this course")
        return 1
    try:
        lesson, change = core.read_json(dest), core.read_json(Path(args.file))
    except (OSError, ValueError) as e:
        print(f"✗ can't read JSON: {e}")
        return 1
    if isinstance(change, list):
        change = {"parts": change}
    ok = isinstance(change, dict) and isinstance(change.get("parts", []), list) \
        and all(isinstance(p, dict) and p.get("id") for p in change.get("parts", [])) and isinstance(change.get("remove", []), list)
    if not ok or not core.is_parts_module(lesson) or set(change) - {"parts", "remove", "synthesis"} or not change:
        print('✗ expected {"parts": [...], "remove": ["<part id>"], "synthesis": {...}} (each optional) for a lesson with parts')
        return 1
    parts_state = ((core.load_state().get("modules") or {}).get(args.lesson_id) or {}).get("parts") or {}
    started = [i for i in change.get("remove", []) if parts_state.get(i)]
    if started:
        print(f"✗ the learner already started {', '.join(started)}; those parts can't be removed")
        return 1
    draft = core.LESSONS / f".{args.lesson_id}.parts.{os.getpid()}.tmp"
    core.write_json_atomic(draft, core.merge_parts(lesson, change))
    try:
        return cmd_push(argparse.Namespace(file=str(draft), replace=True, because=args.because))
    finally:
        draft.unlink(missing_ok=True)


def cmd_inbox(args) -> int:
    _need_course()
    state = core.load_state()
    mods = core.load_raw_modules()
    if not mods:
        print("no lessons yet")
        return 0
    for m in mods:
        created = (m.get("source") or {}).get("created_at", "?")
        origin = "pack" if m.get("_origin") == "content" else "tutor"
        print(f"{m['id']:<14} {core.inbox_status(m, state):<9} {_progress_label(m, state)}  "
              f"track {m.get('track')}  [{origin}{', ' + m['role'] if m.get('role') else ''}]  created {created}  {m.get('title')}")
    return 0


def _progress_label(m: dict, state: dict) -> str:
    """'2/5 parts' (+ synthesis status) for parts modules; 'L3  67%' for flat lessons."""
    if core.is_parts_module(m):
        prog = core.module_progress(m, state)
        syn = prog["synthesis"]
        syn_label = ("done" if syn["unlocked"] else "passed earlier, locked") if syn["complete"] \
            else "open" if syn["unlocked"] else "locked"
        return f"{prog['parts_done']}/{prog['parts_total']} parts, synthesis {syn_label}"
    st = core.lesson_stats(m, state)
    return f"L{st['level']} {st['pct']:>3}%"


# ---------------------------------------------------------------- packs

def _pack_dirs() -> list:
    root = core.REPO / "packs"
    return sorted(p for p in root.iterdir() if (p / "pack.json").exists()) if root.exists() else []


def cmd_pack_list(args) -> int:
    for p in _pack_dirs():
        meta = core.read_json(p / "pack.json")
        n = len(list((p / "lessons").glob("*.json")))
        print(f"{p.name:<16} {n:>2} lessons  {meta.get('title', '')}: {meta.get('description', '')}")
    return 0


def cmd_pack_install(args) -> int:
    _need_course()
    return _install_pack(Path(args.dir), force=args.force, trust=args.trust)


def _install_pack(pack: Path, force: bool, trust: bool) -> int:
    pack = pack.resolve()
    meta_file = pack / "pack.json"
    if not meta_file.exists():
        print(f"✗ {pack} is not a pack (no pack.json)")
        return 1
    meta = core.read_json(meta_file)
    name = str(meta.get("name") or pack.name)
    inside_repo = (core.REPO / "packs") in pack.parents
    files = sorted((pack / "lessons").glob("*.json"))
    n_code = sum(len(list(core.iter_challenges(core.read_json(f)))) for f in files)
    if n_code and not inside_repo and not trust:
        print(f"✗ pack {name!r} comes from outside this repo and has {n_code} code challenges.\n"
              "  Validation runs their tests and solutions on this machine. Read the lessons first,\n"
              "  then re-run with --trust.")
        return 1
    print(f"Installing pack {name!r} ({len(files)} lessons, {n_code} code challenges) into {core.DATA.name}")
    old_tracks = core.TRACKS_FILE.read_bytes() if core.TRACKS_FILE.exists() else None
    pack_tracks = core.read_json(pack / "tracks.json") if (pack / "tracks.json").exists() else []
    existing = core._read_list(core.TRACKS_FILE)
    known = {t["id"] for t in existing}
    core.write_json_atomic(core.TRACKS_FILE, existing + [t for t in pack_tracks if t.get("id") not in known])
    current = {m["id"]: m for m in core.load_raw_modules()}
    accepted, skipped, bad = [], [], 0
    for f in files:
        m = core.read_json(f)
        if not isinstance(m, dict) or not m.get("id"):
            print(f"✗ {f.name}: not a lesson object")
            bad += 1
            continue
        if m["id"] in current and not force:
            skipped.append(m["id"])
            continue
        m["source"] = dict(m.get("source") or {}, pack=name)
        others = [o for o in current.values() if o["id"] != m["id"]] + [a for a, _ in accepted]
        errs, warns = core.validate_module(m, require_solution=True, run_code=True, others=others)
        if not _print_result(m, errs, warns, f"{pack.name}/lessons/{f.name}"):
            bad += 1
            continue
        accepted.append((m, core.LESSONS / f"{m['id']}.json"))
    if bad:
        if old_tracks is None:
            core.TRACKS_FILE.unlink(missing_ok=True)
        else:
            core.TRACKS_FILE.write_bytes(old_tracks)
        print(f"✗ pack install refused: {bad} lesson(s) failed validation; nothing was installed")
        return 1
    for m, dest in accepted:
        _write_lesson(m, dest)
    core.append_event({"type": "pack_installed", "pack": name, "lessons": [m["id"] for m, _ in accepted]})
    print(f"✓ installed {len(accepted)} lesson(s) from {name!r}"
          + (f"; kept {len(skipped)} existing (use --force to replace): {skipped}" if skipped else ""))
    return 0


# ---------------------------------------------------------------- evidence and decisions

def cmd_report(args) -> int:
    _need_course()
    try:
        print(labreport.build_report(args.since), end="")
    except ValueError as e:
        raise UsageError(f"bad --since {args.since!r}: {e}")
    return 0


def cmd_brief(args) -> int:
    """Start of every session: target, profile, notes, mistakes, recent decisions, what happened, flags."""
    _need_course()
    b = labplan.brief()
    if args.json:
        print(json.dumps(b, indent=2, ensure_ascii=False))
        return 0
    c = b["course"]
    print(f"# {c.get('title') or c.get('name')}  ·  next step: {b['next']}  ·  target: {b['target_status']}\n")
    print("## Target\n" + (b["target"] or "(missing: teacher/01-onboard.md)") + "\n")
    print("## Learner\n" + b["profile"])
    print("\n## Noticed\n" + ("\n".join(b["notes"]) or "(nothing yet: learner/notes.md)"))
    print("\n## Open mistakes\n" + ("\n".join(b["open_mistakes"]) or "(none)"))
    print("\n## Recent decisions\n" + ("\n".join(b["journal"]) or "(none yet)"))
    s = b["since_last_session"]
    mod, rev = s["answers_module"], s["answers_review"]
    print(f"\n## Since last session ({s['since'] or 'the start'})")
    print(f"- active days: {', '.join(s['active_days']) or 'none'}")
    print(f"- new questions: {mod[0]}/{mod[1]} right first try · reviews: {rev[0]}/{rev[1]} right · reviews due now: {s['reviews_due_now']}")
    print(f"- finished: {', '.join(s['finished']) or 'nothing'}")
    print(f"- code runs: {s['code_runs']}" + (f" · passed: {', '.join(s['challenges_passed'])}" if s["challenges_passed"] else ""))
    if s["felt"]:
        print(f"- felt: {', '.join(s['felt'])}")
    if b["recent_units"]:
        print("\n## Recent units (first try · most runs on one challenge · felt)")
        for u in b["recent_units"]:
            ft = "-" if u["first_try"] is None else f"{u['first_try']:.0%}"
            print(f"- {u['part_id'] or u['lesson_id']}: {ft} · {u['max_runs']} runs · {u['felt'] or '-'}")
    if b["review_candidates"]:
        print("\n## Due for review, not used lately (fold into the next lesson where it fits)")
        print(", ".join(f"{c} ({n})" for c, n in b["review_candidates"]))
    print("\n## Worth a look\n" + ("\n".join(f"- {f}" for f in b["flags"]) or "(nothing flagged)"))
    print("\nDetails: labctl report --since <date> · labctl mistakes · labctl mastery")
    return 0


def cmd_mastery(args) -> int:
    """Facts per concept, recent units, and flags. No verdicts: the tutor decides (teacher/05-adapt.md)."""
    _need_course()
    rows = labplan.concept_mastery()
    units, flags = labplan.recent_units(), labplan.attention_flags()
    if args.json:
        print(json.dumps({"concepts": rows, "recent_units": units, "flags": flags}, indent=2, ensure_ascii=False))
        return 0
    if not rows:
        print("no concept evidence yet (tag questions and challenges with `concepts`)")
    for cid, r in sorted(rows.items()):
        ft = f"{r['first_ok']}/{r['first_try']}" if r["first_try"] else "-"
        latest = f"{sum(r['recent'])}/{len(r['recent'])}" if r["recent"] else "-"
        runs = max(((c["passed_on"] or c["runs"]) for c in r["challenges"].values()), default=0)
        hints = sum(1 for c in r["challenges"].values() if c.get("hints"))
        print(f"{cid:<28} first try {ft:<6} latest {latest:<5} reviews right {r['review_ok']:<3} "
              f"review misses(14d) {r['lapses']}  most runs {runs}  hints used {hints}" + (f"  right answers took {', '.join(map(str, r['seconds']))}s" if r["seconds"] else ""))
        for i, d in r["drills"].items():
            print(f"{'':<28} drill {i}: {d['seconds'] or '?'}s each, goal {d['goal']:g}s, {d['right']} right"
                  + (" · automatic" if d["automatic"] else f" · STUCK on {', '.join(d['hard'])}" if d["stuck"] else ""))
        for note in r["checks"][-1:]:
            print(f"{'':<28} last chat check: {note}")
    if units:
        print("\nrecent units (first try · most runs on one challenge · felt):")
        for u in units:
            ft = "-" if u["first_try"] is None else f"{u['first_try']:.0%}"
            print(f"  {u['part_id'] or u['lesson_id']:<20} {ft:<5} {u['max_runs']} runs  {u['felt'] or '-'}")
    print("\nworth a look:" + ("".join(f"\n  - {f}" for f in flags) if flags else " nothing flagged"))
    return 0


def cmd_mistakes(args) -> int:
    _need_course()
    rows = labplan.mistakes(since_adapt=not args.all)
    if args.json:
        print(json.dumps(rows, indent=2, ensure_ascii=False))
        return 0
    scope = "all time" if args.all else "since the last adapt"
    if not rows:
        print(f"no wrong answers or failing code runs {scope}")
    for concept, b in sorted(rows.items()):
        print(f"## {concept}")
        for qid, r in b["answers"].items():
            modes = ", ".join(sorted({m or "?" for m in r["modes"]}))
            print(f"- {qid} ({len(r['given'])}x wrong, {modes}): {r['prompt']}")
            print(f"    answered: {' | '.join(dict.fromkeys(r['given']))}")
            print(f"    right:    {r['right']}")
        for cid, r in b["code"].items():
            state = "passed" if r["passed"] else "not passed yet"
            print(f"- {cid}: {r['runs']} runs, {state}")
            for err in r["errors"][:4]:
                print(f"    error: {err}")
    known = core.DATA / "learner" / "mistakes.md"
    print(f"\n({scope}) Known patterns: {'learner/mistakes.md' if known.exists() else 'none yet (learner/mistakes.md)'}")
    return 0


def cmd_words(args) -> int:
    _need_course()
    rows, typed = labplan.words_met(), {}
    for e in core.read_events():
        if e.get("type") == "word_answer":
            typed.setdefault(str(e.get("word")).lower(), []).append(bool(e.get("correct")))
    said = lambda w: typed.get(w.lower())
    print("\n".join(f"{r['word']} ({r['part']}): {r['means']}\n    used again in: {', '.join(r['used_again'][:8]) or 'nowhere yet'}"
                    + (f"\n    practised: {sum(said(r['word']))} of {len(said(r['word']))} right" if said(r["word"]) else "")
                    + (f"\n    later ({r['later_in'] or 'no concept yet'}): {r['later']}" if r["later"] else "") for r in rows)
          or "no words yet (a part's `words`, see teacher/04-author.md §4)")
    return 0


def cmd_outbox(args) -> int:
    _need_course()
    pending = labplan.pending_outbox()
    targets = [p for p, _ in pending] if args.done_all else [core.OUTBOX / n for n in (args.done or [])]
    if targets:
        for p in targets:
            if not p.exists():
                print(f"✗ no such message: {p.name}")
                return 1
            msg = core.read_json(p)
            shutil.move(str(p), str(core.OUTBOX / "done" / p.name))
            core.append_event({"type": "outbox_handled", "file": p.name, "kind": msg.get("kind")})
            print(f"✓ handled {p.name}")
        return 0
    if not pending:
        print("no unread messages")
    for p, m in pending:
        print(f"{p.name}: {json.dumps(m, ensure_ascii=False)}")
    return 0


def cmd_assess(args) -> int:
    """Record what a chat check of understanding showed (teacher/08-check.md), as a note per concept."""
    _need_course()
    known = {k.get("id") for k in (labplan.load_curriculum() or {}).get("concepts") or [] if isinstance(k, dict)}
    unknown = [c for c in args.concepts if known and c not in known]
    if unknown:
        raise UsageError(f"not in the curriculum: {', '.join(unknown)}")
    note = " ".join((args.note or "").split())
    if not note:
        raise UsageError("--note is required: what they showed, and what was missing")
    core.append_event({"type": "understanding_checked", "concepts": args.concepts, "by": args.by, "note": note[:2000]})
    print(f"✓ check recorded for {', '.join(args.concepts)} (by {args.by})")
    return 0


def cmd_concept(args) -> int:
    """Set the status of curriculum concepts without hand-editing the JSON."""
    _need_course()
    known = {k.get("id") for k in (labplan.load_curriculum() or {}).get("concepts") or [] if isinstance(k, dict)}
    unknown = [c for c in args.concepts if c not in known]
    if unknown:
        raise UsageError(f"not in the curriculum: {', '.join(unknown)}")
    changed = labplan.set_concepts(args.concepts, status=args.status)
    print(f"✓ {', '.join(args.concepts)} -> {args.status}" + ("" if changed else " (already)"))
    return 0


PAPER_MAX = 80_000_000
DOWNLOAD_TRIES = 8
PAPER_BATCH = 100        # links taken from one page
BROWSER = {"User-Agent": "Mozilla/5.0 (compatible; StudyLab)"}


class _Redirects(urllib.request.HTTPRedirectHandler):
    """Python before 3.11 doesn't follow a 308 (moved for good)."""

    def http_error_308(self, req, fp, code, msg, headers):
        return self.http_error_301(req, fp, 301, msg, headers)


urllib.request.install_opener(urllib.request.build_opener(_Redirects))


def _paper_links(page: str, match: str | None) -> list:
    """Every PDF or zip linked from a page (public, https, and allowed by the site's robots.txt), as [(link, its text)]."""
    from html.parser import HTMLParser
    from urllib.parse import quote, urldefrag, urljoin, urlsplit
    from urllib.robotparser import RobotFileParser

    class Links(HTMLParser):
        def __init__(self):
            super().__init__()
            self.found, self.href = [], None

        def handle_starttag(self, tag, attrs):
            if tag == "a":
                self.href = dict(attrs).get("href")
                if self.href:
                    self.found.append([self.href, ""])

        def handle_data(self, data):
            if self.href:
                self.found[-1][1] += data

        def handle_endtag(self, tag):
            if tag == "a":
                self.href = None

    if not page.startswith("https://"):
        raise UsageError("only https links")
    with urllib.request.urlopen(urllib.request.Request(page, headers=BROWSER), timeout=40) as r:
        base, html = r.geturl(), r.read(10_000_000).decode("utf-8", "replace")
    parser, robots, out = Links(), {}, {}
    parser.feed(html)
    for href, text in parser.found:
        url = quote(urldefrag(urljoin(base, href.strip()))[0], safe=":/?&=%+,;@~()!$'*")
        text = " ".join(text.split())
        if not (url.startswith("https://") and re.search(r"\.(pdf|zip)($|\?)", url, re.I)) or (match and not re.search(match, f"{url} {text}", re.I)):
            continue
        host = urlsplit(url).netloc
        if host not in robots:
            robots[host] = RobotFileParser()
            try:
                with urllib.request.urlopen(urllib.request.Request(f"https://{host}/robots.txt", headers=BROWSER), timeout=15) as r:
                    robots[host].parse(r.read(500_000).decode("utf-8", "replace").splitlines())
            except (OSError, ValueError):
                robots[host].parse([])
        if robots[host].can_fetch("StudyLab", url):
            out.setdefault(url, text)
    return list(out.items())


PICTURE_MAX = 8_000_000


def cmd_picture(args) -> int:
    """Keep a picture in the course (from a link, or a file they or you made), and print the line that shows it."""
    _need_course()
    if args.src.startswith("https://"):
        try:
            data, _ = _download(args.src)
        except (OSError, ValueError) as e:
            print(f"✗ {args.src}: {e}\n  Use another picture, or draw a simple one yourself as an .svg file")
            return 1
    elif Path(args.src).expanduser().is_file():
        data = Path(args.src).expanduser().read_bytes()
    else:
        raise UsageError("picture <https link to the picture itself, or a file>")
    kind = core.picture_type(data)
    if not kind or len(data) > PICTURE_MAX:
        print("✗ too big (8 MB at most): take a smaller size" if kind else "✗ that isn't a picture (png, jpg, gif, webp or svg). A page about a picture isn't the picture: find the link to the file itself")
        return 1
    stem = re.sub(r"[^A-Za-z0-9_-]+", "-", Path(args.src.split("?")[0]).stem).strip("-_")[:60] or "picture"
    folder, name, n = core.DATA / "pictures", f"{stem}.{kind}", 2
    folder.mkdir(exist_ok=True)
    while (folder / name).exists() and (folder / name).read_bytes() != data:
        name, n = f"{stem}-{n}.{kind}", n + 1
    (folder / name).write_bytes(data)
    index = folder / "index.json"
    core.write_json_atomic(index, {**(core.read_json(index) if index.exists() else {}), name: {"from": args.src, "credit": args.credit, "shows": args.shows}})
    clean = lambda s: re.sub(r'[\[\]"\n]', " ", s).strip()
    print(f"✓ {folder / name}\n  Look at it before you use it. Then put this on a line of its own:\n\n![{clean(args.shows)}](pictures/{name} \"{clean(args.credit)}\")")
    return 0


def _ask_for(links: list):
    """The site refuses programs, but a person can open the page: hand it over, clearly."""
    print("\nThese need a person. Ask the learner to open each link in their browser and save the file (Desktop or Downloads is fine):")
    print("\n".join(f"  {u}" for u in links))
    print("When they say it's done, find that file and keep it:  ./labctl bank fetch <the file> --link <its link>")


def _keep_paper(path: Path, link: str | None, to: str = "papers") -> int:
    """A paper the learner downloaded: copy it in (their own file stays where it is), with where it came from."""
    if not (link or "").startswith("https://"):
        raise UsageError("add --link <https link>: the page it came from, so every question has its source")
    if path.stat().st_size > PAPER_MAX:
        print(f"✗ {path.name}: too big")
        return 1
    data = path.read_bytes()
    ext = ".pdf" if b"%PDF-" in data[:1024] else ".zip" if data[:4] == b"PK\x03\x04" else ".png" if data[:4] == b"\x89PNG" else ".jpg" if data[:3] == b"\xff\xd8\xff" else None
    if not ext:
        print(f"✗ {path.name} isn't a PDF, zip or picture. The site may have saved a web page instead: ask them to try the download button again")
        return 1
    folder = core.DATA / to
    folder.mkdir(exist_ok=True)
    index = folder / "index.json"
    known = core.read_json(index) if index.exists() else {}
    stem = re.sub(r"[^A-Za-z0-9_-]+", "-", path.stem).strip("-")[:70] or "paper"
    name, n = stem + ext, 2
    while (folder / name).exists():
        if (folder / name).read_bytes() == data:
            print(f"= already have {folder / name}")
            return 0
        name, n = f"{stem}-{n}{ext}", n + 1
    (folder / name).write_bytes(data)
    core.write_json_atomic(index, {**known, name: link})
    print(f"✓ {folder / name}  ({len(data) // 1024} KB, downloaded by the learner)")
    return 0


def _blocked(e: Exception) -> bool:
    """Would a person in a browser probably get through? (A missing page is missing for them too.)"""
    return getattr(e, "code", None) not in (400, 404, 410) and "nodename" not in str(e) and "not known" not in str(e)


def _curl(url: str) -> tuple:
    """Some Pythons carry an older list of trusted certificates and refuse good sites. The computer's own curl uses the
    computer's list. The site is still checked: curl refuses a bad certificate too."""
    with tempfile.TemporaryDirectory() as tmp:
        out, problem = Path(tmp) / "file", ""
        for _ in range(DOWNLOAD_TRIES):
            r = subprocess.run(["curl", "-sS", "-f", "-L", "--http1.1", "--proto", "=https", "--max-filesize", str(PAPER_MAX), "--connect-timeout", "20",
                                "--speed-time", "40", "--speed-limit", "1", "-C", "-", "-A", BROWSER["User-Agent"], "-o", str(out), "-w", "%{content_type}", "--", url],
                               capture_output=True, text=True)
            if r.returncode == 0 and out.exists():
                return out.read_bytes(), r.stdout.split(";")[0].strip()
            problem = r.stderr.strip() or f"curl stopped with {r.returncode}"
            if r.returncode not in (18, 28, 52, 56):          # only a dropped or sleepy line is worth another try
                break
    raise OSError(problem)


def _download(url: str) -> tuple:
    """(the file, its type). Some public sites are slow and drop the line halfway: carry on from there, not from the start."""
    data, kind, problem = b"", "", None
    for _ in range(DOWNLOAD_TRIES):
        before, want = len(data), None
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={**BROWSER, **({"Range": f"bytes={before}-"} if data else {})}), timeout=40) as r:
                if data and r.status != 206:                 # the site can't continue, so it starts over
                    data, before = b"", 0
                kind, size = r.headers.get_content_type(), r.headers.get("Content-Length")
                want = before + int(size) if size else None
                while len(data) <= PAPER_MAX and (chunk := r.read(65536)):
                    data += chunk
            if want is None or len(data) >= want or len(data) > PAPER_MAX:
                return data, kind
        except http.client.HTTPException as e:
            problem = e
        except OSError as e:
            if isinstance(getattr(e, "reason", e), ssl.SSLCertVerificationError) and shutil.which("curl"):
                return _curl(url)
            if not data:                                      # refused or missing: trying again won't help
                raise
            problem = e
    raise OSError(f"the connection keeps dropping ({problem or 'the file never arrived whole'})")


def _fetch_papers(urls: list, pause: float = 0, to: str = "papers") -> int:
    """Save public papers or books next to the course, with where they came from. They stay on this computer."""
    folder, bad, ask = core.DATA / to, 0, []
    folder.mkdir(exist_ok=True)
    index = folder / "index.json"
    known = core.read_json(index) if index.exists() else {}
    for url in urls:
        if not url.startswith("https://"):
            print(f"✗ {url}: only https links")
            bad += 1
            continue
        if url in known.values():
            print(f"= already have {url}")
            continue
        time.sleep(pause)
        try:
            data, kind = _download(url)
        except (OSError, ValueError) as e:
            print(f"✗ {url}: {e}")
            bad += 1
            if _blocked(e):
                ask.append(url)
            continue
        if kind == "text/html" and re.search(r"\.(pdf|zip)($|\?)", url, re.I):       # a "are you human?" page, not the paper
            print(f"✗ {url}: the site sent a web page instead of the file")
            bad += 1
            ask.append(url)
            continue
        if len(data) > PAPER_MAX:
            print(f"✗ {url}: too big")
            bad += 1
            continue
        ext = ".pdf" if b"%PDF-" in data[:1024] else ".zip" if data[:4] == b"PK\x03\x04" else ".html" if kind == "text/html" else ".bin"
        stem = re.sub(r"[^A-Za-z0-9_-]+", "-", Path(url.split("?")[0]).stem).strip("-")[:70] or "paper"
        name, n = stem + ext, 2
        while (folder / name).exists():
            name, n = f"{stem}-{n}{ext}", n + 1
        (folder / name).write_bytes(data)
        known[name] = url
        core.write_json_atomic(index, known)
        print(f"✓ {folder / name}  ({len(data) // 1024} KB{', a web page, not a PDF' if ext == '.html' else ''})")
    if ask:
        _ask_for(ask)
    return 1 if bad else 0


def cmd_bank(args) -> int:
    """Add researched questions and speed drills, or show what's there."""
    _need_course()
    old = labexam.load_bank()
    cur = labplan.load_curriculum()
    if args.action == "fetch":
        to = "books" if args.book else "papers"
        if not args.file:
            raise UsageError("bank fetch <https link>...   or   bank fetch <page> --every [--match 2023]")
        if len(args.file) == 1 and Path(args.file[0]).expanduser().is_file():
            return _keep_paper(Path(args.file[0]).expanduser(), args.link, to)
        if args.every or args.list:
            links, shut = [], []
            for page in args.file:
                try:
                    links += _paper_links(page, args.match)
                except (OSError, ValueError, re.error) as e:
                    print(f"✗ {page}: {e}")
                    if isinstance(e, OSError) and _blocked(e):
                        shut.append(page)
            if shut:
                _ask_for(shut)
            print(f"{len(links)} papers linked" + (f", taking the first {PAPER_BATCH}: narrow it with --match" if len(links) > PAPER_BATCH and not args.list else ""))
            if args.list:
                print("\n".join(f"  {u}   {t}" for u, t in links))
            if args.list or not links:
                return 0 if links else 1
            return _fetch_papers([u for u, _ in links[:PAPER_BATCH]], pause=1, to=to)
        return _fetch_papers(args.file, to=to)
    if args.action == "add":
        if len(args.file) != 1:
            raise UsageError("bank add <file>")
        args.file = args.file[0]
        try:
            new = core.read_json(Path(args.file))
        except (OSError, ValueError) as e:
            print(f"✗ can't read JSON: {e}")
            return 1
        name = re.sub(r"[^A-Za-z0-9_-]+", "-", Path(args.file).stem)
        dest = core.DATA / "bank" / f"{name}.json"
        if dest.exists():
            if not args.replace:
                print(f"✗ bank/{dest.name} exists; use another file name, or --replace")
                return 1
            mine = core.read_json(dest)
            gone = {x["id"] for key in ("questions", "drills") for x in mine.get(key) or []}
            old = {key: [x for x in old[key] if x["id"] not in gone] for key in old}
        concepts = {k["id"] for k in cur["concepts"]} if isinstance(cur, dict) and not labplan.check_curriculum(cur)[0] else None
        errs, warns = labexam.check_bank(new, old, concepts)
        for w in warns:
            print(f"  warning: {w}")
        if errs:
            print("\n".join(f"  ERROR: {e}" for e in errs[:40]) + (f"\n  … and {len(errs) - 40} more" if len(errs) > 40 else ""))
            print("✗ nothing was added")
            return 1
        dest.parent.mkdir(exist_ok=True)
        core.write_json_atomic(dest, new)
        print(f"✓ added {len(new.get('questions') or [])} question(s) and {len(new.get('drills') or [])} drill(s) -> {dest}")
        return 0
    past = [q for q in old["questions"] if q["source"]["kind"] == "past"]
    print(f"{len(old['questions'])} questions ({len(past)} from real papers, {sum(1 for q in old['questions'] if q.get('hold'))} held back for tests), {len(old['drills'])} drills")
    for k in (cur or {}).get("concepts") or []:
        mine = [q for q in old["questions"] if q["concepts"][0] == k["id"]]
        if mine or k.get("weight"):
            print(f"  {k['id']:<28} weight {k.get('weight', 0):>4}   " + "  ".join(f"level {n}: {sum(1 for q in mine if q['level'] == n)}" for n in labexam.LEVELS))
    return 0


def cmd_tree(args) -> int:
    """The skill tree's shape, and what is worth a second look. Facts only: the tutor judges."""
    _need_course()
    cur = labplan.load_curriculum()
    errs, _ = labplan.check_curriculum(cur)
    if errs:
        print("\n".join(f"  ERROR: {e}" for e in errs))
        return 1
    if args.apply:
        try:
            change = json.loads(Path(args.apply).read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            raise UsageError(f"can't read {args.apply}: {e}")
        new, errs, n = labtree.apply(cur, change, {c for q in labexam.load_bank()["questions"] for c in q["concepts"]})
        errs = errs or labplan.check_curriculum(new)[0]
        files = {f: core.read_json(f) for f in labexam.bank_files()}
        bad, touched, settled = ([], [], 0) if errs else labtree.settle(change, files)
        errs = errs or bad
        if errs:
            print("\n".join(f"  ERROR: {e}" for e in errs) + "\nNothing was changed.")
            return 1
        if cur.get("status") == "approved" and not args.because:
            raise UsageError('say why: --because "Q12 and Q30 need it" (what a skill is stays; where it sits may change, with a reason)')
        core.write_json_atomic(core.CURRICULUM, new)
        for f in touched:
            core.write_json_atomic(f, files[f])
        labplan.journal("note", f"tree: {', '.join(f'{v} {k}' for k, v in n.items() if v)}. {args.because or 'first draft'}")
        print(f"{len(cur['concepts'])} → {len(new['concepts'])} skills: " + ", ".join(f"{v} {k}" for k, v in n.items() if v) + (f"; {settled} missing steps settled in the bank" if settled else ""))
        return 0
    if args.weigh:
        new, said = labtree.weigh(cur, labexam.load_bank())
        if new:
            core.write_json_atomic(core.CURRICULUM, new)
        print(said)
        return 0 if new else 1
    r = labtree.look(cur)
    if args.json:
        print(json.dumps(r, indent=2, ensure_ascii=False))
        return 0
    print(f"{r['skills']} skills, longest path {r['longest_path']}. " + ", ".join(f"{t}: {n}" for t, n in r["tracks"].items()))
    if r["real_questions"]:
        print(f"{r['covered']} of {r['real_questions']} real questions are fully covered by the tree")
    print("Most others stand on: " + ", ".join(f"{i} ({n})" for i, n in r["holds_up_most"] if n))
    for name, found in r["look_at"].items():
        print(f"\n{name} ({len(found)}):")
        print("\n".join("  " + (" · ".join(map(str, f)) if isinstance(f, list) else f) for f in found[:15]) + (f"\n  … {len(found) - 15} more (--json)" if len(found) > 15 else ""))
    return 0


def cmd_exam(args) -> int:
    """How ready they are: what each skill is worth, how they do on real questions, and what to gain."""
    _need_course()
    exam, cur = labexam.load_exam(), labplan.load_curriculum()
    tracks = {t.get("id") for t in cur.get("tracks") or []} if isinstance(cur, dict) else None
    errs, warns = labexam.check_exam(exam, tracks)
    for x in errs:
        print(f"  ERROR: {x}")
    for x in warns:
        print(f"  warning: {x}")
    if errs:
        return 1
    r = labexam.report(exam, cur, core.read_events(), None, core.load_raw_modules(), core.load_state())
    if args.json:
        print(json.dumps(r, indent=2, ensure_ascii=False))
        return 0
    print(f"{r['exam']}: {r['goal']}\n\nMost marks to gain:")
    print("\n".join(f"  {s['id']:<28} {s['to_gain']:>5}  {s['why']}" for s in r["most_to_gain"]) or "  (give concepts a `weight` in the curriculum)")
    c = r["coverage"]
    print(f"\nCan try now: {c['open_now']} of {c['questions']} questions. To open more:")
    print("\n".join(f"  {s['id']:<28} opens {s['opens_alone']}, needed by {s['needed_by']}   ({s['why']})" for s in c["opens_most"]) or "  nothing: every question is open")
    if r["no_questions"]:
        print(f"\nSkills no question in the bank needs yet: {', '.join(r['no_questions'])}")
    for t in r["tests"]:
        print(f"\n{(t['ts'] or '')[:10]} {t['name']}: {t['score']} of {t['max']}, {t['wrong']} wrong (cost {t['lost_to_wrong']}), {t['skipped']} skipped")
    return 0


def cmd_journal(args) -> int:
    _need_course()
    try:
        line = labplan.journal(args.action, " ".join(args.text))
    except ValueError as e:
        raise UsageError(str(e))
    print("✓ " + line.strip())
    return 0


# ---------------------------------------------------------------- parser

def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="labctl", description="StudyLab control for tutor harnesses")
    ap.add_argument("--course", help="course name (default: STUDYLAB_COURSE or $STUDYLAB_HOME/current)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("init", help="create a course and make it active")
    s.add_argument("name")
    s.add_argument("--title")
    s.add_argument("--subject")
    s.add_argument("--pack", action="append", help="install a pack right away (repeatable)")
    s.add_argument("--trust", action="store_true", help="allow packs from outside this repo")
    s.set_defaults(fn=cmd_init)
    sub.add_parser("courses", help="list courses (* = active)").set_defaults(fn=cmd_courses)
    s = sub.add_parser("use", help="make a course active")
    s.add_argument("name")
    s.set_defaults(fn=cmd_use)
    s = sub.add_parser("open", help="make sure the app is running for a course, and print its URL")
    s.add_argument("name", nargs="?", help="switch to this course first (default: the active one)")
    s.add_argument("--browser", action="store_true", help="also open it in the learner's browser")
    s.add_argument("--restart", action="store_true", help="restart it (after updating StudyLab)")
    s.set_defaults(fn=cmd_open)

    for name, fn, hlp in (("next", cmd_next, "the next tutor step and its playbook"),
                          ("status", cmd_status, "snapshot of the course")):
        s = sub.add_parser(name, help=hlp)
        s.add_argument("--json", action="store_true")
        s.set_defaults(fn=fn)
    s = sub.add_parser("brief", help="start of every session: target, learner, notes, decisions, what happened, flags")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_brief)
    sub.add_parser("check", help="validate profile.json and curriculum.json").set_defaults(fn=cmd_check)

    v = sub.add_parser("validate", help="schema check + run template (must fail) and solution (must pass)")
    v.add_argument("files", nargs="*")
    v.add_argument("--all", action="store_true", help="validate every lesson in the course")
    v.add_argument("--strict", action="store_true", help="require a solution for every challenge")
    v.add_argument("--no-run", action="store_true", help="schema checks only; skip running code")
    v.set_defaults(fn=cmd_validate)
    s = sub.add_parser("push", help="validate (solution required) then add to the course")
    s.add_argument("file")
    s.add_argument("--replace", action="store_true", help="overwrite a lesson with the same id (progress is kept)")
    s.set_defaults(fn=cmd_push)
    s.add_argument("--because", metavar="REASON", help="push although a rule is broken, and note why")
    s = sub.add_parser("picture", help="keep a picture for a lesson, from a link or a file (teacher/more/pictures.md)")
    s.add_argument("src", help="https link to the picture itself, or a file")
    s.add_argument("--shows", required=True, help="what it shows, in words")
    s.add_argument("--credit", required=True, help="who made it and its licence, like \"Map: A. Name, CC BY 4.0\"; or \"Drawn for this lesson\"")
    s.set_defaults(fn=cmd_picture)

    s = sub.add_parser("edit", help="open a lesson of this course as a Markdown file, to fix it or write its next parts")
    s.add_argument("lesson_id")
    s.set_defaults(fn=cmd_edit)
    s = sub.add_parser("parts", help="fill in planned parts of a lesson, or add/remove parts")
    s.add_argument("lesson_id")
    s.add_argument("file", help='{"parts": [...], "remove": ["<part id>"], "synthesis": {...}}, each optional')
    s.add_argument("--because", metavar="REASON", help="push although a rule is broken, and note why")
    s.set_defaults(fn=cmd_parts)
    sub.add_parser("inbox", help="every lesson and its progress").set_defaults(fn=cmd_inbox)

    pk = sub.add_parser("pack", help="list or install lesson packs")
    psub = pk.add_subparsers(dest="pack_cmd", required=True)
    psub.add_parser("list", help="packs shipped in packs/").set_defaults(fn=cmd_pack_list)
    s = psub.add_parser("install", help="validate every lesson, then copy them into the course")
    s.add_argument("dir")
    s.add_argument("--force", action="store_true", help="replace lessons that already exist")
    s.add_argument("--trust", action="store_true", help="allow a pack from outside this repo (its code runs here)")
    s.set_defaults(fn=cmd_pack_install)

    r = sub.add_parser("report", help="markdown summary of activity, mastery and pace")
    r.add_argument("--since", default="all", help="all | ISO timestamp or date | 24h | 7d (default: all)")
    r.set_defaults(fn=cmd_report)
    s = sub.add_parser("mastery", help="facts per concept, recent units, and flags")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_mastery)
    s = sub.add_parser("mistakes", help="wrong answers and failing code runs by concept, since the last adapt")
    s.add_argument("--all", action="store_true", help="all time, not just since the last adapt")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_mistakes)
    sub.add_parser("words", help="the words taught so far, and where they were used again").set_defaults(fn=cmd_words)
    s = sub.add_parser("outbox", help="unread learner messages; --done marks them handled")
    s.add_argument("--done", action="append", metavar="FILE")
    s.add_argument("--done-all", action="store_true")
    s.set_defaults(fn=cmd_outbox)
    s = sub.add_parser("assess", help="record what a chat check of understanding showed (a note per concept)")
    s.add_argument("concepts", nargs="+")
    s.add_argument("--note", required=True, help="what they showed, and what was missing")
    s.add_argument("--by", default="tutor", choices=("tutor", "examiner"))
    s.set_defaults(fn=cmd_assess)
    s = sub.add_parser("concept", help="set curriculum concept status, e.g. concept py.input --status mastered")
    s.add_argument("concepts", nargs="+", metavar="concept")
    s.add_argument("--status", required=True, choices=labplan.CONCEPT_STATUSES)
    s.set_defaults(fn=cmd_concept)
    s = sub.add_parser("bank", help="exam questions and drills: `bank` shows them, `bank add <file>` checks and adds, `bank fetch <link>...` saves papers")
    s.add_argument("action", nargs="?", choices=("show", "add", "fetch"), default="show")
    s.add_argument("file", nargs="*")
    s.add_argument("--every", action="store_true", help="fetch: every PDF linked from the page")
    s.add_argument("--list", action="store_true", help="fetch: only list the papers a page links to")
    s.add_argument("--book", action="store_true", help="fetch: a book to teach from; it goes in books/ instead of papers/ (teacher/more/books.md)")
    s.add_argument("--link", help="fetch <file>: where a paper the learner downloaded came from")
    s.add_argument("--match", help="with --every or --list: only links whose address or text matches this")
    s.add_argument("--replace", action="store_true")
    s.set_defaults(fn=cmd_bank)
    s = sub.add_parser("tree", help="the skill tree's shape, and what is worth a second look; --apply changes it")
    s.add_argument("--because", help="with --apply: why, for the journal")
    s.add_argument("--weigh", action="store_true", help="set every weight by counting the past questions in the bank")
    s.add_argument("--apply", metavar="FILE", help="apply a file of changes: add, change, remove, split (teacher/03-plan.md)")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_tree)
    s = sub.add_parser("exam", help="check plan/exam.json and show which skills have the most marks to gain")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_exam)
    s = sub.add_parser("journal", help="record a tutor decision and why")
    s.add_argument("action", choices=labplan.JOURNAL_ACTIONS)
    s.add_argument("text", nargs="+")
    s.set_defaults(fn=cmd_journal)
    return ap


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    if args.course:
        core.configure(core.courses_dir() / args.course)
    try:
        return args.fn(args)
    except UsageError as e:
        print(f"labctl: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

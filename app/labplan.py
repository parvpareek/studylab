"""StudyLab tutor layer: learner profile, target, curriculum, facts about learning, and the next step.

Everything a tutor needs to resume lives in the course folder, so any harness (or a fresh session
of the same one) can pick up where the last one stopped:

    plan/target.md         what they want, how deep -> target_status()
    learner/profile.json   who the learner is      -> check_profile()
    plan/curriculum.json   what to learn, in order -> check_curriculum()
    plan/journal.md        why past decisions were made
    events.ndjson          what actually happened  -> concept_mastery(), recent_units(), attention_flags()

The code keeps facts; the tutor judges (teacher/05-adapt.md). next_step() says which playbook in teacher/ to
run now, and brief() gathers what a session starts from. Stdlib only.
"""
from __future__ import annotations

import json
import os
import re
from datetime import date, datetime, timedelta, timezone
from statistics import median

import labcore as core
import labexam

SCHEMA_VERSION = 1
DEPTHS = ("L0", "L1", "L2", "L3")
DEPTH_NAMES = {"L0": "use it", "L1": "how it works", "L2": "why it's built this way", "L3": "build it"}
LEVELS = ("none", "some", "rusty", "working", "strong")  # rusty: learned it once, mostly forgot
PACES = ("slow", "normal", "fast")
CONCEPT_STATUSES = ("todo", "active", "mastered", "tested_out", "skipped")
HARD_RUNS = 4            # an exercise that took this many runs was hard
RECENT_EXERCISES = 6
MAX_WORDS = 8            # new terms one lesson can introduce without becoming a word list
DONE_STATUSES = ("mastered", "tested_out", "skipped")
CONCEPT_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$")
JOURNAL_ACTIONS = ("onboard", "diagnose", "plan", "author", "adapt", "answer", "note", "tree", "research", "update", "workshop")
MAX_STEPS = 8        # more small moves than this is more than one skill
PLAYBOOKS = {
    "init": "AGENTS.md (First run)",
    "onboard": "teacher/01-onboard.md",
    "diagnose": "teacher/02-diagnose.md",
    "research": "teacher/09-exam.md",
    "plan": "teacher/03-plan.md",
    "break_down": "teacher/roles/tree-splitter.md",
    "author": "teacher/04-author.md",
    "workshop": "teacher/06-workshop.md",
    "adapt": "teacher/05-adapt.md",
    "answer": "teacher/07-answer.md",
    "update": "teacher/update.md",
    "wait": "teacher/00-loop.md",
    "complete": "teacher/05-adapt.md",
}


# ---------------------------------------------------------------- files

def _read(path):
    if path is None or not path.exists():
        return None
    try:
        return core.read_json(path)
    except Exception as e:  # reported by the checks
        return {"__error__": str(e)}


def load_profile():
    return _read(core.PROFILE)


def load_curriculum():
    return _read(core.CURRICULUM)


# ---------------------------------------------------------------- checks

def _str(v) -> bool:
    return isinstance(v, str) and v.strip() != ""


def _num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def check_profile(p) -> tuple[list, list]:
    """(errors, warnings) for learner/profile.json. See teacher/templates/profile.json."""
    errs, warns = [], []
    if p is None:
        return ["learner/profile.json does not exist (run the onboarding playbook)"], warns
    if not isinstance(p, dict):
        return ["profile must be a JSON object"], warns
    if "__error__" in p:
        return [f"profile is not valid JSON: {p['__error__']}"], warns
    if p.get("status") not in ("draft", "complete"):
        errs.append("status must be 'draft' or 'complete'")
    if not _str(p.get("subject")):
        errs.append("missing 'subject'")
    goals = p.get("goals")
    if not (isinstance(goals, list) and goals and all(_str(g) for g in goals)):
        errs.append("goals must be a non-empty list of strings")
    if not _str(p.get("why")):
        warns.append("no 'why': the reason behind the goal shapes examples and projects")
    bg = p.get("background")
    if not (isinstance(bg, dict) and bg.get("level") in LEVELS):
        errs.append(f"background.level must be one of {LEVELS}")
    if p.get("pace") not in PACES:
        errs.append(f"pace must be one of {PACES}")
    dl = p.get("deadline")
    if dl not in (None, ""):
        try:
            date.fromisoformat(str(dl))
        except ValueError:
            errs.append("deadline must be YYYY-MM-DD (or null)")
    if "used_for" in p and not isinstance(p["used_for"], str):
        errs.append("used_for must be text: where they'll use this, and what the real thing looks like there")
    if not _str(p.get("used_for")):
        warns.append("no 'used_for': where they'll really use this (an exam answer, their project, a decision at work). Workshops are shaped like it")
    if "news" in p and not isinstance(p["news"], str):
        errs.append("news must be text: what kind of news they need, like \"polity and economy, for UPSC\"")
    if "keep_ready" in p and not isinstance(p["keep_ready"], bool):
        errs.append("keep_ready must be true or false: may the tutor look in by itself on a schedule?")
    if "skip_diagnostic" in p and not isinstance(p["skip_diagnostic"], bool):
        errs.append("skip_diagnostic must be true or false")
    return errs, warns


def is_mix(k) -> bool:
    """A workshop's place in the tree: it stands on the skills it mixes, so it comes up once they've been taught."""
    return isinstance(k, dict) and k.get("kind") == "workshop"


def check_curriculum(c) -> tuple[list, list]:
    """(errors, warnings) for plan/curriculum.json. See teacher/templates/curriculum.json."""
    errs, warns = [], []
    if c is None:
        return ["plan/curriculum.json does not exist (run the planning playbook)"], warns
    if not isinstance(c, dict):
        return ["curriculum must be a JSON object"], warns
    if "__error__" in c:
        return [f"curriculum is not valid JSON: {c['__error__']}"], warns
    if c.get("status") not in ("draft", "approved"):
        errs.append("status must be 'draft' or 'approved'")
    if not _str(c.get("goal")):
        errs.append("missing 'goal'")
    tracks = c.get("tracks")
    track_ids = set()
    if not (isinstance(tracks, list) and tracks):
        errs.append("tracks must be a non-empty list")
    else:
        for i, t in enumerate(tracks):
            if not (isinstance(t, dict) and isinstance(t.get("id"), str) and core.ID_RE.match(t["id"]) and _str(t.get("name"))):
                errs.append(f"tracks[{i}] needs an 'id' (letters, digits, - or _) and a 'name'")
                continue
            if t["id"] in track_ids:
                errs.append(f"tracks[{i}]: duplicate track id {t['id']!r}")
            track_ids.add(t["id"])
            if "color" in t and not (isinstance(t["color"], str) and core.COLOR_RE.match(t["color"])):
                errs.append(f"tracks[{i}].color must be a hex color like #a78bfa")
            if "depth" in t and not isinstance(t["depth"], str):
                errs.append(f"tracks[{i}].depth must be text: the depth the learner chose for this area, in plain words")
    concepts = c.get("concepts")
    if not (isinstance(concepts, list) and concepts):
        errs.append("concepts must be a non-empty list")
        return errs, warns
    seen: set = set()
    for i, k in enumerate(concepts):
        where = f"concepts[{i}]"
        if not isinstance(k, dict):
            errs.append(f"{where} must be an object")
            continue
        cid = k.get("id")
        if not (isinstance(cid, str) and CONCEPT_ID_RE.match(cid)):
            errs.append(f"{where}: id must match {CONCEPT_ID_RE.pattern}, got {cid!r}")
            continue
        where = f"concepts[{i}] ({cid})"
        if cid in seen:
            errs.append(f"{where}: duplicate concept id")
        if not _str(k.get("title")):
            errs.append(f"{where}: missing title")
        if track_ids and k.get("track") not in track_ids:
            errs.append(f"{where}: track {k.get('track')!r} is not in tracks")
        for key in ("depth", "depth_note"):
            if key in k and not isinstance(k[key], str):
                errs.append(f"{where}: {key} must be text (plain words)")
        if k.get("status") not in CONCEPT_STATUSES:
            errs.append(f"{where}: status must be one of {CONCEPT_STATUSES}")
        if "weight" in k and not (_num(k["weight"]) and 0 <= k["weight"] <= 100):
            errs.append(f"{where}: weight must be 0-100: about how much of the exam's marks need it")
        if "can" in k and not _str(k["can"]):
            errs.append(f"{where}: can must be one sentence: what they can write alone when it's learned")
        if not (isinstance(k.get("words", []), list) and all(_str(w) for w in k.get("words", []))):
            errs.append(f"{where}: words must be a list of the terms this lesson introduces")
        if "read" in k and not _str(k["read"]):
            errs.append(f"{where}: read must be text: the book in books/ and the pages to teach this from")
        steps = k.get("steps", [])
        if not (isinstance(steps, list) and all(_str(s) for s in steps)):
            errs.append(f"{where}: steps must be a list of short lines: the small moves inside this skill, in order")
        elif len(steps) > MAX_STEPS:
            errs.append(f"{where}: {len(steps)} steps (at most {MAX_STEPS}): that is more than one skill, so split it (teacher/roles/tree-splitter.md)")
        if len(k.get("words", []) if isinstance(k.get("words", []), list) else []) > MAX_WORDS:
            warns.append(f"{where}: {len(k['words'])} new words in one lesson (at most {MAX_WORDS}); move some to where they're first needed")
        pre = k.get("prereqs", [])
        if not (isinstance(pre, list) and all(isinstance(x, str) for x in pre)):
            errs.append(f"{where}: prereqs must be a list of concept ids")
        else:
            later = [x for x in pre if x not in seen]
            if later:
                errs.append(f"{where}: prereqs {later} must be listed earlier in concepts (order = teaching order)")
        if k.get("kind", "skill") not in ("skill", "workshop"):
            errs.append(f"{where}: kind must be 'skill' (or left out) or 'workshop'")
        if is_mix(k) and not (_str(k.get("can")) and isinstance(pre, list) and len(pre) >= 2):
            errs.append(f"{where}: a workshop needs 'can' (what they'll have made) and two or more prereqs: the skills it mixes")
        mods = k.get("modules", [])
        if not (isinstance(mods, list) and all(isinstance(x, str) for x in mods)):
            errs.append(f"{where}: modules must be a list of lesson ids")
        seen.add(cid)
    vague = [k["id"] for k in concepts if isinstance(k, dict) and k.get("id") in seen and k.get("status") == "todo" and not k.get("can")]
    if vague:
        warns.append(f"no 'can' (what they can write alone when it's learned) for: {', '.join(vague[:5])}{' …' if len(vague) > 5 else ''}")
    if c.get("status") == "approved" and not _str(c.get("approved_at")):
        warns.append("status is approved but approved_at is empty")
    return errs, warns


def concept_depth(concept: dict, profile: dict | None = None, cur: dict | None = None) -> str:
    """How deep to teach a concept, in plain words: its own depth_note/depth, else its track's (area's) depth."""
    own = concept.get("depth_note") or concept.get("depth")
    if own:
        return own
    for t in (cur or {}).get("tracks") or []:
        if isinstance(t, dict) and t.get("id") == concept.get("track") and t.get("depth"):
            return t["depth"]
    return ""


def next_concepts(cur: dict, limit: int = 3) -> list:
    """Concepts to teach next: in curriculum order, not done and not being taught, every prerequisite done or
    being taught. Moving on while a concept is still 'getting there' is normal: later lessons reuse it (layering).
    The tutor holds back when a prerequisite isn't landing (teacher/04-author.md §1)."""
    concepts = [k for k in (cur or {}).get("concepts") or [] if isinstance(k, dict)]
    status = {k.get("id"): k.get("status") for k in concepts}
    out = []
    for k in concepts:
        if k.get("status") in DONE_STATUSES or k.get("status") == "active":
            continue
        if all(status.get(p) in DONE_STATUSES + ("active",) for p in k.get("prereqs") or []):
            out.append(k)
        if len(out) >= limit:
            break
    return out


# ---------------------------------------------------------------- evidence

def _concept_index(mods: list) -> tuple[dict, dict]:
    """question id -> concepts and challenge id -> concepts (own tags, else part's, else lesson's)."""
    qmap, cmap = {}, {}
    for m in mods:
        top = m.get("concepts") if isinstance(m.get("concepts"), list) else []
        parts = {p.get("id"): p for p in (m.get("parts") or []) if isinstance(p, dict)} if core.is_parts_module(m) else {}

        def tags(item, ukey):
            own = item.get("concepts") if isinstance(item.get("concepts"), list) else None
            part = parts.get(ukey) or {}
            return own or (part.get("concepts") if isinstance(part.get("concepts"), list) else None) or top

        for _, _, ukey, q in core.iter_questions(m):
            if isinstance(q, dict) and q.get("id"):
                qmap[q["id"]] = tags(q, ukey)
        for _, _, ukey, c in core.iter_challenges(m):
            if isinstance(c, dict) and c.get("id"):
                cmap[c["id"]] = tags(c, ukey)
    qmap.update({q["id"]: q["concepts"] for q in labexam.load_bank()["questions"] if isinstance(q.get("concepts"), list)})
    return qmap, cmap


RECENT_ANSWERS = 6      # status looks at the latest answers, so recovery counts
RECENT_DAYS = 14        # lapses and slow code older than this no longer mark a concept shaky


def lesson_concepts(m: dict) -> list:
    """Every concept id a lesson is tagged with, in order of first appearance."""
    qmap, cmap = _concept_index([m])
    ids = list(m.get("concepts") or [])
    for p in (m.get("parts") or []) if core.is_parts_module(m) else []:
        ids += p.get("concepts") or []
    for tags in list(qmap.values()) + list(cmap.values()):
        ids += tags or []
    return list(dict.fromkeys(i for i in ids if isinstance(i, str)))


def set_concepts(ids: list, status: str | None = None, lesson_id: str | None = None,
                 only_if: tuple = ()) -> list:
    """Update curriculum concepts in place: set status (optionally only from statuses in only_if) and/or add a
    lesson id to their modules. Returns the ids changed; unknown ids are ignored."""
    cur = load_curriculum()
    if not isinstance(cur, dict):
        return []
    changed = []
    for k in cur.get("concepts") or []:
        if not isinstance(k, dict) or k.get("id") not in ids:
            continue
        before = (k.get("status"), list(k.get("modules") or []))
        if status and (not only_if or k.get("status") in only_if):
            k["status"] = status
        if lesson_id and lesson_id not in (k.get("modules") or []):
            k["modules"] = list(k.get("modules") or []) + [lesson_id]
        if (k.get("status"), k.get("modules")) != before:
            changed.append(k["id"])
    if changed:
        tmp = core.CURRICULUM.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(cur, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        os.replace(tmp, core.CURRICULUM)
    return changed


def _days_ago_iso(days: int) -> str:
    t = datetime.now(timezone.utc) - timedelta(days=days)
    return t.isoformat(timespec="seconds").replace("+00:00", "Z")


def concept_mastery(mods: list | None = None, events: list | None = None) -> dict:
    """Facts per concept, from questions and challenges tagged with it: first-try answers, the latest answers,
    review answers and recent misses, code runs and chat-check notes. No verdicts:
    the tutor judges what they mean (teacher/05-adapt.md).
    """
    mods = core.load_raw_modules() if mods is None else mods
    events = core.read_events() if events is None else events
    qmap, cmap = _concept_index(mods)
    cutoff = _days_ago_iso(RECENT_DAYS)
    stats: dict = {}

    def row(cid):
        return stats.setdefault(cid, {"first_try": 0, "first_ok": 0, "answers": 0, "correct": 0, "recent": [],
                                      "review_ok": 0, "lapses": 0, "challenges": {},
                                      "seconds": [], "drills": {}, "checks": []})

    seen_q: set = set()
    for e in events:
        t, ts = e.get("type"), e.get("ts") or ""
        if t == "answer" and e.get("question_id") in qmap:
            qid, ok = e["question_id"], bool(e.get("correct"))
            for cid in qmap[qid]:
                r = row(cid)
                r["answers"] += 1
                r["correct"] += ok
                r["recent"] = (r["recent"] + [ok])[-RECENT_ANSWERS:]
                if ok and isinstance(e.get("seconds"), (int, float)):          # how long the right ones took, oldest first
                    r["seconds"] = (r["seconds"] + [round(e["seconds"])])[-RECENT_ANSWERS:]
                if qid not in seen_q and e.get("mode") == "module":
                    r["first_try"] += 1
                    r["first_ok"] += ok
                if e.get("mode") == "review":
                    r["review_ok"] += ok
                    r["lapses"] += (not ok) and ts >= cutoff
            if e.get("mode") == "module":
                seen_q.add(qid)
        elif t == "code_run" and e.get("challenge_id") in cmap:
            for cid in cmap[e["challenge_id"]]:
                ch = row(cid)["challenges"].setdefault(e["challenge_id"], {"runs": 0, "passed_on": None, "last": "", "hints": False})
                ch["last"] = ts
                if e.get("mode") == "review":        # written again from an empty box, days later
                    ch["again"] = ch.get("again", 0) + 1
                    if e.get("passed"):
                        ch["solid"], ch["again"] = ch["again"] <= 2, 0
                    if ch["passed_on"]:
                        continue
                ch["runs"] += 1
                if e.get("passed") and ch["passed_on"] is None:
                    ch["passed_on"] = ch["runs"]
        elif t == "hint_opened" and e.get("challenge_id") in cmap:
            for cid in cmap[e["challenge_id"]]:
                row(cid)["challenges"].setdefault(e["challenge_id"], {"runs": 0, "passed_on": None, "last": "", "hints": False})["hints"] = True
        elif t == "set_aside" and e.get("challenge_id") in cmap:
            for cid in cmap[e["challenge_id"]]:
                row(cid)["challenges"].setdefault(e["challenge_id"], {"runs": 0, "passed_on": None, "last": ts, "hints": False})["aside"] = True
        elif t == "drill_finished" and e.get("concept"):         # the latest round of each: its goal in seconds is the standard
            row(e["concept"])["drills"][e.get("drill_id")] = {
                "seconds": round(e["median_ms"] / 1000, 1) if e.get("median_ms") else None, "goal": (e.get("target_ms") or 0) / 1000, "right": f"{e.get('right')}/{e.get('total')}",
                "automatic": bool(e.get("automatic")), "stuck": bool(e.get("stuck")), "hard": e.get("hard") or []}
        elif t == "understanding_checked":
            for cid in e.get("concepts") or []:
                row(cid)["checks"].append(e.get("note") or e.get("level") or "")
    return stats


_OLD_FEEDBACK = {"harder": "too_easy", "easier": "too_hard"}   # pre-"feel" difficulty buttons


def _unit_first_try(events: list) -> list:
    """[(finished_ts, lesson_id, part_id, first_try_acc, runs_max, feel)] per finished part/lesson, oldest first.
    feel is the learner's latest too_easy | just_right | too_fast | too_hard rating for that unit, or None."""
    first: dict = {}
    seen: set = set()
    runs: dict = {}
    feel: dict = {}
    for e in events:
        if e.get("type") == "answer" and e.get("mode") == "module" and e.get("question_id") not in seen:
            seen.add(e["question_id"])
            key = (e.get("lesson_id"), e.get("part_id"))
            ok, n = first.get(key, (0, 0))
            first[key] = (ok + (1 if e.get("correct") else 0), n + 1)
        elif e.get("type") == "code_run" and e.get("mode") != "review":
            key = (e.get("lesson_id"), e.get("part_id"))
            runs.setdefault(key, {}).setdefault(e.get("challenge_id"), 0)
            runs[key][e.get("challenge_id")] += 1
        elif e.get("type") == "feel" and e.get("rating") in core.FEEL_RATINGS:
            feel[(e.get("lesson_id"), e.get("part_id"))] = e["rating"]
        elif e.get("type") == "feedback" and e.get("signal") in _OLD_FEEDBACK:
            feel[(e.get("lesson_id"), None)] = _OLD_FEEDBACK[e["signal"]]
    out = []
    synth_done = {e.get("lesson_id") for e in events if e.get("type") == "synthesis_finished"}
    for e in events:
        if e.get("type") == "part_finished":
            key = (e.get("lesson_id"), e.get("part_id"))
        elif e.get("type") == "synthesis_finished":
            key = (e.get("lesson_id"), None)
        elif e.get("type") == "lesson_finished" and e.get("lesson_id") not in synth_done:
            key = (e.get("lesson_id"), None)
        else:
            continue
        ok, n = first.get(key, (0, 0))
        out.append((e.get("ts"), key[0], key[1], ok / n if n else None,
                    max((runs.get(key) or {0: 0}).values()), feel.get(key)))
    return out


def recent_units(events: list | None = None, n: int = 5) -> list:
    """The last n finished units (part / synthesis / flat lesson) with first-try accuracy, most code runs on one
    challenge, and how it felt. Facts for the tutor's pace judgment."""
    events = core.read_events() if events is None else events
    return [{"lesson_id": u[1], "part_id": u[2], "first_try": None if u[3] is None else round(u[3], 2),
             "max_runs": u[4], "felt": u[5]} for u in _unit_first_try(events)[-n:]]


def words_met(mods: list | None = None) -> list:
    """Every word a part introduces (`words`), with the later parts whose text or questions use it again."""
    units = [(u, " ".join([u.get("brief") or ""] + [str(q.get("prompt", "")) + " " + " ".join(map(str, q.get("options") or []))
                                                    for q in u.get("quiz") or []] + [str(c.get("prompt", "")) for c in u.get("challenges") or []]))
             for m in sorted(core.load_raw_modules() if mods is None else mods,
                             key=lambda m: str((m.get("source") or {}).get("created_at") or ""))   # in the order they were taught
             for _, _, u in core.units_of(m)]
    out, met = [], {}
    for i, (u, _) in enumerate(units):
        for w in u.get("words") or []:
            old = met.get(w["word"].lower())
            if old:                                  # taught again, deeper: what's still left out is now the new one's
                old.update(deeper_in=u.get("id"), later=w.get("later"), later_in=w.get("later_in"))
                continue
            again = [str(v.get("id") or "synthesis") for v, text in units[i + 1:] if re.search(rf"\b{re.escape(w['word'])}", text, re.I)]
            row = met[w["word"].lower()] = {"word": w["word"], "means": w["means"], "part": u.get("id"), "used_again": again,
                                            "later": w.get("later"), "later_in": w.get("later_in")}
            out.append(row)
    return out


def shaky_under(concept: dict, cur, mastery: dict) -> list:
    """What this concept stands on that isn't solid yet: [{concept, why}]. Looks at the latest exercises only, so good new work clears it."""
    by_id = {k["id"]: k for k in (cur or {}).get("concepts") or [] if isinstance(k, dict) and k.get("id")}
    under, todo = [], list(concept.get("prereqs") or [])
    while todo:
        cid = todo.pop(0)
        if cid not in under:
            under.append(cid)
            todo += (by_id.get(cid) or {}).get("prereqs") or []
    out = []
    for cid in under:
        r = mastery.get(cid)
        if not r:
            continue
        last = sorted(((i, c) for i, c in r["challenges"].items() if c["last"]), key=lambda x: x[1]["last"])[-RECENT_EXERCISES:]
        hard = [i for i, c in last if not c.get("solid") and (c.get("aside") or (c["passed_on"] or c["runs"]) >= HARD_RUNS)]
        wrong = len(r["recent"]) - sum(r["recent"])
        stuck = next(((i, d) for i, d in r["drills"].items() if d["stuck"]), None)
        if stuck:
            i, d = stuck
            out.append({"concept": cid, "why": f"stuck on the drill {i}: {d['seconds'] or '?'} seconds each, goal {d['goal']:g}, {d['right']} right. Hardest: {', '.join(d['hard'][:5]) or '-'}"})
        elif len(hard) >= 2:
            out.append({"concept": cid, "why": f"{len(hard)} of the last {len(last)} exercises took {HARD_RUNS}+ runs: {', '.join(hard)}"})
        elif wrong >= 3:
            out.append({"concept": cid, "why": f"{wrong} of the last {len(r['recent'])} answers wrong"})
    return out


def revisit(upcoming: list, cur, mods: list, events: list) -> dict | None:
    """The learned skill to teach again before anything new: something coming next stands on it, and it isn't solid.
    The deepest one first, because the others may only be hard because of it. (teacher/principles.md, "The one truth")"""
    mastery, waiting = concept_mastery(mods, events), {}
    for k in upcoming:
        for s in shaky_under(k, cur, mastery):
            waiting.setdefault(s["concept"], {**s, "holds_up": []})["holds_up"].append(k["id"])
    first = next((k for k in learned(cur) if k["id"] in waiting), None)          # curriculum order: foundations come first
    if not first:
        return None
    again = {m.get("id") for m in mods if m.get("role") == "review" and core.is_parts_module(m) and first["id"] in lesson_concepts(m)}
    done = {e.get("lesson_id") for e in events if e.get("type") == "lesson_finished"} & again
    return {"skill": first, "times_before": len(done), **waiting[first["id"]]}


WORKSHOP_EVERY = 3       # finished lessons between two workshops
WORKSHOP_SKILLS = 3      # solid skills before there is something to make with them


def _index_of_workshop(mods: list, events: list) -> int:
    made = {m.get("id") for m in mods if core.is_workshop(m)}
    return _last_index(events, lambda e: (e.get("type") in ("lesson_pushed", "lesson_finished") and e.get("lesson_id") in made)
                       or (e.get("type") == "tutor_note" and e.get("action") == "workshop"))


def workshop_due(mods: list, events: list, cur, state: dict | None = None) -> dict | None:
    """Is it time to make something? After a few finished lessons, with enough solid skills to make it from. Only solid ones are offered:
    in a workshop the one new thing is putting them together."""
    lessons = {m.get("id") for m in mods if (m.get("role") or "lesson") == "lesson"}
    since = list(dict.fromkeys(e.get("lesson_id") for e in events[_index_of_workshop(mods, events) + 1:]
                               if e.get("type") == "lesson_finished" and e.get("lesson_id") in lessons))
    if len(since) < WORKSHOP_EVERY:
        return None
    mix = workshop_mix(mods, events, cur)
    return {"finished_since_last": since, **mix} if len(mix["solid"]) >= WORKSHOP_SKILLS else None


def workshop_mix(mods: list, events: list, cur) -> dict:
    """What a workshop can be made from now: the solid skills (never mixed yet first), the ones that aren't ready, and workshops already in the tree."""
    mastery, known = concept_mastery(mods, events), [k for k in learned(cur) if not is_mix(k)]
    shaky = {k["id"]: s[0]["why"] for k in known if (s := shaky_under({"prereqs": [k["id"]]}, {}, mastery))}
    mixed = {c for m in mods if core.is_workshop(m) for c in lesson_concepts(m)}
    solid = sorted((k for k in known if k["id"] not in shaky), key=lambda k: k["id"] in mixed)
    return {"solid": [{"id": k["id"], "can": k.get("can") or k.get("title"), "mixed_before": k["id"] in mixed} for k in solid],
            "not_ready": shaky,
            "in_the_tree": [{x: k.get(x) for x in ("id", "title", "can", "prereqs")} for k in (cur or {}).get("concepts") or [] if is_mix(k) and k.get("status") == "todo"][:3]}


def workshop_results(mods: list, events: list, since: int = -1) -> list:
    """How the mixing went, for each workshop touched since then. They can combine the skills when the steps they did alone went well;
    a hard step names its skills, and whether each of those is fine by itself."""
    out, mastery = [], None
    for m in mods:
        if not core.is_workshop(m) or not any(e.get("lesson_id") == m["id"] and e.get("type") in ("code_run", "work", "lesson_finished") for e in events[since + 1:]):
            continue
        mastery = concept_mastery([x for x in mods if not core.is_workshop(x)], events) if mastery is None else mastery
        mine, steps = [e for e in events if e.get("lesson_id") == m["id"]], []
        for c in m.get("challenges") or []:
            if c.get("kind") == "own":
                continue
            runs = [e for e in mine if e.get("type") == "code_run" and e.get("challenge_id") == c["id"]]
            work = [e for e in mine if e.get("type") == "work" and e.get("challenge_id") == c["id"]]
            tries = next((i for i, e in enumerate(runs, 1) if e.get("passed")), None)
            steps.append({"c": c, "done": bool(tries or work), "tries": tries or len(runs), "work": work,
                          "help": any(e.get("type") == "hint_opened" and e.get("challenge_id") == c["id"] for e in mine)})
        alone = [s for s in steps if s["c"].get("alone") and s["c"].get("kind") != "text"]
        hard = [s for s in steps if s["tries"] >= HARD_RUNS or (s["help"] and s["c"].get("alone"))]
        weak = {x["concept"] for x in shaky_under({"prereqs": sorted({t for s in hard for t in s["c"].get("concepts") or []})}, {}, mastery)}
        row = {"lesson_id": m["id"], "done": f"{sum(s['done'] for s in steps)} of {len(steps)} steps",
               "alone": {s["c"]["id"]: ("not yet" if not s["done"] else f"{s['tries']} tries" + (", with help" if s["help"] else "")) for s in alone}}
        if alone:
            row["can_combine"] = all(s["done"] and s["tries"] < HARD_RUNS and not s["help"] for s in alone)
        if hard:
            row["hard_steps"] = [{"step": s["c"]["id"], "title": s["c"].get("title"), "tries": s["tries"],
                                  "skills": {t: "also shaky by itself" if t in weak else "fine by itself" for t in s["c"].get("concepts") or []}} for s in hard]
        written = [{"step": s["c"]["id"], "asked": s["c"].get("prompt"), "alone": bool(s["c"].get("alone")), "skills": s["c"].get("concepts") or [], "text": s["work"][-1].get("text"),
                    "seconds": s["work"][-1].get("seconds"), "they_say_it_has": [x for i, x in enumerate(s["c"]["look_for"]) if i in (s["work"][-1].get("ticked") or [])],
                    "they_say_it_lacks": [x for i, x in enumerate(s["c"]["look_for"]) if i not in (s["work"][-1].get("ticked") or [])]}
                   for s in steps if s["work"] and s["work"][-1] in events[since + 1:]]
        out.append({**row, **({"read_and_answer": written} if written else {})})
    return out


TREE_AHEAD = 5           # how far ahead a tree check looks; the rest stays rough


def tree_check(mods: list, events: list, cur) -> dict | None:
    """Due once per finished lesson, until `journal tree` is written: is the plan still the best path? (teacher/05-adapt.md §4)"""
    tests = {m.get("id") for m in mods if m.get("role") == "diagnostic"}
    finished = _last_index(events, lambda e: e.get("type") == "lesson_finished" and e.get("lesson_id") not in tests)
    if finished <= _last_index(events, lambda e: e.get("type") == "tutor_note" and e.get("action") == "tree"):
        return None
    mastery = concept_mastery(mods, events)
    ahead = [k for k in (cur or {}).get("concepts") or [] if isinstance(k, dict) and k.get("status") == "todo"][:TREE_AHEAD]
    return {"after": events[finished].get("lesson_id"), "guide": "teacher/05-adapt.md §4",
            "ahead": [{"id": k.get("id"), "can": k.get("can"), "shaky": [s["concept"] for s in shaky_under(k, cur, mastery)]} for k in ahead]}


HOLDS_AFTER = 7          # days: a skill is proved when a new task on it goes well this long after they last learned or used it
CHECK_LATEST = 14        # days: one old skill alone is reason enough by now


def later_tries(mods: list, events: list) -> dict:
    """Per skill, how new tasks went after a week or more without one: {skill: {"last": when, "held": True, False or None (not tried yet)}}.
    Reviews don't count here: those are questions they have seen before."""
    qmap, cmap = _concept_index(mods)
    out, seen, runs = {}, set(), {}
    for e in events:
        ts, item, ok = e.get("ts") or "", None, False
        if e.get("type") == "answer" and e.get("mode") == "module" and e.get("question_id") in qmap and e["question_id"] not in seen:
            item, ids, ok = e["question_id"], qmap[e["question_id"]], bool(e.get("correct"))
            seen.add(item)
        elif e.get("type") == "code_run" and e.get("mode") != "review" and e.get("challenge_id") in cmap:
            item, ids = e["challenge_id"], cmap[e["challenge_id"]]
            runs[item] = runs.get(item, 0) + 1
            if runs[item] > 2:                               # the first two runs say whether they still have it
                continue
            ok = bool(e.get("passed"))
        if item is None:
            continue
        for cid in ids:
            r = out.setdefault(cid, {"last": ts, "day": None, "tries": {}})
            if (_days_between(r["last"], ts) or 0) >= HOLDS_AFTER:
                r["day"], r["tries"] = ts[:10], {}
            if r["day"] == ts[:10]:
                r["tries"][item] = r["tries"].get(item, False) or ok
            r["last"] = ts
    return {cid: {"last": r["last"], "day": r["day"], "held": sum(r["tries"].values()) * 2 > len(r["tries"]) if r["tries"] else None} for cid, r in out.items()}


def _days_between(a: str, b: str) -> float | None:
    try:
        return (datetime.fromisoformat(b.replace("Z", "+00:00")) - datetime.fromisoformat(a.replace("Z", "+00:00"))).total_seconds() / 86400
    except ValueError:
        return None


def to_prove(mods: list, events: list, cur) -> list:
    """Solid skills nobody has seen them use on something new since: oldest first. Does it still hold, without help?"""
    tries = later_tries(mods, events)
    old = [(r["last"], k) for k in (cur or {}).get("concepts") or [] if isinstance(k, dict) and k.get("status") == "mastered" and not is_mix(k)
           and (r := tries.get(k["id"])) and r["held"] is not True and (_days_since(r["last"]) or 0) >= HOLDS_AFTER]
    return [{**k, "days": int(_days_since(last) or 0)} for last, k in sorted(old, key=lambda x: x[0])]


def did_not_hold(mods: list, events: list, cur, since: int = -1) -> list:
    """Solid skills that failed on a new task after a week, since the last adaptation."""
    tries, day = later_tries(mods, events), (events[since].get("ts") or "")[:10] if since >= 0 else ""
    return [k["id"] for k in (cur or {}).get("concepts") or [] if isinstance(k, dict) and k.get("status") == "mastered"
            and (r := tries.get(k["id"])) and r["held"] is False and r["day"] >= day]


def can_now(cur) -> list:
    """What they've shown they can do since they started. Only solid skills: the page never says more than is true."""
    return [k.get("can") or k.get("title") for k in (cur or {}).get("concepts") or [] if isinstance(k, dict) and k.get("status") == "mastered"] if isinstance(cur, dict) else []


NEWS_HOURS = 20


def news_due(profile, mods: list, rows: list) -> bool:
    """They want news, the last one is from another day, and no unread one is waiting: it never piles up."""
    mine = [m for m in mods if str(m.get("id")).startswith("NEWS")]
    if not (profile or {}).get("news") or any(r["id"].startswith("NEWS") and r["status"] != "finished" for r in rows):
        return False
    last = max((str((m.get("source") or {}).get("created_at") or "") for m in mine), default="")
    return not last or (_days_since(last) or 0) * 24 >= NEWS_HOURS


def learned(cur) -> list:
    """Concepts the learner has met: everything taught or tested out."""
    return [k for k in (cur or {}).get("concepts") or [] if isinstance(k, dict) and k.get("status") in ("active", "mastered", "tested_out")]


MIX_IN = 4


def mix_in(mods: list, events: list, state: dict, cur, without=()) -> list:
    """Older skills to bring back inside the next lesson: shaky ones, then ones due for review, then the longest unused."""
    mastery, (qmap, cmap), last = concept_mastery(mods, events), _concept_index(mods), {}
    due = dict(review_candidates(mods, events, state))
    for e in events:
        for cid in (cmap.get(e.get("challenge_id")) if e.get("type") == "code_run" else qmap.get(e.get("question_id"))) or []:
            last[cid] = e.get("ts") or ""
    rows = []
    for k in learned(cur):
        cid = k["id"]
        if cid in without:
            continue
        shaky = next((s["why"] for s in shaky_under({"prereqs": [cid]}, {}, mastery)), None)
        why = shaky or ("due for review" if cid in due else f"last used {last[cid][:10]}" if cid in last else "no practice here yet")
        rows.append((0 if shaky else 1 if cid in due else 2 if cid in last else 3, last.get(cid, ""), {"concept": cid, "can": k.get("can") or k.get("title"), "why": why}))
    return [r[2] for r in sorted(rows, key=lambda r: r[:2])[:MIX_IN]]


def student(mods: list, events: list, state: dict, cur, profile, without=()) -> dict:
    """Who the next lesson is for, in one place, so its writer needn't read the whole course."""
    p, known = profile or {}, learned(cur)
    return {"goal": (cur or {}).get("goal"), **({"used_for": p["used_for"]} if p.get("used_for") else {}), "level": f"{(p.get('background') or {}).get('level', '?')}, pace {p.get('pace', '?')}",
            "can_do": [k.get("can") or k.get("title") for k in known], "words_known": [w["word"] for w in words_met(mods)],
            "mix_in": mix_in(mods, events, state, cur, without),
            "mistakes": [ln.strip() for ln in _md_body(core.MISTAKES).splitlines() if "[watching]" in ln]}


def _to_teach(concepts: list, profile, cur, mods: list, events: list | None = None) -> list:
    """The concepts to write next: how deep to go, what under them is shaky, planned words nobody has taught yet, and the simple
    version of it they've already met (teacher/principles.md)."""
    words, mastery = words_met(mods), concept_mastery(mods, events)
    known = {w["word"].lower() for w in words}
    late = [w for k in (cur or {}).get("concepts") or [] if isinstance(k, dict) and k.get("status") in ("active", "mastered")
            for w in k.get("words") or [] if w.lower() not in known]
    bank = labexam.load_bank()["questions"]
    return [{**k, **({"past_questions": [q["id"] for q in bank if k["id"] in q["concepts"]][:12]} if bank else {}),
             "shaky": shaky_under(k, cur, mastery), "words_missed": late[:MAX_WORDS], "teach_at": concept_depth(k, profile, cur),
             "already_met": [{x: w[x] for x in ("word", "means", "part", "later")} for w in words if w["later_in"] == k["id"]]}
            for k in concepts]


def mistakes(mods: list | None = None, events: list | None = None, since_adapt: bool = True) -> dict:
    """Raw material for spotting mistake patterns (teacher/05-adapt.md): wrong answers and failing code runs,
    grouped by concept, since the last adapt (or all time). The tutor names the patterns; this only gathers."""
    mods = core.load_raw_modules() if mods is None else mods
    events = core.read_events() if events is None else events
    if since_adapt:
        cut = _last_index(events, lambda e: e.get("type") == "tutor_note" and e.get("action") == "adapt")
        events = events[cut + 1:]
    qmap, cmap = _concept_index(mods)
    qinfo = {q.get("id"): q for m in mods for _, _, _, q in core.iter_questions(m) if isinstance(q, dict)}
    out: dict = {}

    def bucket(tags):
        return out.setdefault(", ".join(tags) if tags else "(untagged)", {"answers": {}, "code": {}})

    for e in events:
        if e.get("type") == "answer" and not e.get("correct") and e.get("question_id"):
            qid = e["question_id"]
            q = qinfo.get(qid, {})
            right = ((q.get("options") or [None] * 99)[q["answer"]] if q.get("type") == "mcq"
                     and isinstance(q.get("answer"), int) and q["answer"] < len(q.get("options") or [])
                     else (q.get("accept") or [None])[0])
            row = bucket(qmap.get(qid))["answers"].setdefault(qid, {
                "prompt": " ".join(str(q.get("prompt", qid)).split())[:120], "right": right, "given": [], "modes": []})
            row["given"].append(str(e.get("given", ""))[:120])
            row["modes"].append(e.get("mode"))
        elif e.get("type") == "code_run" and e.get("challenge_id"):
            cid = e["challenge_id"]
            row = bucket(cmap.get(cid))["code"].setdefault(cid, {"runs": 0, "passed": False, "errors": []})
            row["runs"] += 1
            row["passed"] = row["passed"] or bool(e.get("passed"))
            err = " ".join(str(e.get("error") or "").split())[:160]
            if err and not e.get("passed") and err not in row["errors"]:
                row["errors"].append(err)
    for b in out.values():   # a challenge passed on the first run is not a mistake
        b["code"] = {k: v for k, v in b["code"].items() if v["runs"] > 1 or not v["passed"]}
    return {k: v for k, v in out.items() if v["answers"] or v["code"]}


# ---------------------------------------------------------------- outbox / journal

def pending_outbox() -> list:
    """Unhandled learner messages, oldest first: [(path, message)]."""
    if core.OUTBOX is None or not core.OUTBOX.exists():
        return []
    out = []
    for p in sorted(core.OUTBOX.glob("*.json")):
        try:
            out.append((p, core.read_json(p)))
        except Exception:
            out.append((p, {"kind": "unreadable"}))
    return out


def journal(action: str, text: str) -> str:
    if action not in JOURNAL_ACTIONS:
        raise ValueError(f"action must be one of {JOURNAL_ACTIONS}")
    text = " ".join(str(text).split())
    if not text:
        raise ValueError("journal text is empty")
    ts = core.now_iso()
    line = f"- {ts} [{action}] {text}\n"
    if not core.JOURNAL.exists():
        core.JOURNAL.write_text(JOURNAL_HEADER, encoding="utf-8")
    with open(core.JOURNAL, "a", encoding="utf-8") as f:
        f.write(line)
    core.append_event({"type": "tutor_note", "action": action, "text": text[:2000]})
    if action == "update":
        core.set_course_method()
    return line


JOURNAL_HEADER = """# Tutor journal

One line per decision, newest last. Written with `labctl journal <action> "<why>"`.
Read the last ~20 lines at the start of every session.

"""


# ---------------------------------------------------------------- status / next step

def review_due(state: dict, mods: list) -> int:
    existing = {q.get("id") for m in mods for _, _, _, q in core.iter_questions(m) if isinstance(q, dict)}
    today = datetime.now().date().isoformat()
    return sum(1 for qid, card in (state.get("srs") or {}).items()
               if qid in existing and isinstance(card, dict) and str(card.get("due", "9999")) <= today)


def _lesson_rows(mods: list, state: dict) -> list:
    rows = []
    for m in mods:
        prog = core.module_progress(m, state) if core.is_parts_module(m) else core.lesson_stats(m, state)
        rows.append({"id": m.get("id"), "title": m.get("title"), "role": m.get("role") or "lesson",
                     "status": core.inbox_status(m, state), "pct": prog.get("pct", 0),
                     "from": "pack" if m.get("_origin") == "content" else "tutor"})
    return rows


def _last_index(events: list, pred) -> int:
    """Position of the last matching event (-1 if none). The log is append-only, so position is order;
    timestamps have 1-second resolution and tie."""
    return max((i for i, e in enumerate(events) if pred(e)), default=-1)


# ---------------------------------------------------------------- brief: facts + attention flags

NO_ACTIVITY_DAYS = 3


def _learner_events(events: list) -> list:
    return [e for e in events if e.get("type") not in core.TUTOR_EVENT_TYPES]


def _days_since(ts: str) -> float | None:
    t = core.event_time({"ts": ts}) if ts else None
    if t is None:
        return None
    return (datetime.now(timezone.utc) - t).total_seconds() / 86400


def attention_flags(mods: list | None = None, events: list | None = None, state: dict | None = None,
                    cur: dict | None = None) -> list:
    """Facts worth a look, so a long history doesn't hide them. Not verdicts: the tutor decides what they mean."""
    mods = core.load_raw_modules() if mods is None else mods
    events = core.read_events() if events is None else events
    state = core.load_state() if state is None else state
    cur = load_curriculum() if cur is None else cur
    flags = []
    checks = {e["check"]: e for e in events if e.get("type") == "quiz_finished" and e.get("check")}
    for cid, e in checks.items():
        if not (e.get("passed") and e.get("quick")):
            again = f"; steps to go over: {', '.join(e['missed'])}" if e.get("missed") else ""
            flags.append(f"{cid}: skill check {'right but slow' if e.get('passed') else 'not passed'} ({e.get('score')}/{e.get('total')}){again}")
    cutoff = _days_ago_iso(RECENT_DAYS)
    for cid, r in sorted(concept_mastery(mods, events).items()):
        wrong = len(r["recent"]) - sum(r["recent"])
        if len(r["recent"]) >= 3 and wrong >= 3:
            flags.append(f"{cid}: {wrong} of the last {len(r['recent'])} answers wrong")
        if r["lapses"] >= 2:
            flags.append(f"{cid}: {r['lapses']} review misses in the last {RECENT_DAYS} days")
        for chid, ch in r["challenges"].items():
            runs = ch["passed_on"] or ch["runs"]
            if ch.get("aside") and not ch["passed_on"]:
                flags.append(f"{chid}: left for later after {ch['runs']} runs, not solved yet")
            elif runs >= 4 and ch["last"] >= cutoff and not ch.get("solid"):
                flags.append(f"{chid}: {'passed on run ' + str(runs) if ch['passed_on'] else str(runs) + ' runs, not passed yet'}")
    feels = [e.get("rating") for e in events if e.get("type") == "feel"]
    if "too_fast" in feels[-2:]:
        flags.append("they said a part went too fast: next ones start from the plain idea and its words, one step per line (teacher/05-adapt.md)")
    if feels[-2:] == ["too_hard", "too_hard"]:
        flags.append("the last two parts both felt too hard")
    if feels[-2:] == ["too_easy", "too_easy"]:
        flags.append("the last two parts both felt too easy")
    learner = _learner_events(events)
    if learner:
        days = _days_since(learner[-1].get("ts"))
        if days is not None and days >= NO_ACTIVITY_DAYS:
            flags.append(f"no activity for {int(days)} days (last: {learner[-1].get('ts', '')[:10]})")
    flags += _failed_twice(mods, events)
    rows = _lesson_rows(mods, state)
    if cur and cur.get("status") == "approved" and not any(r["status"] != "finished" and r["role"] != "diagnostic" for r in rows):
        flags.append("no lesson ready ahead: everything pushed is finished")
    return list(dict.fromkeys(flags))


RECENTLY_USED_DAYS = 3


def review_candidates(mods: list | None = None, events: list | None = None, state: dict | None = None) -> list:
    """Concepts with spaced-review questions due that no recent work has exercised: [(concept, n_due)].
    The tutor folds these into the next lesson where it fits (layering), instead of leaving them to separate review."""
    mods = core.load_raw_modules() if mods is None else mods
    events = core.read_events() if events is None else events
    state = core.load_state() if state is None else state
    qmap, cmap = _concept_index(mods)
    today = datetime.now().date().isoformat()
    due: dict = {}
    for qid, card in (state.get("srs") or {}).items():
        if qid in qmap and isinstance(card, dict) and str(card.get("due", "9999")) <= today:
            for cid in qmap[qid]:
                due[cid] = due.get(cid, 0) + 1
    recent = _days_ago_iso(RECENTLY_USED_DAYS)
    used = set()
    for e in events:
        if (e.get("ts") or "") < recent:
            continue
        if e.get("type") == "answer" and e.get("correct"):
            used.update(qmap.get(e.get("question_id")) or [])
        elif e.get("type") == "code_run" and e.get("passed"):
            used.update(cmap.get(e.get("challenge_id")) or [])
    return sorted(((c, n) for c, n in due.items() if c not in used), key=lambda x: (-x[1], x[0]))


def _failed_twice(mods: list, events: list) -> list:
    """Units whose quiz was failed 2+ times and that still aren't complete (teacher/04-author.md: switch, come back,
    then prerequisites)."""
    by_id = {m.get("id"): m for m in mods}
    done = set()
    for e in events:
        if e.get("type") == "part_finished":
            done.add((e.get("lesson_id"), e.get("part_id")))
        elif e.get("type") in ("synthesis_finished", "lesson_finished"):
            done.add((e.get("lesson_id"), None))
    fails: dict = {}
    for e in events:
        if e.get("type") != "quiz_finished" or e.get("mode") != "module" or not e.get("total"):
            continue
        m = by_id.get(e.get("lesson_id"))
        if not m or m.get("role") == "diagnostic":
            continue
        pid = e.get("part_id")
        if core.is_parts_module(m):
            unit = next((p for p in m.get("parts") or [] if p.get("id") == pid), None) if pid else (m.get("synthesis") or {})
            mark = (unit or {}).get("passMark", core.PARTS_PASS)
        else:
            mark = m.get("passMark", core.FLAT_PASS)
        if e.get("score", 0) < core.pass_need(e["total"], mark):
            fails.setdefault((e.get("lesson_id"), pid), []).append(f"{e.get('score')}/{e['total']}")
    return [f"{pid or lid}: quiz failed {len(f)} times ({', '.join(f[-3:])}) and not complete yet"
            for (lid, pid), f in fails.items() if len(f) >= 2 and (lid, pid) not in done]


def _since_last_session(events: list, mods: list, state: dict) -> dict:
    """What the learner did since the tutor last recorded anything (a journal line)."""
    cut = _last_index(events, lambda e: e.get("type") == "tutor_note")
    new = _learner_events(events[cut + 1:])
    answers = [e for e in new if e.get("type") == "answer"]
    seen = {e.get("question_id") for e in events[:cut + 1] if e.get("type") == "answer" and e.get("mode") == "module"}
    first = []
    for e in answers:                      # first attempt at each question only; retakes don't count as new
        if e.get("mode") == "module" and e.get("question_id") not in seen:
            seen.add(e.get("question_id"))
            first.append(e)
    reviews = [e for e in answers if e.get("mode") == "review"]
    runs = [e for e in new if e.get("type") == "code_run"]
    finished = [e.get("part_id") or e.get("lesson_id") for e in new
                if e.get("type") in ("part_finished", "lesson_finished", "synthesis_finished")]
    return {
        "since": events[cut].get("ts") if cut >= 0 else None,
        "active_days": sorted({str(e.get("ts", ""))[:10] for e in new if e.get("ts")}),
        "answers_module": [sum(1 for e in first if e.get("correct")), len(first)],
        "answers_review": [sum(1 for e in reviews if e.get("correct")), len(reviews)],
        "code_runs": len(runs),
        "challenges_passed": sorted({e.get("challenge_id") for e in runs if e.get("passed")}),
        "finished": list(dict.fromkeys(finished)),
        "felt": [f"{e.get('part_id') or e.get('lesson_id')}: {e.get('rating')}" for e in new if e.get("type") == "feel"],
        "reviews_due_now": review_due(state, mods),
    }


def _md_body(path, skip_comments: bool = True) -> str:
    if path is None or not path.exists():
        return ""
    text = path.read_text(encoding="utf-8")
    if skip_comments:
        text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    return "\n".join(line for line in text.splitlines() if line.strip()).strip()


def brief() -> dict:
    """Everything the tutor needs at the start of a session, in one place (`labctl brief`)."""
    mods, state, events = core.load_raw_modules(), core.load_state(), core.read_events()
    profile, cur = load_profile(), load_curriculum()
    journal_lines = []
    if core.JOURNAL is not None and core.JOURNAL.exists():
        journal_lines = [ln for ln in core.JOURNAL.read_text(encoding="utf-8").splitlines() if ln.startswith("- ")][-15:]
    open_mistakes = [ln.strip() for ln in _md_body(core.MISTAKES).splitlines() if "[watching]" in ln]
    p = profile or {}
    bg = p.get("background") or {}
    return {
        "course": core.course_info(),
        "next": next_step()["step"],
        "target_status": target_status(),
        "target": "\n".join(ln for ln in _md_body(core.TARGET).splitlines() if not ln.startswith("# ")),
        "profile": (f"{p.get('subject', '?')}: {'; '.join(p.get('goals') or [])}. "
                    f"{('deadline ' + str(p['deadline']) + ', ') if p.get('deadline') else ''}"
                    f"Background {bg.get('level', '?')}, pace {p.get('pace', '?')}."
                    if profile else "missing"),
        "notes": [ln for ln in _md_body(core.NOTES).splitlines() if ln.startswith("- ")],
        "open_mistakes": open_mistakes,
        "journal": journal_lines,
        "since_last_session": _since_last_session(events, mods, state),
        "recent_units": recent_units(events),
        "review_candidates": review_candidates(mods, events, state),
        "flags": attention_flags(mods, events, state, cur),
    }


TARGET_DRAFT_MARK = "<!-- draft:"


def target_status() -> str:
    """missing | draft | ready. plan/target.md is ready once the draft marker line is gone (teacher/01-onboard.md)."""
    if core.TARGET is None or not core.TARGET.exists():
        return "missing"
    text = core.TARGET.read_text(encoding="utf-8")
    return "draft" if TARGET_DRAFT_MARK in text or not text.strip() else "ready"


READY_PARTS = 2     # with this many written parts left to do, it's time to write more


def _running_low(mods: list, state: dict) -> dict | None:
    """The first unfinished lesson with planned parts whose learner is about to run out of written ones."""
    for m in mods:
        if not core.is_parts_module(m):
            continue
        parts = core.module_progress(m, state)["parts"]
        planned = [p for p in parts if p["planned"]]
        ready = [p for p in parts if not p["planned"] and not p["complete"]]
        if planned and len(ready) <= READY_PARTS:
            return {"lesson_id": m["id"], "ready": len(ready), "synthesis_written": "synthesis" in m,
                    "planned": [{"id": p["id"], "title": p["title"]} for p in planned]}
    return None


REASONS = {"didnt_know": "didn't know how", "slip": "small mistake", "guessed": "guessed", "no_time": "ran out of time", "skipped": "chose to skip it"}


def what_happened(mods: list, events: list, since: int = -1) -> list:
    """Questions where the learner said what happened, newest first: the skills it needs, their reason and their own words."""
    qmap, _ = _concept_index(mods)
    last = {(e.get("question_id"), e.get("mode")): e for e in events[since + 1:] if e.get("type") == "why"}
    return [{"question": e["question_id"], "skills": qmap.get(e.get("question_id"), []), "happened": REASONS.get(e.get("reason"), "didn't say"),
             **({"in_their_words": str(e["note"])[:500]} if e.get("note") else {})}
            for e in sorted(last.values(), key=lambda e: e.get("ts") or "", reverse=True) if e.get("reason") or e.get("note")][:25]


def placement(mods: list, events: list) -> dict | None:
    """The placement check, question by question: right, how long it took, and how long this learner usually takes."""
    tests = [m for m in mods if m.get("role") == "diagnostic"]
    last = {e.get("question_id"): e for e in events if e.get("type") == "answer" and e.get("lesson_id") in {m.get("id") for m in tests}}
    qs = {q["id"]: q.get("concepts") or [] for m in tests for _, _, _, q in core.iter_questions(m) if isinstance(q, dict) and q.get("id") in last}
    if not qs:
        return None
    right = [last[i]["seconds"] for i in qs if last[i].get("correct") and isinstance(last[i].get("seconds"), (int, float))]
    return {"usual_seconds_when_right": round(median(right)) if right else None,
            "answers": [{"question": i, "concepts": c, "correct": bool(last[i].get("correct")), "seconds": last[i].get("seconds"),
                         **({"happened": REASONS.get(last[i]["reason"])} if last[i].get("reason") else {}),
                         **({"in_their_words": last[i]["note"][:500]} if last[i].get("note") else {}),
                         **({"said": "I don't know"} if "don't know" in str(last[i].get("given")).replace("\u2019", "'").lower() else {})} for i, c in qs.items()]}


def unopened_parts(mods: list, state: dict) -> list:
    """Written parts the learner hasn't opened, that fall short of today's rules for a part."""
    out = []
    for m in mods:
        if not core.is_parts_module(m) or m.get("role") == "diagnostic":
            continue
        seen = ((state.get("modules") or {}).get(m["id"]) or {}).get("parts") or {}
        for p in m["parts"]:
            if core.is_planned(p) or seen.get(p.get("id")):
                continue
            misses = core.house_rules(p)
            if misses:
                out.append({"lesson_id": m["id"], "part_id": p.get("id"), "title": p.get("title"), "misses": misses})
    return out


def next_step() -> dict:
    """The single next thing the tutor should do. Order matters: earlier rules win."""
    if core.DATA is None or not core.DATA.exists():
        return _step("init", "No course yet. Run `labctl init <name>` (see AGENTS.md).")
    profile, cur = load_profile(), load_curriculum()
    perrs, _ = check_profile(profile)
    tstat = target_status()
    if perrs or profile.get("status") != "complete" or tstat != "ready":
        problems = perrs + ([f"plan/target.md is {tstat} (the learner hasn't agreed to it yet)"] if tstat != "ready" else [])
        return _step("onboard", "The learner profile or target is missing or not agreed yet.", problems=problems)
    mods, state, events = core.load_raw_modules(), core.load_state(), core.read_events()
    rows = _lesson_rows(mods, state)
    questions = [(p.name, m) for p, m in pending_outbox() if m.get("kind") == "question"]
    if questions:
        return _step("answer", f"{len(questions)} question(s) from the learner are waiting.",
                     messages=[{"file": f, **m} for f, m in questions])
    exam = labexam.load_exam()
    if _str(profile.get("exam")) and (exam is None or labexam.check_exam(exam)[0]):
        return _step("research", f"They want to do well in {profile['exam']}, and plan/exam.json isn't ready. Find out what it really takes.",
                     problems=labexam.check_exam(exam)[0])
    marks = {"exam": {k: v for k, v in labexam.report(exam, cur if isinstance(cur, dict) else None, events, None, mods, state).items() if k != "skills" and v}} if exam else {}
    diag = [r for r in rows if r["role"] == "diagnostic"]
    if not profile.get("skip_diagnostic") and not diag and not core.CURRICULUM.exists():
        return _step("diagnose", "No placement check yet. Write one before planning.")
    diag_done = any(e.get("type") == "quiz_finished" and e.get("lesson_id") in {d["id"] for d in diag} for e in events)
    cerrs, _ = check_curriculum(cur)
    if cur is None and diag and not diag_done:
        return _step("wait", f"The learner hasn't taken the placement check ({diag[0]['id']}) yet. "
                             "Ask them to open the app and do it.", lessons=rows)
    if cerrs or cur.get("status") != "approved":
        return _step("plan", "The curriculum is missing, invalid, or not approved by the learner yet.", problems=cerrs, placement=placement(mods, events))
    if core.course_method() < core.METHOD:
        ahead, mastery = next_concepts(cur, limit=10), concept_mastery(mods, events)
        shaky = {s["concept"]: s for k in ahead for s in shaky_under(k, cur, mastery)}
        return _step("update", "StudyLab was updated and teaches better now. Bring this course up to date once, before anything new.",
                     tree={"next_skills_without_can": [k["id"] for k in ahead if not k.get("can")]}, unopened=unopened_parts(mods, state),
                     not_solid=[shaky[k["id"]] for k in learned(cur) if k["id"] in shaky])
    others = [(p.name, m) for p, m in pending_outbox() if m.get("kind") != "question"]
    tree = tree_check(mods, events, cur)
    broken = {m["id"]: m["_broken"] for m in mods if m.get("_broken")}
    due = {"tree_check": tree} if tree else {}       # rides along with a step the tutor takes anyway; never a step of its own
    if broken:
        due["questions_without_code"] = broken
    last_adapt = _last_index(events, lambda e: e.get("type") == "tutor_note" and e.get("action") in ("adapt", "plan"))
    last_finish = _last_index(events, lambda e: e.get("type") in ("part_finished", "lesson_finished", "synthesis_finished", "test_finished", "work")
                              or (e.get("type") == "why" and (e.get("note") or e.get("reason") == "didnt_know"))
                              or (e.get("type") == "drill_finished" and e.get("stuck")))
    if others or last_finish > last_adapt:
        return _step("adapt", "New results or messages since the last adaptation.", **due, **marks,
                     messages=[{"file": f, **m} for f, m in others], recent_units=recent_units(events),
                     **({"workshops": made} if (made := workshop_results(mods, events, last_adapt)) else {}),
                     **({"what_happened": said} if (said := what_happened(mods, events, last_adapt)) else {}),
                     **({"did_not_hold": gone} if (gone := did_not_hold(mods, events, cur, last_adapt)) else {}),
                     flags=attention_flags(mods, events, state, cur))
    low = _running_low(mods, state)
    if low:
        return _step("author", f"{low['ready']} written part(s) left in {low['lesson_id']}. Write the next few planned parts, "
                               "using how the finished ones went (teacher/04-author.md §7).",
                     **low, recent_units=recent_units(events), flags=attention_flags(mods, events, state, cur),
                     student=student(mods, events, state, cur, profile, [c for m in mods if m.get("id") == low["lesson_id"] for c in lesson_concepts(m)]))
    prove = to_prove(mods, events, cur)
    checking = any(r["id"].startswith("CHECK") and r["status"] != "finished" for r in rows)
    if not checking and (len(prove) >= 3 or prove and prove[0]["days"] >= CHECK_LATEST):
        return _step("author", guide="teacher/more/real-life.md", reason=f"{len(prove)} solid skill(s) haven't been used on anything new for a week or more. One short check with fresh tasks and no help: "
                               "do they still hold?", still_solid=prove[:5], student=student(mods, events, state, cur, profile))
    upcoming = next_concepts(cur)
    if exam:
        upcoming = labexam.frontier(cur, next_concepts(cur, limit=999), labexam.skill_states(cur, events, mods, state, labexam.load_bank()))
    teaching = [r for r in rows if r["role"] != "diagnostic" and r["status"] != "finished"]
    unstarted = [r for r in teaching if r["status"] == "new"]
    being_taught = [k for k in cur.get("concepts") or [] if k.get("status") not in DONE_STATUSES]
    if not upcoming and not teaching and being_taught:
        return _step("author", "Everything has been taught, but some concepts haven't been shown to hold up yet. Write a "
                               "mixed check on them (teacher/04-author.md §6), or mark the ones that already have.",
                     concepts=_to_teach(being_taught, profile, cur, mods, events),
                     recent_units=recent_units(events), flags=attention_flags(mods, events, state, cur),
                     student=student(mods, events, state, cur, profile))
    if news_due(profile, mods, rows):
        return _step("author", guide="teacher/more/books.md", reason=f"Today's news: {profile['news']}. One story that matters for the goal.", news=profile["news"],
                     student=student(mods, events, state, cur, profile))
    if not upcoming and not teaching:
        return _step("complete", "Every concept in the curriculum is done. Look at what the target calls done, then propose a new goal.")
    if upcoming and (not teaching or (not unstarted and all(r["pct"] >= 50 for r in teaching))):
        back = revisit(upcoming, cur, mods, events)
        if back:
            skill = back.pop("skill")
            reason = f"Next lesson: {skill['id']} again, before anything new. {back['why']}, and {', '.join(back['holds_up'])} needs it (teacher/04-author.md §6)."
            if back["times_before"]:
                reason += " It has been revisited before and still isn't solid: look for a smaller skill underneath that the tree is missing, and teach that."
            return _step("author", reason, **due, **marks, revisit=back, concepts=_to_teach([skill], profile, cur, mods, events),
                         recent_units=recent_units(events), flags=attention_flags(mods, events, state, cur),
                         student=student(mods, events, state, cur, profile))
        make = workshop_due(mods, events, cur)
        if is_mix(upcoming[0]) or make:
            node = upcoming[0] if is_mix(upcoming[0]) else None
            return _step("workshop", f"{node['id']} is next in the tree: every skill it mixes has been taught." if node else
                         f"{len(make['finished_since_last'])} lessons finished since they last made something, and {len(make['solid'])} skills are solid. Time to put them together.",
                         **due, **marks, **({"workshop": node} if node else {}), **(make or workshop_mix(mods, events, cur)),
                         flags=attention_flags(mods, events, state, cur), student=student(mods, events, state, cur, profile))
        if not upcoming[0].get("steps"):         # nobody sees a whole tree at once: look closely at each skill when you reach it
            k, bank = upcoming[0], labexam.load_bank()["questions"]
            stands = {p: next((x.get("can") or x.get("title") for x in cur["concepts"] if x.get("id") == p), "") for p in k.get("prereqs") or []}
            return _step("break_down", f"Next is {k['id']}. Look closely at just this one: what are the smaller skills or steps inside it? Write them in the tree, then run next again.",
                         **due, skill=k, stands_on=stands, needed_by=[x["id"] for x in cur["concepts"] if k["id"] in (x.get("prereqs") or [])],
                         **({"past_questions": [q["id"] for q in bank if k["id"] in q["concepts"]][:12]} if bank else {}),
                         flags=attention_flags(mods, events, state, cur))
        return _step("author", "Nothing new is queued. Write the next lesson from the skill's steps (teacher/04-author.md §1).", **due, **marks,
                     concepts=_to_teach(upcoming, profile, cur, mods, events),
                     recent_units=recent_units(events), flags=attention_flags(mods, events, state, cur),
                     student=student(mods, events, state, cur, profile))
    return _step("wait", "The learner has work queued; nothing is required until they study. If you've decided a "
                         "lesson is needed (a review, a fix, the next one ahead), you may still write it.",
                 lessons=teaching, review_due=review_due(state, mods),
                 **({} if "keep_ready" in profile else {"ask_once": "Ask if you may look in by yourself every few hours, so the next lesson is always ready (teacher/00-loop.md, "
                                                                     "\"On a schedule\"). Write the answer in the profile: \"keep_ready\": true or false"}))


def guide_card(path: str) -> dict:
    """The top of a guide: its one line, what to do, what not to do, and when it's done. `next` shows it, so a tutor
    that reads nothing else still has the most important part. The guide is the only place it's written."""
    f = core.REPO / path
    if not f.exists():
        return {}
    text = f.read_text(encoding="utf-8")
    line = lambda name: (m.group(1).strip() if (m := re.search(rf"^\*\*{name}:\*\* (.+)$", text, re.M)) else "")
    bullets = lambda name: re.findall(r"^- (.+)$", m.group(1), re.M) if (m := re.search(rf"^\*\*{name}\*\*\n((?:- .+\n)+)", text, re.M)) else []
    return {"in_one_line": line("In one line"), "do": bullets("Do"), "dont": bullets("Don't"), "done_when": line("Done when")}


def _step(step: str, reason: str, guide: str | None = None, **details) -> dict:
    guide = guide or PLAYBOOKS[step]
    card = guide_card(guide)
    return {"step": step, "playbook": guide, "reason": reason, **({"card": card} if card else {}), **details}


def status() -> dict:
    """Machine-readable snapshot for `labctl status --json`."""
    if core.DATA is None or not core.DATA.exists():
        return {"course": None, "next": next_step()}
    profile, cur = load_profile(), load_curriculum()
    mods, state = core.load_raw_modules(), core.load_state()
    concepts = [k for k in (cur or {}).get("concepts") or [] if isinstance(k, dict)] if isinstance(cur, dict) else []
    counts: dict = {}
    for k in concepts:
        counts[k.get("status")] = counts.get(k.get("status"), 0) + 1
    return {
        "course": core.course_info(),
        "data": str(core.DATA),
        "profile": {"status": (profile or {}).get("status"), "subject": (profile or {}).get("subject"),
                    "pace": (profile or {}).get("pace")}
        if isinstance(profile, dict) else None,
        "curriculum": {"status": cur.get("status"), "concepts": len(concepts), "by_status": counts}
        if isinstance(cur, dict) else None,
        "lessons": _lesson_rows(mods, state),
        "review_due": review_due(state, mods),
        "outbox": [{"file": p.name, **m} for p, m in pending_outbox()],
        "next": next_step(),
    }


"""Exams: what the exam is (plan/exam.json), a bank of real questions and speed drills (bank/*.json), and where the marks are.
The tutor researches and writes the files (teacher/09-exam.md); this checks them and counts. Nothing here uses the network."""
from __future__ import annotations

import ast
import hashlib
import math
import operator
import random
import re
from datetime import date
from fractions import Fraction
from statistics import median

import labcore as core

LEVELS = (1, 2, 3)              # easy, typical for the exam, hard for the exam
KINDS = ("past", "practice")    # a real past question, or one written in its style
QUESTION_KEYS = {"id", "type", "prompt", "options", "answer", "tolerance", "accept", "code", "explanation", "concepts", "level", "seconds",
                 "marks", "negative", "partial", "missing", "context", "set", "hold", "source", "checked"}
URL_RE = re.compile(r"^https?://\S+$")


def _text(v) -> bool:
    return isinstance(v, str) and bool(v.strip())


def _num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


# ---------------------------------------------------------------- files

def exam_file():
    return core.DATA / "plan" / "exam.json" if core.DATA else None


def load_exam():
    p = exam_file()
    if p is None or not p.exists():
        return None
    try:
        return core.read_json(p)
    except (OSError, ValueError) as e:
        return {"__error__": str(e)}


def bank_files() -> list:
    return sorted((core.DATA / "bank").glob("*.json")) if core.DATA and (core.DATA / "bank").is_dir() else []


def load_bank() -> dict:
    """Every question and drill in the course: {"questions": [...], "drills": [...]}. A broken file is skipped, not fatal."""
    out = {"questions": [], "drills": []}
    for p in bank_files():
        try:
            d = core.read_json(p)
        except (OSError, ValueError):
            continue
        for key in out:
            out[key] += [x for x in (d.get(key) if isinstance(d, dict) else None) or [] if isinstance(x, dict) and x.get("id")]
    return out


def bank_rev() -> str:
    return hashlib.sha1("".join(f"{p.name}{p.stat().st_mtime_ns}{p.stat().st_size}" for p in bank_files()).encode()).hexdigest()[:12]


# ---------------------------------------------------------------- generated practice: as many easy exercises as they need

_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: lambda a, b: Fraction(a) / Fraction(b) if not isinstance(a, float) and not isinstance(b, float) else a / b,
        ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod, ast.USub: operator.neg, ast.UAdd: operator.pos, ast.Not: operator.not_,
        ast.Eq: operator.eq, ast.NotEq: operator.ne, ast.Lt: operator.lt, ast.LtE: operator.le, ast.Gt: operator.gt, ast.GtE: operator.ge}
_CALLS = {"abs": abs, "min": min, "max": max, "round": lambda x, n=0: round(float(x), int(n)) if n else round(x), "gcd": math.gcd, "lcm": lambda a, b: a * b // math.gcd(a, b), "sqrt": math.sqrt,
          "comb": lambda n, k: math.comb(n, k) if n <= 200 else 0, "fact": lambda n: math.factorial(n) if n <= 20 else 0, "log": math.log,
          "sin": lambda d: math.sin(math.radians(d)), "cos": lambda d: math.cos(math.radians(d)), "tan": lambda d: math.tan(math.radians(d))}


def calc(expr: str, names: dict):
    """A small, safe calculator for generated practice: numbers, names, + - * / // % **, comparisons, and/or, and a few functions."""
    def go(n):
        if isinstance(n, ast.Expression):
            return go(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return n.value
        if isinstance(n, ast.Name) and n.id in names:
            return names[n.id]
        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Pow):
            a, b = go(n.left), go(n.right)
            if abs(b) > 20 or abs(a) > 10**6:
                raise ValueError("power too big")
            return a ** b
        if isinstance(n, ast.BinOp) and type(n.op) in _OPS:
            return _OPS[type(n.op)](go(n.left), go(n.right))
        if isinstance(n, ast.UnaryOp) and type(n.op) in _OPS:
            return _OPS[type(n.op)](go(n.operand))
        if isinstance(n, ast.BoolOp):
            vals = [go(v) for v in n.values]
            return all(vals) if isinstance(n.op, ast.And) else any(vals)
        if isinstance(n, ast.Compare) and all(type(o) in _OPS for o in n.ops):
            vals = [go(n.left)] + [go(c) for c in n.comparators]
            return all(_OPS[type(o)](a, b) for o, a, b in zip(n.ops, vals, vals[1:]))
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in _CALLS and not n.keywords:
            return _CALLS[n.func.id](*[go(a) for a in n.args])
        raise ValueError(f"can't use {ast.unparse(n)!r} here")
    return go(ast.parse(str(expr), mode="eval"))


def _show(v) -> str:
    if isinstance(v, Fraction):
        return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"
    if isinstance(v, float):
        return f"{v:.4f}".rstrip("0").rstrip(".") or "0"
    return str(v)


def make_items(spec: dict, seed: str, limit: int = 40) -> list:
    """[[prompt, answer], ...] from {"let": {"a": [2, 20], "b": {"pick": [2, 5]}, "c": "a*b"}, "if": "a > b", "ask": "[[a]] × [[b]]", "answer": "[[c]]"}."""
    rng, out = random.Random(seed), {}
    fill = lambda text, names: re.sub(r"\[\[(.+?)\]\]", lambda m: _show(calc(m[1], names)), text)
    for _ in range(limit * 25):
        names: dict = {}
        for k, v in spec["let"].items():
            names[k] = calc(v, names) if isinstance(v, str) else rng.choice(v["pick"]) if isinstance(v, dict) else rng.randint(v[0], v[1])
        if spec.get("if") and not calc(spec["if"], names):
            continue
        out.setdefault(fill(spec["ask"], names), fill(spec["answer"], names))
        if len(out) >= limit:
            break
    return [list(x) for x in out.items()]


def drills_for_browser(drills: list) -> list:
    """Generated drills get fresh items every day; a drill that can't be generated is left out rather than breaking the page."""
    out = []
    for d in drills:
        try:
            out.append({**{k: v for k, v in d.items() if k != "make"}, "items": make_items(d["make"], f"{d['id']}{date.today()}")} if d.get("make") else d)
        except Exception:
            continue
    return out


# ---------------------------------------------------------------- checks

def check_exam(e, tracks: set | None = None) -> tuple[list, list]:
    errs, warns = [], []
    if e is None:
        return ["plan/exam.json does not exist (teacher/09-exam.md §1)"], warns
    if not isinstance(e, dict) or "__error__" in e:
        return [f"exam.json is not a JSON object {e.get('__error__', '') if isinstance(e, dict) else ''}".strip()], warns
    for key in ("name", "goal"):
        if not _text(e.get(key)):
            errs.append(f"missing '{key}'")
    src = e.get("sources")
    if not (isinstance(src, list) and src and all(isinstance(s, dict) and _text(s.get("for")) and URL_RE.match(str(s.get("url"))) and _text(s.get("checked")) for s in src)):
        errs.append("sources must list where each fact comes from: {\"for\": \"pattern and marks\", \"url\": \"https://…\", \"checked\": \"2026-12-25\"}")
    elif not any(s.get("official") is True for s in src):
        warns.append("no source is marked \"official\": true; check the pattern on the exam's own site")
    secs = e.get("sections")
    if not (isinstance(secs, list) and secs):
        errs.append("sections must be a non-empty list")
        return errs, warns
    for i, s in enumerate(secs):
        where = f"sections[{i}]"
        if not (isinstance(s, dict) and _text(s.get("name")) and isinstance(s.get("tracks"), list) and s["tracks"]):
            errs.append(f"{where}: needs 'name' and 'tracks' (the areas of the skill tree it tests)")
            continue
        for key in ("questions", "minutes", "marks"):
            if not (_num(s.get(key)) and s[key] > 0):
                errs.append(f"{where}: {key} must be a number above 0 (marks = for one right answer)")
        if not (_num(s.get("negative", 0)) and s.get("negative", 0) >= 0):
            errs.append(f"{where}: negative is what a wrong choice costs, as a positive number")
        types = s.get("types", {})
        if not (isinstance(types, dict) and all(k in core.QUIZ_TYPES and isinstance(v, dict) and v and not set(v) - {"marks", "negative", "partial"}
                                                and all(_num(x) and x >= 0 for x in v.values()) for k, v in types.items())):
            errs.append(f"{where}: types gives a question type its own marks: {{\"multi\": {{\"marks\": 4, \"negative\": 2, \"partial\": 1}}}}")
        missing = [t for t in s["tracks"] if tracks and t not in tracks]
        if missing:
            errs.append(f"{where}: tracks {missing} aren't in the curriculum")
    return errs, warns


def check_question(q, concepts: set | None, seen: set) -> tuple[list, list]:
    errs, warns = [], []
    core._check_question(q, 0, errs, warns)
    if not isinstance(q, dict):
        return errs, warns
    name = q.get("id", "?")
    errs = [e.replace("quiz[0] ", "") for e in errs]
    warns = []
    if not (isinstance(name, str) and core.ID_RE.match(name)):
        errs.append(f"({name}): id must match {core.ID_RE.pattern}")
    if name in seen:
        errs.append(f"({name}): id is used twice")
    if not (isinstance(q.get("concepts"), list) and q["concepts"] and all(_text(c) for c in q["concepts"])):
        errs.append(f"({name}): concepts must list the skills it needs, the main one first")
    elif concepts is not None and set(q["concepts"]) - concepts:
        errs.append(f"({name}): concepts {sorted(set(q['concepts']) - concepts)} aren't in the curriculum")
    if isinstance(q.get("options"), list) and q["options"] and all(re.fullmatch(r"\(?[A-Da-d]\)?\.?", str(o).strip()) for o in q["options"]):
        errs.append(f"({name}): options must hold the text of each choice, not only its letter")
    if "missing" in q and not (isinstance(q["missing"], list) and all(_text(x) for x in q["missing"])):
        errs.append(f"({name}): missing = a list of steps it needs that no skill in the tree says")
    if q.get("level") not in LEVELS:
        errs.append(f"({name}): level must be 1 (easy), 2 (typical for this exam) or 3 (hard for this exam)")
    if not (_num(q.get("seconds")) and q["seconds"] > 0):
        errs.append(f"({name}): seconds = how long a strong candidate takes")
    if not _text(q.get("explanation")):
        errs.append(f"({name}): explanation must be a worked solution")
    if not _text(q.get("checked")):
        errs.append(f"({name}): checked must say how you know the answer is right (\"official key\", \"solved twice, options match\")")
    src = q.get("source")
    if not (isinstance(src, dict) and src.get("kind") in KINDS):
        errs.append(f"({name}): source.kind must be 'past' (a real exam question) or 'practice' (written in its style)")
    elif src["kind"] == "past" and not (_text(src.get("exam")) and _num(src.get("year")) and URL_RE.match(str(src.get("url")))):
        errs.append(f"({name}): a past question needs source.exam, source.year and source.url. Can't show where it's from? Then it isn't 'past'")
    for key in ("marks", "negative", "partial"):
        if key in q and not (_num(q[key]) and q[key] >= 0):
            errs.append(f"({name}): {key} must be a number, 0 or more")
    if set(q) - QUESTION_KEYS:
        warns.append(f"({name}): unknown keys {sorted(set(q) - QUESTION_KEYS)}")
    return errs, warns


def check_drill(d, concepts: set | None, seen: set) -> list:
    name = d.get("id", "?") if isinstance(d, dict) else "?"
    if not (isinstance(d, dict) and isinstance(name, str) and core.ID_RE.match(name) and name not in seen):
        return [f"drill ({name}): needs its own id"]
    errs = []
    if not _text(d.get("title")) or not (_num(d.get("seconds")) and d["seconds"] > 0):
        errs.append(f"drill ({name}): needs 'title' and 'seconds' (the target for one answer)")
    items = d.get("items")
    if "make" in d:
        try:
            items = make_items(d["make"], "check")
        except Exception as e:                     # the tutor wrote the expressions: say what is wrong, whatever it is
            return errs + [f"drill ({name}): make doesn't work: {type(e).__name__}: {e}"]
    if not (isinstance(items, list) and len(items) >= 8 and all(isinstance(x, list) and len(x) == 2 and all(_text(y) for y in x) for x in items)):
        errs.append(f"drill ({name}): items must be at least 8 pairs of text: [[\"1/8 as %\", \"12.5%\"], …]")
    elif len({x[0] for x in items}) != len(items):
        errs.append(f"drill ({name}): the same prompt appears twice")
    if not _text(d.get("concept")):
        errs.append(f"drill ({name}): concept = the skill it makes automatic")
    elif concepts is not None and d["concept"] not in concepts:
        errs.append(f"drill ({name}): concept {d['concept']!r} isn't in the curriculum")
    return errs


def _same(q: dict) -> str:
    return re.sub(r"\W+", "", (str(q.get("context") or "")[:200] + str(q.get("prompt"))).lower())


def check_bank(new: dict, old: dict, concepts: set | None) -> tuple[list, list]:
    """(errors, warnings) for a file of questions and drills about to join `old`."""
    if not isinstance(new, dict) or not (new.get("questions") or new.get("drills")) or set(new) - {"questions", "drills"}:
        return ['expected {"questions": [...], "drills": [...]} (either can be left out)'], []
    errs, warns = [], []
    seen, texts = {q["id"] for q in old["questions"]}, {_same(q): q["id"] for q in old["questions"]}
    for q in new.get("questions") or []:
        e, w = check_question(q, concepts, seen)
        errs, warns = errs + e, warns + w
        if isinstance(q, dict):
            seen.add(q.get("id"))
            twin = texts.setdefault(_same(q), q.get("id"))
            if twin != q.get("id"):
                errs.append(f"({q.get('id')}): the same question is already there as {twin}")
    fresh = [q for q in new.get("questions") or [] if isinstance(q, dict) and isinstance(q.get("concepts"), list)]
    sizes = [len(q["concepts"]) + len(q.get("missing") or []) for q in fresh]
    if len(fresh) >= 12 and not any(q.get("missing") for q in fresh) and max(sizes.count(n) for n in set(sizes)) >= 0.8 * len(sizes):
        warns.append(f"{max(set(sizes), key=sizes.count)} skills on nearly every question and no missing step at all: that looks quick. Solve five again step by step, "
                     "and write down each step no skill really says (teacher/roles/tree-matcher.md)")
    dseen = {d["id"] for d in old["drills"]}
    for d in new.get("drills") or []:
        errs += check_drill(d, concepts, dseen)
        dseen.add(d.get("id") if isinstance(d, dict) else None)
    return errs, warns


# ---------------------------------------------------------------- where the marks are

TEST_MODES = ("past", "test")
ENOUGH = 5                      # answers on a skill before its accuracy means much


SLOW = 1.5      # times the target: above this, right answers are slow (the app says so too)


def skill_states(cur, events: list, mods: list, state: dict, bank: dict) -> dict:
    """How solid each skill is. A question opens when its skills are (the gate in opens()):
    taught = its lesson is finished; fluent = its drills went right and fast; ready = taught, fluent, not shaky;
    solid = ready, and it has held up: automatic on three days, or 4 of the last 5 exam questions right and quick enough, or marked mastered."""
    import labplan
    cur = cur if isinstance(cur, dict) else {}
    by_id, mastery = {m.get("id"): m for m in mods}, labplan.concept_mastery(mods, events)
    rounds, answers, times = {}, {}, {}
    main, target = {q["id"]: q["concepts"][0] for q in bank["questions"]}, {q["id"]: q["seconds"] for q in bank["questions"]}
    for e in events:
        if e.get("type") == "drill_finished":
            rounds.setdefault(e.get("drill_id"), []).append(e)
        elif e.get("type") == "answer" and e.get("mode") in TEST_MODES and e.get("question_id") in main:
            answers.setdefault(main[e["question_id"]], []).append(bool(e.get("correct")))
            if e.get("correct") and _num(e.get("seconds")):
                times.setdefault(main[e["question_id"]], []).append(e["seconds"] / target[e["question_id"]])
    out = {}
    for k in cur.get("concepts") or []:
        if not isinstance(k, dict):
            continue
        cid, done = k.get("id"), k.get("status") in ("mastered", "tested_out")
        lessons = [by_id[i] for i in k.get("modules") or [] if i in by_id]
        finished = any(core.module_progress(m, state)["complete"] if core.is_parts_module(m) else core.lesson_stats(m, state)["finished"] for m in lessons)
        taught = done or k.get("status") == "active" and (finished or not lessons)
        mine = [d["id"] for d in bank["drills"] if d.get("concept") == cid]
        slow = [d for d in mine if not any(r.get("good") for r in rounds.get(d, [])[-3:])]
        fluent = taught and (not slow or k.get("status") == "mastered")
        shaky = [] if done else labplan.shaky_under({"prereqs": [cid]}, {}, mastery)
        ready = fluent and not shaky
        last, asked = answers.get(cid, [])[-5:], sum(1 for c in main.values() if c == cid)
        quick = median(times.get(cid, [0])[-5:]) <= SLOW          # right but slow isn't solid yet: there is no time for it in a harder question
        solid = ready and (done or (len(last) >= 4 and sum(last) >= len(last) - 1 and quick) or (asked < 4 and all((rounds.get(d) or [{}])[-1].get("automatic") for d in mine)))
        out[cid] = {"taught": taught, "fluent": fluent, "ready": ready, "solid": solid,
                    "why": "" if ready else "not taught yet" if not taught else f"not quick enough yet: {', '.join(slow)}" if not fluent else shaky[0]["why"]}
    return out


def is_wide(q: dict) -> bool:
    return q["level"] == 3 or len(q["concepts"]) >= 3


def missing(q: dict, skills: dict) -> list:
    """The skills that keep a question closed. Narrow ones need every skill ready; wide ones need them solid. (Mirrors opens() in exam.js.)
    The main skill may be shaky: practising it is how it gets better."""
    if q.get("missing"):                          # a step nobody teaches yet: closed until the tree has a skill for it
        return ["(not in the tree yet)"]
    none = {"fluent": False, "ready": False, "solid": False}
    out = [c for i, c in enumerate(q["concepts"]) if not skills.get(c, none)["fluent" if i == 0 else "ready"]]
    return out or ([c for c in q["concepts"] if not skills.get(c, none)["solid"]] if is_wide(q) and len(q["concepts"]) > 1 else [])


def coverage(cur, skills: dict, bank: dict) -> dict:
    """How much of the real exam they could try today, and which next skill opens the most of it."""
    past = [q for q in bank["questions"] if (q.get("source") or {}).get("kind") == "past"] or bank["questions"]
    shut = [set(m) for m in (missing(q, skills) for q in past) if m]
    titles = {k["id"]: k for k in (cur or {}).get("concepts") or [] if isinstance(k, dict) and k.get("id")}
    rows = [{"id": c, "needed_by": sum(1 for s in shut if c in s), "opens_alone": sum(1 for s in shut if s == {c}), "why": skills.get(c, {}).get("why") or "ready, but not solid yet"}
            for c in {c for s in shut for c in s} if c in titles]
    return {"questions": len(past), "open_now": len(past) - len(shut), "opens_most": sorted(rows, key=lambda r: (-r["opens_alone"], -r["needed_by"]))[:6]}


def worth(cur) -> dict:
    """What learning each skill is worth: its own weight, plus the weight of everything unlearned that stands on it."""
    ks = {k["id"]: k for k in cur.get("concepts") or [] if isinstance(k, dict) and k.get("id")}
    out = {i: 0.0 for i in ks}
    for i, k in ks.items():
        if k.get("status") in ("mastered", "tested_out", "skipped"):
            continue
        under, todo = {i}, list(k.get("prereqs") or [])
        while todo:
            p = todo.pop()
            if p in ks and p not in under:
                under.add(p)
                todo += ks[p].get("prereqs") or []
        for p in under:
            out[p] += k.get("weight") or 0
    return out


def frontier(cur, upcoming: list, skills: dict) -> list:
    """What to teach next in an exam course: skills whose foundations are ready, then the ones worth most, and one from each subject,
    so a hard spot in one never stops the rest."""
    subject = {t.get("id"): t.get("subject") or t.get("id") for t in cur.get("tracks") or []}
    blocked = lambda k: any(not skills.get(p, {"ready": True})["ready"] for p in k.get("prereqs") or [])
    value = worth(cur)
    ranked, first, rest = sorted(upcoming, key=lambda k: (blocked(k), -value.get(k["id"], 0))), [], []
    for k in ranked:
        (rest if subject.get(k.get("track")) in {subject.get(x.get("track")) for x in first} else first).append(k)
    return (first + rest)[:max(3, len(first))]


def report(exam, cur, events: list, bank: dict | None = None, mods: list = (), state: dict | None = None) -> dict:
    """Per skill: how much it's worth, how they do on exam questions and how fast; and what is costing the most marks."""
    bank = load_bank() if bank is None else bank
    by_q = {q["id"]: q for q in bank["questions"]}
    states = skill_states(cur, events, list(mods), state or {}, bank)
    stats: dict = {}
    for e in events:
        q = by_q.get(e.get("question_id"))
        if e.get("type") == "answer" and e.get("mode") in TEST_MODES and q:
            for cid in q["concepts"][:1]:                    # the main skill: a hard question shouldn't blame five
                stats.setdefault(cid, []).append((bool(e.get("correct")), (e.get("seconds") or 0) / q["seconds"]))
    have: dict = {}
    for q in bank["questions"]:
        have.setdefault(q["concepts"][0], []).append(q)
    drills = {}
    for e in events:
        if e.get("type") == "drill_finished":
            drills[e.get("drill_id")] = {k: e.get(k) for k in ("right", "total", "median_ms", "target_ms", "automatic")}
    skills = []
    for k in (cur or {}).get("concepts") or []:
        if not isinstance(k, dict) or k.get("status") == "skipped":
            continue
        got, weight = stats.get(k["id"], [])[-10:], k.get("weight") or 0
        acc = sum(ok for ok, _ in got) / len(got) if got else None
        pace = median(t for _, t in got) if got else None
        taught = states[k["id"]]["taught"]
        sure = min(len(got) / ENOUGH, 1)
        lost = weight * (1 - (acc or 0) * sure)               # few answers: still mostly unknown, so mostly to gain
        why = ("not taught yet" if not taught else "no exam questions tried" if not got
               else f"{round(acc * 100)}% right on {len(got)}" + (f", {pace:.1f}x the target time" if pace and pace > 1.3 else ""))
        skills.append({"id": k["id"], "weight": weight, "taught": taught, "tried": len(got), "accuracy": None if acc is None else round(acc, 2),
                       "pace": None if pace is None else round(pace, 2), "bank": len(have.get(k["id"], [])), "to_gain": round(lost, 1), "why": why})
    tests = [{k: e.get(k) for k in ("ts", "name", "score", "max", "wrong", "skipped", "lost_to_wrong")} for e in events if e.get("type") == "test_finished"]
    return {"exam": (exam or {}).get("name"), "goal": (exam or {}).get("goal"),
            "most_to_gain": [{k: s[k] for k in ("id", "to_gain", "why")} for s in sorted(skills, key=lambda s: -s["to_gain"])[:6] if s["to_gain"] > 0],
            "coverage": coverage(cur, states, bank),
            "no_questions": [s["id"] for s in skills if s["weight"] and not any(s["id"] in q["concepts"] for q in bank["questions"])][:10] if bank["questions"] else [],
            "drills": drills, "tests": tests[-5:], "skills": skills}


def for_browser(exam, cur, events: list = (), mods: list = (), state: dict | None = None) -> dict:
    """What the app needs besides the questions themselves."""
    if not bank_files():
        return {}
    ok = exam if isinstance(exam, dict) and not check_exam(exam)[0] else None
    concepts = [k for k in (cur or {}).get("concepts") or [] if isinstance(k, dict)] if isinstance(cur, dict) else []
    states = skill_states(cur, list(events), list(mods), state or {}, load_bank())
    subject = {t.get("id"): t.get("subject") or t.get("name") for t in cur.get("tracks") or [] if isinstance(t, dict)} if isinstance(cur, dict) else {}
    return {"rev": bank_rev(), "questions": len(load_bank()["questions"]), "exam": ok and {k: ok.get(k) for k in ("name", "goal", "sections", "locked_sections")},
            "skills": [{"id": k.get("id"), "title": k.get("title"), "track": k.get("track"), "weight": k.get("weight") or 0, "prereqs": k.get("prereqs") or [], "subject": subject.get(k.get("track")),
                        **states[k.get("id")]} for k in concepts]}

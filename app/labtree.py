"""The skill tree's shape: facts that are easy to miss in a long list. It points; the planner and the critic judge (teacher/03-plan.md, "A strong tree")."""
from __future__ import annotations

import re
from collections import Counter
from difflib import SequenceMatcher

import labexam

VAGUE = re.compile(r"^(understand|know|learn|be (able|aware|familiar)|get|appreciate|explore|study|master|grasp|have)\b", re.I)
MANY_NEEDS = 6           # a skill that needs this many others at once is probably several skills
ENOUGH = 60              # questions in the bank, before "nobody asks this" or a weight means anything
RECENT_YEARS = 5
UNASKED = 0.2            # weight of a skill that is in the syllabus but not in these papers
TOGETHER = 3             # questions that need two skills together, before a missing link is worth a look


def _words(s) -> set:
    return set(re.findall(r"[a-z0-9]{3,}", str(s or "").lower()))


def look(cur: dict, bank: dict | None = None) -> dict:
    bank = labexam.load_bank() if bank is None else bank
    ks = {k["id"]: k for k in cur.get("concepts") or [] if isinstance(k, dict) and k.get("id")}
    needs = {i: [p for p in k.get("prereqs") or [] if p in ks] for i, k in ks.items()}
    under: dict = {}
    for i in ks:                                  # listed in teaching order, so what's below is already worked out
        under[i] = set(needs[i]).union(*(under.get(p, set()) for p in needs[i]))
    above = Counter(p for i in ks for p in under[i])
    depth: dict = {}
    for i in ks:
        depth[i] = 1 + max((depth.get(p, 0) for p in needs[i]), default=0)
    drilled, asked, pairs = {d.get("concept") for d in bank["drills"]}, Counter(), Counter()
    for q in bank["questions"]:
        main, *rest = [c for c in q["concepts"] if c in ks] or [None]
        asked.update(q["concepts"])
        pairs.update((main, c) for c in rest if main and c not in under[main] and main not in under[c])
    ids, twins = list(ks), []
    for n, a in enumerate(ids):
        for b in ids[n + 1:]:
            ta, tb = str(ks[a].get("title")).lower(), str(ks[b].get("title")).lower()
            wa, wb = _words(ks[a].get("can")), _words(ks[b].get("can"))
            if ta == tb or (len(wa & wb) >= 4 and len(wa & wb) / len(wa | wb) > .6) or (_words(ta) & _words(tb) and SequenceMatcher(None, ta, tb).ratio() > .88):
                twins.append([a, b])
    graded = any(k.get("weight") for k in ks.values())
    notes = {
        "no clear 'can'": [i for i, k in ks.items() if not k.get("can") or VAGUE.match(str(k["can"]).strip())],
        "maybe several skills": [i for i, k in ks.items() if k.get("kind") != "workshop" and (len(needs[i]) >= MANY_NEEDS or len(re.findall(r";|\band\b", str(k.get("can") or ""))) >= 3)],
        "nothing needs it, and it has no weight": [i for i, k in ks.items() if graded and not above[i] and not k.get("weight") and k.get("kind") != "workshop"],
        "stands on nothing": [i for i in ks if not needs[i] and not above[i]],
        "maybe the same skill twice": twins,
        "questions need both, but there's no link": [[a, b, n] for (a, b), n in pairs.most_common() if n >= TOGETHER],
        "link already there through another skill": [[i, p] for i in ks for p in needs[i] if any(p in under[o] for o in needs[i] if o != p)],
        "many stand on it, and it has no drill": [i for i, n in above.most_common() if n >= max(5, len(ks) // 10) and i not in drilled] if graded else [],
        "real steps that no skill covers": [[f"{q['id']}#{n}", step] for q in bank["questions"] for n, step in enumerate(q.get("missing") or [], 1)],
        "no question in the bank needs it": [i for i in ks if i not in asked and ks[i].get("kind") != "workshop" and not any(i in under[a] for a in asked if a in ks)] if len(bank["questions"]) >= ENOUGH else [],
    }
    past = [q for q in bank["questions"] if q["source"]["kind"] == "past"] if bank["questions"] else []
    tracks = Counter(k.get("track") for k in ks.values())
    return {"skills": len(ks), "longest_path": max(depth.values(), default=0), "tracks": dict(tracks),
            "real_questions": len(past), "covered": sum(1 for q in past if not q.get("missing")),
            "holds_up_most": [[i, n] for i, n in above.most_common(8)], "look_at": {k: v for k, v in notes.items() if v}}


def weigh(cur: dict, bank: dict) -> tuple[dict | None, str]:
    """Weights counted from the bank instead of guessed: the share of recent past questions (by marks, if given) that need each skill directly."""
    past = [q for q in bank["questions"] if q["source"]["kind"] == "past"]
    newest = max((q["source"]["year"] for q in past), default=0)
    recent = [q for q in past if q["source"]["year"] > newest - RECENT_YEARS]
    if len(recent) < ENOUGH:
        return None, f"only {len(recent)} past questions from the last {RECENT_YEARS} years in the bank; {ENOUGH} are needed before counting means something"
    total, got = sum(q.get("marks") or 1 for q in recent), Counter()
    for q in recent:
        for c in set(q["concepts"]):
            got[c] += q.get("marks") or 1
    return {**cur, "concepts": [{**k, "weight": round(100 * got[k["id"]] / total, 1) or UNASKED} for k in cur["concepts"]]}, f"weights counted from {len(recent)} questions, {newest - RECENT_YEARS + 1}–{newest}"


def settle(change: dict, files: dict) -> tuple[list, list, int]:
    """After new skills: move each step they cover from a question's `missing` to its `concepts`, and forget the dropped ones.
    `files`: {name: bank file content}, changed in place. Returns (errors, names changed, steps settled)."""
    where = {q["id"]: (name, q) for name, d in files.items() for q in d.get("questions") or [] if isinstance(q, dict) and q.get("id")}
    jobs = [(ref, k.get("id")) for k in change.get("add") or [] if isinstance(k, dict) for ref in k.get("covers") or []] + [(ref, None) for ref in change.get("drop") or []]
    errs, todo = [], {}
    for ref, cid in jobs:
        qid, _, n = str(ref).rpartition("#")
        steps = where[qid][1].get("missing") or [] if qid in where else []
        if not (n.isdigit() and 1 <= int(n) <= len(steps)):
            errs.append(f"{ref}: no such missing step (./labctl tree lists them)")
        else:
            todo.setdefault(qid, []).append((int(n) - 1, cid))
    if errs:
        return errs, [], 0
    for qid, moves in todo.items():
        q, gone = where[qid][1], {n for n, _ in moves}
        q["concepts"] = list(dict.fromkeys(q["concepts"] + [c for _, c in moves if c]))
        q["missing"] = [s for n, s in enumerate(q["missing"]) if n not in gone]
        if not q["missing"]:
            del q["missing"]
    return [], sorted({where[q][0] for q in todo}), sum(len({n for n, _ in m}) for m in todo.values())


# ---------------------------------------------------------------- changing a big tree with small files

MOVABLE = {"id", "prereqs", "weight", "track"}
LOCKED = ("active", "mastered", "tested_out")       # already taught or proven: a plan change never touches these


def apply(cur: dict, change: dict, used: set = frozenset()) -> tuple[dict | None, list, dict]:
    """(new curriculum, errors, counts). `change` = {"add": [skill], "change": [{"id", ...}], "remove": [id],
    "split": [{"id", "under": [smaller skills, in learning order], "can": what is left}]}.
    A split keeps the old id as the last, hardest piece, so links, lessons and exam questions still point to the right thing.
    `used`: ids that questions in the bank need, which can't be removed."""
    errs, count = [], {"added": 0, "changed": 0, "removed": 0, "split": 0}
    if not isinstance(change, dict) or not change or set(change) - {"add", "change", "remove", "split", "drop"} or not all(isinstance(v, list) for v in change.values()):
        return None, ['expected {"add": [...], "change": [...], "remove": [...], "split": [...]}'], count
    ks = {k["id"]: {**k, "prereqs": list(k.get("prereqs") or [])} for k in cur["concepts"]}
    change = {**change, "add": [{x: v for x, v in k.items() if x != "covers"} if isinstance(k, dict) else k for k in change.get("add", [])]}
    change.pop("drop", None)

    def new(k, like=None, first=()):
        if not (isinstance(k, dict) and isinstance(k.get("id"), str)):
            errs.append(f"a new skill needs an id: {str(k)[:80]}")
        elif k["id"] in ks:
            errs.append(f"{k['id']}: already in the tree")
        else:
            base = {"track": like.get("track"), **({"weight": like["weight"]} if like.get("weight") is not None else {})} if like else {}
            can = str(k.get("can") or "")
            ks[k["id"]] = {"title": can.rstrip("."), **base, "status": "todo", "modules": [], **k, "prereqs": list(k.get("prereqs") or first)}
            return True
        return False

    def open_(cid, what, locked=LOCKED):
        if cid not in ks:
            errs.append(f"{cid}: can't {what} it, it isn't in the tree")
        elif ks[cid].get("status") in locked:
            errs.append(f"{cid}: can't {what} it, it's {ks[cid]['status']}. Add a new skill instead")
        else:
            return True
        return False

    for s in change.get("split", []):
        cid, under = (s.get("id"), s.get("under")) if isinstance(s, dict) else (None, None)
        if not (isinstance(under, list) and under and s.get("can")):
            errs.append(f"{cid}: a split needs 'under' (the smaller skills) and 'can' (what is left for the old one)")
        elif open_(cid, "split", LOCKED[1:]):          # being taught is exactly when you see how many steps it really is
            old = ks[cid]
            made = [p["id"] for i, p in enumerate(under) if new(p, old, old["prereqs"] if i == 0 else [str(under[i - 1].get("id"))])]
            if old.get("status") == "active":
                old = {**old, "status": "todo", "modules": []}      # what is left of it comes after its smaller skills
            old = {x: v for x, v in old.items() if x != "steps"}           # they described the bigger skill
            ks[cid] = {**old, **({"steps": s["steps"]} if s.get("steps") else {}), "can": s["can"], "title": s.get("title") or old["title"], "prereqs": list(dict.fromkeys((s.get("prereqs") or old["prereqs"]) + made))}
            count["split"] += 1
    for k in change.get("add", []):
        count["added"] += new(k)
    for k in change.get("change", []):
        cid = k.get("id") if isinstance(k, dict) else None
        if cid in ks and set(k) <= MOVABLE:            # where a skill sits is a best guess, so it may move even when it's taught
            ks[cid].update(k)
            count["changed"] += 1
        elif open_(cid, "change"):
            if set(k) & {"status", "modules"}:
                errs.append(f"{cid}: status and modules aren't changed here (./labctl concept)")
            ks[cid].update(k)
            count["changed"] += 1
    for cid in change.get("remove", []):
        if cid in used:
            errs.append(f"{cid}: can't remove it, questions in the bank need it")
        elif open_(cid, "remove"):
            gone = ks.pop(cid)
            for k in ks.values():
                if cid in k["prereqs"]:
                    k["prereqs"] = list(dict.fromkeys(p for q in k["prereqs"] for p in (gone["prereqs"] if q == cid else [q])))
            count["removed"] += 1
    for k in ks.values():
        lost = [p for p in k["prereqs"] if p not in ks]
        if lost:
            errs.append(f"{k['id']}: stands on {lost}, which aren't in the tree")
    order: dict = {}

    def visit(cid, path):
        if cid in order or cid not in ks:
            return
        if cid in path:
            errs.append(f"a circle: {' → '.join(path[path.index(cid):] + [cid])}")
            return
        for p in ks[cid]["prereqs"]:
            visit(p, path + [cid])
        order.setdefault(cid, ks[cid])

    for cid in list(ks):
        visit(cid, [])
    return (None if errs else {**cur, "concepts": list(order.values())}), list(dict.fromkeys(errs)), count

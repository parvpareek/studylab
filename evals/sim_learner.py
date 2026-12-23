#!/usr/bin/env python3
"""A pretend learner that does one sitting in the active course, the way the web app would record it.

    STUDYLAB_HOME=<sandbox> python3 evals/sim_learner.py <persona>

Behaviour is scripted (evals/learners/<persona>.json) and deterministic, so two runs of the same tutor see the
same learner. The tutor must not read the .json (that's the learner's hidden mind); it may read the .md.

What the learner model does (simple on purpose):
- Each question's chance of a miss depends on its concepts: already known, rusty, new, never taught, or a
  misconception. New material gets easier each time a later lesson uses it again (practice pays off).
- A misconception keeps causing misses until a lesson that *targets* it (its keyword appears in a brief, and a
  question on it is asked) has been done, then fades.
- Misses are spread evenly (a 20% miss chance means every fifth question), so a score depends on what was asked,
  never on luck or on what the ids are called.
- `speeds_up_after`: after that many sittings, everything new gets easier (the learner found their feet), and it feels
  too easy until the tutor raises the pace.
- A sitting lasts `stamina_minutes` (from the learner's own file; the tutor doesn't plan by time). Reading, questions, code and failed runs all
  take time, so long lessons mean less progress.
- Due reviews come first (at most 8, like the app). Between sittings the review deck ages `days_between` days.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "app"))
import labcore as core  # noqa: E402
import labplan  # noqa: E402

SRS_LADDER = [1, 3, 7, 14, 30]
REVIEW_CAP = 8


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def today() -> str:
    return date.today().isoformat()


def minutes(unit: dict) -> float:
    """Roughly how long a unit takes this learner before any trouble: read, answer, code."""
    return (len((unit.get("brief") or "").split()) / 130 + 1.0 * len(unit.get("quiz") or [])
            + 6.0 * len(unit.get("challenges") or []))


def same_shape(a: str, b: str) -> bool:
    """Would this wrong answer be typed into a box that expects `b`? (no "O(1)" where a number is asked for)"""
    num = lambda s: bool(re.fullmatch(r"[\d\s.,-]+", s.strip()))
    return num(a) == num(b)


class Learner:
    def __init__(self, persona: str):
        self.name = persona
        self.p = json.loads((ROOT / "evals" / "learners" / f"{persona}.json").read_text())
        self.state = core.load_state() or {}
        for k in ("modules", "srs", "fumbles"):
            self.state.setdefault(k, {})
        self.sim_file = core.DATA / "sim-learner.json"            # the simulator's own memory, not app state
        self.sim = json.loads(self.sim_file.read_text()) if self.sim_file.exists() else {"sittings": 0, "targeted": []}
        self.sim.setdefault("carry", {})
        self.profile = labplan.load_profile() or {}
        self.sim.setdefault("start_pace", self.profile.get("pace"))
        self.used = 0.0                                           # minutes used in this sitting
        self.mods = core.load_raw_modules()
        self.qmap, self.cmap = labplan._concept_index(self.mods)
        self.log: list[str] = []

    # ---------------------------------------------------------------- learner model
    @staticmethod
    def _tokens(cid: str) -> list:
        return [t for t in re.split(r"[^a-z0-9]+", cid.lower()) if t]

    def _match(self, cid: str, pats) -> bool:
        """A pattern matches whole words of the concept id, plural-tolerant: 'loop' matches py.for-loops,
        'default' matches py.default-args but not py.defaultdict."""
        toks = self._tokens(cid)
        for pat in pats or []:
            pt = self._tokens(pat)
            n = len(pt)
            for i in range(len(toks) - n + 1):
                if all(toks[i + j] in (w, w + "s", w + "es") for j, w in enumerate(pt)):
                    return True
        return False

    def kind(self, cid: str) -> str:
        """known | rusty | new: from the persona's lists, else its `unmatched` default."""
        if self._match(cid, self.p.get("knows")):
            return "known"
        if self._match(cid, self.p.get("rusty")):
            return "rusty"
        return self.p.get("unmatched", "new")

    def slips(self, source: str, rate: float) -> bool:
        """Spread misses evenly: each source of trouble adds up until it makes one miss."""
        total = self.sim["carry"].get(source, 0.5) + rate
        self.sim["carry"][source] = total - 1 if total >= 1 else total
        return total >= 1

    def names(self, mc: dict) -> list:
        return [mc["match"], *mc.get("also", [])]

    def exposures(self, cid: str, before_lesson: str | None) -> int:
        """Finished lessons (other than this one) tagged with the concept."""
        done = {mid for mid, m in self.state["modules"].items() if isinstance(m, dict) and m.get("finishedAt")}
        return sum(1 for m in self.mods if m.get("id") in done and m.get("id") != before_lesson
                   and cid in labplan.lesson_concepts(m))

    def taught(self, cid: str, lesson: dict) -> bool:
        return cid in labplan.lesson_concepts(lesson) or self.exposures(cid, lesson.get("id")) > 0

    def miss_chance(self, cids: list, lesson: dict | None, mode: str) -> tuple[float, str | None, str]:
        """-> (chance of a wrong answer, wrong answer text if a misconception drives it, what causes it)."""
        p = self.p
        worst, wrong, source = 0.0, None, "known"
        for cid in cids or ["?"]:
            mc = next((m for m in p.get("misconceptions", []) if self._match(cid, self.names(m))), None)
            if mc and mc["match"] not in self.sim["targeted"]:
                if mc["rate"] > worst:
                    worst, wrong, source = mc["rate"], mc.get("wrong"), "misconception:" + mc["match"]
                continue
            k = self.kind(cid)
            if k == "known":
                rate = p["rates"]["known"]
            elif k == "rusty":
                rate = p["rates"]["rusty"] * (0.3 ** self.exposures(cid, lesson and lesson.get("id")))
            elif lesson is not None and not self.taught(cid, lesson):
                rate, k = p["rates"]["untaught"], "untaught"
            else:
                rate = p["rates"]["new"] * (0.6 ** self.exposures(cid, lesson and lesson.get("id")))
            if mc:                                   # a targeted misconception leaves a small residue
                rate = max(rate, 0.15)
            if self.sim["sittings"] >= p.get("speeds_up_after", 10**6):
                # found their feet: easy at the starting pace, about right once the tutor speeds up
                rate *= 0.5 if self.profile.get("pace") == self.sim["start_pace"] else 0.75
            if rate > worst:
                worst, wrong, source = rate, None, k
        if mode == "review":
            worst *= 0.7
        return worst, wrong, source

    # ---------------------------------------------------------------- app-like recording
    def ev(self, **e):
        core.append_event({k: v for k, v in e.items() if v is not None or k == "part_id"})

    def unit_state(self, mid: str, ukey):
        m = self.state["modules"].setdefault(mid, {})
        if ukey is None:
            return m
        if ukey == core.SYNTHESIS:
            return m.setdefault("synthesis", {})
        return m.setdefault("parts", {}).setdefault(ukey, {})

    def grade_card(self, qid: str, ok: bool):
        s = self.state["srs"].get(qid) or {"reps": 0, "interval": 0, "ease": 2.5, "lapses": 0}
        if ok:
            s["reps"] = s.get("reps", 0) + 1
            s["interval"] = SRS_LADDER[min(s["reps"], len(SRS_LADDER)) - 1]
        else:
            s["reps"], s["interval"] = 0, 1
            s["lapses"] = s.get("lapses", 0) + 1
        s["due"] = (date.today() + timedelta(days=s["interval"])).isoformat()
        s["last"] = today()
        self.state["srs"][qid] = s

    def answer(self, q: dict, lesson: dict, mode: str, attempt: int, part_id, diagnostic=False) -> bool:
        cids = self.qmap.get(q["id"]) or []
        rate, wrong_text, source = self.miss_chance(cids, None if mode == "review" else lesson, mode)
        if attempt > 1:
            rate *= 0.5                                         # they read the explanations
        if diagnostic and cids and all(self.kind(c) == "new" for c in cids):
            ok = False                                          # honest: "I don't know yet"
        else:
            ok = not self.slips(source, rate)
        if q["type"] == "mcq":
            opts = q.get("options") or []
            if ok:
                given = q["answer"]
            else:
                idk = next((i for i, o in enumerate(opts) if "don't know" in o.lower()), None)
                given = idk if diagnostic and idk is not None else next(i for i in range(len(opts)) if i != q["answer"])
            text = f"{'ABCDEFGH'[given]}. {opts[given]}"
        else:
            right = str((q.get("accept") or [""])[0])
            if wrong_text and not same_shape(wrong_text, right):
                wrong_text = None
            text = right if ok else (wrong_text or ("I don't know yet" if diagnostic else "not sure"))
        if not diagnostic:
            self.grade_card(q["id"], ok)
            if not ok:
                f = self.state["fumbles"].get(q["id"]) or {"qid": q["id"], "moduleId": lesson["id"], "count": 0}
                f["count"] += 1
                f["last"] = today()
                self.state["fumbles"][q["id"]] = f
        self.ev(type="answer", lesson_id=lesson["id"], question_id=q["id"], correct=ok, given=text, mode=mode, part_id=part_id)
        return ok

    # ---------------------------------------------------------------- one unit
    def do_unit(self, m: dict, ukey, unit: dict) -> bool:
        """Read, quiz (one retake), challenges, finish. Returns False if they gave up for today."""
        mid, pid = m["id"], core.event_part_id(ukey)
        diagnostic = m.get("role") == "diagnostic"
        us = self.unit_state(mid, ukey)
        if ukey not in (None, core.SYNTHESIS):
            self.ev(type="part_started", lesson_id=mid, part_id=pid)
        if not us.get("briefRead"):
            us["briefRead"] = True
            self.ev(type="brief_read", lesson_id=mid, part_id=pid)
        brief = (unit.get("brief") or "").lower()
        quiz = [q for q in unit.get("quiz") or [] if isinstance(q, dict)]
        self.used += minutes(unit)
        mark = unit.get("passMark", core.PARTS_PASS if core.is_parts_module(m) else core.FLAT_PASS)
        first_acc, passed_quiz = 1.0, True
        if quiz:
            for attempt in (1, 2):
                score = sum(self.answer(q, m, "module", attempt, pid, diagnostic) for q in quiz)
                us["quizBest"] = max(us.get("quizBest", 0), score)
                us.update(quizLast=score, quizTotal=len(quiz), quizAt=today())
                self.ev(type="quiz_finished", lesson_id=mid, score=score, total=len(quiz), mode="module", part_id=pid)
                if attempt == 2:
                    self.used += 0.5 * len(quiz)
                if attempt == 1:
                    first_acc = score / len(quiz)
                passed_quiz = diagnostic or score >= core.pass_need(len(quiz), mark)
                if passed_quiz:
                    break
            self.log.append(f"{pid or mid}: quiz first try {first_acc:.0%}" + ("" if passed_quiz else ", failed twice"))
        # a misconception counts as targeted once a unit names it in the brief and asks about it
        for mc in self.p.get("misconceptions", []):
            if any(n in brief for n in self.names(mc)) and any(self._match(c, self.names(mc)) for q in quiz for c in self.qmap.get(q["id"]) or []):
                if mc["match"] not in self.sim["targeted"]:
                    self.sim["targeted"].append(mc["match"])
        if diagnostic:
            if not us.get("finishedAt"):
                us["finishedAt"] = now()
                self.ev(type="lesson_finished", lesson_id=mid)
            return True
        max_fails = 0
        for c in unit.get("challenges") or []:
            if not isinstance(c, dict):
                continue
            rate, _, _ = self.miss_chance(self.cmap.get(c["id"]) or [], m, "module")
            fails = 0 if rate < 0.15 else 1 if rate < 0.3 else 2 if rate < 0.5 else 3
            cs = us.setdefault("challenges", {}).setdefault(c["id"], {"passed": False, "attempts": 0})
            for i in range(fails):
                if i == 1:
                    self.ev(type="hint_opened", lesson_id=mid, challenge_id=c["id"], part_id=pid)
                self.run(m, pid, c, self.buggy(c, i), cs)
            res = self.run(m, pid, c, c.get("solution") or "", cs)
            max_fails = max(max_fails, fails)
            self.used += 2 * fails
            self.log.append(f"{pid or mid}: challenge {c['id']} passed on run {fails + 1}" if res.get("passed")
                            else f"{pid or mid}: challenge {c['id']} solution did not pass")
        # how it felt
        p = self.p["feel"]
        felt = ("too_hard" if (first_acc < p["hard_below"] or max_fails >= 3) else
                "too_easy" if (first_acc >= p["easy_at"] and max_fails == 0) else "just_right")
        if not passed_quiz:
            felt = "too_hard"
        us["feel"] = felt
        self.ev(type="feel", lesson_id=mid, rating=felt, part_id=pid)
        if not passed_quiz:
            return False
        if not us.get("completedAt"):
            us["completedAt"] = now()
            if ukey not in (None, core.SYNTHESIS):
                self.ev(type="part_finished", lesson_id=mid, part_id=pid)
            elif ukey == core.SYNTHESIS:
                self.ev(type="synthesis_finished", lesson_id=mid)
        if ukey in (None, core.SYNTHESIS):
            mstate = self.state["modules"][mid]
            if not mstate.get("finishedAt"):
                mstate["finishedAt"] = now()
                self.ev(type="lesson_finished", lesson_id=mid)
            gap = next((mc["explain_gap"] for mc in self.p.get("misconceptions", [])
                        if mc["match"] not in self.sim["targeted"] and mc.get("explain_gap")
                        and any(self._match(c, self.names(mc)) for c in labplan.lesson_concepts(m))), "")
            names = [c.split(".")[-1].replace("-", " ").replace("_", " ") for c in labplan.lesson_concepts(m)][:3]
            text = (self.p["explain"].format(title=m.get("title", mid), ideas=", ".join(names) or "this")
                    + (" " + gap if gap else ""))
            self.ev(type="explain", lesson_id=mid, text=text)
        return True

    @staticmethod
    def buggy(c: dict, i: int) -> str:
        """A realistic wrong attempt: first a typo (a missing bracket or colon), then the solution with one meaningful
        line dropped, or the template if there's no solution."""
        lines = (c.get("solution") or "").splitlines()
        body = [n for n, ln in enumerate(lines) if ln.strip() and not ln.strip().startswith(("#", "def ", "import ", "from "))]
        if not body:
            return c.get("template") or ""
        typo = next((n for n in reversed(body) if lines[n].rstrip().endswith((")", ":"))), None)
        if i == 0 and typo is not None:
            return "\n".join(ln.rstrip()[:-1] if n == typo else ln for n, ln in enumerate(lines)) + "\n"
        drop = body[-1 - (i % len(body))]
        return "\n".join(ln for n, ln in enumerate(lines) if n != drop) + "\n"

    def run(self, m, pid, c, code, cs) -> dict:
        res = core.run_challenge(code, c) if code.strip() else {"passed": False, "stderr": "", "exit_code": 1,
                                                                 "elapsed_ms": 0, "stdout": "", "timed_out": False}
        attempt = core.count_code_runs(c["id"]) + 1
        self.ev(type="code_run", lesson_id=m["id"], part_id=pid, challenge_id=c["id"], passed=bool(res.get("passed")),
                attempt=attempt, elapsed_ms=res.get("elapsed_ms", 0), error=core.error_summary(res))
        cs["attempts"] = cs.get("attempts", 0) + 1
        cs["code"] = code
        if res.get("passed"):
            cs["passed"] = True
        return res

    # ---------------------------------------------------------------- a sitting
    def reviews(self):
        due = [qid for qid, s in self.state["srs"].items() if isinstance(s, dict) and str(s.get("due", "9")) <= today()]
        due = sorted(due, key=lambda q: self.state["srs"][q]["due"])[:REVIEW_CAP]
        if not due:
            return
        by_q = {q["id"]: (m, q) for m in self.mods for _, _, _, q in core.iter_questions(m)}
        due = [q for q in due if q in by_q]
        score = sum(self.answer(by_q[q][1], by_q[q][0], "review", 1, None) for q in due)
        self.ev(type="quiz_finished", lesson_id=None, score=score, total=len(due), mode="review")
        self.used += 0.5 * len(due)
        self.log.append(f"reviews: {score}/{len(due)}")

    def next_units(self):
        """Unfinished units in the order the app offers them: oldest lesson first, parts in order."""
        mods = sorted(self.mods, key=lambda m: ((m.get("source") or {}).get("created_at") or "", m.get("id")))
        for m in mods:
            ms = self.state["modules"].get(m["id"]) or {}
            if ms.get("finishedAt"):
                continue
            for ukey, unit in [(p.get("id"), p) for p in core.ordered_parts(m)] + (
                    [(core.SYNTHESIS, m["synthesis"])] if m.get("synthesis") else []) if core.is_parts_module(m) else [(None, m)]:
                if core.is_planned(unit):       # not written yet: the learner has to stop here
                    break
                st = (ms if ukey is None else (ms.get("synthesis") or {}) if ukey == core.SYNTHESIS
                      else (ms.get("parts") or {}).get(ukey) or {})
                if not st.get("completedAt"):
                    yield m, ukey, unit

    def sitting(self):
        # time passes between sittings: age the review deck
        days = self.p.get("days_between", 1) if self.sim["sittings"] else 0
        for s in self.state["srs"].values():
            if isinstance(s, dict) and s.get("due"):
                s["due"] = (date.fromisoformat(s["due"]) - timedelta(days=days)).isoformat()
        self.reviews()
        budget = self.p.get("stamina_minutes") or 30
        done = 0
        for m, ukey, unit in list(self.next_units()):
            if done and self.used + minutes(unit) > budget:          # always at least one, even if it runs over
                break
            if m.get("id") not in self.state["modules"]:
                self.state["modules"][m["id"]] = {"startedAt": now()}
                self.ev(type="lesson_started", lesson_id=m["id"])
                if core.is_parts_module(m):
                    self.state["modules"][m["id"]]["introRead"] = True
                    self.ev(type="intro_read", lesson_id=m["id"])
            done += 1
            if not self.do_unit(m, ukey, unit):
                self.log.append("stopped for today after failing a quiz twice")
                break
        self.sim["sittings"] += 1
        core.write_json_atomic(core.STATE, self.state)
        core.write_json_atomic(self.sim_file, self.sim)
        print(f"{self.name}: sitting {self.sim['sittings']} done, about {self.used:.0f} of {budget} minutes, {done} part(s)")
        for line in self.log or ["nothing to do: no unfinished lessons"]:
            print("  " + line)


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    if core.DATA is None or not core.DATA.exists():
        print("no active course (set STUDYLAB_HOME to the sandbox)")
        return 2
    Learner(sys.argv[1]).sitting()
    return 0


if __name__ == "__main__":
    sys.exit(main())

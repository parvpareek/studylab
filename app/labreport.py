"""Markdown activity report built from events.ndjson + state.json + content.

This is what the tutor reads (via `labctl report`) to decide what to teach next.
"""
from __future__ import annotations

from collections import OrderedDict
from datetime import date

import labcore as core
import labplan

MAX_TEXT = 160


def _short(s, n: int = MAX_TEXT) -> str:
    s = " ".join(str(s if s is not None else "").split())
    return s if len(s) <= n else s[: n - 1] + "…"


def _code(s) -> str:
    """Short text safe to wrap in a markdown code span."""
    return _short(s, 60).replace("`", "'")


def _expected(q: dict) -> str:
    if q.get("type") == "mcq":
        opts = q.get("options") or []
        a = q.get("answer")
        return opts[a] if isinstance(a, int) and 0 <= a < len(opts) else "?"
    return (q.get("accept") or ["?"])[0]


def _index(mods: list):
    """question/challenge id -> (module, item, unit_key) across flat lessons, parts and synthesis."""
    questions, challenges = {}, {}
    for m in mods:
        for _, _, ukey, q in core.iter_questions(m):
            questions[q.get("id")] = (m, q, ukey)
        for _, _, ukey, c in core.iter_challenges(m):
            challenges[c.get("id")] = (m, c, ukey)
    return questions, challenges


def _filter_events(events: list, since) -> list:
    if since is None:
        return events
    out = []
    for e in events:
        t = core.event_time(e)
        if t is not None and t >= since:
            out.append(e)
    return out


def _lesson_of(e: dict, questions: dict, challenges: dict):
    if e.get("lesson_id"):
        return e["lesson_id"]
    if e.get("question_id") in questions:
        return questions[e["question_id"]][0].get("id")
    if e.get("challenge_id") in challenges:
        return challenges[e["challenge_id"]][0].get("id")
    return None


def _group(events: list, questions: dict, challenges: dict):
    by_lesson: "OrderedDict[str, list]" = OrderedDict()
    for e in events:
        lid = _lesson_of(e, questions, challenges)
        if lid:
            by_lesson.setdefault(lid, []).append(e)
    return by_lesson


def _lesson_section(lid: str, evs: list, mod_by_id: dict, questions: dict, challenges: dict, state: dict) -> list:
    m = mod_by_id.get(lid)
    if core.is_parts_module(m):
        return _parts_section(m, evs, questions, challenges, state)
    title = m.get("title") if m else "(lesson no longer loaded)"
    lines = [f"### {lid} · {title}"]
    if m:
        st = core.lesson_stats(m, state)
        lines.append(
            f"- Progress: level {st['level']}/4 ({st['pct']}%) · brief {'read' if st['brief_read'] else 'unread'}"
            f" · quiz best {st['quiz_best']}/{st['quiz_total']} (pass {st['quiz_pass']})"
            f" · challenges {st['passed']}/{st['challenges']}"
            f"{' · finished' if st['finished'] else ''}"
        )
    lines += _quiz_lines(evs, questions)
    lines += _code_lines(evs)
    for e in evs:
        if e.get("type") == "feedback":
            lines.append(f"- Feedback: **{e.get('signal')}**{(' — ' + _short(e.get('note'))) if e.get('note') else ''}")
        elif e.get("type") == "feel":
            lines.append(f"- Felt **{e.get('rating')}**{(' (' + e['part_id'] + ')') if e.get('part_id') else ''}")
    return lines


def _unit_of_event(e: dict, m: dict, questions: dict, challenges: dict):
    """Which unit of parts-module m an event belongs to: part id, 'synthesis', or None (lesson-level/old)."""
    for key, index in (("question_id", questions), ("challenge_id", challenges)):
        hit = index.get(e.get(key))
        if hit and hit[0] is m:
            return hit[2]
    if "part_id" in e:                      # key present: new-style event; null means synthesis
        return e["part_id"] or (core.SYNTHESIS if e.get("type") in ("quiz_finished", "brief_read") else None)
    return None                             # no part_id at all: flat-era event or lesson-level


def _unit_status(pr: dict) -> str:
    if pr.get("planned"):
        return "planned, not written yet"
    if pr["complete"] and pr.get("unlocked") is False:   # passed, then the tutor added parts before it
        return f"passed earlier{' ' + str(pr['completed_at'])[:10] if pr.get('completed_at') else ''}, locked until new parts are done"
    if pr["complete"]:
        return f"complete{' ' + str(pr['completed_at'])[:10] if pr.get('completed_at') else ''}"
    return "open" if pr.get("unlocked") else "locked"


def _unit_line(label: str, pr: dict, brief: bool) -> str:
    if pr.get("planned"):
        return f"- {label}: planned, not written yet"
    last = f", last {pr['quiz_last']}" if pr.get("quiz_last") is not None else ""
    return (f"- {label}: **{_unit_status(pr)}**"
            f"{(' · brief ' + ('read' if pr['brief_read'] else 'unread')) if brief else ''}"
            f" · quiz best {pr['quiz_best']}/{pr['quiz_total']} (pass {pr['quiz_pass']}){last}"
            f" · challenges {pr['passed']}/{pr['challenges']}")


def _parts_section(m: dict, evs: list, questions: dict, challenges: dict, state: dict) -> list:
    prog = core.module_progress(m, state)
    syn = prog["synthesis"]
    lines = [f"### {m['id']} · {m.get('title')}",
             f"- Progress: {prog['parts_done']}/{prog['parts_total']} parts · synthesis {_unit_status(syn)}"
             f" · level {prog['level']}/4 ({prog['pct']}%){' · finished' if prog['complete'] else ''}"]
    if prog["has_intro"]:
        lines.append(f"- Intro: {'read' if prog['intro_read'] else 'not read (Part 1 locked)'}")
    legacy = prog["legacy"]
    if legacy:
        lines.append(f"- Previous flat version: quiz best {legacy.get('quizBest', 0)}/{legacy.get('quizTotal', '?')}"
                     f"{', finished ' + str(legacy['finishedAt'])[:10] if legacy.get('finishedAt') else ''}")
    if prog["orphaned_parts"]:
        lines.append(f"- State kept for parts no longer in the module (ignored): {prog['orphaned_parts']}")
    buckets: dict = {}
    for e in evs:
        buckets.setdefault(_unit_of_event(e, m, questions, challenges), []).append(e)
    for pr in prog["parts"]:
        lines.append(_unit_line(f"Part {pr['index']} `{pr['id']}` {pr['title']}", pr, brief=True))
        bucket = buckets.get(pr["id"], [])
        lines += _quiz_lines(bucket, questions, "  ", f" [{pr['id']}]") + _code_lines(bucket, "  ")
    lines.append(_unit_line("Synthesis", syn, brief=False))
    bucket = buckets.get(core.SYNTHESIS, [])
    lines += _quiz_lines(bucket, questions, "  ", " [synthesis]") + _code_lines(bucket, "  ")
    other = [e for e in buckets.get(None, []) if e.get("type") in ("answer", "quiz_finished", "code_run")]
    other += [e for k, b in buckets.items() if k not in (None, core.SYNTHESIS) and k not in
              {x["id"] for x in prog["parts"]} for e in b]
    if other:
        lines.append("- Older activity (previous version or removed parts):")
        lines += _quiz_lines(other, questions, "  ") + _code_lines(other, "  ")
    for e in evs:
        if e.get("type") == "feedback":
            lines.append(f"- Feedback: **{e.get('signal')}**{(' — ' + _short(e.get('note'))) if e.get('note') else ''}")
        elif e.get("type") == "feel":
            lines.append(f"- Felt **{e.get('rating')}**{(' (' + e['part_id'] + ')') if e.get('part_id') else ''}")
    return lines


def _quiz_lines(evs: list, questions: dict, indent: str = "", part_label: str = "") -> list:
    lines = []
    scores = [f"{e.get('score')}/{e.get('total')}" for e in evs
              if e.get("type") == "quiz_finished" and e.get("mode", "module") == "module"]
    if scores:
        lines.append(f"{indent}- Quiz runs: {', '.join(scores)}")
    answers = [e for e in evs if e.get("type") == "answer"]
    if answers:
        right = sum(1 for e in answers if e.get("correct"))
        lines.append(f"{indent}- Answers: {right}/{len(answers)} correct")
    for e in answers:
        if e.get("correct"):
            continue
        q = questions.get(e.get("question_id"), (None, {}, None))[1]
        lines.append(
            f"{indent}  - ✗ `{e.get('question_id')}`{part_label} ({e.get('mode', 'module')}): {_short(q.get('prompt', ''), 110)}"
            f" — gave `{_code(e.get('given'))}`, expected `{_code(_expected(q))}`"
        )
    return lines


def _code_lines(evs: list, indent: str = "") -> list:
    runs: "OrderedDict[str, list]" = OrderedDict()
    hinted = {e.get("challenge_id") for e in evs if e.get("type") == "hint_opened"}
    for e in evs:
        if e.get("type") == "code_run":
            runs.setdefault(e.get("challenge_id"), []).append(e)
    lines = []
    for cid, rs in runs.items():
        passed = any(r.get("passed") for r in rs)
        first_pass = next((i + 1 for i, r in enumerate(rs) if r.get("passed")), None)
        status = f"passed on run {first_pass} of {len(rs)}" if passed else f"not passed after {len(rs)} run(s)"
        lines.append(f"{indent}- Code `{cid}`: {status}" + (" (opened the hints)" if cid in hinted else ""))
        errors = [r.get("error") for r in rs if r.get("error")]
        for err in list(OrderedDict.fromkeys(errors))[-3:]:
            lines.append(f"{indent}  - error: `{_short(err, 140)}`")
    return lines


def _due_lines(state: dict, questions: dict) -> list:
    today = date.today().isoformat()
    due = [(qid, s) for qid, s in (state.get("srs") or {}).items()
           if isinstance(s, dict) and s.get("due") and s["due"] <= today and qid in questions]
    fumbles = [qid for qid in (state.get("fumbles") or {}) if qid in questions]
    lines = [f"- Review due today: **{len(due)}**", f"- Open fumbles: **{len(fumbles)}**"]
    for qid in fumbles[:15]:
        m, q, ukey = questions[qid]
        count = (state["fumbles"][qid] or {}).get("count", 1)
        where = m.get("id") + (f" / {ukey}" if ukey else "")
        lines.append(f"  - `{qid}` ({where}, missed {count}x): {_short(q.get('prompt'), 100)}")
    return lines


def _misc_lines(events: list) -> list:
    lines = []
    explains = [e for e in events if e.get("type") == "explain"]
    if explains:
        lines.append("## Explain-backs")
        for e in explains:
            lines.append(f"**{e.get('lesson_id')}** ({e.get('ts')}):")
            lines.append("> " + "\n> ".join(str(e.get("text") or "").strip().splitlines() or [""]))
            lines.append("")
    grades = [e for e in events if e.get("type") == "explain_graded"]
    if grades:
        lines.append("## Explain-back grades (0-3)")
        for e in grades:
            note = f": {_short(e.get('note'), 200)}" if e.get("note") else ""
            lines.append(f"- {e.get('lesson_id')} · **{e.get('score')}**{note}")
        lines.append("")
    checks = [e for e in events if e.get("type") == "understanding_checked"]
    if checks:
        lines.append("## Understanding checks (chat)")
        for e in checks:
            note = f": {_short(e.get('note'), 200)}" if e.get("note") else ""
            lines.append(f"- {', '.join(e.get('concepts') or [])} ({e.get('by', 'tutor')}){note}")
        lines.append("")
    asks = [e for e in events if e.get("type") == "question"]
    if asks:
        lines.append("## Questions the learner asked")
        for e in asks:
            where = " / ".join(str(e[k]) for k in ("lesson_id", "part_id", "question_id", "challenge_id") if e.get(k))
            lines.append(f"- {e.get('ts')}{f' ({where})' if where else ''}: {_short(e.get('note'), 400)}")
        lines.append("")
    requests = [e for e in events if e.get("type") == "request_next"]
    if requests:
        lines.append("## Requests for next lesson")
        for e in requests:
            where = f" (after {e['lesson_id']})" if e.get("lesson_id") else ""
            lines.append(f"- {e.get('ts')}{where}: {_short(e.get('note') or '(no note)', 400)}")
        lines.append("")
    return lines


def _mastery_lines(mods: list, events: list) -> list:
    rows = labplan.concept_mastery(mods, events)
    if not rows:
        return []
    out = ["## Concepts (facts)", "| concept | first try | latest answers | all answers | review misses (14d) | code runs to pass |",
           "|---|---|---|---|---|---|"]
    for cid, r in sorted(rows.items()):
        ft = f"{r['first_ok']}/{r['first_try']}" if r["first_try"] else "-"
        runs = ", ".join(f"{k}:{v['passed_on'] or str(v['runs']) + '✗'}" for k, v in r["challenges"].items()) or "-"
        latest = f"{sum(r['recent'])}/{len(r['recent'])}" if r["recent"] else "-"
        out.append(f"| `{cid}` | {ft} | {latest} | {r['correct']}/{r['answers']} | {r['lapses']} | {runs} |")
    return out + [""]


def _pace_lines(mods: list, events: list) -> list:
    units = labplan.recent_units(events)
    flags = labplan.attention_flags(mods, events, None, None)
    out = ["## Recent units (first try · most runs · felt)"]
    for u in units:
        ft = "-" if u["first_try"] is None else f"{u['first_try']:.0%}"
        out.append(f"- {u['part_id'] or u['lesson_id']}: {ft} · {u['max_runs']} runs · {u['felt'] or '-'}")
    if not units:
        out.append("- (none finished yet)")
    out += ["", "## Worth a look"] + ([f"- {f}" for f in flags] or ["- (nothing flagged)"])
    out += ["- Facts, not verdicts: teacher/pacing.md says how to judge them.", ""]
    return out


def _inbox_lines(mods: list, state: dict) -> list:
    inbox = mods
    if not inbox:
        return ["- (empty)"]
    out = []
    for m in inbox:
        extra = ""
        if core.is_parts_module(m):
            prog = core.module_progress(m, state)
            extra = f" ({prog['parts_done']}/{prog['parts_total']} parts)"
        origin = "pack" if m.get("_origin") == "content" else "tutor"
        role = f", {m['role']}" if m.get("role") and m.get("role") != "lesson" else ""
        out.append(f"- `{m['id']}` {m.get('title')} — {core.inbox_status(m, state)}{extra} [{origin}{role}]")
    return out


def build_report(since_spec: str = "all") -> str:
    since = core.parse_since(since_spec)
    mods = core.load_raw_modules()
    mod_by_id = {m["id"]: m for m in mods}
    questions, challenges = _index(mods)
    state = core.load_state()
    events = _filter_events(core.read_events(), since)
    by_lesson = _group(events, questions, challenges)

    answers = [e for e in events if e.get("type") == "answer"]
    runs = [e for e in events if e.get("type") == "code_run"]
    all_events = core.read_events()
    out = [
        f"# StudyLab report · {core.course_info()['title']}",
        f"_Generated {core.now_iso()} · since: {since.isoformat(timespec='seconds') if since else 'all'}"
        f" · {len(events)} events_",
        "",
        "## Summary",
        f"- Lessons touched: {', '.join(by_lesson) or 'none'}",
        f"- Answers: {sum(1 for e in answers if e.get('correct'))}/{len(answers)} correct",
        f"- Code runs: {len(runs)} ({sum(1 for e in runs if e.get('passed'))} passing)",
    ]
    out += _due_lines(state, questions)
    out += ["", "## Lessons"]
    for lid, evs in by_lesson.items():
        out += _lesson_section(lid, evs, mod_by_id, questions, challenges, state) + [""]
    if not by_lesson:
        out += ["_No lesson activity in this window._", ""]
    out += _misc_lines(events)
    out += _mastery_lines(mods, all_events)   # mastery and pace always use the full history
    out += _pace_lines(mods, all_events)
    out += ["## Lessons in this course"] + _inbox_lines(mods, state)
    return "\n".join(out).rstrip() + "\n"


if __name__ == "__main__":  # pragma: no cover
    print(build_report())

"""Lessons as plain Markdown. Tutors write text and code well, and JSON full of escaped text badly, so a lesson is written
as one .md file and turned into the app's JSON here. `to_lesson` reads it, `to_md` writes it; nothing gets lost on the way.
The format, by example: teacher/templates/example-part.md. Python stdlib only."""
from __future__ import annotations

import ast
import json
import re

TODO = "[[TODO"          # a place the tutor still has to fill in
SECTIONS = ("Quiz", "Exercises", "Words", "Common mistake", "Map", "Worked examples", "Skills")
FRONT = {"id": "id", "track": "track", "track name": "", "track color": "", "track blurb": "", "title": "title", "subtitle": "subtitle", "role": "role",
         "skills": "concepts", "why": "", "goals": "", "intro title": "", "intro minutes": "", "pass": "passMark", "minutes": "minutes", "order": "order",
         "explain": "explain_prompt", "by": "", "created": "", "pack": ""}
PART = {"Id": "id", "Subtitle": "subtitle", "Skills": "concepts", "From": "from", "Pass": "passMark", "Drill": "drill", "Check": "check",
        "Ask": "ask", "Order": "order", "Uses": "connects", "Minutes": "minutes", "Explain": "explain_prompt"}
ITEM = {"Id": "id", "Answer": "", "Why": "explanation", "From": "from", "Skills": "concepts", "Step": "step", "Seconds": "seconds", "Type": "type",
        "Tolerance": "tolerance", "Kind": "kind", "Hint": "", "Must use": "", "Repeat": "repeat", "Alone": "alone", "Minutes": "minutes",
        "Look for": "", "Set": "", "Timeout": "timeout"}
NUMBERS = {"passMark", "minutes", "order", "ask", "seconds", "tolerance", "timeout"}
FLAGS = {"check", "repeat", "alone"}
BLOCKS = ("start", "solution", "input", "output", "tests", "model")
FENCE = re.compile(r"^(`{3,})\s*([\w+-]*)\s*$")
FIELD = re.compile(rf"^({'|'.join(ITEM)}):(?:\s+(.*))?$")
OPTION = re.compile(r"^- \[([ xX])\] (.*)$")
SPECIAL = re.compile(rf"^(# |### |## (?:{'|'.join(SECTIONS)})\s*$|(?:{'|'.join(ITEM)}):|- \[[ xX]\] |<!--|\\)")
NUMBER = re.compile(r"^-?\d[\d,]*(\.\d+)?(/\d+)?%?$|^-?\.\d+%?$")


class MdError(ValueError):
    """What's wrong with the file, one line each, with line numbers."""


# ---------------------------------------------------------------- reading

def _lines(text: str) -> list:
    """[(line number, text, inside a code block?)], without <!-- notes -->."""
    out, fence, note, opened = [], "", False, 0
    for n, raw in enumerate(text.replace("\r\n", "\n").split("\n"), 1):
        line = raw.rstrip()
        if not fence:
            if note or line.lstrip().startswith("<!--"):
                note = "-->" not in line
                continue
            if m := FENCE.match(line):
                fence, opened = m.group(1), n
                out.append((n, line, True))
                continue
            out.append((n, line, False))
        else:
            out.append((n, raw if raw.strip() else "", True))
            if re.fullmatch(r"`{3,}", line) and len(line) >= len(fence):
                fence = ""
    if fence:
        raise MdError(f"line {opened}: this code block is never closed (``` on its own line)")
    return out


def _text(rows: list) -> str:
    return "\n".join(t if code else t[1:] if t.startswith("\\") and SPECIAL.match(t[1:]) else t for _, t, code in rows).strip("\n")


def _split(rows: list, mark: str) -> tuple:
    """(rows before the first heading, [(line, heading text, its rows)])."""
    head, out = [], []
    for row in rows:
        n, t, code = row
        if not code and t.startswith(mark + " "):
            out.append((n, t[len(mark) + 1:].strip(), []))
        else:
            (out[-1][2] if out else head).append(row)
    return head, out


def _sections(rows: list) -> tuple:
    """(the text, {section: (line, rows)})."""
    head, out, now = [], {}, None
    for row in rows:
        n, t, code = row
        name = t[3:].strip() if not code and t.startswith("## ") else None
        if name in SECTIONS:
            now = out.setdefault(name, (n, []))[1]
        else:
            (head if now is None else now).append(row)
    return head, out


def _value(key: str, raw: str, n: int):
    if key in NUMBERS:
        try:
            x = float(raw)
        except ValueError:
            raise MdError(f"line {n}: expected a number, got {raw!r}") from None
        return int(x) if x == int(x) and "." not in raw else x
    if key in FLAGS:
        return raw.strip().lower() in ("yes", "true")
    if key == "concepts":
        return [x.strip() for x in raw.split(",") if x.strip()]
    if key == "connects":
        return [x.strip() for x in raw.split("; ") if x.strip()]
    return raw.strip()


def _meta(rows: list, keys: dict) -> tuple:
    """`Key: value` lines directly under a heading."""
    out, i = {}, 0
    while i < len(rows):
        n, t, code = rows[i]
        m = re.match(r"^([A-Z][a-z]*):\s*(.*)$", t) if not code else None
        if not t and not out:
            i += 1
            continue
        if not m or m.group(1) not in keys:
            break
        if m.group(2).strip():
            out[keys[m.group(1)]] = _value(keys[m.group(1)], m.group(2), n)
        i += 1
    return out, rows[i:]


def _blocks(rows: list) -> tuple:
    """(rows outside code blocks, [(line, label, code)])."""
    out, blocks, i = [], [], 0
    while i < len(rows):
        n, t, code = rows[i]
        if not code:
            out.append(rows[i])
            i += 1
            continue
        fence, label = FENCE.match(t).groups()
        j = i + 1
        while not (re.fullmatch(r"`{3,}", rows[j][1].strip()) and len(rows[j][1].strip()) >= len(fence)):
            j += 1
        blocks.append((n, label, "\n".join(r[1] for r in rows[i + 1:j])))
        i = j + 1
    return out, blocks


def _item(rows: list) -> tuple:
    """An exercise or question: (its text, [(line, key, value rows)], options). Fields can be in any order and run over several lines."""
    text, fields, options = [], [], []
    for row in rows:
        n, t, code = row
        if not code and (m := FIELD.match(t)):
            fields.append((n, m.group(1), [(n, m.group(2) or "", False)]))
        elif not code and not fields and (m := OPTION.match(t)):
            options.append([m.group(1) != " ", m.group(2).strip()])
        elif fields:
            fields[-1][2].append(row)
        elif options:
            if t:
                options[-1][1] += "\n" + t
        else:
            text.append(row)
    return text, fields, options


def _question(n: int, title: str, rows: list, qid: str) -> dict:
    text, fields, options = _item(rows)
    q, got = {"id": qid}, {}
    for line, key, val in fields:
        v = _text(val)
        if ITEM[key]:
            q[ITEM[key]] = _value(ITEM[key], v, line)
        elif key == "Answer":
            got = {"line": line, "v": v.strip()}
        else:
            raise MdError(f"line {line}: a question has no {key!r}")
    plain, blocks = _blocks(text)
    if len(blocks) == 1 and not _text(plain[_after(plain, blocks[0][0]):]).strip():
        q["code"] = blocks[0][2]
        text = plain
    q["prompt"] = (title + "\n" + _text_keep(text)).strip()
    kind = q.pop("type", None)
    if options:
        right = [i for i, (x, _) in enumerate(options) if x]
        if not right:
            raise MdError(f"line {n}: no right answer: mark it with [x]")
        q.update(type=kind or ("multi" if len(right) > 1 else "mcq"), options=[o for _, o in options])
        q["answer"] = right if q["type"] == "multi" else right[0]
    elif got:
        v = got["v"]
        if kind in (None, "number") and NUMBER.match(v) and not (kind is None and "code" in q and re.search(r"what (does|will) .*(print|show)", q["prompt"], re.I)):
            q["type"] = "number"
            q["answer"] = int(v) if re.fullmatch(r"-?\d+", v) else float(v) if re.fullmatch(r"-?\d*\.\d+", v) else v
        else:
            q["type"] = kind or ("predict" if "code" in q else "short")
            q["accept"] = [x.replace("\\n", "\n").strip() for x in re.split(r"\s+\|\s+", v) if x.strip()]
    else:
        raise MdError(f"line {n}: this question has no answer: options like `- [x] right` and `- [ ] wrong`, or `Answer: …`")
    return q


def _after(plain: list, line: int) -> int:
    return next((i for i, r in enumerate(plain) if r[0] > line), len(plain))


def _text_keep(rows: list) -> str:
    return _text(rows).strip("\n") if not rows or rows[0][1] else "\n" + _text(rows[1:]).strip("\n")


def _exercise(n: int, title: str, rows: list, cid: str) -> dict:
    c, text, case, cases, hints = {"id": cid, "kind": "write", "title": title}, [], {}, [], []
    look, i, now = [], 0, text
    while i < len(rows):
        line, t, code = rows[i]
        if code:
            fence, label = FENCE.match(t).groups()
            j = i + 1
            while not (re.fullmatch(r"`{3,}", rows[j][1].strip()) and len(rows[j][1].strip()) >= len(fence)):
                j += 1
            body = "\n".join(r[1] for r in rows[i + 1:j])
            if label not in BLOCKS:
                if now is text:
                    text += rows[i:j + 1]
                else:
                    raise MdError(f"line {line}: a code block here needs one of these names after the ```: {', '.join(BLOCKS)}")
            elif label == "input":
                case["stdin"] = body
            elif label == "output":
                cases.append({**case, "output": body})
                case = {}
            else:
                c[{"start": "template"}.get(label, label)] = body + ("\n" if label in ("start", "solution") and body else "")
            if label in BLOCKS:
                now = None
            i = j + 1
            continue
        if m := FIELD.match(t):
            key, v, now = m.group(1), (m.group(2) or "").strip(), None
            if key == "Hint":
                hints.append(v)
                now = hints
            elif key == "Must use":
                c["must_use"] = [x.strip().strip("`") for x in re.split(r"\s+\|\s+", v)]
            elif key == "Look for":
                now = look
            elif key == "Set":
                name, _, val = v.partition("=")
                try:
                    case.setdefault("set", {})[name.strip()] = ast.literal_eval(val.strip())
                except (ValueError, SyntaxError):
                    raise MdError(f"line {line}: Set needs a name and a plain value, like  Set: name = \"Leo\"") from None
            elif ITEM[key]:
                c[ITEM[key]] = _value(ITEM[key], v, line)
            else:
                raise MdError(f"line {line}: an exercise has no {key!r}")
        elif now is look and t.startswith("- "):
            look.append(t[2:].strip())
        elif now is hints and t:
            hints[-1] += "\n" + t
        elif now is text:
            text.append(rows[i])
        elif t:
            raise MdError(f"line {line}: this text isn't in the exercise's instructions. Put it right under the title, before the blocks and fields")
        i += 1
    c["prompt"] = _text(text).strip("\n")
    if hints:
        c["hints"] = hints
    if look:
        c["look_for"] = look
    if case.get("stdin") is not None:
        c["stdin"] = case["stdin"]
    if len(cases) == 1 and set(cases[0]) == {"output"}:
        c["output"] = cases[0]["output"]
    elif cases:
        c["cases"] = cases
    return c


def _cells(t: str) -> list:
    return [x.replace("\\|", "|").strip() for x in re.split(r"(?<!\\)\|", t.strip().strip("|") if not t.strip().endswith("\\|") else t.strip()[1:])]


def _table(rows: list, names: tuple, what: str) -> list:
    out = []
    for n, t, _ in rows:
        if not t.strip():
            continue
        cells = _cells(t)
        if re.fullmatch(r"[\s|:-]+", t) or [x.lower() for x in cells][:len(names)] == list(names):
            continue
        if not t.startswith("|") or len(cells) != len(names):
            raise MdError(f"line {n}: {what} needs a row like  | {' | '.join(names)} |")
        out.append(dict(zip(names, cells)))
    return out


def _unit(rows: list, base: str, lines: dict) -> dict:
    """What a part, the last step and a flat lesson have in common."""
    text, secs = _sections(rows)
    u = {"brief": _text(text)}
    for name, key, letter, make in (("Quiz", "quiz", "q", _question), ("Exercises", "challenges", "c", _exercise)):
        if name not in secs:
            continue
        before, items = _split(secs[name][1], "###")
        if _text(before).strip():
            raise MdError(f"line {secs[name][0]}: under ## {name}, each one starts with  ### its {'question' if letter == 'q' else 'title'}")
        made, taken = [], {t[3:].strip() for _, _, r in items for _, t, c in r if not c and t.startswith("Id:")}
        free = (f"{base}-{letter}{i}" for i in range(1, 999) if f"{base}-{letter}{i}" not in taken)
        for n, title, r in items:
            own = any(not c and t.startswith("Id:") for _, t, c in r)
            x = make(n, title, r, "" if own else next(free))
            lines[x["id"]] = n
            made.append(x)
        u[key] = made
    if "Words" in secs:
        words = []
        for n, t, _ in secs["Words"][1]:
            if m := re.match(r"^- \*\*(.+?)\*\*:\s*(.+)$", t):
                words.append({"word": m.group(1), "means": m.group(2)})
            elif (m := re.match(r"^\s+- (also|later in|later):\s*(.+)$", t)) and words:
                words[-1][m.group(1).replace(" ", "_")] = [x.strip() for x in m.group(2).split(" | ")] if m.group(1) == "also" else m.group(2)
            elif t.strip():
                raise MdError(f"line {n}: a word is written like  - **operator**: a sign that does a job, like +")
        u["words"] = words
    if "Common mistake" in secs:
        n, r = secs["Common mistake"]
        why, blocks = _blocks(r)
        got = {label: body for _, label, body in blocks}
        if set(got) != {"wrong", "right"} or not _text(why).strip():
            raise MdError(f"line {n}: a common mistake needs a ```wrong block, a sentence that says why, and a ```right block")
        u["trap"] = {"wrong": got["wrong"], "why": " ".join(_text(why).split()), "right": got["right"]}
    if "Map" in secs:
        u["map"] = _table(secs["Map"][1], ("kind", "name", "takes", "gives"), "the map")
    if "Worked examples" in secs:
        exs = []
        for n, title, r in _split(secs["Worked examples"][1], "###")[1]:
            exs.append({"ask": title, "steps": [re.sub(r"^\d+\. ", "", t) for _, t, _ in r if t.strip()]})
        u["examples"] = exs
    return u


def to_lesson(text: str) -> dict:
    """The lesson in a Markdown file, as the app's JSON. `_lines` says where each part, question and exercise starts."""
    todo = [str(n) for n, t, _ in _lines(text) if TODO in t]
    if todo:
        raise MdError(f"still to write: {TODO}…]] on line {', '.join(todo[:12])}{' …' if len(todo) > 12 else ''}")
    rows = _lines(text)
    while rows and not rows[0][1]:
        rows.pop(0)
    if not rows or rows[0][1] != "---" or not (end := next((i for i, r in enumerate(rows[1:], 1) if r[1] == "---"), 0)):
        raise MdError("line 1: start with the lesson's facts between two --- lines: id, track, title, skills, why")
    front = {}
    for n, t, _ in rows[1:end]:
        if not t:
            continue
        key, sep, v = t.partition(":")
        if not sep or key.strip().lower() not in FRONT:
            raise MdError(f"line {n}: {key.strip()!r} isn't one of: {', '.join(FRONT)}")
        if v.strip():
            front[key.strip().lower()] = (n, v.strip())
    get = lambda k: front.get(k, (0, ""))[1]
    for k in ("id", "track", "title", "why"):
        if not get(k):
            raise MdError(f"the lesson's facts need '{k}'" + (": why this lesson now, in a sentence the learner will see" if k == "why" else ""))
    m = {"schema_version": 1}
    for k, field in FRONT.items():
        if field and k in front:
            m[field] = _value(field, get(k).replace("\\n", "\n"), front[k][0])
    if get("track name"):
        m["track_meta"] = {"name": get("track name"), **{k: get(f"track {k}") for k in ("color", "blurb") if get(f"track {k}")}}
    m["source"] = {"generated_by": get("by") or "tutor", **({"created_at": get("created")} if get("created") else {}), "reason": get("why"), **({"pack": get("pack")} if get("pack") else {})}
    lines: dict = {}
    top, parts = _split(rows[end + 1:], "#")
    if not parts:
        m.update({k: v for k, v in _unit(top, m["id"], lines).items()})
    else:
        text_rows, secs = _sections(top)
        brief = _text(text_rows)
        if set(secs) - {"Skills"}:
            raise MdError(f"line {min(s[0] for k, s in secs.items() if k != 'Skills')}: this belongs to a part, so put it under a  # Part title")
        if brief or get("goals"):
            m["intro"] = {"title": get("intro title") or m["title"], "brief": brief, "goals": [g.strip() for g in get("goals").split(" | ") if g.strip()],
                          **({"minutes": _value("minutes", get("intro minutes"), 0)} if get("intro minutes") else {})}
        if "Skills" in secs:
            m["skills"] = [{**{k: v for k, v in s.items() if k != "uses" and v}, **({"uses": [x.strip() for x in s["uses"].split(",")]} if s["uses"] else {})}
                           for s in _table(secs["Skills"][1], ("id", "title", "can", "uses"), "a skill")]
        m["parts"] = []
        for n, title, r in parts:
            meta, rest = _meta(r, PART)
            last = re.match(r"^(.*?)\s*\((planned|all together)\)$", title)
            title = last.group(1) if last else title
            if last and last.group(2) == "all together":
                u = _unit(rest, f"{m['id']}-s", lines)
                m["synthesis"] = {"title": title, **{k: v for k, v in meta.items() if k not in ("id", "concepts")}, **u}
                _pass_mark(m["synthesis"])
                continue
            pid = meta.pop("id", f"{m['id']}-p{len(m['parts']) + 1}")
            p = {"order": len(m["parts"]) + 1, "id": pid, "title": title, **meta}
            lines[pid] = n
            if last:
                p["planned"] = True
            else:
                p.update(_unit(rest, pid, lines))
                if "concepts" not in p and m.get("concepts"):
                    p["concepts"] = list(m["concepts"])
                _pass_mark(p)
            m["parts"].append(p)
    m["_lines"] = lines
    return m


def _pass_mark(u: dict) -> None:
    """One miss still passes, also in a short quiz."""
    if "passMark" not in u and not u.get("check") and len(u.get("quiz") or []) in (3, 4, 5):
        u["passMark"] = {3: 0.6, 4: 0.75, 5: 0.6}[len(u["quiz"])]


# ---------------------------------------------------------------- writing

def _safe(text: str) -> str:
    """Text that would be read as a heading or a field gets a \\ in front."""
    out, fence = [], ""
    for line in str(text).split("\n"):
        m = FENCE.match(line.rstrip())
        if fence:
            if re.fullmatch(r"`{3,}", line.strip()) and len(line.strip()) >= len(fence):
                fence = ""
        elif m:
            fence = m.group(1)
        elif SPECIAL.match(line):
            line = "\\" + line
        out.append(line)
    return "\n".join(out)


def _code(label: str, body: str) -> str:
    fence = "`" * max(3, max((len(x) for x in re.findall(r"`{3,}", body)), default=2) + 1)
    return f"{fence}{label}\n{body}\n{fence}"


def _plain(v) -> str:
    return "yes" if v is True else "no" if v is False else ", ".join(v) if isinstance(v, list) else str(v)


def _q_md(q: dict) -> str:
    out = [f"### {_safe(q['prompt'])}"]
    if "code" in q:
        out.append(_code("python", q["code"]))
    if "options" in q:
        right = q["answer"] if isinstance(q["answer"], list) else [q["answer"]]
        out.append("\n".join(f"- [{'x' if i in right else ' '}] {o}" for i, o in enumerate(q["options"])))
        kind = "multi" if len(right) > 1 else "mcq"
        answer = []
    elif q["type"] == "number":
        kind, answer = "number", [f"Answer: {q['answer']}"]
        if "code" in q and re.search(r"what (does|will) .*(print|show)", q["prompt"], re.I):
            kind = ""
    else:
        accept = " | ".join(a.replace("\n", "\\n") for a in q["accept"])
        kind, answer = ("predict" if "code" in q else "short"), [f"Answer: {accept}"]
        if "code" not in q and NUMBER.match(accept):
            kind = ""
    fields = answer + ([f"Type: {q['type']}"] if kind != q["type"] else []) + [f"Why: {_safe(q['explanation'])}"] * bool(q.get("explanation"))
    fields += [f"{k}: {_plain(q[ITEM[k]])}" for k in ("From", "Skills", "Step", "Seconds", "Tolerance") if ITEM[k] in q]
    return "\n\n".join(out) + "\n\n" + "\n".join(fields + [f"Id: {q['id']}"])


def _c_md(c: dict) -> str:
    out = [f"### {c['title']}", _safe(c["prompt"])]
    fields = [f"{k}: {_plain(c[ITEM[k]])}" for k in ("Kind", "Skills", "Repeat", "Alone", "Minutes", "Timeout", "Step", "From", "Seconds") if ITEM[k] in c and not (k == "Kind" and c["kind"] == "write")]
    if c.get("must_use"):
        fields.append("Must use: " + " | ".join(c["must_use"]))
    if "look_for" in c:
        fields.append("Look for:\n" + "\n".join(f"- {x}" for x in c["look_for"]))
    for key, label in (("template", "start"), ("solution", "solution"), ("tests", "tests"), ("model", "model")):
        if key in c:
            out.append(_code(label, c[key][:-1] if label in ("start", "solution") and c[key].endswith("\n") else c[key]))
    if "output" in c:
        out.append(_code("output", c["output"]))
    for x in c.get("cases") or []:
        out += ["\n".join(f"Set: {k} = {v!r}" for k, v in x["set"].items())] if x.get("set") else []
        out += [_code("input", x["stdin"])] if "stdin" in x else []
        out.append(_code("output", x["output"]))
    if "stdin" in c:
        out.append(_code("input", c["stdin"]))
    return "\n\n".join(out + ["\n".join(fields + [f"Hint: {h}" for h in c.get("hints") or []] + [f"Id: {c['id']}"])])


def _unit_md(u: dict) -> str:
    out, cell = [_safe(u.get("brief") or "")], lambda s: str(s).replace("|", "\\|")
    if u.get("examples"):
        out.append("## Worked examples\n\n" + "\n\n".join(f"### {e['ask']}\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(e["steps"], 1)) for e in u["examples"]))
    if u.get("trap"):
        out.append("## Common mistake\n\n" + "\n\n".join([_code("wrong", u["trap"]["wrong"]), u["trap"]["why"], _code("right", u["trap"]["right"])]))
    if u.get("map"):
        out.append("## Map\n\n| kind | name | takes | gives |\n|---|---|---|---|\n" + "\n".join("| " + " | ".join(cell(r[k]) for k in ("kind", "name", "takes", "gives")) + " |" for r in u["map"]))
    if u.get("words"):
        out.append("## Words\n\n" + "\n".join(f"- **{w['word']}**: {w['means']}" + "".join(
            f"\n  - {k.replace('_', ' ')}: {' | '.join(w[k]) if k == 'also' else w[k]}" for k in ("also", "later", "later_in") if w.get(k)) for w in u["words"]))
    if "quiz" in u:
        out.append("## Quiz\n\n" + "\n\n".join(map(_q_md, u["quiz"])))
    if "challenges" in u:
        out.append("## Exercises\n\n" + "\n\n".join(map(_c_md, u["challenges"])))
    return "\n\n".join(x for x in out if x.strip())


def to_md(m: dict) -> str:
    src, intro = m.get("source") or {}, m.get("intro") or {}
    one = lambda v: _plain(v).replace("\n", "\\n")
    front = {"id": m["id"], "track": m["track"], "track name": (m.get("track_meta") or {}).get("name"), "track color": (m.get("track_meta") or {}).get("color"), "track blurb": (m.get("track_meta") or {}).get("blurb"),
             "title": m["title"], "subtitle": m.get("subtitle"), "role": m.get("role"), "skills": m.get("concepts"), "why": src.get("reason") or "From the course",
             "goals": " | ".join(intro.get("goals") or []), "intro title": intro.get("title") if intro.get("title") != m["title"] else None, "intro minutes": intro.get("minutes"),
             "pass": m.get("passMark"), "minutes": m.get("minutes"), "order": m.get("order"), "explain": m.get("explain_prompt"), "by": src.get("generated_by"), "created": src.get("created_at"), "pack": src.get("pack")}
    out = ["---\n" + "\n".join(f"{k}: {one(v)}" for k, v in front.items() if v not in (None, "", [])) + "\n---"]
    if not m.get("parts"):
        return "\n\n".join(out + [_unit_md(m)]) + "\n"
    if intro.get("brief"):
        out.append(_safe(intro["brief"]))
    if m.get("skills"):
        out.append("## Skills\n\n| id | title | can | uses |\n|---|---|---|---|\n" + "\n".join(f"| {s['id']} | {s['title']} | {s.get('can', '')} | {', '.join(s.get('uses') or [])} |" for s in m["skills"]))

    def meta(u, keys):
        show = lambda k: "; ".join(u[PART[k]]) if k == "Uses" else _plain(u[PART[k]])
        rows = [f"{k}: {show(k)}" for k in keys if u.get(PART[k]) not in (None, "", [])]
        if "passMark" not in u and len(u.get("quiz") or []) in (3, 4, 5) and not u.get("check"):
            rows.append("Pass: 0.8")
        return "\n".join(rows)
    for i, p in enumerate(sorted(m["parts"], key=lambda p: p.get("order") or 0), 1):
        keys = [k for k in PART if not (k == "Order" and p.get("order") == i) and k != "Explain"]
        out.append(f"# {p['title']}{' (planned)' if p.get('planned') else ''}\n{meta(p, keys)}")
        if not p.get("planned"):
            out.append(_unit_md(p))
    if m.get("synthesis"):
        s = m["synthesis"]
        out.append(f"# {s['title']} (all together)\n{meta(s, ('Subtitle', 'Pass', 'Minutes', 'Explain'))}")
        out.append(_unit_md(s))
    return "\n\n".join(x for x in out if x.strip()) + "\n"


def _seen(m: dict):
    """A lesson in its simplest equal form, to compare two of them."""
    m = json.loads(json.dumps(m))
    m.pop("_lines", None)
    m["schema_version"] = 1
    if not (m.get("source") or {}).get("reason"):
        m["source"] = {**(m.get("source") or {}), "reason": "From the course"}
    m["source"].setdefault("generated_by", "tutor")
    if m.get("parts"):
        m["parts"].sort(key=lambda p: p.get("order") or 0)
    for u in [m, m.get("synthesis") or {}, *(m.get("parts") or [])]:
        if u is not m and u.get("quiz") and len(u["quiz"]) in (3, 4, 5) and not u.get("check"):
            u.setdefault("passMark", 0.8)
        if u in (m.get("parts") or []) and not u.get("planned") and m.get("concepts"):
            u.setdefault("concepts", m["concepts"])
        u["brief"] = re.sub(r"[ \t]+$", "", u.get("brief") or "", flags=re.M).strip("\n")
        for q in u.get("quiz") or []:
            q["prompt"], q["explanation"] = q["prompt"].strip(), (q.get("explanation") or "").strip()
            if q["type"] == "number":
                q["answer"] = str(q["answer"])
            if "code" in q:
                q["code"] = q["code"].rstrip()
        for c in u.get("challenges") or []:
            c["prompt"] = c["prompt"].strip("\n")
            c.setdefault("kind", "write")
            for k in ("template", "solution", "output", "tests", "model", "stdin"):
                if k in c:
                    c[k] = c[k].rstrip("\n")
            for x in c.get("cases") or []:
                for k in ("stdin", "output"):
                    if k in x:
                        x[k] = x[k].rstrip("\n")
            c["cases"] = c.get("cases") or ([{"output": c["output"]}] if "output" in c else [])
            if len(c["cases"]) == 1 and set(c["cases"][0]) == {"output"}:
                c["output"] = c["cases"][0]["output"]
        for key in ("quiz", "challenges", "words", "map", "examples", "connects", "concepts"):
            if not u.get(key):
                u.pop(key, None)
    return m


def same(a: dict, b: dict) -> bool:
    return _seen(a) == _seen(b)


# ---------------------------------------------------------------- a lesson already started

def starter(lid: str, skill: dict, mix: list, mistakes: list, code: bool, role: str = "", used_for: str = "") -> str:
    """The file a tutor fills in: everything we know is there, and each empty place says what goes in it."""
    todo = lambda what: f"{TODO}: {what}]]"
    steps = [s[:1].upper() + s[1:] for s in skill.get("steps") or []]
    old = ", ".join(x["concept"] for x in mix[:2] if x.get("concept"))
    notes = [f"The skill: {skill.get('can') or skill.get('title')}"]
    notes += [f"What they want to use it for: {used_for}"] if used_for else []
    notes += ["New words, each where it is first needed: " + ", ".join(skill["words"])] if skill.get("words") else []
    notes += [f"Teach it from: {skill['read']} (books/). Read those pages first, and put `From:` on the part and on every question"] if skill.get("read") else []
    notes += ["Bring back in the exercises: " + "; ".join(f"{x['concept']} ({x.get('why') or x.get('can')})" for x in mix[:3])] if mix else []
    notes += ["Mistakes to work on: " + "; ".join(re.sub(r"^- (\[\w+\] )?", "", x) for x in mistakes[:3])] if mistakes else []
    head = {"id": lid, "track": skill.get("track") or todo("track"), "title": todo("short and plain"), "subtitle": todo("one line"), "role": role,
            "skills": skill["id"], "why": todo("why now, one sentence they will see"), "goals": todo("what they can do after | another one")}
    source = f"From: {todo('the book and pages')}\n" if skill.get("read") else ""
    asked = f"\nFrom: {todo('page')}" if skill.get("read") else ""
    question = f"""### {todo("a question about what this part taught")}

- [x] {todo("right")}
- [ ] {todo("wrong, but easy to believe")}
- [ ] {todo("wrong, but easy to believe")}

Why: {todo("why it is right, and why the tempting one is not")}{asked}

### {todo("a typed question, with the code it asks about under it if there is any")}

Answer: {todo("the answer | another fair way to write it")}
Why: {todo("one or two sentences")}{asked}
"""
    practice = f"""
<!-- 6 to 10 of these. Tiny steps: the same with new values, one small change, fix the mistake, mix with an old skill, and the last one alone.
     Use only what an example above showed. push fills in the ids and checks that every solution works. -->
## Exercises

### {todo("the name of the thing they make")}
{todo("what to make, not how")}

```start
{todo("their first lines, with one gap")}
```

```solution
{todo("the whole program")}
```

```output
{todo("what it prints")}
```

Hint: {todo("a nudge")}

### {todo("the last one: an empty box, something real")}
{todo("what to make")}
Skills: {skill["id"]}{", " + old if old else ""}

```start
# your code here
```

```solution
{todo("the whole program")}
```

```input
{todo("what the person types, if anything")}
```

```output
{todo("what it prints then")}
```
""" if code else ""
    examples = "" if code else f"""
<!-- They calculate? Three or more. Otherwise take this section out. -->
## Worked examples

### {todo("a question like the ones below")}
1. {todo("one step")}
2. {todo("the next step")}
"""
    first = steps[0] if steps else todo("a question, like: How do I show what is inside?")
    rest = "".join(f"\n# {s} (planned)\n" for s in steps[1:]) or f"\n# {todo('the next part')} (planned)\n"
    return "---\n" + "\n".join(f"{k}: {v}" for k, v in head.items() if v) + f"""
---

<!-- {chr(10).join("     " + n for n in notes).strip()}
     A finished one to match: teacher/templates/{"example-part" if code else "example-lesson-book" if skill.get("read") else "example-lesson-maths"}.md -->

{todo("two or three sentences: what they will be able to do, and why they'd want it")}

# {first}
Subtitle: {todo("one line")}
{source}
{todo("a real problem that truly needs this idea. True to life, in simple words")}

?? {todo("a guess they can really make")}

{todo("the answer: what happened, and why. Then 2 or 3 small examples" + (", each a ```python block with its ```output under it" if code else ""))}

*{todo("what they can do now, and the question that leads to the next part")}*
{examples}
## Common mistake

```wrong
{todo("what people write or think")}
```

{todo("why it goes wrong")}

```right
{todo("the right way")}
```

<!-- Only when this part gives them a new tool. Otherwise take it out. -->
## Map

| kind | name | takes | gives |
|---|---|---|---|
| {todo("group")} | {todo("the tool")} | {todo("what goes in")} | {todo("what comes out")} |

## Words

- **{todo("new word")}**: {todo("what it means, simply")}

<!-- {"3 to 5, one or more typed" if code else "6 to 10, half of them typed"}. Ask about what this part taught, in a new situation. -->
## Quiz

{question}{practice}{rest}"""


WAYS = ("do it, on a case they've never seen", "find what's wrong: a finished piece with one real mistake in it", "judge: two answers, which one is better, and why",
        "choose: a situation where the usual way doesn't work", "begin from nothing: somebody says what they want, in their own vague words")


def check_file(lid: str, skills: list, code: bool) -> str:
    """Do the solid skills still hold? One fresh task each, every one shown in another way, without help."""
    todo = lambda what: f"{TODO}: {what}]]"
    out = [f"""---
id: {lid}
track: {skills[0].get("track")}
title: Still got it?
subtitle: A few new tasks on things you learned a while ago
role: review
skills: {", ".join(k["id"] for k in skills)}
why: {todo("one friendly sentence: you learned these a while ago, let's see what stayed")}
---

<!-- No teaching, no hints, and nothing they've seen before: new stories, new numbers. A miss is useful: the skill comes back. -->

{todo("two sentences. Say it's short, and that forgetting some of it is normal")}

## Quiz"""]
    for i, k in enumerate(skills):
        out.append(f"""<!-- {k["id"]}: {k.get("can") or k.get("title")}. {WAYS[i % len(WAYS)].capitalize()} -->
### {todo("the task")}

Answer: {todo("the answer | another fair way to write it. Or take this out and give choices, like  - [x] right  - [ ] wrong")}
Why: {todo("why, in one or two sentences")}
Skills: {k["id"]}""")
    if code:
        out.append("## Exercises")
        for k in skills[:3]:
            out.append(f"""### {todo("what they make")}
{todo("what it should do. Not how")}

```start
# your code here
```

```solution
{todo("the whole program")}
```

```input
{todo("what the person types. Nothing typed? Take this block out")}
```

```output
{todo("what it prints")}
```

Skills: {k["id"]}""")
    return "\n\n".join(out) + "\n"


def news_file(lid: str, wants: str) -> str:
    todo = lambda what: f"{TODO}: {what}]]"
    return f"""---
id: {lid}
track: NEWS
track name: In the news
title: {todo("the story in a few plain words")}
role: review
skills: {todo("the skill in the tree this story stands on")}
why: {todo("why this one matters for their goal")}
---

<!-- What they need: {wants}. Pick by that, not by how loud the story is. Nothing today that matters? Write nothing: delete this file.
     Read two sources, an official one if there is one. How: teacher/more/books.md, "The news" -->

{todo("what happened, in three or four plain sentences")}

?? {todo("a guess: why would they do that? Who wins, who loses?")}

{todo("the idea behind it, with the words they know from their lessons")}

*{todo("the one line worth remembering")}*

Sources: {todo("the sources and the date")}

## Quiz

### {todo("the fact: who, what or how much")}

Answer: {todo("the answer | another fair way to write it")}
Why: {todo("one sentence")}
From: {todo("source, date")}

### {todo("the idea behind it, in a new situation")}

- [x] {todo("right")}
- [ ] {todo("easy to believe")}
- [ ] {todo("easy to believe")}

Why: {todo("why, and why the tempting one is wrong")}
From: {todo("source, date")}

### {todo("in the style of the exam, or: what could happen next, and why?")}

- [x] {todo("right")}
- [ ] {todo("easy to believe")}
- [ ] {todo("easy to believe")}

Why: {todo("why")}
From: {todo("source, date")}
"""

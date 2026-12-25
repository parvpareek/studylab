/* Exam practice: past questions by skill, speed drills, and timed tests. Shown only when the course has a question bank.
   Uses S, esc, md, inline, render… from index.html. */
const EX = { bank: null, rev: null, q: null, drill: null, timer: null };
const LEVEL_NAME = { 1: "Easier", 2: "Typical", 3: "Hard" };
const ROUND = 5, DRILL_ROUND = 15, DRILL_ENOUGH = 8, DRILL_DAYS = 3;   // a round stops early when the first 8 are all right and fast

function bankInfo(){ return (S.content && S.content.bank) || {}; }
function hasBank(){ return !!bankInfo().rev; }
function hasExam(){ return hasBank() && !!(bankInfo().exam || bankInfo().questions); }     // drills alone live in Practice
async function loadBank(){
  if(!hasBank() || EX.rev === bankInfo().rev) return;
  const rev = bankInfo().rev;
  try{
    const b = await fetch("/api/bank").then(r => r.json());
    EX.bank = { questions: b.questions, drills: b.drills, by: Object.fromEntries(b.questions.map(q => [q.id, q])) };
    EX.rev = rev;
    if(["exam", "home"].includes(S.view)) render(); else renderChrome();
  } catch(e){ /* the next poll tries again */ }
}
function skillById(id){ return (bankInfo().skills || []).find(k => k.id === id) || { id, title: id }; }
function bankState(){ return S.state.bank = S.state.bank || {}; }
const mainSkill = q => q.concepts[0];
/* The gate: every skill a question needs is ready before they meet it; wide questions wait until those skills are solid. Mirrors missing() in labexam.py. */
const isWide = q => q.level === 3 || q.concepts.length >= 3;
const opens = q => !(q.missing || []).length && q.concepts.every((c, i) => i ? skillById(c).ready : skillById(c).fluent) && (!isWide(q) || q.concepts.length === 1 || q.concepts.every(c => skillById(c).solid));

/* ---------- one answer, checked and drawn the same way everywhere ---------- */
function isRight(q, given){
  if(q.type === "mcq") return given === q.answer;
  if(q.type === "multi") return Array.isArray(given) && given.length === q.answer.length && q.answer.every(a => given.includes(a));
  if(q.type === "number") return sameNumber(given, q.answer, q.tolerance);
  return checkAnswer(q, given);
}
const isBlank = g => g == null || g === "" || (Array.isArray(g) && !g.length);
function answerText(q, a){
  if(isBlank(a)) return "no answer";
  if(q.type === "mcq") return `${LETTERS[a]}. ${q.options[a]}`;
  if(q.type === "multi") return a.slice().sort().map(i => LETTERS[i]).join(", ");
  return String(a);
}
const rightText = q => q.type === "short" || q.type === "predict" ? q.accept[0] : answerText(q, q.answer);
function sourceText(q){
  const s = q.source || {};
  return s.kind === "past" ? `<a href="${escAttr(s.url)}" target="_blank" rel="noopener noreferrer">${esc([s.exam, s.year, s.paper].filter(Boolean).join(" "))}</a>` : "Practice question in this exam's style";
}
/* pick(value) is the name of the function to call; done = show what was right */
function questionHtml(q, given, done, pick){
  let area;
  if(q.type === "mcq" || q.type === "multi"){
    const right = i => q.type === "mcq" ? i === q.answer : q.answer.includes(i), on = i => q.type === "mcq" ? given === i : (given || []).includes(i);
    area = `${q.type === "multi" ? `<p class="sub">Pick every right answer.</p>` : ""}<div class="options">${q.options.map((o, i) =>
      `<button class="option ${done ? (right(i) ? "correct" : on(i) ? "wrong" : "") : on(i) ? "selected" : ""}" aria-pressed="${on(i)}" onclick="${pick}(${i})" ${done ? "disabled" : ""}>
        <span class="letter">${LETTERS[i]}</span><span>${inline(o)}</span></button>`).join("")}</div>`;
  } else {
    area = `<input id="ex-input" class="answer-input" type="text" ${q.type === "number" ? 'inputmode="decimal"' : ""} autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="${q.type === "number" ? "Type the number" : "Type your answer"}"
      aria-label="Your answer" value="${escAttr(given || "")}" ${done ? "disabled" : ""} oninput="${pick}(this.value)" onkeydown="if(event.key==='Enter'){event.preventDefault(); ${pick}Enter();}">`;
  }
  return `${q.context ? `<div class="q-context">${md(q.context)}</div>` : ""}<div class="q-prompt">${md(q.prompt)}</div>${q.code ? codeHtml(q.code) : ""}${area}`;
}
function toggleIn(list, i){ return (list || []).includes(i) ? list.filter(x => x !== i) : [...(list || []), i]; }
function noteAnswer(q, given, correct, secs, mode, extra){
  if(S.state.why) delete S.state.why[q.id];           // a new answer, a new reason
  const all = bankState(), b = all[q.id] || { n: 0, ok: 0 };
  all[q.id] = { n: b.n + 1, ok: b.ok + (correct ? 1 : 0), right: correct, last: todayStr(), secs, due: correct ? null : addDays(todayStr(), 3) };
  logEvent("answer", Object.assign({ lesson_id: null, question_id: q.id, correct, given: answerText(q, given), mode, seconds: secs }, extra));
}

/* ---------- what happened? One tap after a miss, and their own words if they like ---------- */
const WHYS = { didnt_know: "Didn't know how", slip: "Small mistake", guessed: "I guessed", no_time: "Ran out of time", skipped: "Chose to skip it" };
function whyOf(id){ return (S.state.why || {})[id] || {}; }
function whyRow(q, ok, mode, blank){
  if(ok && q.type !== "mcq" && q.type !== "multi") return "";
  const now = whyOf(q.id), keys = ok ? ["guessed"] : blank ? ["didnt_know", "no_time", "skipped"] : ["didnt_know", "slip", "guessed", ...(mode === "test" ? ["no_time"] : [])];
  return `<div class="why-row" data-q="${escAttr(q.id)}" data-mode="${mode}" data-ok="${ok ? 1 : ""}">${ok ? "" : `<h3>What happened?</h3>`}
    <div class="why-taps">${keys.map(k => `<button class="btn small ${now.reason === k ? "on" : ""}" aria-pressed="${now.reason === k}" onclick="tapWhy(this, '${k}')">${WHYS[k]}</button>`).join("")}</div>
    ${ok ? "" : `<input class="answer-input why-note" type="text" maxlength="500" aria-label="In your own words" placeholder="Or say it in your own words. Which step was hard?" value="${escAttr(now.note || "")}" onchange="noteWhy(this)">`}
    <span class="saved" role="status"></span></div>`;
}
/* These change only their own row: drawing the page again would close what they opened and lose a click. */
function tapWhy(btn, k){
  const row = btn.closest(".why-row"), on = whyOf(row.dataset.q).reason === k ? null : k;
  row.querySelectorAll(".why-taps .btn").forEach(b => { const me = b === btn && !!on; b.classList.toggle("on", me); b.setAttribute("aria-pressed", me); });
  saveWhy(row, { reason: on });
}
function noteWhy(el){ saveWhy(el.closest(".why-row"), { note: el.value.trim() }); }
function saveWhy(row, change){
  const id = row.dataset.q, all = S.state.why = S.state.why || {}, w = all[id] = Object.assign({}, all[id], change), b = bankState()[id];
  if(b && row.dataset.ok){ const lucky = w.reason === "guessed"; b.right = !lucky; b.due = lucky ? addDays(todayStr(), 3) : null; }   // a lucky guess comes back, like a miss
  const kept = Object.entries(all); if(kept.length > 300) S.state.why = Object.fromEntries(kept.slice(-300));
  logEvent("why", { question_id: id, mode: row.dataset.mode, reason: w.reason || null, note: w.note || "" });
  row.querySelector(".saved").textContent = "Saved ✓ Your tutor will see it";
  saveState();
}

/* ---------- past questions, one skill at a time ---------- */
/* Missed ones first (after a few days), then new ones. Harder once the last answers were right, easier after a miss. */
function pickQuestions(skill){
  const st = bankState(), mine = EX.bank.questions.filter(q => (skill ? mainSkill(q) === skill : true) && opens(q) && !(q.hold && !(st[q.id] || {}).n));
  const seen = mine.filter(q => st[q.id]).sort((a, b) => st[a.id].last.localeCompare(st[b.id].last)).slice(-4);
  const right = seen.filter(q => st[q.id].right).length;
  const top = seen.length ? Math.max(...seen.map(q => q.level)) : 1;
  const level = seen.length < 3 ? top : right === seen.length ? Math.min(3, top + 1) : right <= 1 ? Math.max(1, top - 1) : top;
  const again = mine.filter(q => (st[q.id] || {}).due && st[q.id].due <= todayStr());
  const fresh = shuffle(mine.filter(q => !st[q.id])).sort((a, b) => Math.abs(a.level - level) - Math.abs(b.level - level) || a.level - b.level);
  const out = again.slice(0, 2).concat(fresh).slice(0, ROUND);
  return out.length ? out.sort((a, b) => a.level - b.level) : shuffle(mine).sort((a, b) => st[a.id].last.localeCompare(st[b.id].last)).slice(0, ROUND);
}
function startPast(skill){
  const qs = pickQuestions(skill);
  if(!qs.length) return;
  EX.q = { skill, qs, i: 0, given: null, done: false, results: [], from: activeNow() };
  S.view = "past"; render(true); focusEx();
}
function focusEx(){ const el = document.getElementById("ex-input"); if(el && !el.disabled) el.focus(); }
function pickPast(v){
  const x = EX.q, q = x.qs[x.i];
  if(q.type === "multi") x.given = toggleIn(x.given, v); else x.given = v;
  if(q.type === "mcq" || q.type === "multi") render();
}
function pickPastEnter(){ checkPast(); }
function checkPast(gaveUp){
  const x = EX.q, q = x.qs[x.i];
  if(x.done || (!gaveUp && isBlank(x.given))) return;
  const secs = Math.round((activeNow() - x.from) / 1000), ok = !gaveUp && isRight(q, x.given);
  x.done = true; x.secs = secs; x.ok = ok; x.gaveUp = !!gaveUp;
  x.results.push({ q, ok, secs });
  noteAnswer(q, gaveUp ? null : x.given, ok, secs, "past");
  if(gaveUp){ (S.state.why = S.state.why || {})[q.id] = { reason: "didnt_know" }; logEvent("why", { question_id: q.id, mode: "past", reason: "didnt_know", note: "" }); }
  markActivity(); saveState(); render();
  const b = document.getElementById("ex-next"); if(b) b.focus();
}
function nextPast(){
  const x = EX.q; x.i += 1; x.given = null; x.done = false; x.from = activeNow(); render(true); focusEx();
}
const clock = s => `${Math.floor(s / 60)}:${String(Math.round(s) % 60).padStart(2, "0")}`;
function solutionHtml(q){ return `<div class="solution"><h3>How to solve it</h3>${md(q.explanation)}</div>`; }
function renderPast(){
  const x = EX.q, back = `<button class="btn ghost" onclick="goExam()">Back to exam practice</button>`;
  if(x.i >= x.qs.length){
    const right = x.results.filter(r => r.ok), slow = right.filter(r => r.secs > r.q.seconds * 1.5);
    return `${viewHeader("Past questions", x.skill ? esc(skillById(x.skill).title) : "")}<div class="card summary"><div class="score-big">${right.length} <span>of ${x.results.length} right</span></div>
      <p class="sub">${right.length < x.results.length ? "The ones you missed come back in a few days." : slow.length ? `All right. Now make it quicker: ${slow.length} took longer than you'd want in the exam.` : "All right, and quick enough for the exam."}</p>
      <div class="quiz-actions"><button class="btn primary" onclick="startPast(${jsArg(x.skill)})">${ROUND} more</button>${back}</div></div>`;
  }
  const q = x.qs[x.i];
  return `${viewHeader("Past questions", x.skill ? esc(skillById(x.skill).title) : "Mixed: first decide which skill it needs")}<div class="card quiz-wrap">
    <div class="quiz-top"><span>Question ${x.i + 1} of ${x.qs.length}</span><span>${LEVEL_NAME[q.level]}</span></div>
    ${questionHtml(q, x.given, x.done, "pickPast")}
    ${x.done ? `<div class="feedback ${x.ok ? "ok" : "bad"}" role="status"><div class="fb-title">${x.ok ? "Correct" : `The answer is ${inline(rightText(q))}`}</div>
      <p>You took ${clock(x.secs)}. A strong candidate takes about ${clock(q.seconds)}.</p></div>${whyRow(q, x.ok, "past")}${solutionHtml(q)}<p class="sub">${sourceText(q)}</p>` : ""}
    <div class="quiz-actions">${x.done ? `<button id="ex-next" class="btn primary" onclick="nextPast()">${x.i + 1 < x.qs.length ? "Next question" : "See how it went"}</button>`
      : `<button class="btn primary" onclick="checkPast()">Check my answer</button><button class="btn ghost" onclick="checkPast(true)">I don't know, show me</button>`}</div></div>`;
}

/* ---------- speed drills: until it's automatic ---------- */
function drillState(d){ const all = S.state.drills = S.state.drills || {}; return all[d.id] = all[d.id] || { items: {}, good: [], best: null }; }
function drillAutomatic(d){ return ((S.state.drills || {})[d.id] || { good: [] }).good.length >= DRILL_DAYS; }
/* Stuck = three slow or shaky rounds, on two days or more, and hardly getting quicker. More of the same won't help: something underneath is slow. */
function drillStuck(d){
  const bad = ((S.state.drills || {})[d.id] || {}).bad || [], a = bad[0], z = bad[bad.length - 1];
  return bad.length >= 3 && new Set(bad.map(x => x.day)).size >= 2 && !(a.ms && z.ms && z.ms < a.ms * .85);
}
const treeAt = id => (bankInfo().skills || []).findIndex(k => k.id === id);
function taughtDrills(){ return EX.bank ? EX.bank.drills.filter(d => skillById(d.concept).taught).sort((a, b) => treeAt(a.concept) - treeAt(b.concept)) : []; }   // foundations first
/* The lowest drill under this one that isn't automatic yet. */
function drillUnder(d){
  const under = new Set(), todo = [...(skillById(d.concept).prereqs || [])];
  while(todo.length){ const id = todo.pop(); if(!under.has(id)){ under.add(id); todo.push(...(skillById(id).prereqs || [])); } }
  return taughtDrills().find(x => under.has(x.concept) && !drillAutomatic(x) && !drillStuck(x) && !drillState(x).good.includes(todayStr()));
}
/* The next drill worth doing: one that was never quick, then one that isn't automatic yet. Stuck on it? The one underneath. */
function nextDrillUp(){
  const ds = S.state.drills || {}, all = taughtDrills(), good = d => (ds[d.id] || { good: [] }).good;
  for(const d of [...all.filter(d => !good(d).length), ...all.filter(d => good(d).length && !drillAutomatic(d) && !good(d).includes(todayStr()))]){
    const under = drillStuck(d) ? drillUnder(d) : d;
    if(under) return under;
  }
  return null;
}
/* One round a day in Practice. */
function drillDue(){ return Object.values(S.state.drills || {}).some(x => x.day === todayStr()) ? null : nextDrillUp(); }
function startPracticeDrill(){ const d = drillDue(); if(d) startDrill(d.id, true); }
/* The part's own drill, until it was quick once today. */
function partDrill(u){ const d = u.drill && EX.bank && EX.bank.drills.find(x => x.id === u.drill); return d && !drillAutomatic(d) && !((S.state.drills || {})[d.id] || { good: [] }).good.includes(todayStr()) ? d : null; }
function backToPart(){ S.view = "module"; render(true); }
function startDrill(id, practice, part){
  const d = EX.bank.drills.find(x => x.id === id), st = drillState(d);
  const need = i => { const x = st.items[d.items[i][0]]; return !x ? 2 : !x.ok ? 3 : x.ms > d.seconds * 1000 ? 1.5 : 0; };   // wrong, then new, then slow, then known
  const order = shuffle(d.items.map((_, i) => i)).sort((a, b) => need(b) - need(a)).slice(0, DRILL_ROUND);
  EX.drill = { d, queue: shuffle(order), total: order.length, first: {}, shown: false, from: 0, practice: !!practice, part: !!part };
  S.view = "drill"; render(true); askDrill();
}
function askDrill(){ EX.drill.from = activeNow(); const el = document.getElementById("drill-input"); if(el) el.focus(); }
function drillRight(given, answer){ return readNumber(answer) ? sameNumber(given, answer, 0, true) : normAns(given) === normAns(answer); }
function answerDrill(){
  const x = EX.drill, el = document.getElementById("drill-input"), given = el ? el.value.trim() : "";
  if(x.shown || !given) return;
  const i = x.queue[0], [, answer] = x.d.items[i], ms = Math.round(activeNow() - x.from), ok = drillRight(given, answer);
  if(!(i in x.first)){ x.first[i] = { ok, ms }; drillState(x.d).items[x.d.items[i][0]] = { ok, ms }; }
  const tries = Object.values(x.first), sure = tries.length >= DRILL_ENOUGH && tries.every(r => r.ok && r.ms <= x.d.seconds * 1000);
  if(ok){ x.queue.shift(); x.queue.length && !sure ? (render(), askDrill()) : endDrill(); }
  else { x.shown = true; x.given = given; render(); const b = document.getElementById("drill-next"); if(b) b.focus(); }
}
function nextDrill(){ const x = EX.drill; x.queue.push(x.queue.shift()); x.shown = false; render(); askDrill(); }
function endDrill(){
  const x = EX.drill, st = drillState(x.d), all = Object.values(x.first), right = all.filter(r => r.ok).length;
  const times = all.filter(r => r.ok).map(r => r.ms).sort((a, b) => a - b), mid = times.length ? times[Math.floor(times.length / 2)] : null;
  x.result = { right, mid, before: st.best };
  const good = mid && mid <= x.d.seconds * 1000 && right >= all.length * .9;
  if(good && !st.good.includes(todayStr())) st.good.push(todayStr());
  if(!good) st.good = st.good.slice(-1);
  const kept = Object.entries(st.items); if(kept.length > 200) st.items = Object.fromEntries(kept.slice(-200));
  if(mid && right >= all.length * .9 && (!st.best || mid < st.best)) st.best = mid;
  x.result.good = good; st.day = todayStr();
  st.bad = good ? [] : [...(st.bad || []), { day: todayStr(), ms: right >= all.length * .7 ? mid : null }].slice(-6);
  const hard = Object.entries(x.first).filter(([, r]) => !r.ok || r.ms > x.d.seconds * 1500).sort((a, b) => a[1].ok - b[1].ok || b[1].ms - a[1].ms).map(([i]) => x.d.items[i][0]).slice(0, 8);
  logEvent("drill_finished", { drill_id: x.d.id, concept: x.d.concept, right, total: all.length, median_ms: mid, target_ms: x.d.seconds * 1000, good: !!good, automatic: drillAutomatic(x.d), stuck: drillStuck(x.d), hard });
  if(x.practice) S.practised = todayStr();
  markActivity(); saveState(true); render(true); setTimeout(pollContent, 300);     // it may have opened new questions
}
const secs1 = ms => (ms / 1000).toFixed(1);
function renderDrill(){
  const x = EX.drill, r = x.result;
  if(r){
    const slow = Object.entries(x.first).filter(([, v]) => !v.ok || v.ms > x.d.seconds * 1500).map(([i]) => x.d.items[i]);
    const stuck = drillStuck(x.d), under = stuck && drillUnder(x.d);
    return `${viewHeader(esc(x.d.title), x.practice ? "Practice" : "Speed drill")}<div class="card summary"><div class="score-big">${r.mid ? secs1(r.mid) : "–"} <span>seconds each</span></div>
      <p class="sub">${r.right} of ${Object.keys(x.first).length} right the first time. ${drillAutomatic(x.d) ? "This is automatic now." : r.good ? `Fast enough. Do it again on ${DRILL_DAYS - drillState(x.d).good.length} more day${DRILL_DAYS - drillState(x.d).good.length === 1 ? "" : "s"} and it's yours.`
        : under ? `This one leans on something smaller. Make that quick first, and this gets easy.` : stuck ? "Leave this one for now. Your tutor will look for the smaller step that slows you down."
        : r.right < x.total * .9 ? "Get them right first. Speed comes after." : `The goal is ${x.d.seconds} seconds each.`}</p>
      ${slow.length ? `<div class="wrong-list"><h3>Look at these</h3>${slow.map(([p, a]) => `<div class="wrong-item"><div class="wq">${inline(p)}</div><div class="wa">${inline(a)}</div></div>`).join("")}</div>` : ""}
      <div class="quiz-actions">${x.part ? (r.good ? `<button class="btn primary" onclick="backToPart()">Back to the lesson</button>` : `<button class="btn primary" onclick="startDrill('${x.d.id}', false, true)">Go again</button><button class="btn ghost" onclick="backToPart()">Back to the lesson</button>`) : x.practice ? practiceNext() + `<button class="btn ghost" onclick="startDrill('${x.d.id}', true)">Go again</button>`
        : `<button class="btn primary" onclick="startDrill('${(under || x.d).id}')">${under ? esc(under.title) : "Go again"}</button><button class="btn ghost" onclick="${hasExam() ? "goExam()" : "goHome()"}">${hasExam() ? "Back to exam practice" : "Back to Today"}</button>`}</div></div>`;
  }
  const [p, a] = x.d.items[x.queue[0]];
  return `${viewHeader(esc(x.d.title), `Aim for ${x.d.seconds} seconds each`)}<div class="card quiz-wrap">
    <div class="quiz-top"><span>${x.total - x.queue.length} of ${x.total} done</span></div><div class="bar"><i style="width:${(x.total - x.queue.length) / x.total * 100}%"></i></div>
    <div class="drill-prompt">${inline(p)}</div>
    <input id="drill-input" class="answer-input drill-input" type="text" aria-label="Your answer" autocomplete="off" autocapitalize="off" spellcheck="false" value="${x.shown ? escAttr(x.given) : ""}" ${x.shown ? "disabled" : ""}
      onkeydown="if(event.key==='Enter'){event.preventDefault(); answerDrill();}">
    ${x.shown ? `<div class="feedback bad" role="status"><div class="fb-title">${inline(p)} is ${inline(a)}</div></div>` : ""}
    <div class="quiz-actions">${x.shown ? `<button id="drill-next" class="btn primary" onclick="nextDrill()">Got it</button>` : `<button class="btn primary" onclick="answerDrill()">Enter</button>`}</div></div>`;
}

/* ---------- timed tests, marked like the real thing ---------- */
function questionTrack(q){ return skillById(mainSkill(q)).track; }
/* Fill a section: never-seen questions first, sets kept together, a mix of levels. Fewer questions than the real paper means less time, too. */
function fillSection(sec, all, used){
  const st = bankState(), pool = shuffle(EX.bank.questions.filter(q => sec.tracks.includes(questionTrack(q)) && !used.has(q.id) && (all || opens(q))))
    .sort((a, b) => ((st[a.id] || {}).n || 0) - ((st[b.id] || {}).n || 0));
  const groups = new Map(); pool.forEach(q => { const k = q.set || q.id; groups.set(k, [...(groups.get(k) || []), q]); });
  const out = [];
  for(const g of groups.values()) if(out.length + g.length <= sec.questions) out.push(...g);
  out.forEach(q => used.add(q.id));
  return out;
}
function papersInBank(){
  const by = {};
  for(const q of EX.bank.questions){ const s = q.source || {}; if(s.kind === "past" && s.paper){ const k = `${s.exam} ${s.year} ${s.paper}`; (by[k] = by[k] || []).push(q); } }
  return Object.entries(by).filter(([, qs]) => qs.length >= 10).sort((a, b) => b[0].localeCompare(a[0]));
}
function planTest(kind, key){
  const exam = bankInfo().exam; if(!exam) return null;
  const used = new Set(), paper = kind === "paper" ? new Set((papersInBank().find(([k]) => k === key) || [, []])[1].map(q => q.id)) : null;
  const secs = exam.sections.filter((s, i) => kind !== "section" || i === key).map(s => {
    const qs = paper ? EX.bank.questions.filter(q => paper.has(q.id) && s.tracks.includes(questionTrack(q))) : fillSection(s, kind === "full", used);
    return { name: s.name, qs: qs.map(q => q.id), secs: Math.max(60, Math.round(s.minutes * 60 * Math.min(1, qs.length / s.questions))), marks: s.marks, negative: s.negative || 0, types: s.types || {} };
  }).filter(s => s.qs.length);
  if(!secs.length) return null;
  const name = kind === "paper" ? key : kind === "full" ? `${exam.name} full test` : `${secs[0].name} test`;
  const blocks = exam.locked_sections ? secs.map((_, i) => [i]) : [secs.map((_, i) => i)];     // each block has its own clock
  return { name, secs, blocks };
}
/* Before the clock: how many questions, how long, what a mistake costs. Nothing runs until they press Start. */
function askTest(kind, key){ const plan = planTest(kind, key); if(!plan) return; EX.plan = plan; S.view = "ready"; render(true); }
const mins = s => plural(Math.max(1, Math.round(s / 60)), "minute");
function renderReady(){
  const p = EX.plan, n = p.secs.reduce((k, s) => k + s.qs.length, 0), len = p.secs.reduce((k, s) => k + s.secs, 0);
  const costs = p.secs.some(s => s.qs.some(id => EX.bank.by[id] && worth(EX.bank.by[id], s).minus));
  return `${viewHeader(esc(p.name), "This one is timed.")}<div class="card quiz-start"><h2>${plural(n, "question")} in ${mins(len)}</h2>
    ${p.secs.length > 1 ? `<dl class="word-list">${p.secs.map(s => `<div><dt>${esc(s.name)}</dt><dd>${plural(s.qs.length, "question")}, ${mins(s.secs)}</dd></div>`).join("")}</dl>` : ""}
    <p class="sub">The clock starts when you press Start. It keeps going if you close the page, and the test ends by itself when time is up.${p.blocks.length > 1 ? " Each section has its own time, and you can't go back to one you finished." : ""}</p>
    <p class="sub">${costs ? "Some wrong answers cost marks. Skipping costs nothing." : "Wrong answers cost nothing, so answer everything."} Afterwards you'll see how long each question took.</p>
    <div class="quiz-actions"><button class="btn primary" onclick="startTest()">Start the clock</button><button class="btn ghost" onclick="goExam()">Not now</button></div></div>`;
}
function startTest(kind, key){
  const plan = kind ? planTest(kind, key) : EX.plan; if(!plan) return;
  const { name, secs, blocks } = plan, len = b => b.reduce((n, i) => n + secs[i].secs, 0);
  EX.plan = null;
  S.state.test = { name, secs, blocks, b: 0, i: 0, answers: {}, spent: {}, marked: {}, ends: Date.now() + len(blocks[0]) * 1000, at: Date.now() };
  S.view = "test"; saveState(true); render(true); testClock();
}
function test(){ return S.state.test; }
function blockQs(t){ return t.blocks[t.b].flatMap(i => t.secs[i].qs); }
function testClock(){
  clearInterval(EX.timer);
  EX.timer = setInterval(() => {
    const t = test(); if(!t){ clearInterval(EX.timer); return; }
    const left = Math.max(0, Math.round((t.ends - Date.now()) / 1000)), el = document.getElementById("test-clock");
    if(el){ el.textContent = clock(left); el.classList.toggle("low", left <= 60); }
    const on = document.getElementById("q-clock"); if(on) on.textContent = clock(onQuestion(t));
    if(left <= 0) endBlock();
  }, 500);
}
function spend(){ const t = test(), id = blockQs(t)[t.i]; if(id) t.spent[id] = (t.spent[id] || 0) + Math.min(Date.now(), t.ends) - t.at; t.at = Date.now(); }
function onQuestion(t){ return ((t.spent[blockQs(t)[t.i]] || 0) + Math.min(Date.now(), t.ends) - t.at) / 1000; }
function goTest(i){ spend(); test().i = i; saveState(true); render(true); focusEx(); }
function pickTest(v){
  const t = test(), q = EX.bank.by[blockQs(t)[t.i]];
  if(q.type === "multi") t.answers[q.id] = toggleIn(t.answers[q.id], v);
  else t.answers[q.id] = q.type === "mcq" && t.answers[q.id] === v ? null : v;      // tap again to take it back
  saveState(true);
  if(q.type === "mcq" || q.type === "multi") render();
}
function pickTestEnter(){ const t = test(); if(t.i + 1 < blockQs(t).length) goTest(t.i + 1); }
function markTest(){ const t = test(), id = blockQs(t)[t.i]; t.marked[id] = !t.marked[id]; saveState(true); render(); }
function endBlock(){
  const t = test(); if(!t) return;
  spend();
  if(t.b + 1 < t.blocks.length){
    t.b += 1; t.i = 0; t.at = Date.now(); t.ends = Date.now() + t.blocks[t.b].reduce((n, i) => n + t.secs[i].secs, 0) * 1000;
    saveState(true); if(S.view === "test") render(true); return;
  }
  clearInterval(EX.timer); finishTest();
}
function askEndBlock(){
  const t = test(), left = blockQs(t).filter(id => isBlank(t.answers[id])).length;
  if(!left || confirm(`${left} question${left === 1 ? " has" : "s have"} no answer. Finish ${t.b + 1 < t.blocks.length ? "this section" : "the test"}?`)) endBlock();
}
/* What one question is worth: its own marks, else the section's rule for its type, else the section's.
   partial = marks for each right choice when some, but no wrong ones, are picked. */
function worth(q, s){
  const k = (s.types || {})[q.type] || {}, first = (...v) => v.find(x => x != null);
  return { plus: first(q.marks, k.marks, s.marks), minus: first(q.negative, k.negative, q.type === "mcq" ? s.negative : 0), part: q.type === "multi" ? first(q.partial, k.partial, 0) : 0 };
}
function partMarks(q, given, w){ return w.part && Array.isArray(given) && given.length && given.every(x => q.answer.includes(x)) ? Math.min(w.plus, given.length * w.part) : 0; }
function finishTest(){
  const t = test(), rows = [], secs = [];
  for(const s of t.secs){
    let score = 0, max = 0, lost = 0;
    for(const id of s.qs){
      const q = EX.bank.by[id]; if(!q) continue;
      const given = t.answers[id], blank = isBlank(given), ok = !blank && isRight(q, given), took = Math.round((t.spent[id] || 0) / 1000);
      const w = worth(q, s), { plus, minus } = w, part = blank || ok ? 0 : partMarks(q, given, w);
      max += plus; if(ok) score += plus; else if(part) score += part; else if(!blank){ score -= minus; lost += minus; }
      rows.push({ id, sec: s.name, given, blank, ok, part, took, slow: took > q.seconds * 1.5 });
      if(!blank) noteAnswer(q, given, ok, took, "test"); else if(S.state.why) delete S.state.why[id];
    }
    secs.push({ name: s.name, score: +score.toFixed(2), max, lost: +lost.toFixed(2) });
  }
  const sum = k => +secs.reduce((n, s) => n + s[k], 0).toFixed(2);
  const r = { name: t.name, day: todayStr(), score: sum("score"), max: sum("max"), lost: sum("lost"), secs, rows };
  logEvent("test_finished", { name: r.name, score: r.score, max: r.max, right: rows.filter(x => x.ok).length, wrong: rows.filter(x => !x.ok && !x.blank && !x.part).length, partly: rows.filter(x => x.part).length,
    skipped: rows.filter(x => x.blank).length, lost_to_wrong: r.lost, sections: secs, skipped_ids: rows.filter(x => x.blank).map(x => x.id).slice(0, 100), slow_ids: rows.filter(x => x.slow).map(x => x.id).slice(0, 100) });
  S.state.tests = [r, ...(S.state.tests || [])].slice(0, 10); S.state.test = null;
  EX.shown = 0; S.view = "result"; markActivity(); saveState(true); render(true);
}
function renderTest(){
  const t = test(); if(!t || !EX.bank) return `<div class="card empty"><h2>Loading the test…</h2></div>`;
  const ids = blockQs(t), q = EX.bank.by[ids[t.i]], sec = t.secs[t.blocks[t.b].find(i => t.secs[i].qs.includes(ids[t.i]))];
  if(!q) return `<div class="card empty"><h2>This question was removed</h2><div class="quiz-actions"><button class="btn primary" onclick="goTest(${(t.i + 1) % ids.length})">Next question</button></div></div>`;
  const { plus, minus, part } = worth(q, sec);
  return `<div class="test-top"><div><b>${esc(t.name)}</b><span class="sub">${esc(sec.name)}</span></div><div id="test-clock" role="timer">${clock(Math.max(0, Math.round((t.ends - Date.now()) / 1000)))}</div></div>
    <div class="palette">${ids.map((id, i) => `<button class="step ${i === t.i ? "active" : ""} ${isBlank(t.answers[id]) ? "" : "done"} ${t.marked[id] ? "marked" : ""}" onclick="goTest(${i})"
      aria-label="Question ${i + 1}${isBlank(t.answers[id]) ? "" : ", answered"}${t.marked[id] ? ", marked" : ""}">${i + 1}</button>`).join("")}</div>
    <div class="card quiz-wrap"><div class="quiz-top"><span>Question ${t.i + 1} of ${ids.length}, <span id="q-clock">${clock(onQuestion(t))}</span> on this one</span><span>+${plus}${part ? `, +${part} for each right one if none are wrong` : ""}${minus ? `, −${+minus.toFixed(2)} if wrong` : ", nothing lost if wrong"}</span></div>
    ${questionHtml(q, t.answers[q.id], false, "pickTest")}
    <div class="quiz-actions">${t.i + 1 < ids.length ? `<button class="btn primary" onclick="goTest(${t.i + 1})">Next</button>` : ""}
      <button class="btn ghost" onclick="markTest()">${t.marked[q.id] ? "Remove the mark" : "Mark, come back later"}</button>
      <button class="btn ${t.i + 1 < ids.length ? "ghost" : "primary"}" onclick="askEndBlock()">${t.b + 1 < t.blocks.length ? "Finish this section" : "Finish the test"}</button></div></div>`;
}
function renderResult(){
  const r = (S.state.tests || [])[EX.shown || 0]; if(!r) return renderExam();
  const n = f => r.rows.filter(f).length, skill = {};
  for(const x of r.rows){ const q = EX.bank && EX.bank.by[x.id]; if(q){ const k = skill[mainSkill(q)] = skill[mainSkill(q)] || { right: 0, all: 0 }; k.all++; if(x.ok) k.right++; } }
  const weak = Object.entries(skill).filter(([, v]) => v.right < v.all).sort((a, b) => (b[1].all - b[1].right) - (a[1].all - a[1].right)).slice(0, 4);
  const slowRight = n(x => x.ok && x.slow), box = (v, t) => `<div class="wrap-stat"><b>${v}</b><span>${t}</span></div>`;
  return `${viewHeader(esc(r.name), r.day)}<div class="card summary"><div class="score-big">${r.score} <span>of ${r.max} marks</span></div>
    <div class="test-stats">${box(n(x => x.ok), "right")}${n(x => x.part) ? box(n(x => x.part), "partly right") : ""}${box(n(x => !x.ok && !x.blank && !x.part), `wrong${r.lost ? `, cost ${r.lost} mark${r.lost === 1 ? "" : "s"}` : ""}`)}${box(n(x => x.blank), "skipped")}${box(slowRight, "right but slow")}</div>
    ${r.secs.length > 1 ? `<dl class="word-list">${r.secs.map(s => `<div><dt>${esc(s.name)}</dt><dd>${s.score} of ${s.max}</dd></div>`).join("")}</dl>` : ""}
    ${weak.length ? `<h3>Where the marks went</h3><dl class="word-list">${weak.map(([id, v]) => `<div><dt>${v.all - v.right} lost</dt><dd>${esc(skillById(id).title)}</dd></div>`).join("")}</dl>` : ""}
    <p class="sub">${n(x => !x.ok) && !EX.shown ? "Open the ones you missed below and say what happened. That tells your tutor what to teach next." : "Your tutor plans what comes next from this."}</p><div class="quiz-actions"><button class="btn primary" onclick="goExam()">Back to exam practice</button></div></div>
    <section class="lesson-group"><h2>Every question</h2>${r.rows.map((x, i) => { const q = EX.bank && EX.bank.by[x.id]; return q ? `<details class="trap-row"><summary>${i + 1}. ${x.ok ? `<span class="ok">Right</span>` : x.blank ? "Skipped" : `<span class="no">Wrong</span>`}, ${clock(x.took)} (aim for ${clock(q.seconds)})</summary>
      ${questionHtml(q, x.given, true, "void")}${q.options ? "" : `<p>The answer is <b>${inline(rightText(q))}</b>.</p>`}${EX.shown ? "" : whyRow(q, x.ok, "test", x.blank)}${solutionHtml(q)}<p class="sub">${sourceText(q)}</p></details>` : ""; }).join("")}</section>`;
}

/* ---------- the exam practice page ---------- */
/* One clear next thing: get a taught skill quick, then missed questions, then keep speed alive, then the skill with the most marks to gain. */
function bestNext(){
  if(!EX.bank) return null;
  const st = bankState(), ds = S.state.drills || {}, today = todayStr(), up = nextDrillUp();
  const drill = (d, why) => ({ title: d.title, why, go: `startDrill('${d.id}')` });
  if(up && !(ds[up.id] || { good: [] }).good.length) return drill(up, "Get this quick first. It opens new questions.");
  const open = EX.bank.questions.filter(q => opens(q) && !q.hold), due = open.find(q => (st[q.id] || {}).due && st[q.id].due <= today);
  if(due) return { title: skillById(mainSkill(due)).title, why: "You missed one of these. Try it again.", go: `startPast('${mainSkill(due)}')` };
  if(up) return drill(up, "Once more today, so it stays automatic.");
  const by = {};
  for(const q of open){ const k = by[mainSkill(q)] = by[mainSkill(q)] || { tried: 0, right: 0, fresh: 0, today: false }, s = st[q.id]; if(s){ k.tried++; if(s.right) k.right++; if(s.last === today) k.today = true; } else k.fresh++; }
  const best = Object.entries(by).filter(([, k]) => k.fresh).map(([id, k]) => [id, ((skillById(id).weight || 1) * (1 - (k.tried ? k.right / k.tried : 0) * Math.min(1, k.tried / 5)) + .1) * (k.today ? .3 : 1), k]).sort((a, b) => b[1] - a[1])[0];
  return best ? { title: skillById(best[0]).title, why: best[2].tried ? "The most marks to gain right now." : "Real questions on what you just learned.", go: `startPast('${best[0]}')` } : null;
}
function nextCard(){
  const n = bestNext();
  return n ? `<section class="card up-next" style="margin-bottom:26px"><h2>${esc(n.title)}</h2><p class="sub">${n.why}</p><div class="quiz-actions"><button class="btn primary" onclick="${n.go}">Start</button></div></section>` : "";
}
function goExam(){ S.view = test() ? "test" : "exam"; S.quiz = null; S.moduleId = S.partId = null; S.run = null; if(test()) testClock(); render(true); }
function showResult(i){ EX.shown = i; S.view = "result"; render(true); }
function renderExam(){
  const info = bankInfo(), exam = info.exam, st = bankState();
  if(!EX.bank){ loadBank(); return `<div class="card empty"><h2>Loading the questions…</h2></div>`; }
  const rows = (info.skills || []).map(k => ({ k, qs: EX.bank.questions.filter(q => mainSkill(q) === k.id) })).filter(x => x.qs.length)
    .sort((a, b) => (b.k.taught - a.k.taught) || (b.k.weight - a.k.weight));
  const open = rows.filter(x => pickQuestions(x.k.id).length), later = rows.filter(x => !open.includes(x)), total = EX.bank.questions.length, now = EX.bank.questions.filter(opens).length;
  const subjects = [...new Set(open.map(x => x.k.subject || ""))];
  const score = qs => { const t = qs.filter(q => st[q.id]); return t.length ? `${t.filter(q => st[q.id].right).length} of ${t.length} right` : "Not tried yet"; };
  const drills = taughtDrills(), papers = exam ? papersInBank() : [];
  const can = s => EX.bank.questions.filter(q => s.tracks.includes(questionTrack(q)) && opens(q)).length;
  const row = (title, note, btn) => `<div class="ex-row"><div><b>${title}</b><span class="sub">${note}</span></div>${btn}</div>`;
  return `${viewHeader("Exam practice", exam ? esc(`${exam.name}: ${exam.goal}`) : "Real questions on what you've learned.")}
    ${nextCard()}
    <div style="margin-bottom:26px"><p class="sub">You have the skills for <b>${now} of ${total}</b> questions.</p><div class="bar" style="margin-top:8px"><i style="width:${total ? now / total * 100 : 0}%"></i></div></div>
    ${drills.length ? `<section class="lesson-group"><h2>Speed</h2>${drills.map(d => { const s = (S.state.drills || {})[d.id];
      return row(esc(d.title), drillAutomatic(d) ? "Automatic" : s && s.best ? `Best ${secs1(s.best)} seconds each. Goal ${d.seconds}` : `Goal: ${d.seconds} seconds each`, `<button class="btn small" onclick="startDrill('${d.id}')">Start</button>`); }).join("")}</section>` : ""}
    <section class="lesson-group"><h2>Questions by skill</h2>
      ${open.length > 1 ? row("Mixed", "Any skill you've learned. You decide which one it needs", `<button class="btn small" onclick="startPast(null)">Practise</button>`) : ""}
      ${subjects.map(sub => (subjects.length > 1 ? `<h3 class="ex-subject">${esc(sub)}</h3>` : "") + open.filter(x => (x.k.subject || "") === sub)
        .map(x => row(esc(x.k.title), score(x.qs), `<button class="btn small" onclick="startPast('${x.k.id}')">Practise</button>`)).join("")).join("")}
      ${open.length ? "" : `<p class="sub">Questions open up here once you have every skill they need.</p>`}
      ${later.length ? `<p class="sub" style="margin-top:14px">Still to open: ${later.map(x => esc(x.k.title)).join(", ")}.</p>` : ""}</section>
    ${exam ? `<section class="lesson-group"><h2>Timed tests</h2>
      ${exam.sections.map((s, i) => { const n = Math.min(can(s), s.questions); return n >= 5 ? row(esc(s.name), `${n} questions, ${Math.max(1, Math.round(s.minutes * n / s.questions))} minutes. Only what you've learned`, `<button class="btn small" onclick="askTest('section', ${i})">Start</button>`) : ""; }).join("")}
      ${total < 10 ? "" : now < total / 2 ? `<p class="sub">Full tests open once you have the skills for half the questions.</p>` : row("Full test", "Everything, like the real exam", `<button class="btn small" onclick="askTest('full')">Start</button>`)}
      ${(now < total / 2 ? [] : papers).map(([k, qs]) => row(esc(k), `The real paper: ${qs.length} questions`, `<button class="btn small" onclick="askTest('paper', '${escAttr(k.replace(/['\\]/g, ""))}')">Start</button>`)).join("")}
      ${(S.state.tests || []).map((r, i) => row(esc(r.name), `${r.day}: ${r.score} of ${r.max}`, `<button class="btn small ghost" onclick="showResult(${i})">Look back</button>`)).join("")}</section>` : ""}`;
}

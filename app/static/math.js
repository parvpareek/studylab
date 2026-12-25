/* \( … \) and \[ … \] in LaTeX, drawn with the browser's own MathML. Covers school and entrance-exam maths; no library, no network. */
const TEX_SIGNS = {
  times:"×", cdot:"·", div:"÷", pm:"±", mp:"∓", le:"≤", leq:"≤", ge:"≥", geq:"≥", ne:"≠", neq:"≠", approx:"≈", equiv:"≡", sim:"∼", cong:"≅", propto:"∝",
  infty:"∞", to:"→", rightarrow:"→", leftarrow:"←", Rightarrow:"⇒", implies:"⇒", iff:"⇔", Leftrightarrow:"⇔", leftrightarrow:"↔", mapsto:"↦",
  in:"∈", notin:"∉", subset:"⊂", subseteq:"⊆", supset:"⊃", cup:"∪", cap:"∩", emptyset:"∅", setminus:"∖", forall:"∀", exists:"∃", neg:"¬", land:"∧", wedge:"∧", lor:"∨", vee:"∨", oplus:"⊕",
  int:"∫", iint:"∬", oint:"∮", sum:"∑", prod:"∏", partial:"∂", nabla:"∇", angle:"∠", perp:"⊥", parallel:"∥", mid:"∣", triangle:"△", circ:"∘", degree:"°", prime:"′",
  ldots:"…", dots:"…", cdots:"⋯", vdots:"⋮", ddots:"⋱", star:"⋆", ast:"∗", therefore:"∴", because:"∵", lfloor:"⌊", rfloor:"⌋", lceil:"⌈", rceil:"⌉", langle:"⟨", rangle:"⟩",
  "{":"{", "}":"}", "%":"%", "$":"$", "&":"&", "#":"#", "_":"_", "|":"‖", lbrace:"{", rbrace:"}", vert:"|", colon:":" };
const TEX_LETTERS = { alpha:"α", beta:"β", gamma:"γ", delta:"δ", epsilon:"ϵ", varepsilon:"ε", zeta:"ζ", eta:"η", theta:"θ", iota:"ι", kappa:"κ", lambda:"λ", mu:"μ", nu:"ν", xi:"ξ",
  pi:"π", rho:"ρ", sigma:"σ", tau:"τ", upsilon:"υ", phi:"ϕ", varphi:"φ", chi:"χ", psi:"ψ", omega:"ω", Gamma:"Γ", Delta:"Δ", Theta:"Θ", Lambda:"Λ", Xi:"Ξ", Pi:"Π", Sigma:"Σ", Phi:"Φ", Psi:"Ψ", Omega:"Ω",
  ell:"ℓ", hbar:"ℏ", Re:"ℜ", Im:"ℑ" };
const TEX_WORDS = new Set("sin cos tan cot sec csc cosec arcsin arccos arctan sinh cosh tanh log ln exp lim max min sup inf det dim ker gcd lcm deg arg mod Pr".split(" "));
const TEX_OVER = { vec:"→", hat:"^", bar:"¯", overline:"¯", dot:"˙", ddot:"¨", tilde:"~", widehat:"^", overrightarrow:"→" };
const TEX_SPACE = { ",":".17em", ";":".28em", ":":".22em", " ":".25em", "!":"0", quad:"1em", qquad:"2em" };
const TEX_FENCE = { matrix:["",""], pmatrix:["(",")"], bmatrix:["[","]"], vmatrix:["|","|"], Vmatrix:["‖","‖"], cases:["{",""], array:["",""], aligned:["",""], align:["",""] };

function texToMathml(src, block){
  const toks = String(src).match(/\\[a-zA-Z]+|\\[\s\S]|\d+(?:\.\d+)?|\s+|[\s\S]/g) || [];
  let i = 0;
  const x = s => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  const skip = () => { while(i < toks.length && /^\s+$/.test(toks[i])) i++; };
  const row = a => a.length === 1 ? a[0] : `<mrow>${a.join("")}</mrow>`;
  const op = (s, extra) => `<mo${extra || ""}>${x(s)}</mo>`;
  const raw = () => {          // the text of a {group}, for \text and \begin
    skip(); if(toks[i] !== "{") return toks[i++] || "";
    let depth = 1, out = ""; i++;
    while(i < toks.length){ if(toks[i] === "{") depth++; else if(toks[i] === "}" && !--depth) break; out += toks[i++]; }
    i++; return out;
  };
  const arg = () => { skip(); return i < toks.length ? atom() : "<mrow></mrow>"; };
  const digit = () => {        // \frac12 is 1/2 and \frac15( is 1/5: without braces, a fraction takes one digit at a time
    skip(); if(/^\d./.test(toks[i] || "")) toks.splice(i, 1, ...toks[i].match(/^(.)(.*)$/).slice(1));
    return arg();
  };
  const fence = () => { skip(); const t = toks[i++] || "."; return t === "." ? "" : t[0] === "\\" ? TEX_SIGNS[t.slice(1)] || "" : t; };
  function until(stop){
    const out = [];
    while(i < toks.length){ skip(); if(i >= toks.length || stop(toks[i])) break;
      const word = toks[i][0] === "\\" && TEX_WORDS.has(toks[i].slice(1)), gap = '<mspace width=".17em"></mspace>';      // 10 sin x, not 10sinx
      if(word && out.length) out.push(gap);
      out.push(scripts());
      if(word && i < toks.length && !stop(toks[i]) && !/^(\(|\^|_|\\left)$/.test(toks[i])) out.push(gap);
    }
    return out;
  }
  function scripts(){
    const name = toks[i], under = /^\\(sum|prod|lim|max|min)$/.test(name) && block;
    let base = atom(), sub = null, sup = null;
    for(;;){
      skip();
      if(toks[i] === "_" && !sub){ i++; sub = arg(); }
      else if(toks[i] === "^" && !sup){ i++; sup = arg(); }
      else if(toks[i] === "'" && !sup){ let n = ""; while(toks[i] === "'"){ n += "′"; i++; } sup = op(n); }
      else if(/^\\(no)?limits$/.test(toks[i] || "")) i++;
      else break;
    }
    const tag = under ? "under" : "sub", both = under ? "munderover" : "msubsup";
    return sub && sup ? `<${both}>${base}${sub}${sup}</${both}>` : sub ? `<m${tag}>${base}${sub}</m${tag}>` : sup ? (under ? `<mover>${base}${sup}</mover>` : `<msup>${base}${sup}</msup>`) : base;
  }
  function table(env){
    if(env === "array") raw();
    const rows = [[]], left = env === "cases" || env.startsWith("align");
    while(i < toks.length){
      rows[rows.length - 1].push(row(until(t => t === "&" || t === "\\\\" || t === "\\end")));
      const t = toks[i++];
      if(t === "\\\\"){ rows.push([]); } else if(t !== "&"){ raw(); break; }
    }
    const [a, b] = TEX_FENCE[env] || ["", ""];
    const body = `<mtable${left ? ' columnalign="left"' : ""}>${rows.filter(r => r.some(c => c !== "<mrow></mrow>")).map(r => `<mtr>${r.map(c => `<mtd>${c}</mtd>`).join("")}</mtr>`).join("")}</mtable>`;
    return `<mrow>${a ? op(a, ' stretchy="true" fence="true"') : ""}${body}${b ? op(b, ' stretchy="true" fence="true"') : ""}</mrow>`;
  }
  function atom(){
    const t = toks[i++];
    if(t === "{"){ const r = row(until(z => z === "}")); i++; return r; }
    if(/^\d/.test(t)) return `<mn>${t}</mn>`;
    if(/^[a-zA-Z]$/.test(t)) return `<mi>${t}</mi>`;
    if(t[0] !== "\\") return t === "-" ? op("−") : t === "}" ? "" : op(t, /[()[\]|]/.test(t) ? ' stretchy="false"' : "");
    const c = t.slice(1);
    if(/^[dt]?frac$/.test(c)){ const a = digit(), b = digit(); return `<mfrac>${a}${b}</mfrac>`; }
    if(/^[dt]?binom$/.test(c)){ const a = digit(), b = digit(); return `<mrow>${op("(")}<mfrac linethickness="0">${a}${b}</mfrac>${op(")")}</mrow>`; }
    if(c === "sqrt"){
      skip();
      if(toks[i] === "["){ i++; const n = row(until(z => z === "]")); i++; return `<mroot>${arg()}${n}</mroot>`; }
      return `<msqrt>${arg()}</msqrt>`;
    }
    if(c === "left"){ const a = fence(), body = until(z => z === "\\right"); i++; const b = fence(); return `<mrow>${a ? op(a, ' stretchy="true"') : ""}${body.join("")}${b ? op(b, ' stretchy="true"') : ""}</mrow>`; }
    if(/^(big|Big|bigg|Bigg)[lr]?$/.test(c)) return op(fence());
    if(/^(text|textrm|textbf|mbox|operatorname)$/.test(c)) return `<mtext>${x(raw()).replace(/ /g, "\u00a0")}</mtext>`;
    if(/^(mathrm|mathbf|mathbb|mathcal|boldsymbol|displaystyle|textstyle|limits|nolimits)$/.test(c)){
      if(/style$|limits$/.test(c)) return "";
      if(c === "mathbb"){ const s = raw(); return `<mi>${({ R:"ℝ", N:"ℕ", Z:"ℤ", Q:"ℚ", C:"ℂ", P:"ℙ" })[s] || x(s)}</mi>`; }
      return c === "mathrm" ? `<mi mathvariant="normal">${x(raw())}</mi>` : arg();
    }
    if(TEX_OVER[c]) return `<mover accent="true">${arg()}${op(TEX_OVER[c])}</mover>`;
    if(c === "underline") return `<munder>${arg()}${op("_")}</munder>`;
    if(c === "begin") return table(raw().replace("*", ""));
    if(TEX_SPACE[c]) return `<mspace width="${TEX_SPACE[c]}"></mspace>`;
    if(TEX_LETTERS[c]) return `<mi>${TEX_LETTERS[c]}</mi>`;
    if(TEX_WORDS.has(c)) return `<mi>${c}</mi>`;
    if(TEX_SIGNS[c]) return op(TEX_SIGNS[c]);
    if(c === "\\") return "";
    return `<mtext>${x(c)}</mtext>`;          // unknown: show its name rather than nothing
  }
  const body = [];
  while(i < toks.length){ body.push(...until(() => false)); }
  return `<math${block ? ' display="block"' : ""}><mrow>${body.join("")}</mrow></math>`;
}

/* ---------- number answers: 12.5, 12.5%, 1/8, 1,250 ---------- */
function readNumber(s){
  const t = String(s == null ? "" : s).replace(/[,\s₹$]/g, "").replace(/−/g, "-");
  const m = t.match(/^(-?\d*\.?\d+)(?:\/(\d*\.?\d+))?(%)?$/) || t.match(/^(-?\d+)\.()()$/);
  if(!m || (m[2] && !Number(m[2]))) return null;
  return { value: Number(m[1]) / (m[2] ? Number(m[2]) : 1), fraction: !!m[2], percent: !!m[3] };
}
/* "12.5" is right for "12.5%", but "0.125" isn't: the question says which form it wants. sameForm also tells 1/8 from 0.125 (speed drills). */
function sameNumber(given, answer, tolerance, sameForm){
  const g = readNumber(given), a = readNumber(answer);
  if(!g || !a || (g.percent && !a.percent)) return false;
  if(sameForm && g.fraction !== a.fraction) return false;
  if(sameForm && a.fraction) return String(given).replace(/\s/g, "") === String(answer).replace(/\s/g, "");
  return Math.abs(g.value - a.value) <= (tolerance || 0) + 1e-9 * Math.max(1, Math.abs(a.value));
}

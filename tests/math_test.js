// Run by run_all.py when node is installed: number answers and LaTeX → MathML (app/static/math.js).
const fs = require("node:fs"), path = require("node:path");
const { sameNumber, texToMathml } = new Function(fs.readFileSync(path.join(__dirname, "../app/static/math.js"), "utf8") + "; return { sameNumber, texToMathml };")();
const bad = [], ok = (c, m) => { if(!c) bad.push(m); };
const same = [["12.5", "12.5%"], ["12.5 %", "12.5%"], ["3/8", 0.375], ["1,250", 1250], ["\u22123", -3], ["9.81", 9.8, 0.05], ["2/16", "1/8"], [".5", 0.5], ["5.", 5]];
const not = [["0.125", "12.5%"], ["abc", 1], ["1/0", 1], ["50%", 0.5], ["", 0], ["9.9", 9.8, 0.05]];
same.forEach(a => ok(sameNumber(...a), `should match: ${a}`)); not.forEach(a => ok(!sameNumber(...a), `should not match: ${a}`));
ok(sameNumber("1/8", "1/8", 0, true) && !sameNumber("0.125", "1/8", 0, true) && !sameNumber("2/16", "1/8", 0, true) && !sameNumber("1/8", "0.125", 0, true), "a drill wants the form it asks for");
const tex = [String.raw`\frac{-b \pm \sqrt{b^2-4ac}}{2a}`, String.raw`\int_0^1 x^2\,dx`, String.raw`\begin{bmatrix}1&2\\3&4\end{bmatrix}`, String.raw`\left(\frac12\right)^{n+1}`, "x_{1}<3", "f'(x)",
  String.raw`\lim_{x \to 0} \frac{\sin x}{x}`, String.raw`\sum_{i=1}^{n} i`, String.raw`\vec{a} \cdot \vec{b}`, String.raw`\text{if } x > 0`, String.raw`\frac{1}{`, "}{", String.raw`\begin{cases}x&1`, String.raw`\left(`, String.raw`\unknown{x}`, "^", "x^", String.raw`\sqrt[3]{x`];
for(const s of tex) for(const block of [true, false]){
  const m = texToMathml(s, block), count = re => (m.match(re) || []).length;
  ok(count(/<m[a-z]+/g) === count(/<\/m[a-z]+/g) && !m.includes("undefined") && !/<(?!\/?m)/.test(m), `broken markup for ${s}: ${m}`);
}
ok(texToMathml(tex[0]).includes("<mfrac><mrow>") && texToMathml(tex[0]).includes("<msup><mi>b</mi><mn>2</mn></msup>"), "the quadratic formula has its fraction and power");
ok(texToMathml(String.raw`\frac15(3)`).includes("<mfrac><mn>1</mn><mn>5</mn></mfrac><mo") && texToMathml(String.raw`\frac12`).includes("<mfrac><mn>1</mn><mn>2</mn></mfrac>") && texToMathml(String.raw`\frac{15}{120}`).includes("<mn>15</mn><mn>120</mn>"), "fractions without braces take one digit each");
ok(texToMathml(String.raw`10\sin x`).split("mspace width").length === 3, "sin has room around it");
ok(!texToMathml("<img onerror=x>").includes("<img"), "maths can't smuggle in HTML");
console.log(bad.length ? bad.join("\n") : "MATH OK");

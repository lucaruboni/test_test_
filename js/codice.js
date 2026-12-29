// Il testo che viene digitato È il sorgente: main.js lo passa così com'è al browser dentro il monitor.
export const HTML = `<nav>LR
  <a href="#progetti">Progetti</a>
  <a href="#contatti">Contatti</a>
</nav>
<h1>Luca Ruboni</h1>
<p>Costruisco prodotti web veloci
e affidabili, end-to-end.</p>
<a class="cta" href="#progetti">
  Vedi i progetti</a>
<ul>
  <li>Sol y Mar</li>
  <li>Alusonic</li>
  <li>Torre San Bartolo</li>
</ul>`;
export const css = (acc) => `:root { --accento: ${acc}; }
body {
  margin: 0;
  background: var(--accento);
  color: #08090d;
  font: 500 21px/1.4 "Space Grotesk";
}
h1 {
  margin: 18px 28px;
  font: 400 156px/1.1 Anton;
  text-transform: uppercase;
}
nav, p {
  margin: 28px;
}
nav a, .cta {
  color: inherit;
  margin-left: 28px;
}
.cta {
  display: inline-block;
  padding: 14px 24px;
  background: #08090d;
  color: #e9e6df;
  text-decoration: none;
}
ul {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 14px;
  padding: 20px 28px;
  list-style: none;
}
li {
  height: 150px;
  padding: 16px;
  border-radius: 14px;
  background: #e9e6df;
  box-shadow: 0 24px 30px #0005;
}
li {
  transform: translateZ(40cm);
}`;
export const DEPLOY = `git add index.html style.css
git commit -m "Primo giorno online"
git push`;

const esc = s => s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
const rules = {
  html: /(<\/?)([a-z0-9]+)|([a-z]+)(=)|("[^"]*"?)|(>)/g,
  css: /([.:]?[a-z][a-z0-9-]*)(?=[^;{}]*\{)|(--?[a-z][a-z-]*|[a-z][a-z-]*)(?=\s*:)|(#[0-9a-f]{3,8}\b|-?\d*\.?\d+(?:px|cm|fr|em)?)|("[^"]*"?)/g,
};
export function colora(src, kind) {
  const re = rules[kind]; if (!re) return esc(src);
  let out = '', i = 0;
  for (const m of src.matchAll(re)) {
    out += esc(src.slice(i, m.index)); i = m.index + m[0].length;
    if (kind === 'html') out += m[2] ? esc(m[1]) + `<b>${m[2]}</b>` : m[3] ? `<i>${m[3]}</i>=` : m[5] ? `<s>${esc(m[5])}</s>` : esc(m[0]);
    else out += m[1] ? `<b>${esc(m[1])}</b>` : m[2] ? `<i>${m[2]}</i>` : `<s>${esc(m[0])}</s>`;
  }
  return out + esc(src.slice(i));
}
// carattere → tasto fisico (+ maiuscole)
const SH = {'~':'`','!':'1','@':'2','#':'3','$':'4','%':'5','^':'6','&':'7','*':'8','(':'9',')':'0','_':'-','+':'=','{':'[','}':']','|':'\\',':':';','"':"'",'<':',','>':'.','?':'/'};
export function tasti(ch) {
  if (ch === '\n') return ['Enter'];
  if (SH[ch]) return [SH[ch], 'ShiftL'];
  if (ch >= 'A' && ch <= 'Z') return [ch.toLowerCase(), 'ShiftL'];
  return [ch];
}

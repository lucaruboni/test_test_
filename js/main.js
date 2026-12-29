import { HTML, css, DEPLOY, colora, tasti } from './codice.js';
import { crea } from './scena.js';
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const root = document.documentElement, calm = matchMedia('(prefers-reduced-motion: reduce)');
const sat = x => Math.min(1, Math.max(0, x)), ss = (a, b, x) => { x = sat((x-a)/(b-a)); return x*x*(3-2*x); }, lerp = (a, b, t) => a+(b-a)*t;
$('#anno').textContent = new Date().getFullYear();

// ---- lingua
$$('[data-en]').forEach(e => e.dataset.it = e.textContent);
$('#lang').onclick = () => { const l = root.lang === 'it' ? 'en' : 'it'; root.lang = l; $$('[data-en]').forEach(e => e.textContent = e.dataset[l]); $('#lang').textContent = l === 'it' ? 'EN' : 'IT'; $('#lang').setAttribute('aria-label', l === 'it' ? 'Switch to English' : 'Passa all’italiano'); nudi(); misura(); };
// ---- schede
$$('.apri').forEach(b => b.onclick = () => document.getElementById(b.dataset.dlg).showModal());
$$('dialog').forEach(d => { $('.x', d).onclick = () => d.close(); d.onclick = e => { if (e.target === d) d.close(); }; });

// ---- "riga di compilazione": sotto la riga la sezione è HTML nudo, sopra è finita
const riga = document.createElement('div'); riga.id = 'riga'; riga.ariaHidden = 'true'; riga.innerHTML = '<span></span>'; document.body.append(riga);
const fasce = $$('.fascia'), REG = { chi: '#chi { display: grid; color: #0b0a09; }', servizi: '#servizi { background: var(--accento); }', percorso: '#percorso h2 { font-family: Anton; }' };
function nudi() { fasce.forEach(f => { $('.nudo', f)?.remove(); if (calm.matches) return; const n = document.createElement('div'); n.className = 'nudo'; n.ariaHidden = 'true'; n.inert = true; n.innerHTML = $('.col', f).innerHTML.replace(/ (class|id|data-[a-z]+)="[^"]*"/g, ''); f.append(n); f._n = n; }); }
nudi();

// ---- schermo del monitor
const schermo = $('#schermo'), pre = $('.code pre'), tabs = $$('.tabs span'), pagina = $('#pagina').attachShadow({ mode: 'open' });
pagina.innerHTML = '<style>:host{display:block}.body{display:block;margin:8px;min-height:100%;color:#000;font:16px/1.2 "Times New Roman",Times,serif}.zoom{height:100%;font-size:16px}</style><style id="s"></style><div class="body"></div>';
const foglio = $('#s', pagina), corpo = $('.body', pagina);
let acc = '#d2601f', vista = { f: '', n: -1, acc: '' }; const target = [1, 1, 1], luceMon = [1, 1, 1];
const lin = c => { c /= 255; return c <= .04045 ? c/12.92 : ((c+.055)/1.055)**2.4; };
function scrivi(f, n) { // f: file, n: caratteri digitati
  if (vista.f === f && vista.n === n && vista.acc === acc) return; const src = f === 'html' ? HTML : f === 'css' ? css(acc) : DEPLOY;
  const t = src.slice(0, n), fatto = f === 'sh' && n >= src.length;
  tabs.forEach(b => b.classList.toggle('on', b.dataset.f === f));
  let h = (f === 'sh' ? t.replace(/&/g, '&amp;').split('\n').map(l => '<b>$</b> ' + l).join('\n') : colora(t, f)) + '<em></em>'; if (fatto) h += '\n\n<s>→ main  index.html  style.css</s>\n<s>✓ online</s>';
  pre.innerHTML = h.split('\n').map(l => `<div>${l}</div>`).join('');
  const ca = $('em', pre), box = pre.parentNode; pre.style.transform = `translateY(${-Math.max(0, ca.offsetTop + ca.offsetHeight + 40 - box.clientHeight)}px)`;
  // lo stesso testo, dato in pasto al browser: HTML anche a metà tag, CSS fino all'ultima dichiarazione chiusa
  const doc = f === 'html' ? t : HTML; if (corpo._t !== doc) { corpo._t = doc; corpo.innerHTML = doc; }
  let st = f === 'html' ? '' : f === 'css' ? t : css(acc); if (f === 'css') st = st.slice(0, Math.max(st.lastIndexOf(';'), st.lastIndexOf('}'))+1);
  st = st.replace(/:root/g, ':host').replace(/(^|\})\s*body\b/g, '$1 .body'); if (foglio._t !== st) { foglio._t = st; foglio.textContent = st; }
  const bg = getComputedStyle(corpo).backgroundColor; pagina.host.style.background = /, 0\)$/.test(bg) ? '#fff' : bg; const m = getComputedStyle(corpo).backgroundColor.match(/[\d.]+/g).map(Number), w = m.length > 3 && !m[3] ? [255, 255, 255] : m; for (let i = 0; i < 3; i++) target[i] = lin(w[i]);
  vista = { f, n, acc };
}
const colore = c => { acc = c; $('#acc').value = c; root.style.setProperty('--acc', c); wake(); };
$$('input[name=acc]').forEach(i => i.onchange = () => colore(i.value)); $('#acc').oninput = e => { $$('input[name=acc]').forEach(i => i.checked = i.value === e.target.value); colore(e.target.value); };

// ---- misure
let vw, vh, port, A = {}; const prog = $$('.prog').map(e => ({ e, slug: e.dataset.slug, mat: $('.mat', e) }));
const pos = e => { const r = e.getBoundingClientRect(); return { t: r.top + scrollY, h: r.height }; };
function misura() { vw = innerWidth; vh = innerHeight; port = vw/vh < 1; for (const id of ['top', 'html', 'css', 'prova', 'progetti', 'alba', 'sito', 'contatti']) A[id] = pos(document.getElementById(id)); prog.forEach(p => p.a = pos(p.e)); fasce.forEach(f => f._a = pos(f)); schermo.classList.toggle('v', port); vista.n = -2; if (S) dimensiona(); wake(); }

// ---- regia: ogni inquadratura è {p posizione, t bersaglio, fov, sx/sy decentramento, fz fuoco, ap apertura}
const SC = [0, .35, -.0912];
const fit = (w, h, fov, k) => { const t = Math.tan(fov*Math.PI/360), a = vw/vh; return Math.max(w/(2*t*a*k), h/(2*t*k)); };
function regia() {
  const [w, h] = port ? [.375, .60] : [.60, .375], K = []; const add = (y, c) => K.push({ y, c: { sx: 0, sy: 0, ap: .5, ...c } });
  const front = (k, dx = 0, dy = 0, o = {}) => { const d = fit(w, h, 28, k); return { p: [dx, SC[1]+dy, SC[2]+d], t: [0, SC[1], SC[2]], fov: 28, f: SC, ap: .35, ...o }; };
  const hero = port ? { p: [.24, .52, 2.05], t: [0, .25, 0], fov: 33, sy: .22, f: SC, ap: .5 } : { p: [-.34, .43, 1.14], t: [.0, .245, 0], fov: 34, sx: .33, f: SC, ap: .5 };
  const macro = port ? { p: [-.10, .24, .50], t: [.0, .015, .16], fov: 36, f: [0, .03, .17], ap: 1.1 } : { p: [-.20, .125, .44], t: [.015, .035, .13], fov: 30, f: [0, .03, .18], ap: 1.7 };
  const over = port ? { p: [.0, .55, 1.12], t: [0, .25, .02], fov: 34, f: SC, ap: .7, sy: .1 } : { p: [-.16, .47, 1.04], t: [.0, .245, .0], fov: 33, f: SC, ap: .7, sy: -.13 };
  const a = A, V = vh; add(0, hero); add(a.top.t+a.top.h-V*.9, { ...hero, p: hero.p.map((v, i) => v*(i === 2 ? .97 : 1)) });
  add(a.html.t+V*.15, macro); add(a.html.t+a.html.h*.24, { ...macro, p: [macro.p[0]+.16, macro.p[1]+.01, macro.p[2]-.02] }); add(a.html.t+a.html.h*.46, over); add(a.html.t+a.html.h*.62, front(port ? .93 : .76, .05, .02, { sy: port ? .12 : -.04 })); 
  add(a.css.t+a.css.h*.06, front(port ? .93 : .76, -.02, .01, { sy: port ? .12 : -.04 })); add(a.css.t+a.css.h*.10, over); add(a.css.t+a.css.h*.26, { ...over, p: [over.p[0]+.34, over.p[1]+.03, over.p[2]+.02] }); add(a.css.t+a.css.h*.42, front(port ? .93 : .77, .04, .0, { sy: port ? .12 : -.04 })); add(a.css.t+a.css.h*.86, front(port ? .93 : .77, -.05, .02, { sy: port ? .12 : -.04 }));
  const w2 = port ? { p: [-.30, .50, 1.55], t: [0, .24, .0], fov: 34, f: SC, ap: .5, sy: .16 } : { p: [.30, .46, 1.20], t: [.0, .25, .0], fov: 36, f: SC, ap: .5, sx: .16 };
  add(a.prova.t, w2); add(a.prova.t+a.prova.h*.5, { ...w2, p: [w2.p[0]*.6, w2.p[1], w2.p[2]] }); add(a.progetti.t+V*.2, over);
  const HV = [0, .30, .28]; prog.forEach((q, i) => { const s = i%2 ? -1 : 1, d = port ? fit(i ? .31 : .42, .2, 26, .86) : fit(.272, .2, 26, .40), yaw = s*(.12+.05*(i%3)); const c = y => ({ p: [HV[0]+Math.sin(y)*d, HV[1]+.035+(i%3)*.03, HV[2]+Math.cos(y)*d], t: HV, fov: 26, sx: port ? 0 : .40*s, sy: port ? .52 : 0, f: HV, ap: 1.9 }); q.s = s; add(q.a.t+V*.05, c(yaw)); add(q.a.t+q.a.h-V*.85, c(yaw-.16*s)); });
  const wide = port ? { p: [.0, .62, 2.35], t: [0, .24, .02], fov: 34, f: [0, .1, 0], ap: .3, sy: .16 } : { p: [-.10, .56, 1.36], t: [.0, .19, .03], fov: 36, f: [0, .06, .02], ap: .35, sx: .0 };
  const ent = S?.keys?.Enter?.x ?? .1, mE = { p: [ent-.12, .15, .42], t: [ent, .025, .17], fov: 28, f: [ent, .03, .18], ap: 2.6, sy: port ? .2 : 0 };
  add(a.alba.t+V*.1, front(port ? .9 : .66, .08, .05, { sy: .06, ap: .6 })); add(a.alba.t+a.alba.h*.34, mE); add(a.alba.t+a.alba.h*.44, mE); add(a.alba.t+a.alba.h*.66, wide); add(a.alba.t+a.alba.h, { ...wide, p: [wide.p[0]+.14, wide.p[1]-.05, wide.p[2]-.08] });
  add(a.contatti.t-V, wide); add(a.contatti.t+V*.3, { ...wide, p: [wide.p[0]+.30, wide.p[1]-.12, wide.p[2]-.14], sx: port ? 0 : .24, sy: port ? .26 : -.10 }); return K;
}
const cam = { p: [0, 0, 0], t: [0, 0, 0], f: [0, 0, 0] };
function inquadra(y) { let i = 0; while (i < K.length-2 && y > K[i+1].y) i++; const a = K[i], b = K[i+1], t = ss(a.y, Math.max(b.y, a.y+1), y); for (const k of ['p', 't', 'f']) for (let j = 0; j < 3; j++) cam[k][j] = lerp(a.c[k][j], b.c[k][j], t); for (const k of ['fov', 'sx', 'sy', 'ap']) cam[k] = lerp(a.c[k], b.c[k], t); }

// posti sulla scrivania dove le lastre si appoggiano a fine corsa
const POSTI = [[.262, .065, -.22], [-.225, -.015, .22], [-.36, -.06, .30], [.185, -.05, -.10], [.345, -.065, -.34], [-.50, -.02, .45], [-.245, .13, .28]];
// ---- ciclo
let S = null, K = [], y = 0, fermo = 0, req = 0, mx = 0, my = 0, tx = 0, ty = 0, scala = 1, lento = 0, tPrima = 0; const giu = new Set();
const wake = () => { fermo = 0; if (!req && S) req = requestAnimationFrame(passo); };
function dimensiona() { const c = $('#gl'), h = c.clientHeight, cap = LOW ? 1.6 : 1.75, d = Math.min(devicePixelRatio, cap)*scala; S.r.setPixelRatio(1); S.r.setSize(Math.round(vw*d), Math.round(h*d), false); S.post.size(Math.round(vw*d), Math.round(h*d)); S.H = h; S.portrait(port); K = regia(); y = scrollY; }
function digita(f, len, p) { // p 0..1 -> caratteri; restituisce la posizione continua per i tasti
  const n = p*len; scrivi(f, Math.floor(n)); const src = f === 'html' ? HTML : f === 'css' ? css(acc) : DEPLOY, now = new Map();
  if (p > 0 && p < 1) for (let i = Math.max(0, Math.floor(n)-1); i <= Math.min(len-1, Math.floor(n)+1); i++) { const u = n-i, d = u < 0 ? ss(-.75, -.05, u) : 1-ss(.25, 1.1, u); if (d > .01) for (const k of tasti(src[i])) now.set(k, Math.max(d, now.get(k) || 0)); }
  return now;
}
function passo(now) {
  req = 0; const dt = Math.min(.05, (now-tPrima)/1000 || .016); const reale = now-tPrima; tPrima = now;
  const ty_ = scrollY, k = calm.matches ? 1 : 1-Math.exp(-dt*9); if (Math.abs(ty_-y) > vh*6) y = ty_; y = Math.abs(ty_-y) < .3 ? ty_ : lerp(y, ty_, k); mx = lerp(mx, tx, 1-Math.exp(-dt*4)); my = lerp(my, ty, 1-Math.exp(-dt*4));
  // nessun lavoro quando il canvas è coperto dalle sezioni piene
  const coperto = y > A.sito.t && y+vh*1.02 < A.sito.t+A.sito.h; compila();
  if (!coperto) scena(now, k); const mosso = Math.abs(ty_-y) > .2 || Math.abs(tx-mx)+Math.abs(ty-my) > .002 || luceMon.some((v, i) => Math.abs(v-obiettivo[i]) > .002);
  if (mosso) { fermo = 0; if (reale > 40 && reale < 400) lento++; else lento = Math.max(0, lento-1); if (lento > 24 && scala > .55) { scala *= .8; lento = 0; dimensiona(); } } else fermo++;
  if (fermo < 4) req = requestAnimationFrame(passo);
}
const obiettivo = [1, 1, 1];
function scena(now, k) {
  const a = A, V = vh, loc = (s, f = 0, b = 0) => sat((y-s.t-V*f)/(s.h-V-V*b-V*f));
  // 1. codice
  let g; const pH = loc(a.html, .1, .15), pC = loc(a.css, .12, .1), pD = sat((y-a.alba.t-V*.05)/(a.alba.h*.36));
  if (y < a.css.t) g = digita('html', HTML.length, pH); else if (y < a.alba.t) { const c = css(acc); g = digita('css', c.length, pC); } else g = digita('sh', DEPLOY.length, pD);
  const inv = a.alba.t+a.alba.h*.42, dE = 1-Math.min(1, Math.abs(y-inv)/(a.alba.h*.035)); if (dE > 0) g.set('Enter', Math.max(ss(0, .6, dE), g.get('Enter') || 0));
  for (const c of giu) if (!g.has(c)) { S.press(c, 0); giu.delete(c); } for (const [c, d] of g) { S.press(c, d); giu.add(c); }
  // 2. camera
  inquadra(y); const C = S.cam, m = calm.matches ? 0 : 1, D = Math.hypot(cam.p[0]-cam.t[0], cam.p[1]-cam.t[1], cam.p[2]-cam.t[2]);
  C.position.set(cam.p[0]+mx*.045*D*m, Math.max(.05, cam.p[1]-my*.03*D*m), cam.p[2]); C.lookAt(...cam.t); C.fov = cam.fov; C.aspect = vw/S.H; C.updateProjectionMatrix(); C.projectionMatrix.elements[8] = -cam.sx; C.projectionMatrix.elements[9] = -cam.sy; C.projectionMatrixInverse.copy(C.projectionMatrix).invert(); C.updateMatrixWorld();
  const T = S.T, fw = new T.Vector3(); C.getWorldDirection(fw); S.post.u.focus.value = Math.max(.1, new T.Vector3(...cam.f).sub(C.position).dot(fw)); S.post.u.ap.value = cam.ap;
  // 3. luce: notte (lampada + monitor) -> studio per le lastre -> alba
  const alba = ss(a.alba.t+a.alba.h*.42, a.alba.t+a.alba.h*.72, y), st = ss(a.progetti.t-V*.2, a.progetti.t+V*.7, y)*(1-ss(a.alba.t-V*.6, a.alba.t+V*.3, y));
  for (let i = 0; i < 3; i++) { obiettivo[i] = target[i]*.95+.012; luceMon[i] = calm.matches ? obiettivo[i] : lerp(luceMon[i], obiettivo[i], Math.min(1, k*.8)); }
  const mu = (1-alba*.72)*(1-st*.5); S.luce({ lamp: (1-alba)*1.0, mon: new T.Color().setRGB(...luceMon.map(v => v*mu), T.LinearSRGBColorSpace), dawn: alba, box: st*.8, st, exp: 1 }); S.post.u.exp.value = lerp(1.75, 1.3, alba);
  // 4. lastre
  const li = $$('li', corpo); let via = -1;
  prog.forEach((q, i) => {
    const o = S.lastre[q.slug]; const s = (y-q.a.t+V*.75)/V, len = q.a.h/V; const e = ss(.12, .95, s), x = ss(len-.55, len+.35, s), t = sat((s-.95)/(len-1.75)); if (s > .15) via = i; const L = q.mat.dataset.mat.split('|'), tot = L.reduce((n, l) => n+l.length, 0); let n = Math.floor(sat(t*1.7)*tot), txt = '', kk = [];
    for (const l of L) { const c = Math.min(l.length, Math.max(0, n)); kk.push(ss(.5, 1, c/l.length)); if (c > 0) txt += '\n  ' + l.slice(0, c); n -= l.length; } if (q.txt !== txt) { q.txt = txt; q.mat.innerHTML = '<b>material</b> = {' + txt.replace(/</g, '&lt;') + '\n}'; }
    const b = S.sh.blob.value[i]; if (!o) { b.w = 0; return; } o.visible = s > .12; if (!o.visible) { b.w = 0; return; }
    q.kv = [0, 1, 2].map(j => calm.matches ? kk[j] : lerp(q.kv?.[j] ?? kk[j], kk[j], Math.min(1, k*1.5))); o.userData.k.set(...q.kv); const d = o.userData.d; if (o.userData.shot) o.userData.shot.emissiveIntensity = .42*q.kv[0]*lerp(1, 1.5, alba);
    const P = POSTI[i], sc = lerp(lerp(.32, 1, e), .44, x), lean = -.26, hy = d.h*.44/2*Math.cos(lean)+.004, sx = port ? .27 : (i%3-1)*.17, sy = port ? .52 : .27, arco = Math.sin(e*Math.PI)*.05;
    const wx = port ? .74 : 1; o.position.set(lerp(lerp(sx*wx, 0, e), P[0]*wx, x), lerp(lerp(sy, .30, e)+arco, hy, x)+Math.sin(x*Math.PI)*.06, lerp(lerp(-.075, .28, e), P[1], x)); o.scale.setScalar(sc);
    const giro = lerp(.62, -.42, sat((s-.6)/(len-.9)))*q.s; o.rotation.set(lerp(Math.sin(e*Math.PI)*-.35 + (my*.10-.05)*e*m, lean, x), lerp(giro*e+mx*.16*m*e, P[2], x), lerp(Math.sin(e*Math.PI)*.10*q.s, 0, x));
    const hgt = o.position.y-hy; b.set(o.position.x, o.position.z, d.w*sc*.62+hgt*.35, .78*Math.exp(-hgt*7)*ss(.12, .4, s));
  }); li.forEach((l, i) => l.style.visibility = i <= via ? 'hidden' : '');
  // 5. il DOM segue il monitor
  const [pw, ph, sw, sh] = port ? [800, 1280, .375, .60] : [1280, 800, .60, .375], M = new T.Matrix4().set(vw/2, 0, 0, vw/2, 0, -S.H/2, 0, S.H/2, 0, 0, 1, 0, 0, 0, 0, 1).multiply(C.projectionMatrix).multiply(C.matrixWorldInverse).multiply(new T.Matrix4().makeTranslation(-sw/2, SC[1]+sh/2, SC[2])).multiply(new T.Matrix4().makeScale(sw/pw, -sh/ph, 1));
  const E = M.elements, w0 = E[15] || 1; schermo.style.transform = `matrix3d(${E.map(v => +(v/w0).toPrecision(9)).join()})`; schermo.style.visibility = 'visible';
  const zs = new T.Vector3(...SC).sub(C.position).dot(fw), co = Math.abs(cam.ap*(zs-S.post.u.focus.value)/zs), bl = Math.min(1, co)*S.H/2*.026*2*.45*(pw/(sw/(2*Math.tan(cam.fov*Math.PI/360)*zs)*S.H)); const bq = bl < .7 ? 0 : Math.round(bl*2)/2; const bk = bq + ',' + st.toFixed(2); if (schermo._b !== bk) { schermo._b = bk; schermo.style.filter = bq ? `blur(${bq}px) brightness(${(1-.5*st).toFixed(2)})` : ''; }
  S.post.u.t.value = calm.matches ? 0 : now*.001 % 10; S.post.render(S.scene, C);
}
function compila() { // riga di compilazione sulle sezioni finali
  const Y = scrollY, linea = vh*.72; $('header').classList.toggle('pieno', Y > vh*.6 || port); if (calm.matches) return; let on = null;
  for (const f of fasce) { const top = f._a.t-Y, c = Math.max(0, linea-top); if (top > vh || top+f._a.h < 0) continue; f._n.style.clipPath = `inset(${Math.min(c, f._a.h)}px 0 0 0)`; if (top < linea && top+f._a.h > linea) on = [f, sat((linea-top)/(f._a.h*.55))]; }
  riga.style.visibility = on ? 'visible' : 'hidden'; if (on) { riga.style.transform = `translateY(${linea}px)`; const t = REG[on[0].id]; const s = t.slice(0, Math.ceil(on[1]*t.length)); if (riga._t !== s) { riga._t = s; riga.firstChild.textContent = s; } }
}
const LOW = matchMedia('(pointer:coarse)').matches || innerWidth < 820 || (navigator.hardwareConcurrency || 8) < 4;
addEventListener('scroll', () => { if (S) wake(); else compila(); }, { passive: true }); let rw = innerWidth, rh = innerHeight; addEventListener('resize', () => { if (LOW && innerWidth === rw && Math.abs(innerHeight-rh) < 130) return; rw = innerWidth; rh = innerHeight; misura(); });
addEventListener('pointermove', e => { if (e.pointerType === 'mouse') { tx = e.clientX/innerWidth*2-1; ty = e.clientY/innerHeight*2-1; wake(); } }, { passive: true });
misura(); scrivi('html', 0); compila();
const carico = $('#carico');
(async () => { try {
  await Promise.all(['30px Anton', '500 20px "Space Grotesk"', '16px "JetBrains Mono"'].map(f => document.fonts.load(f))).catch(() => {});
  const s = await crea($('#gl'), { low: LOW, onProgress: p => carico.style.setProperty('--p', p) }); S = s; S.wake = wake; misura(); wake(); carico.classList.add('via'); S.carica().catch(e => console.warn(e)); window.__S = S;
  new ResizeObserver(() => { const h = document.body.scrollHeight; if (h !== S.bh) { S.bh = h; misura(); } }).observe(document.body);
  $('#gl').addEventListener('webglcontextlost', () => root.classList.add('piatto'));
} catch (e) { console.warn('WebGL non disponibile, versione statica', e); root.classList.add('piatto'); misura(); } })();

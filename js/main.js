import { frasi, tasti } from './codice.js';
import { crea } from './scena.js';
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const root = document.documentElement, calm = matchMedia('(prefers-reduced-motion: reduce)');
const sat = x => Math.min(1, Math.max(0, x)), ss = (a, b, x) => { x = sat((x-a)/(b-a)); return x*x*(3-2*x); }, lerp = (a, b, t) => a+(b-a)*t;
$('#anno').textContent = new Date().getFullYear();

// ---- lingua
$$('[data-en]').forEach(e => e.dataset.it = e.textContent);
$('#lang').onclick = () => { const l = root.lang === 'it' ? 'en' : 'it'; root.lang = l; $$('[data-en]').forEach(e => e.textContent = e.dataset[l]); $('#lang').textContent = l === 'it' ? 'EN' : 'IT'; $('#lang').setAttribute('aria-label', l === 'it' ? 'Switch to English' : 'Passa all’italiano'); S && (S.fuori.u.griglia.value = S.fuori.PAR[l]); misura(); };
// ---- schede
$$('.apri').forEach(b => b.onclick = () => document.getElementById(b.dataset.dlg).showModal());
$$('dialog').forEach(d => { $('.x', d).onclick = () => d.close(); d.onclick = e => { if (e.target === d) d.close(); }; });

// ---- le frasi che si riempiono d'inchiostro mentre scorri
const inchiostro = $$('.inchiostro'); function parole() { inchiostro.forEach(p => { p.innerHTML = p.textContent.split(' ').map(w => `<span>${w.replace(/&/g, '&amp;')}</span>`).join(' '); p._w = $$('span', p); p._n = -1; }); }
parole(); $('#lang').addEventListener('click', parole);

// ---- la pagina dentro il monitor: DOM vero, cambia stato a ogni frase
const schermo = $('#schermo'), pag = $('#pagina'), voce = $('#voce'), vF = $('p', voce), vC = $('code', voce);
let acc = '#d2601f', vista = {}; const target = [1, 1, 1], luceMon = [1, 1, 1];
const lin = c => { c /= 255; return c <= .04045 ? c/12.92 : ((c+.055)/1.055)**2.4; }, rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i+2), 16)), scuro = h => { const [r, g, b] = rgb(h).map(lin); return .2126*r+.7152*g+.0722*b < .16; };
const PASSI = [['html', 0], ['html', 1], ['html', 2], ['css', 0], ['css', 1]];
function stato(n) { // n = richieste gia' esaudite, 0..5
  const k = n + acc; if (pag._k === k) return; pag._k = k; for (let i = 1; i < 6; i++) pag.classList.toggle('s'+i, n >= i);
  pag.style.setProperty('--fondo', acc); pag.style.setProperty('--testo', n >= 4 && scuro(acc) ? '#fff' : '#0b0a09'); (n >= 4 ? rgb(acc) : [250, 250, 250]).forEach((v, i) => target[i] = lin(v));
}
function detta(x) { // x = {f, c, n caratteri, fatto} oppure null
  const k = x ? x.f + x.n + x.fatto : ''; if (voce._k === k) return; voce._k = k; voce.classList.toggle('on', !!x); if (!x) return;
  if (voce._f !== x.f) { voce._f = x.f; vF.innerHTML = '<span></span><i></i><u></u>'; } vF.children[0].textContent = x.f.slice(0, x.n); vF.children[2].textContent = x.f.slice(x.n); vC.textContent = x.c; voce.classList.toggle('fatto', x.fatto);
}
const colore = c => { acc = c; $('#acc').value = c; root.style.setProperty('--acc', c); root.style.setProperty('--su', scuro(c) ? '#fff' : '#0b0a09'); wake(); };
$$('input[name=acc]').forEach(i => i.onchange = () => colore(i.value)); $('#acc').oninput = e => { $$('input[name=acc]').forEach(i => i.checked = i.value === e.target.value); colore(e.target.value); };

// ---- misure
let vw, vh, port, A = {}; const prog = $$('.prog').map(e => ({ e, slug: e.dataset.slug }));
const pos = e => { const r = e.getBoundingClientRect(); return { t: r.top + scrollY, h: r.height }; };
function misura() { vw = innerWidth; vh = innerHeight; port = vw/vh < 1; for (const id of ['film', 'top', 'html', 'css', 'prova', 'progetti', 'alba', 'sito', 'contatti']) A[id] = pos(document.getElementById(id)); prog.forEach(p => p.a = pos(p.e)); inchiostro.forEach(p => p._a = pos(p)); schermo.classList.toggle('v', port); if (S) dimensiona(); wake(); }

// ---- regia: ogni inquadratura è {p posizione, t bersaglio, fov, sx/sy decentramento, fz fuoco, ap apertura}
const SC = [0, .35, -.0912];
const fit = (w, h, fov, k) => { const t = Math.tan(fov*Math.PI/360), a = vw/vh; return Math.max(w/(2*t*a*k), h/(2*t*k)); };
function regia() {
  const [w, h] = port ? [.375, .60] : [.60, .375], K = []; const add = (y, c) => K.push({ y, c: { sx: 0, sy: 0, ap: .5, ...c } });
  const front = (k, dx = 0, dy = 0, o = {}) => { const d = fit(w, h, 28, k); return { p: [dx, SC[1]+dy, SC[2]+d], t: [0, SC[1], SC[2]], fov: 28, f: SC, ap: .35, sy: port ? .16 : .20, ...o }; };
  const a = A, V = vh, F = a.film, y = f => F.t+(F.h-V)*f, q = port ? 1.25 : 1; // fuori: q allarga il campo sul telefono
  // --- piano sequenza: strada -> facciata -> finestra -> scrivania (fl = nessuna sosta, curva di Catmull-Rom)
  const film = (f, p, t, fov, o = {}) => add(y(f), { p, t, fov: fov*q, f: t, ap: .12, fl: 1, ...o });
  film(0, port ? [60, -100, -40] : [54, -100, -26], [-3, port ? -28 : -30, 5], 50, { sx: port ? 0 : -.36 }); film(.13, port ? [61, -99, -41] : [55, -96, -28.5], [-2.8, port ? -29 : -30, 4.5], port ? 50 : 49, { sx: port ? 0 : -.36 });
  film(.34, [46, -58, -44], [1, -36, 0], 44); film(.46, [40, -44, -33], [2, -30, 2], 44);
  film(.60, port ? [17, -23, 7] : [14, -22, 9.5], [2.2, -12.4, 5.8], 48); film(.74, port ? [15, -13, 6] : [11.5, -12.5, 8.5], [2.2, -8.6, 5.4], 46);
  film(.81, [11, -3.4, 5.2], [.6, -.9, 2.4], 42, { ap: .15 }); film(.87, [7.6, 1.15, 1.7], [-1.2, .30, .3], 38, { ap: .2 }); film(.94, [2.5, .74, .82], [-.7, .34, -.05], 38, { ap: .35 });
  const hero = front(port ? .74 : .52, 0, .03, { sy: port ? -.56 : -.58, ap: .5 });
  add(y(1), { ...hero, fl: 1 }); add(a.top.t+a.top.h-V*.9, { ...hero, p: hero.p.map((v, i) => v*(i === 2 ? .95 : 1)) });
  const macro = port ? { p: [-.13, .20, .47], t: [.03, .0, .12], fov: 38, f: [0, .03, .17], ap: 1.1, sy: .1 } : { p: [-.27, .115, .40], t: [.06, .015, .10], fov: 32, f: [0, .03, .18], ap: 1.7, sy: .14 };
  const fr = (dx, dy) => front(port ? .92 : .60, dx, dy);
  add(a.html.t+V*.10, macro); add(a.html.t+a.html.h*.26, { ...macro, p: [macro.p[0]+.14, macro.p[1]+.01, macro.p[2]-.02] }); add(a.html.t+a.html.h*.40, fr(.10, .04)); add(a.css.t-V*.1, fr(-.06, .02));
  const m2 = { ...macro, p: [-macro.p[0], macro.p[1]+.02, macro.p[2]], t: [-macro.t[0], macro.t[1], macro.t[2]] }; add(a.css.t+a.css.h*.05, m2); add(a.css.t+a.css.h*.14, m2);
  add(a.css.t+a.css.h*.28, front(port ? .8 : .44, .32, .10)); add(a.css.t+a.css.h*.50, fr(.08, .03)); add(a.css.t+a.css.h*.92, fr(-.05, .02));
  const w2 = front(port ? .66 : .40, port ? 0 : -.45, .20, { sy: port ? .16 : .26, ap: .5 });
  add(a.prova.t, w2); add(a.prova.t+a.prova.h*.5, { ...w2, p: [w2.p[0]*.5, w2.p[1], w2.p[2]] }); add(a.progetti.t+V*.2, front(port ? .8 : .5, 0, .06, { sy: 0 }));
  const HV = [0, .30, .28]; prog.forEach((g, i) => { const s = i%2 ? -1 : 1, d = port ? fit(i ? .31 : .42, .2, 26, .86) : fit(.272, .2, 26, .42), yaw = s*(.12+.05*(i%3)); const c = y => ({ p: [HV[0]+Math.sin(y)*d, HV[1]+.03+(i%3)*.02, HV[2]+Math.cos(y)*d], t: HV, fov: 26, sx: port ? 0 : .38*s, sy: port ? .46 : 0, f: HV, ap: 1.9 }); g.s = s; add(g.a.t+V*.05, c(yaw)); add(g.a.t+g.a.h-V*.85, c(yaw-.16*s)); });
  const wide = port ? { p: [.0, .62, 2.7], t: [0, .24, .02], fov: 36, f: [0, .1, 0], ap: .3, sy: -.54 } : { p: [-.12, .56, 2.25], t: [.0, .22, .0], fov: 36, f: [0, .06, .02], ap: .35, sy: -.56 };
  const ent = S?.keys?.Enter?.x ?? .1, mE = { p: [ent-.13, .13, .40], t: [ent, .015, .15], fov: 28, f: [ent, .03, .18], ap: 2.6, sy: .16 };
  add(a.alba.t+V*.1, fr(.06, .04)); add(a.alba.t+a.alba.h*.32, mE); add(a.alba.t+a.alba.h*.44, mE); add(a.alba.t+a.alba.h*.66, wide); add(a.alba.t+a.alba.h, { ...wide, p: [wide.p[0]+.16, wide.p[1]-.03, wide.p[2]-.08] });
  add(a.contatti.t-V, wide); add(a.contatti.t+V*.3, { ...wide, p: [wide.p[0]+.34, wide.p[1]-.06, wide.p[2]-.10] }); return K;
}
const cam = { p: [0, 0, 0], t: [0, 0, 0], f: [0, 0, 0] };
function inquadra(y) {
  let i = 0; while (i < K.length-2 && y > K[i+1].y) i++; const a = K[i], b = K[i+1], u = sat((y-a.y)/Math.max(b.y-a.y, 1)), fl = a.c.fl && b.c.fl;
  if (fl) { // Catmull-Rom con tangenti pesate sul tempo: la macchina da presa non si ferma mai tra una chiave e l'altra
    const z = K[i-1]?.c.fl ? K[i-1] : a, w = K[i+2]?.c.fl ? K[i+2] : b, D = b.y-a.y, h = (q, r, s, v) => { const m0 = (s-q)/Math.max(b.y-z.y, 1)*D*(z === a ? .6 : 1), m1 = w === b ? 0 : (v-r)/Math.max(w.y-a.y, 1)*D, u2 = u*u, u3 = u2*u; return (2*u3-3*u2+1)*r + (u3-2*u2+u)*m0 + (3*u2-2*u3)*s + (u3-u2)*m1; };
    for (const k of ['p', 't', 'f']) for (let j = 0; j < 3; j++) cam[k][j] = h(z.c[k][j], a.c[k][j], b.c[k][j], w.c[k][j]); for (const k of ['fov', 'sx', 'sy', 'ap']) cam[k] = h(z.c[k], a.c[k], b.c[k], w.c[k]); return; }
  const t = ss(0, 1, u); for (const k of ['p', 't', 'f']) for (let j = 0; j < 3; j++) cam[k][j] = lerp(a.c[k][j], b.c[k][j], t); for (const k of ['fov', 'sx', 'sy', 'ap']) cam[k] = lerp(a.c[k], b.c[k], t);
}

// posti sulla scrivania dove le lastre si appoggiano a fine corsa
const POSTI = [[.47, -.05, -.16, .5], [-.30, .19, .22, .5], [-.47, .10, .32, .5], [.29, .19, -.22, .5], [-.64, .0, .42, .5], [.65, .06, -.36, .5], [.82, -.04, -.5, .5]];
const POSTIV = [[0, .355, 0, .36], [-.26, .20, .2, .42], [-.27, .03, .25, .42], [.26, .20, -.2, .42], [-.28, -.13, .3, .42], [.27, .03, -.25, .42], [.28, -.13, -.3, .42]];
// ---- ciclo
let S = null, K = [], y = 0, fermo = 0, req = 0, mx = 0, my = 0, tx = 0, ty = 0, scala = 1, lento = 0, tPrima = 0; const giu = new Set();
const wake = () => { fermo = 0; if (!req && S) req = requestAnimationFrame(passo); };
function dimensiona() { const c = $('#gl'), h = c.clientHeight, cap = LOW ? 1.6 : 1.75, d = Math.min(devicePixelRatio, cap)*scala; S.r.setPixelRatio(1); S.r.setSize(Math.round(vw*d), Math.round(h*d), false); S.post.size(Math.round(vw*d), Math.round(h*d)); S.H = h; S.portrait(port); K = regia(); y = scrollY; }
// p 0..1 su un gruppo di frasi: scrive, preme Invio, lascia guardare. Restituisce i tasti premuti e quante richieste sono state esaudite
const POSA = 26;
function digita(f, p) {
  const L = frasi(root.lang, acc)[f], tot = L.reduce((n, l) => n+l.f.length+POSA, 0), now = new Map(); let n = p*tot, i = 0; while (i < L.length-1 && n > L[i].f.length+POSA) { n -= L[i].f.length+POSA; i++; }
  const src = L[i].f+'\n', m = L[i].f.length, inv = m+3; if (p > 0 && p < 1) for (let j = Math.max(0, Math.floor(n)-1); j <= Math.min(m-1, Math.floor(n)+1); j++) { const u = n-j, d = u < 0 ? ss(-.75, -.05, u) : 1-ss(.25, 1.1, u); if (d > .01) for (const k of tasti(src[j])) now.set(k, Math.max(d, now.get(k) || 0)); }
  const e = 1-Math.min(1, Math.abs(n-inv)/2.2); if (e > 0) now.set('Enter', ss(0, .6, e));
  return { now, fatte: i+(n >= inv ? 1 : 0), x: p > 0 && p < 1 ? { ...L[i], n: Math.max(0, Math.min(m, Math.floor(n))), fatto: n >= inv } : null };
}
function passo(now) {
  req = 0; const dt = Math.min(.05, (now-tPrima)/1000 || .016); const reale = now-tPrima; tPrima = now;
  const ty_ = scrollY, k = calm.matches ? 1 : 1-Math.exp(-dt*9); if (Math.abs(ty_-y) > vh*6) y = ty_; y = Math.abs(ty_-y) < .3 ? ty_ : lerp(y, ty_, k); mx = lerp(mx, tx, 1-Math.exp(-dt*4)); my = lerp(my, ty, 1-Math.exp(-dt*4));
  // nessun lavoro quando il canvas è coperto dalle sezioni piene
  const coperto = y > A.sito.t && y+vh*1.02 < A.sito.t+A.sito.h; sezioni();
  if (!coperto) scena(now, k); const mosso = Math.abs(ty_-y) > .2 || Math.abs(tx-mx)+Math.abs(ty-my) > .002 || luceMon.some((v, i) => Math.abs(v-obiettivo[i]) > .002);
  if (mosso) { fermo = 0; if (reale > 40 && reale < 400) lento++; else lento = Math.max(0, lento-1); if (lento > 24 && scala > .55) { scala *= .8; lento = 0; dimensiona(); } } else fermo++;
  if (fermo < 4) req = requestAnimationFrame(passo);
}
const obiettivo = [1, 1, 1];
function scena(now, k) {
  const a = A, V = vh, loc = (s, f = 0, b = 0) => sat((y-s.t-V*f)/(s.h-V-V*b-V*f));
  const film = sat((y-a.film.t)/(a.film.h-V)), dentro = y > a.film.t+(a.film.h-V)*.945;
  // 1. la voce e i tasti
  const pH = loc(a.html, .1, .10), pC = loc(a.css, .05, .10), pD = sat((y-a.alba.t-V*.05)/(a.alba.h*.52)); let g = new Map(), x = null, n = 0;
  if (y < a.css.t) { const d = digita('html', pH); g = d.now; x = d.x; n = pH >= 1 ? 3 : pH > 0 ? d.fatte : 0; } else if (y < a.alba.t) { const d = digita('css', pC); g = d.now; x = d.x; n = 3+(pC >= 1 ? 2 : pC > 0 ? d.fatte : 0); } else { const d = digita('sh', pD); g = d.now; x = d.fatte && pD > .9 ? null : d.x; n = 5; }
  stato(n); detta(x);
  for (const c of giu) if (!g.has(c)) { S.press(c, 0); giu.delete(c); } for (const [c, d] of g) { S.press(c, d); giu.add(c); }
  // 2. camera
  inquadra(y); const C = S.cam, m = calm.matches ? 0 : 1, D = Math.hypot(cam.p[0]-cam.t[0], cam.p[1]-cam.t[1], cam.p[2]-cam.t[2]);
  C.position.set(cam.p[0]+mx*(dentro ? .045 : .006)*D*m, (dentro ? Math.max(.05, cam.p[1]-my*.03*D*m) : cam.p[1]-my*.006*D*m), cam.p[2]); C.lookAt(...cam.t); C.fov = cam.fov; C.aspect = vw/S.H; C.near = dentro ? .07 : .25; C.updateProjectionMatrix(); C.projectionMatrix.elements[8] = -cam.sx; C.projectionMatrix.elements[9] = -cam.sy; C.projectionMatrixInverse.copy(C.projectionMatrix).invert(); C.updateMatrixWorld();
  const T = S.T, fw = new T.Vector3(); C.getWorldDirection(fw); S.post.u.focus.value = Math.max(.1, new T.Vector3(...cam.f).sub(C.position).dot(fw)); S.post.u.ap.value = cam.ap;
  // 3. luce: notte (lampada + monitor) -> studio per le lastre -> alba
  const alba = ss(a.alba.t+a.alba.h*.44, a.alba.t+a.alba.h*.72, y), st = ss(a.progetti.t-V*.2, a.progetti.t+V*.7, y)*(1-ss(a.alba.t-V*.6, a.alba.t+V*.3, y)), giuLuci = ss(a.html.t-V*.5, a.html.t+V*.3, y);
  for (let i = 0; i < 3; i++) { obiettivo[i] = target[i]*.95+.012; luceMon[i] = calm.matches ? obiettivo[i] : lerp(luceMon[i], obiettivo[i], Math.min(1, k*.8)); }
  const mu = (1-alba*.6)*(1-st*.97); S.luce({ lamp: (1-alba)*lerp(2.1, .55, giuLuci)*(1-st*.6), mon: new T.Color().setRGB(...luceMon.map(v => v*mu), T.LinearSRGBColorSpace), dawn: alba, box: st*1.25, st, exp: 1 }); S.post.u.exp.value = lerp(1.75, 1.15, alba); S.post.u.notte.value = 1-alba;
  // 3b. fuori: finestre che scrivono, titoli che spuntano
  const E = S.fuori, w = E.t, en = root.lang === 'en'; E.cu.occhio.value.copy(C.position); E.torre.visible = !dentro; E.u.parola.value = ss(.24, .40, film)*(1-ss(.50, .60, film));
  const nome = !dentro && film < .30, su = ss(.12, .27, film), Q = port ? 7.4 : 15.5;
  for (const [k, s] of [['LUCA', -1], ['RUBONI', 1]]) { const o = w[k]; o.visible = nome; if (!nome) continue; if (port) { o.position.set(17.7, s < 0 ? -63 : -71.6, -9.6); o.scale.set(Q*.86, Q, Q); } else { const u = s < 0 ? 17+3.455*Q/2 : 17+4.845*Q/2; o.position.set(-24-.48*u, s < 0 ? -37 : -55, 14-.88*u); o.scale.setScalar(Q); } o.rotation.y = 2.07; o.position.y -= su*(port ? 30 : 60); o.material.uniforms.velo.value = port ? .35 : .55; }
  for (const k of ['ILTUO', 'SITO', 'YOUR', 'SITE']) { const o = w[k], r = k === 'SITO' || k === 'SITE'; o.visible = !dentro && film > .40 && film < .9 && (en === (k === 'YOUR' || k === 'SITE')); if (!o.visible) continue; const e = r ? ss(.52, .64, film) : ss(.44, .56, film); o.rotation.y = Math.PI/2; o.scale.setScalar(port ? 2.0 : 2.9); o.position.set(lerp(1.7, 3.2, e), r ? -16.2 : -11.2, port ? 5.6 : 5.4); o.material.uniforms.velo.value = 1; }
  // 4. lastre
  const ca = $$('li', pag); let via = -1;
  prog.forEach((q, i) => {
    const o = S.lastre[q.slug]; const s = (y-q.a.t+V*.75)/V, len = q.a.h/V; const e = ss(.12, .95, s), x = ss(len-.55, len+.35, s), t = sat((s-.95)/(len-1.75)); if (s > .15) via = i; const n = t*1.7, kk = [ss(0, .33, n), ss(.33, .66, n), ss(.66, 1, n)];
    const b = S.sh.blob.value[i]; if (!o) { b.w = 0; return; } o.visible = s > .12; if (!o.visible) { b.w = 0; return; }
    q.kv = [0, 1, 2].map(j => calm.matches ? kk[j] : lerp(q.kv?.[j] ?? kk[j], kk[j], Math.min(1, k*1.5))); o.userData.k.set(...q.kv); const d = o.userData.d; if (o.userData.shot) o.userData.shot.emissiveIntensity = .42*q.kv[0]*lerp(1, 1.5, alba);
    const P = (port ? POSTIV : POSTI)[i], sc = lerp(lerp(.32, 1, e), P[3], x), lean = -.26, hy = d.h*P[3]/2*Math.cos(lean)+.004, sx = port ? .27 : (i%3-1)*.17, sy = port ? .52 : .27, arco = Math.sin(e*Math.PI)*.05;
    const wx = port ? .74 : 1; o.position.set(lerp(lerp(sx*wx, 0, e), P[0], x), lerp(lerp(sy, .30, e)+arco, hy, x)+Math.sin(x*Math.PI)*.06, lerp(lerp(-.075, .28, e), P[1], x)); o.scale.setScalar(sc);
    const giro = lerp(.62, -.42, sat((s-.6)/(len-.9)))*q.s; o.rotation.set(lerp(Math.sin(e*Math.PI)*-.35 + (my*.10-.05)*e*m, lean, x), lerp(giro*e+mx*.16*m*e, P[2], x), lerp(Math.sin(e*Math.PI)*.10*q.s, 0, x));
    const hgt = o.position.y-hy; b.set(o.position.x, o.position.z, d.w*sc*.62+hgt*.35, .78*Math.exp(-hgt*7)*ss(.12, .4, s));
  }); ca.forEach((l, i) => l.style.visibility = i <= via ? 'hidden' : '');
  // 5. il DOM segue il monitor
  const [pw, ph, sw, sh] = port ? [800, 1280, .375, .60] : [1280, 800, .60, .375], M = new T.Matrix4().set(vw/2, 0, 0, vw/2, 0, -S.H/2, 0, S.H/2, 0, 0, 1, 0, 0, 0, 0, 1).multiply(C.projectionMatrix).multiply(C.matrixWorldInverse).multiply(new T.Matrix4().makeTranslation(-sw/2, SC[1]+sh/2, SC[2])).multiply(new T.Matrix4().makeScale(sw/pw, -sh/ph, 1));
  const EM = M.elements, w0 = EM[15] || 1; schermo.style.transform = `matrix3d(${EM.map(v => +(v/w0).toPrecision(9)).join()})`; schermo.style.visibility = cam.p[2] > -.05 && cam.p[0] < 14 && y > a.film.t+(a.film.h-V)*.80 ? 'visible' : 'hidden';
  const zs = new T.Vector3(...SC).sub(C.position).dot(fw), co = Math.abs(cam.ap*(zs-S.post.u.focus.value)/zs), bl = Math.min(1, co)*S.H/2*.026*2*.45*(pw/(sw/(2*Math.tan(cam.fov*Math.PI/360)*zs)*S.H)); const bq = bl < .7 ? 0 : Math.round(bl*2)/2; const bk = bq + ',' + st.toFixed(2); if (schermo._b !== bk) { schermo._b = bk; schermo.style.filter = bq ? `blur(${bq}px) brightness(${(1-st).toFixed(2)})` : ''; }
  S.post.u.t.value = calm.matches ? 0 : now*.001 % 10; S.post.render(S.scene, C);
}
function sezioni() { // tutto cio' che e' solo CSS: testata, bande nere del film, capitoli, inchiostro
  const Y = scrollY, F = A.film, f = sat((Y-F.t)/(F.h-vh)), giorno = !root.classList.contains('piatto') && Y > A.alba.t+A.alba.h*.56; root.classList.toggle('giorno', giorno); root.classList.toggle('film', f < .97);
  root.style.setProperty('--banda', (1-ss(.86, .97, f)).toFixed(3)); root.style.setProperty('--via', (1-ss(.015, .07, f)).toFixed(3)); root.style.setProperty('--cta', (ss(A.top.t-vh*.10, A.top.t+vh*.20, Y)).toFixed(3));
  for (const p of inchiostro) { const t = sat((vh*.88-(p._a.t-Y))/(vh*.55+p._a.h)), n = calm.matches ? 1e3 : Math.round(t*p._w.length); if (n !== p._n) { p._n = n; p._w.forEach((w, i) => w.classList.toggle('si', i < n)); } }
}
const LOW = matchMedia('(pointer:coarse)').matches || innerWidth < 820 || (navigator.hardwareConcurrency || 8) < 4;
addEventListener('scroll', () => { if (S) wake(); else sezioni(); }, { passive: true }); let rw = innerWidth, rh = innerHeight; addEventListener('resize', () => { if (LOW && innerWidth === rw && Math.abs(innerHeight-rh) < 130) return; rw = innerWidth; rh = innerHeight; misura(); });
addEventListener('pointermove', e => { if (e.pointerType === 'mouse') { tx = e.clientX/innerWidth*2-1; ty = e.clientY/innerHeight*2-1; wake(); } }, { passive: true });
colore(acc); misura(); stato(0); sezioni();
const carico = $('#carico');
(async () => { try {
  await Promise.all(['600 30px Geist'].map(f => document.fonts.load(f))).catch(() => {});
  const s = await crea($('#gl'), { low: LOW, onProgress: p => carico.style.setProperty('--p', p) }); S = s; S.wake = wake; S.fuori.u.griglia.value = S.fuori.PAR[root.lang]; misura(); wake(); carico.classList.add('via'); S.carica().catch(e => console.warn(e)); window.__S = S;
  new ResizeObserver(() => { const h = document.body.scrollHeight; if (h !== S.bh) { S.bh = h; misura(); } }).observe(document.body);
  $('#gl').addEventListener('webglcontextlost', () => root.classList.add('piatto'));
} catch (e) { console.warn('WebGL non disponibile, versione statica', e); root.classList.add('piatto'); misura(); } })();

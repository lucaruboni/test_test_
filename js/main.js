import { frasi } from './codice.js';
import { crea } from './scena.js';
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const root = document.documentElement, calm = matchMedia('(prefers-reduced-motion: reduce)');
const sat = x => Math.min(1, Math.max(0, x)), ss = (a, b, x) => { x = sat((x-a)/(b-a)); return x*x*(3-2*x); }, lerp = (a, b, t) => a+(b-a)*t;
$('#anno').textContent = new Date().getFullYear();

// ---- parole: titoli che salgono parola per parola, testo che si riempie d'inchiostro
const inchiostro = $$('.inchiostro'), sale = $$('.sale');
const spezza = (p, f) => { p.innerHTML = p.textContent.trim().split(/\s+/).map((w, i) => f(w.replace(/&/g, '&amp;'), i)).join(' '); };
function parole() { inchiostro.forEach(p => { spezza(p, w => `<span>${w}</span>`); p._w = $$('span', p); p._n = -1; }); sale.forEach(p => spezza(p, (w, i) => `<span class="w"><span style="--i:${i}">${w}</span></span>`)); }
// ---- lingua
$$('[data-en]').forEach(e => e.dataset.it = e.textContent);
const etichette = () => { if (!S) return; const en = root.lang === 'en'; S.mondi.lingua(en); S.mondi.pulsante(en ? 'See the work' : 'Guarda i lavori'); };
$('#lang').onclick = () => { const l = root.lang === 'it' ? 'en' : 'it'; root.lang = l; $$('[data-en]').forEach(e => e.textContent = e.dataset[l]); $('#lang').textContent = l === 'it' ? 'EN' : 'IT'; $('#lang').setAttribute('aria-label', l === 'it' ? 'Switch to English' : 'Passa all’italiano'); parole(); etichette(); misura(); };
parole();
// ---- schede
$$('.apri').forEach(b => b.onclick = () => document.getElementById(b.dataset.dlg).showModal());
$$('dialog').forEach(d => { $('.x', d).onclick = () => d.close(); d.onclick = e => { if (e.target === d) d.close(); }; });

// ---- la voce: la frase dettata e la riga di codice che ne esce
const voce = $('#voce'), vF = $('p', voce), vC = $('code', voce), riga = $('#riga'), tinta = $('#tinta');
let acc = '#d2601f'; const lin = c => { c /= 255; return c <= .04045 ? c/12.92 : ((c+.055)/1.055)**2.4; }, rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i+2), 16)), scuro = h => { const [r, g, b] = rgb(h).map(lin); return .2126*r+.7152*g+.0722*b < .16; };
function detta(x) { // x = {f, c, n caratteri, fatto} oppure null
  const k = x ? x.f + x.n + x.fatto : ''; if (voce._k === k) return; voce._k = k; voce.classList.toggle('on', !!x); if (!x) return;
  if (voce._f !== x.f) { voce._f = x.f; vF.innerHTML = '<span></span><i></i><u></u>'; } vF.children[0].textContent = x.f.slice(0, x.n); vF.children[2].textContent = x.f.slice(x.n); vC.textContent = x.c; voce.classList.toggle('fatto', x.fatto);
}
const colore = c => { acc = c; $('#acc').value = c; root.style.setProperty('--acc', c); root.style.setProperty('--su', scuro(c) ? '#fff' : '#0b0a09'); etichette(); wake(); };
$$('input[name=acc]').forEach(i => i.onchange = () => colore(i.value)); $('#acc').oninput = e => { $$('input[name=acc]').forEach(i => i.checked = i.value === e.target.value); colore(e.target.value); };
// p 0..1 su un gruppo di frasi: scrive, preme Invio, lascia guardare. Restituisce la frase in corso e quante sono state esaudite
const POSA = 30;
function digita(f, p) {
  const L = frasi(root.lang, acc)[f], tot = L.reduce((n, l) => n+l.f.length+POSA, 0); let n = p*tot, i = 0; while (i < L.length-1 && n > L[i].f.length+POSA) { n -= L[i].f.length+POSA; i++; }
  const m = L[i].f.length, inv = m+3; return { fatte: p <= 0 ? 0 : i+(n >= inv ? 1 : 0), x: p > 0 && p < 1 ? { ...L[i], n: Math.max(0, Math.min(m, Math.floor(n))), fatto: n >= inv } : null };
}

// ---- misure
let vw, vh, port, A = {}, TAPPE = []; const prog = $$('.prog').map(e => ({ e, slug: e.dataset.slug }));
const pos = e => { const r = e.getBoundingClientRect(); return { t: r.top + scrollY, h: r.height }; };
function misura() {
  vw = innerWidth; vh = innerHeight; port = vw/vh < 1; for (const id of ['film', 'top', 'costruisci', 'prova', 'progetti', 'alba', 'sito', 'contatti']) A[id] = pos(document.getElementById(id)); prog.forEach(p => p.a = pos(p.e)); inchiostro.forEach(p => p._a = pos(p));
  // il canvas come sequenza di riprese: a = dove il bordo superiore entra nella pagina
  TAPPE = [{ n: 'film', a: -1e9 }, { n: 'pagina', a: A.top.t, netto: 1, t: A.top.t, h: A.prova.t+A.prova.h-A.top.t }, ...prog.map(p => ({ n: p.slug, a: p.a.t, ...p.a })), { n: 'fuori', a: A.alba.t, ...A.alba }];
  if (S) dimensiona(); wake();
}

// ---- regia della scena esterna e della suite: chiavi {p posizione, t bersaglio, fov, sx/sy decentramento, f fuoco, ap apertura}
const SC = [0, .35, -.0912];
function regia() {
  const K = [], a = A, V = vh, q = port ? 1.25 : 1; const add = (y, p, t, fov, o = {}) => K.push({ y, c: { sx: 0, sy: 0, ap: .12, p, t, f: t, fov: fov*q, ...o } }), film = (f, ...r) => add(a.film.t+(a.film.h-V)*f, ...r);
  // --- piano sequenza: strada -> facciata -> finestra -> dentro lo schermo (curva di Catmull-Rom, nessuna sosta)
  film(0, port ? [60, -100, -40] : [54, -100, -26], [-3, port ? -28 : -30, 5], 50, { sx: port ? 0 : -.36 }); film(.13, port ? [61, -99, -41] : [55, -96, -28.5], [-2.8, port ? -29 : -30, 4.5], port ? 50 : 49, { sx: port ? 0 : -.36 });
  film(.33, [46, -58, -44], [1, -36, 0], 44); film(.45, [40, -44, -33], [2, -30, 2], 44);
  film(.58, port ? [17, -23, 7] : [14, -22, 9.5], [2.2, -12.4, 5.8], 48); film(.71, port ? [15, -13, 6] : [11.5, -12.5, 8.5], [2.2, -8.6, 5.4], 46);
  film(.78, [11, -3.4, 5.2], [.6, -.9, 2.4], 42, { ap: .15 }); film(.84, [7.6, 1.15, 1.7], [-1.2, .30, .3], 38, { ap: .2 }); film(.90, [2.5, .74, .82], [-.7, .34, -.05], 38, { ap: .3 });
  const [w, h] = port ? [.375, .60] : [.60, .375], tg = Math.tan(14*Math.PI/180), as = vw/vh, dentro = .94*Math.min(h/(2*tg), w/(2*tg*as)); // a questa distanza il quadro sta tutto dentro lo schermo
  film(.955, [.10, SC[1]+.05, SC[2]+Math.max(dentro*2.1, .95)], SC, 28/q, { ap: .25 }); film(1, [0, SC[1], SC[2]+dentro], SC, 28/q, { ap: 0 });
  // --- finale: di nuovo fuori. Le finestre scrivono ONLINE, poi sorge il sole
  const l = a.alba, al = (f, ...r) => add(l.t+(l.h-V)*f, ...r); add(l.t-V, [9, 1.6, -1.2], [-.6, .2, .4], 38, { ap: .15 }); al(.02, [15, -1, -8], [.6, -1.5, 1], 40, { ap: .1 }); al(.34, port ? [47, -37, -43] : [40, -38, -36], [1.5, -37, 0], 44); al(.50, port ? [50, -36, -46] : [43, -36, -39], [1.4, -36, 0], 44);
  al(.80, [66, -6, -58], [-2, -14, 6], 46, { sx: port ? 0 : -.42, sy: port ? -.42 : 0, ap: 0 }); al(1, [70, 4, -60], [-3, -10, 7], 46, { sx: port ? 0 : -.42, sy: port ? -.42 : 0, ap: 0 });
  add(a.contatti.t-V, [74, 12, -52], [-3, -4, 8], 44, { sx: port ? 0 : -.42, sy: port ? -.42 : 0, ap: 0 }); add(a.contatti.t+V*.4, [78, 20, -44], [-3, 0, 8], 44, { sx: port ? 0 : -.42, sy: port ? -.42 : 0, ap: 0 }); return K;
}
const cam = { p: [0, 0, 0], t: [0, 0, 0], f: [0, 0, 0] };
function inquadra(y) { // tangenti pesate sul tempo: la macchina da presa non si ferma mai tra una chiave e l'altra
  let i = 0; while (i < K.length-2 && y > K[i+1].y) i++; const a = K[i], b = K[i+1], u = sat((y-a.y)/Math.max(b.y-a.y, 1)), taglio = (m, n) => m.y < A.top.t+9 && n.y > A.top.t+9;
  const z = K[i-1] && !taglio(K[i-1], a) ? K[i-1] : a, w = K[i+2] && !taglio(b, K[i+2]) ? K[i+2] : b, D = b.y-a.y, h = (q, r, s, v) => { const m0 = (s-q)/Math.max(b.y-z.y, 1)*D*(z === a ? .6 : 1), m1 = w === b ? (s-r)*.9 : (v-r)/Math.max(w.y-a.y, 1)*D, u2 = u*u, u3 = u2*u; return (2*u3-3*u2+1)*r + (u3-2*u2+u)*m0 + (3*u2-2*u3)*s + (u3-u2)*m1; };
  for (const k of ['p', 't', 'f']) for (let j = 0; j < 3; j++) cam[k][j] = h(z.c[k][j], a.c[k][j], b.c[k][j], w.c[k][j]); for (const k of ['fov', 'sx', 'sy', 'ap']) cam[k] = h(z.c[k], a.c[k], b.c[k], w.c[k]);
}

// ---- ciclo
let S = null, K = [], y = 0, fermo = 0, req = 0, mx = 0, my = 0, tx = 0, ty = 0, scala = 1, lento = 0, tPrima = 0, ora = 0; const v = [0, 0, 0, 0, 0], vT = [0, 0, 0, 0, 0];
const wake = () => { fermo = 0; if (!req && S) req = requestAnimationFrame(passo); };
function dimensiona() { const c = $('#gl'), h = c.clientHeight, cap = LOW ? 1.6 : 1.75, d = Math.min(devicePixelRatio, cap)*scala; S.r.setPixelRatio(1); S.r.setSize(Math.round(vw*d), Math.round(h*d), false); S.post.size(Math.round(vw*d), Math.round(h*d)); S.H = h; S.portrait(port); K = regia(); y = scrollY; }
function passo(now) {
  req = 0; const reale = now-tPrima, dt = Math.min(.05, reale/1000 || .016); tPrima = now; if (!calm.matches) ora += dt;
  const ty_ = scrollY, k = calm.matches ? 1 : 1-Math.exp(-dt*9); if (Math.abs(ty_-y) > vh*6) y = ty_; y = Math.abs(ty_-y) < .3 ? ty_ : lerp(y, ty_, k); mx = lerp(mx, tx, 1-Math.exp(-dt*4)); my = lerp(my, ty, 1-Math.exp(-dt*4));
  stato(dt); sezioni(); const coperto = y > A.sito.t && y+vh*1.02 < A.sito.t+A.sito.h; // nessun lavoro quando il canvas è coperto dalle sezioni piene
  const vivo = !coperto && scena(now); const mosso = Math.abs(ty_-y) > .2 || Math.abs(tx-mx)+Math.abs(ty-my) > .002 || v.some((x, i) => x !== vT[i]);
  if (mosso || vivo) { fermo = 0; if (reale > 40 && reale < 400) lento++; else lento = Math.max(0, lento-1); if (lento > 24 && scala > .55) { scala *= .8; lento = 0; dimensiona(); } } else fermo++;
  if (fermo < 4) req = requestAnimationFrame(passo);
}
// le richieste esaudite diventano animazioni nel tempo, non nello scroll: premi Invio e succede
function stato(dt) {
  const c = A.costruisci, pr = sat((y-c.t-vh*.05)/(c.h-vh*.65)), al = sat((y-A.alba.t-vh*.02)/((A.alba.h-vh)*.50)); let n = 0, x = null;
  if (y >= c.t && y < A.prova.t) { const d = digita('pagina', pr); x = d.x; n = pr >= 1 ? 5 : d.fatte; } else if (y >= A.prova.t) n = 5; if (y > A.alba.t) { const d = digita('sh', al); x = al < 1 ? d.x : null; }
  detta(x); for (let i = 0; i < 5; i++) { vT[i] = n > i ? 1 : 0; const d = vT[i]-v[i], g = dt/[1.1, .6, .8, 1.1, 1.9][i]; v[i] = calm.matches || Math.abs(d) <= g ? vT[i] : v[i]+Math.sign(d)*g; }
  const f = v[3]*v[3]*(3-2*v[3]); tinta.style.clipPath = f >= 1 ? 'none' : `circle(${(f*125).toFixed(2)}% at 50% 86%)`; const chiaro = v[3] > .45 && scuro(acc), dopo = y > A.progetti.t; root.style.setProperty('--pt', chiaro || dopo ? '#fff' : '#0b0a09');
}
const alt = c => { c.projectionMatrix.elements[8] = -c._sx; c.projectionMatrix.elements[9] = -c._sy; c.projectionMatrixInverse.copy(c.projectionMatrix).invert(); };
function fuori(film) { // la scena grande: torre, città, suite
  const C = S.cam, T = S.T, m = calm.matches ? 0 : 1, fin = y > A.progetti.t, dentro = !fin && film > .905; inquadra(y); const D = Math.hypot(cam.p[0]-cam.t[0], cam.p[1]-cam.t[1], cam.p[2]-cam.t[2]);
  C.position.set(cam.p[0]+mx*.006*D*m, cam.p[1]-my*.006*D*m, cam.p[2]); C.lookAt(...cam.t); C.fov = cam.fov; C.aspect = vw/S.H; C.near = dentro ? .07 : .25; C.updateProjectionMatrix(); C._sx = cam.sx; C._sy = cam.sy; alt(C); C.updateMatrixWorld();
  const fw = new T.Vector3(); C.getWorldDirection(fw); const l = A.alba, p = (y-l.t)/(l.h-vh), alba = fin ? ss(.53, .82, p) : 0;
  S.luce({ lamp: (1-alba)*2.1, mon: new T.Color().setRGB(.95, .94, .92, T.LinearSRGBColorSpace), dawn: alba, box: 0 });
  const E = S.fuori, w = E.t, en = root.lang === 'en'; E.cu.occhio.value.copy(C.position); E.torre.visible = !dentro; E.u.griglia.value = fin ? E.PAR.online : E.PAR[root.lang]; E.u.parola.value = fin ? ss(.24, .36, p)*(1-ss(.56, .72, p)) : ss(.23, .39, film)*(1-ss(.48, .58, film));
  const nome = !fin && !dentro && film < .30, su = ss(.12, .27, film), Q = port ? 7.4 : 15.5;
  for (const [k, s] of [['LUCA', -1], ['RUBONI', 1]]) { const o = w[k]; o.visible = nome; if (!nome) continue; if (port) { o.position.set(17.7, s < 0 ? -63 : -71.6, -9.6); o.scale.set(Q*.86, Q, Q); } else { const u = s < 0 ? 17+3.455*Q/2 : 17+4.845*Q/2; o.position.set(-24-.48*u, s < 0 ? -37 : -55, 14-.88*u); o.scale.setScalar(Q); } o.rotation.y = 2.07; o.position.y -= su*(port ? 30 : 60); o.material.uniforms.velo.value = port ? .35 : .55; }
  for (const k of ['ILTUO', 'SITO', 'YOUR', 'SITE']) { const o = w[k], r = k === 'SITO' || k === 'SITE'; o.visible = !fin && !dentro && film > .38 && film < .87 && (en === (k === 'YOUR' || k === 'SITE')); if (!o.visible) continue; const e = r ? ss(.50, .62, film) : ss(.42, .54, film); o.rotation.y = Math.PI/2; o.scale.setScalar(port ? 2.0 : 2.9); o.position.set(lerp(1.7, 3.2, e), r ? -16.2 : -11.2, port ? 5.6 : 5.4); o.material.uniforms.velo.value = 1; }
  return { focus: Math.max(.1, new T.Vector3(...cam.f).sub(C.position).dot(fw)), ap: cam.ap, exp: lerp(1.75, 1.15, alba), notte: 1-alba, scr: .5 };
}
function scena(now) {
  const V = vh, film = sat((y-A.film.t)/(A.film.h-V)); let i = 0; while (i < TAPPE.length-1 && y >= TAPPE[i+1].a) i++; const q = [[TAPPE[i], 0, 1]], n = TAPPE[i+1]; if (n && !n.netto && n.a < y+V) { const b = (n.a-y)/S.H; q[0][2] = b; q.push([n, b, 1]); }
  const W = S.mondi, U = S.post.u; Object.assign(W, { vw, vh: S.H, port, mx: calm.matches ? 0 : mx, my: calm.matches ? 0 : my }); const foto = [];
  S.post.render(q.map(([a, da, fi], j) => { const grande = a.n === 'film' || a.n === 'fuori', due = q.length > 1, e = sat((y-a.t+V)/V), u = sat((y-a.t-a.h+V)/V); return { scene: grande ? S.scene : W.scene, cam: grande ? S.cam : W.cam, da, a: fi, alpha: a.n === 'pagina' ? 0 : 1, prima() {
    let f; if (grande) f = fuori(film); else { f = W.prepara(a.n, { t: sat((y-a.t)/(a.h-V)), e, u, ora, v, scuro: scuro(acc) ? 1 : 0, acc }); const c = W.cam; c.near = .25; c.updateProjectionMatrix(); c._sx = W.sx; c._sy = W.sy+(due ? (j ? -(1-e)*.5 : u*.4) : 0); alt(c); }
    foto.push({ ...f, k: fi-da, w: fi }); } }; }), () => { // la lente di due mondi vicini: comanda chi occupa più quadro, con la profondità di campo che si chiude nel passaggio
    const g = foto.reduce((a, b) => b.k > a.k ? b : a), s = foto.length > 1 ? sat(Math.abs(foto[0].k-foto[1].k)*1.6) : 1, tot = foto.reduce((a, f) => a+f.k, 0), mix = c => foto.reduce((a, f) => a+f[c]*f.k, 0)/tot; U.focus.value = g.focus; U.ap.value = g.ap*s; U.exp.value = mix('exp'); U.notte.value = mix('notte'); U.t.value = calm.matches ? 0 : now*.001 % 10; const sc = g.scr || 0; U.scr.value.setRGB(sc, sc, sc);
  });
  root.style.setProperty('--riga', W.righello ? (W.righello.nome*100).toFixed(2)+'%' : '50%'); riga.classList.toggle('on', v[1] > .5 && v[4] < .3 && y > A.top.t && y < A.progetti.t-V*.3);
  return !calm.matches && q.some(([a]) => W.vivi.has(a.n));
}
function sezioni() { // tutto cio' che e' solo CSS: testata, bande nere del film, titoli, inchiostro
  const Y = scrollY, F = A.film, f = sat((Y-F.t)/(F.h-vh)), piatto = root.classList.contains('piatto'), l = A.alba, sotto = Y+28;
  let chiaro = !piatto && sotto > A.top.t+20 && sotto < A.progetti.t && !(v[3] > .45 && scuro(acc)); for (const p of prog) { if (sotto >= p.a.t && sotto < p.a.t+p.a.h) chiaro = !piatto && p.e.classList.contains('chiaro'); p.e.classList.toggle('vivo', piatto || (Y > p.a.t-vh*.42 && Y < p.a.t+p.a.h-vh*.72)); } if (Y > l.t+(l.h-vh)*.62) chiaro = !piatto || (sotto > A.sito.t && sotto < A.sito.t+A.sito.h);
  root.classList.toggle('giorno', chiaro); root.classList.toggle('barra', piatto || (sotto > A.sito.t && sotto < A.sito.t+A.sito.h)); root.classList.toggle('film', f < .97); root.style.setProperty('--banda', (1-ss(.84, .95, f)).toFixed(3)); root.style.setProperty('--via', (1-ss(.015, .07, f)).toFixed(3));
  $('#top').classList.toggle('vivo', piatto || (Y > A.top.t-vh*.06 && Y < A.top.t+A.top.h-vh*.75)); $('#prova').classList.toggle('vivo', piatto || (Y > A.prova.t-vh*.4 && Y < A.prova.t+A.prova.h-vh*.94)); l.e ||= $('#alba'); l.e.classList.toggle('vivo', piatto || Y > l.t+(l.h-vh)*.74); $('#contatti').classList.toggle('vivo', piatto || Y > A.contatti.t-vh*.5);
  for (const p of inchiostro) { const t = sat((vh*.88-(p._a.t-Y))/(vh*.55+p._a.h)), n = calm.matches ? 1e3 : Math.round(t*p._w.length); if (n !== p._n) { p._n = n; p._w.forEach((w, i) => w.classList.toggle('si', i < n)); } }
}
const LOW = matchMedia('(pointer:coarse)').matches || innerWidth < 820 || (navigator.hardwareConcurrency || 8) < 4;
addEventListener('scroll', () => { if (S) wake(); else sezioni(); }, { passive: true }); let rw = innerWidth, rh = innerHeight; addEventListener('resize', () => { if (LOW && innerWidth === rw && Math.abs(innerHeight-rh) < 130) return; rw = innerWidth; rh = innerHeight; misura(); });
addEventListener('pointermove', e => { if (e.pointerType === 'mouse') { tx = e.clientX/innerWidth*2-1; ty = e.clientY/innerHeight*2-1; wake(); } }, { passive: true });
colore(acc); misura(); sezioni();
const carico = $('#carico');
(async () => { try {
  await Promise.all(['600 30px Geist', '500 30px Geist'].map(f => document.fonts.load(f))).catch(() => {});
  const s = await crea($('#gl'), { low: LOW, onProgress: p => carico.style.setProperty('--p', p) }); S = s; S.wake = wake; etichette(); misura(); wake(); carico.classList.add('via'); S.carica().catch(e => console.warn(e)); window.__S = S;
  new ResizeObserver(() => { const h = document.body.scrollHeight; if (h !== S.bh) { S.bh = h; misura(); } }).observe(document.body);
  $('#gl').addEventListener('webglcontextlost', () => root.classList.add('piatto'));
} catch (e) { console.warn('WebGL non disponibile, versione statica', e); root.classList.add('piatto'); misura(); sezioni(); } })();

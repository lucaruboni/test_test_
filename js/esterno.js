// Fuori: il grattacielo ricostruito dalla foto, la città nella nebbia, i titoli di testa in 3D.
// La suite (scena.js) sta all'origine, nell'angolo della torre: +X e -Z sono le due facciate, la strada è 118 m più sotto.
import * as T from '../vendor/three.module.min.js';
const TOP = 48, GIU = -118, X1 = 2.25, X0 = -21.75, Z0 = -1.5, Z1 = 22.5;
const COMUNE = `uniform float alba, tempo; uniform vec3 occhio, sol;
  float h1(vec2 p){ p = fract(p*vec2(.1031,.1130)+.071); p += dot(p, p.yx+33.33); return fract((p.x+p.y)*p.y*7.31); }
  vec3 cielo(vec3 d, float disco){ float y = d.y; vec3 n = mix(vec3(.030,.036,.036), vec3(.098,.106,.099), smoothstep(-.1,.7,y)); n = mix(n, vec3(.050,.036,.024), smoothstep(.02,-.5,y));
    float s = max(dot(d, sol), 0.); vec3 g = mix(vec3(1.05,.52,.27), vec3(.26,.42,.74), smoothstep(-.02,.50,y)); g = mix(g, vec3(.62,.50,.48), smoothstep(.0,-.4,y)); g += vec3(1.5,.70,.25)*(pow(s,5.)*.7+pow(s,60.)*.35) + disco*vec3(8.,4.6,2.2)*smoothstep(.9992,.9997,s);
    return mix(n, g, alba); }
  vec3 cielo(vec3 d){ return cielo(d, 1.); }
  vec3 nebbia(vec3 c, vec3 P){ vec3 d = P-occhio; float r = length(d); d /= r; float alto = smoothstep(4., 46., P.y); float a = 1.-exp(-r*mix(.0034,.0022,alba)); a = max(a, alto*sqrt(alto)*smoothstep(12.,70.,r)*mix(.985,.6,alba)); a = max(a, smoothstep(-62.,-120.,P.y)*.85*(1.-alba*.4));
    vec3 f = cielo(vec3(d.x, d.y*.55+alto*.35, d.z), 0.); return mix(c, f, clamp(a, 0., 1.)); }`;
export async function esterno({ scene, tex, glb, sh }) {
  const luci = await tex('assets/tex/luci.webp', { srgb: true, flip: true }); luci.wrapS = luci.wrapT = T.ClampToEdgeWrapping;
  const cu = { alba: { value: 0 }, tempo: { value: 0 }, occhio: { value: new T.Vector3() }, sol: { value: new T.Vector3(-.80, .085, .47).normalize() } }, u = { ...cu, luci: { value: luci }, parola: { value: 0 }, griglia: { value: null }, vita: { value: 1 } };
  // "PRESENTA" acceso con le finestre: 32 colonne che girano attorno allo spigolo, 5 piani
  const F = { P: '75744', A: '75755', R: '75765', E: '74647', S: '74717', N: '75555', T: '72222', O: '75557', L: '44447', I: '72227' };
  const scritta = w => { const d = new Uint8Array(32*5*4); [...w].forEach((c, i) => { for (let r = 0; r < 5; r++) for (let b = 0; b < 3; b++) if (F[c] && +F[c][r] >> (2-b) & 1) { const j = ((4-r)*32 + i*4+b + (i > 3 ? 1 : 0))*4; d[j] = 255; } }); const t = new T.DataTexture(d, 32, 5); t.needsUpdate = true; return t; };
  const PAR = { it: scritta('PRESENTA'), en: scritta('PRESENTS'), online: scritta(' ONLINE ') }; u.griglia.value = PAR.it;
  const facciata = new T.ShaderMaterial({ uniforms: u, vertexShader: `varying vec3 P, N; varying float id; void main(){ mat4 m = modelMatrix;
      #ifdef USE_INSTANCING
      m = m*instanceMatrix; id = float(gl_InstanceID)+1.;
      #else
      id = 0.;
      #endif
      vec4 w = m*vec4(position,1.); P = w.xyz; N = normal; gl_Position = projectionMatrix*viewMatrix*w; }`,
    fragmentShader: `${COMUNE} varying vec3 P, N; varying float id; uniform sampler2D luci, griglia; uniform float parola, vita;
      void main(){ vec3 V = normalize(P-occhio); if(N.y > .5){ gl_FragColor = vec4(nebbia(vec3(.012), P), 1.); return; }
        bool px = abs(N.x) > .5; bool torre = id < .5; float r = length(P-occhio);
        // coordinate di facciata: u verso destra guardando da fuori, v verso l'alto, moduli 1,5 x 3,5 m
        float U = px ? (N.x > 0. ? ${Z1.toFixed(2)}-P.z : P.z-${Z1.toFixed(2)}) : (N.z < 0. ? ${X1.toFixed(2)}-P.x : P.x-${X1.toFixed(2)}); vec2 q = vec2(U/1.5, (P.y+.75)/3.5), c = floor(q), f = q-c, m = f*vec2(1.5,3.5); vec2 fw = fwidth(q);
        if(torre && c.y == 0. && m.y < 2.7 && ((N.x > .5 && c.x >= 13.) || (N.z < -.5 && c.x < 4.))) discard;   // qui c'e' la suite vera
        float se = id*17.3+(px?3.1:9.7)*(N.x+N.z+2.); float h = h1(c+se), h2 = h1(c*1.7+se+5.), hp = h1(vec2(c.y, se)), aa = 1.-smoothstep(.25,.9,max(fw.x,fw.y));
        // chi e' ancora al lavoro: a gruppi per piano, come nella foto
        float gr = h1(vec2(floor(c.x/3.+hp*7.), c.y)+se); float on = step(torre ? .80 : .72, gr)*step(.22, h); vec3 lc = mix(vec3(1.,.50,.20), vec3(1.,.74,.48), h2)*(.35+.65*h1(c+se+2.)); vec3 foto = vec3(0.); float haf = 0.;
        if(torre && N.x > .5 && c.x >= 0. && c.x < 16.){ float riga = 11.-c.y; if(riga >= 0. && riga < 17.){ haf = 1.; vec2 t = vec2(q.x/16., 1.-(riga+1.-f.y)/17.); foto = textureGrad(luci, t, dFdx(q)/vec2(16.,17.), dFdy(q)/vec2(16.,17.)).rgb*1.6; vec3 md = textureLod(luci, vec2((c.x+.5)/16., 1.-(riga+.62)/17.), 5.3).rgb; on = smoothstep(.02,.10,md.r); lc = md/max(md.r,.02)*min(1.,md.r*2.2); } }
        float pz = 0., pa = 0.; if(torre && parola > 0. && (N.x > .5 || N.z < -.5)){ float col = N.x > .5 ? c.x : c.x+16., rr = c.y+13.; pz = smoothstep(0.,.25,parola); if(rr >= 0. && rr < 5. && col < 32.){ pa = texture2D(griglia, (vec2(col,rr)+.5)/vec2(32.,5.)).r; pa *= step(h*.8+.1, parola); } }
        lc = mix(lc, dot(lc, vec3(.4,.45,.15))*vec3(1.5,.92,.46), .55); float calma = mix(1., .12, pz);
        // vetro: ogni lastra e' montata un filo storta, quindi riflette un pezzo di cielo diverso
        vec3 n = normalize(N + (vec3(h1(c+se+11.),h1(c+se+23.),h1(c+se+37.))-.5)*.035*aa); vec3 R = reflect(V, n); float fr = .05+.95*pow(1.-max(dot(-V,N),0.),5.); vec3 vetro = cielo(R)*(fr*1.1+.05)+vec3(.0035,.005,.0055);
        // interior mapping: dentro ogni finestra c'e' una stanza con pareti, soffitto e neon, calcolata senza geometria
        vec3 d = vec3(0., V.y, px ? abs(V.x) : abs(V.z)); if(px) d.x = N.x > 0. ? -V.z : V.z; else d.x = N.z < 0. ? -V.x : V.x;
        float rw = 4.5, ru = mod(U+hp*9., rw), dp = 5.5; vec3 o = vec3(ru, m.y, 0.); vec3 s = vec3(d.x > 0. ? (rw-o.x)/max(d.x,1e-4) : -o.x/min(d.x,-1e-4), d.y > 0. ? (2.7-o.y)/max(d.y,1e-4) : -o.y/min(d.y,-1e-4), dp/max(d.z,1e-3)); float tt = min(s.x,min(s.y,s.z)); vec3 hit = o+d*tt;
        vec3 st = vec3(.34); if(tt == s.y){ st = d.y > 0. ? vec3(.40) + 5.*smoothstep(.12,.05,abs(mod(hit.x,1.5)-.75))*step(.2,fract(hit.z*.36+h2))*step(hit.z,5.) : vec3(.07); } else if(tt == s.z) st = vec3(.46)*(.7+.3*step(.9,hit.y)); st *= exp(-hit.z*.10);
        float tenda = h2 > .62 ? step(2.7-(h2-.62)*4.5, m.y) : 0.; st = mix(st, vec3(.55), tenda*.8); st = min(st, vec3(3.));
        vec3 dentro = st*lc*1.15; dentro = mix(dentro, foto, haf*smoothstep(18.,52.,r)); if(haf < .5 || r < 30.) dentro *= on;
        vec3 word = (st*.7+.55)*vec3(1.,.80,.56)*1.9; dentro = mix(dentro*calma, word, pa); dentro *= mix(1., .12, alba)*vita;
        // montanti e marcapiani, in rilievo finto: bordo in luce, bordo in ombra
        float lx = min(m.x, 1.5-m.x), wx = .035+fw.x*.6, mx = 1.-smoothstep(wx-fw.x*1.1, wx+fw.x*1.1, lx); float band = smoothstep(2.7-fw.y*3., 2.7+fw.y*3., m.y); float ly = min(abs(m.y-2.72), min(m.y, 3.5-m.y)); float my = 1.-smoothstep(.03, .03+fw.y*4.5+.015, ly);
        float g = max(mx*mix(.55,1.,aa), my*mix(.4,1.,aa)); vec3 metallo = mix(vec3(.0022,.0025,.0028), cielo(N)*.05, .5) + cielo(vec3(N.x,.4,N.z))*.10*smoothstep(.02,.0,abs(m.x-.03))*aa;
        vec3 fascia = cielo(R)*(fr*.8+.035)+.002; vec3 k = mix(vetro+dentro*(1.-fr), fascia, band); k = mix(k, metallo, g*(1.-pa*.55)); k = mix(k, vec3(1.,.80,.56)*1.25, pa*band*(1.-g*.5));
        gl_FragColor = vec4(nebbia(k, P), 1.); }` });
  const G = new T.Group(); scene.add(G); const add = (g, m) => { const o = new T.Mesh(g, m); o.frustumCulled = false; G.add(o); return o; };
  const bx = new T.BoxGeometry(X1-X0, TOP-GIU, Z1-Z0); bx.translate((X0+X1)/2, (TOP+GIU)/2, (Z0+Z1)/2); const torre = add(bx, facciata);
  // citta': palazzi istanziati, stesso vetro, semi diversi
  const NP = 150, ist = new T.InstancedMesh(new T.BoxGeometry(1, 1, 1), facciata, NP), M4 = new T.Matrix4(); let sd = 7; const rnd = () => (sd = (sd*16807)%2147483647)/2147483647;
  for (let i = 0, n = 0; n < NP && i < 4000; i++) { const a = rnd()*Math.PI*2, d = 62+Math.pow(rnd(), .8)*420, x = Math.cos(a)*d-9, z = Math.sin(a)*d+10; if (x > 0 && z < 40 && x-z < 190 && x < 150 && z > -150) continue; { const u = Math.min(100, Math.max(0, (x+24)*-.48+(z-14)*-.88)), dx = x+24+.48*u, dz = z-14+.88*u; if (dx*dx+dz*dz < 2600) continue; } // spazio libero attorno al nome
    const w = 9*Math.ceil(1+rnd()*2.4), e = 9*Math.ceil(1+rnd()*2.4), h = 24+Math.pow(rnd(), 1.7)*132; M4.makeScale(w, h, e).setPosition(Math.round(x/1.5)*1.5+.75, GIU+h/2, Math.round(z/1.5)*1.5); ist.setMatrixAt(n++, M4); }
  ist.frustumCulled = false; G.add(ist);
  const volta = add(new T.SphereGeometry(800, 32, 20), new T.ShaderMaterial({ uniforms: cu, side: T.BackSide, depthWrite: false, vertexShader: 'varying vec3 P; void main(){ P = position; gl_Position = projectionMatrix*viewMatrix*vec4(position+cameraPosition, 1.); }', fragmentShader: COMUNE + ' varying vec3 P; void main(){ gl_FragColor = vec4(cielo(normalize(P)), 1.); }' })); volta.renderOrder = -1;
  // titoli di testa
  const tm = () => new T.ShaderMaterial({ uniforms: { ...cu, acceso: { value: 1 }, velo: { value: 1 } }, vertexShader: 'varying vec3 P, N; void main(){ vec4 w = modelMatrix*vec4(position,1.); P = w.xyz; N = mat3(modelMatrix)*normal; gl_Position = projectionMatrix*viewMatrix*w; }',
    fragmentShader: `${COMUNE} varying vec3 P, N; uniform float acceso, velo; void main(){ vec3 n = normalize(N), V = normalize(P-occhio); float f = pow(1.-abs(dot(n,V)),3.); vec3 k = vec3(.80,.78,.74)*(.10+.55*max(dot(n, normalize(vec3(.7,.35,-.5))),0.)+.10*max(n.y,0.)) + vec3(1.,.52,.22)*.22*max(-n.y,0.) + cielo(reflect(V,n))*(.3+f); k += vec3(1.,.95,.88)*acceso*.55*smoothstep(.5,1.,abs(dot(n,V))); gl_FragColor = vec4(mix(k, nebbia(k, P), velo), 1.); }` });
  const g = {}; glb.scene.traverse(o => { if (o.isMesh) g[o.name.slice(2)] = o.geometry; });
  const par = n => { const o = add(g[n], tm()); o.visible = false; return o; }; const t = {}; for (const n of ['LUCA', 'RUBONI', 'ILTUO', 'SITO', 'YOUR', 'SITE']) t[n] = par(n);
  return { G, u, cu, PAR, t, torre, ist };
}

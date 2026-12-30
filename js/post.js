// Post-produzione in lineare HDR: profondità di campo → bloom → AgX → vignettatura, aberrazione, grana.
// L'alpha resta intatta: dove il canvas è trasparente si vede il vero DOM dello schermo.
import * as T from '../vendor/three.module.min.js';
const vs = `varying vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy, 0., 1.); }`;
const pass = (fs, u, defines = {}) => new T.ShaderMaterial({ vertexShader: vs, fragmentShader: 'varying vec2 v;\n' + fs, uniforms: u, defines, depthTest: false, depthWrite: false, blending: T.NoBlending });
const U = value => ({ value });
export class Post {
  constructor(r, low) {
    this.r = r; this.low = low; this.cam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    this.q = new T.Mesh(new T.PlaneGeometry(2, 2)); this.q.frustumCulled = false; this.s = new T.Scene(); this.s.add(this.q);
    const rt = (o = {}) => new T.WebGLRenderTarget(4, 4, { type: T.HalfFloatType, depthBuffer: false, ...o });
    this.main = rt({ depthBuffer: true, samples: 4, depthTexture: new T.DepthTexture(4, 4, T.UnsignedIntType) });
    this.half = rt({ minFilter: T.NearestFilter, magFilter: T.NearestFilter }); this.dof = rt(); this.mips = Array.from({ length: low ? 4 : 5 }, () => rt());
    this.u = { focus: U(1), ap: U(0), near: U(.03), far: U(12), px: U(new T.Vector2()), scr: U(new T.Color()), exp: U(1), bloom: U(.07), t: U(0), max: U(14), notte: U(1) };
    const u = this.u, C = `uniform float focus, ap, near, far; float coc(float d){ float z = near*far/(far-d*(far-near)); return clamp(ap*(z-focus)/max(z,.02), -1., 1.); }`;
    this.pHalf = pass(`uniform sampler2D c, d; uniform vec2 px; ${C}
      // sul bordo il MSAA mescola il riflesso del soggetto a un pixel con la profondità dello sfondo: il colore si prende dal vicino più lontano
      vec2 pulito(vec2 p){ float a = coc(texture2D(d, p).r), lo = a, hi = a-.05; vec2 b = p; for(int i=0;i<4;i++){ vec2 q = p+(vec2(i&1, i>>1)*2.-1.)*2.*px; float k = coc(texture2D(d, q).r); lo = min(lo, k); if(k > hi){ hi = k; b = q; } } return lo < a-.06 ? b : p; }
      void main(){ vec3 s = vec3(0.); float n = 0., a = coc(texture2D(d, v-.25*px).r); for(int i=0;i<4;i++){ vec2 o = (vec2(i&1, i>>1)-.5)*px; float w = abs(coc(texture2D(d, v+o).r)-a) < .06 ? 1. : .001; s += min(texture2D(c, pulito(v+o)).rgb, vec3(24.))*w; n += w; } gl_FragColor = vec4(s/n, a); }`,
      { c: U(this.main.texture), d: U(this.main.depthTexture), px: u.px, focus: u.focus, ap: u.ap, near: u.near, far: u.far });
    this.pDof = pass(`uniform sampler2D c; uniform vec2 hp; uniform float mx;
      void main(){ vec4 c0 = texture2D(c, v); vec3 s = c0.rgb; float w = 1., best = abs(c0.a);
        float a0 = fract(52.9829189*fract(dot(gl_FragCoord.xy, vec2(.06711056,.00583715))))*6.2831;
        for(int i=0;i<TAPS;i++){ float r = sqrt((float(i)+.5)/float(TAPS)); float a = float(i)*2.39996323 + a0;
          vec4 t = texture2D(c, v + vec2(cos(a), sin(a))*r*mx*hp); float k = abs(t.a);
          if(t.a > 0.) k = min(k, max(abs(c0.a), .0)*1.6 + (c0.a < 0. ? 1. : 0.)); // lo sfondo sfocato non sbava sul soggetto a fuoco
          float q = smoothstep(r-.12, r+.05, k); if(c0.a > .08) q *= t.a >= 0. ? smoothstep(.6, .8, t.a/c0.a) : smoothstep(.24, .45, -t.a); s += t.rgb*q; w += q; best = max(best, k*q*(t.a<0.?1.:0.)); }
        gl_FragColor = vec4(s/w, best); }`, { c: U(this.half.texture), hp: U(new T.Vector2()), mx: u.max }, { TAPS: low ? 18 : 42 });
    this.pDown = pass(`uniform sampler2D c, m; uniform vec3 scr; uniform vec2 px; uniform float first; vec3 g(vec2 o){ vec3 k = texture2D(c, v+o*px).rgb; if(first > .5) k += (1.-texture2D(m, v+o*px).a)*scr; return first > .5 ? k*smoothstep(.25, 1.6, max(k.r, max(k.g, k.b))) : k; }
      void main(){ vec3 s = g(vec2(0.))*4.; s += g(vec2(1.,1.))+g(vec2(-1.,1.))+g(vec2(1.,-1.))+g(vec2(-1.,-1.)); s += .5*(g(vec2(2.,0.))+g(vec2(-2.,0.))+g(vec2(0.,2.))+g(vec2(0.,-2.))); gl_FragColor = vec4(s/10., 1.); }`, { c: U(null), m: U(this.main.texture), scr: u.scr, px: U(new T.Vector2()), first: U(0) });
    this.pUp = pass(`uniform sampler2D c; uniform vec2 px; void main(){ vec3 s = texture2D(c,v).rgb*4.; for(int i=0;i<4;i++){ vec2 o = vec2(i&1, i>>1)*2.-1.; s += texture2D(c, v+o*px).rgb*2.; s += texture2D(c, v+vec2(o.x,0.)*px*(i<2?1.5:0.)+vec2(0.,o.y)*px*(i<2?0.:1.5)).rgb; } gl_FragColor = vec4(s/16., 1.); }`, { c: U(null), px: U(new T.Vector2()) });
    this.pUp.blending = T.AdditiveBlending; this.pUp.transparent = true;
    this.pOut = pass(`uniform sampler2D c, dofT, bl, hf; uniform float exp_, bloom, t, mx, notte; uniform vec2 px;
      vec3 agxC(vec3 x){ vec3 a = x*x, b = a*a; return 15.5*b*a - 40.14*b*x + 31.96*b - 6.868*a*x + .4298*a + .1191*x - .00232; }
      vec3 agx(vec3 k){ const mat3 S = mat3(.6274,.0691,.0164,.3293,.9195,.0880,.0433,.0113,.8956), Si = mat3(1.6605,-.1246,-.0182,-.5876,1.1329,-.1006,-.0728,-.0083,1.1187);
        const mat3 I = mat3(.856627153315983,.137318972929847,.11189821299995,.0951212405381588,.761241990602591,.0767994186031903,.0482516061458583,.101439036467562,.811302368396859);
        const mat3 O = mat3(1.1271005818144368,-.1413297634984383,-.14132976349843826,-.11060664309660323,1.157823702216272,-.11060664309660294,-.016493938717834573,-.016493938717834257,1.2519364065950405);
        k = I*(S*k); k = clamp((log2(max(k, 1e-10))+12.47393)/16.5, 0., 1.); k = agxC(k); float l = dot(k, vec3(.2126,.7152,.0722)); k = pow(max(k, 0.), vec3(1.18)); k = l + 1.28*(k-l); return clamp(Si*pow(max(O*k, 0.), vec3(2.2)), 0., 1.); }
      float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233)))*43758.5453); }
      void main(){ vec2 e = v-.5; vec2 ca = e*dot(e,e)*.006; vec4 m = texture2D(c, v); vec3 k = vec3(texture2D(c, v+ca).r, m.g, texture2D(c, v-ca).b); if(m.a < .99) k = m.rgb;
        vec4 b = texture2D(dofT, v); float q = smoothstep(.07, .30, b.a), A = m.a; k = mix(k, b.rgb, q);
        if(q > 0.){ float s = 0., n = 0., a0 = h(gl_FragCoord.xy)*6.28; for(int i=0;i<18;i++){ float r = sqrt((float(i)+.5)/18.), a = float(i)*2.39996+a0; vec2 p = v+vec2(cos(a),sin(a))*r*b.a*mx*2.*px; float w = step(b.a*.7, abs(texture2D(hf, p).a))+.001; s += texture2D(c, p).a*w; n += w; } A = mix(A, s/n, q); }
        float un = smoothstep(.02, .25, A); k *= mix(1., 1./max(A,.02), un); k += texture2D(bl, v).rgb*bloom*mix(.3, 1., A);
         k *= exp_*mix(1., 1.-1.15*dot(e,e), A); k = agx(k);
        float lg = dot(k, vec3(.3,.6,.1)); k = mix(k, mix(k*vec3(.86,1.02,1.05), k*vec3(1.05,1.,.93), smoothstep(.02,.45,lg)), notte); // color grading: ombre verso il petrolio, luci verso l'ambra
        k = mix(k*12.92, 1.055*pow(k, vec3(.41666))-.055, step(.0031308, k));
        float l = dot(k, vec3(.3,.6,.1)); k += (h(gl_FragCoord.xy + fract(t)*311.)-.5)*(.030*(1.-l)+.008); k *= mix(1., A, un); gl_FragColor = vec4(max(k, 0.), A); }`,
      { c: U(this.main.texture), dofT: U(this.dof.texture), bl: U(this.mips[0].texture), hf: U(this.half.texture), mx: u.max, exp_: u.exp, bloom: u.bloom, t: u.t, px: u.px, notte: u.notte });
  }
  size(w, h) {
    this.main.setSize(w, h); this.u.px.value.set(1/w, 1/h); let a = w >> 1, b = h >> 1; this.half.setSize(a, b); this.dof.setSize(a, b); this.pDof.uniforms.hp.value.set(1/a, 1/b);
    this.u.max.value = h/2*.026; for (const m of this.mips) { a = Math.max(a >> 1, 2); b = Math.max(b >> 1, 2); m.setSize(a, b); }
  }
  go(m, target) { this.q.material = m; this.r.setRenderTarget(target); this.r.render(this.s, this.cam); }
  // riprese = [{scene, cam, da, a, alpha, prima()}]: da/a sono frazioni verticali del quadro (0 = alto). Due mondi condividono fotogramma, profondità e lente
  render(riprese, foto) {
    const r = this.r, u = this.u, m = this.main, W = m.width, H = m.height;
    for (const q of riprese) { q.prima(); u.near.value = q.cam.near; u.far.value = q.cam.far; const y0 = Math.round((1-q.a)*H), y1 = Math.round((1-q.da)*H); m.scissor.set(0, y0, W, Math.max(1, y1-y0)); m.scissorTest = riprese.length > 1; r.setClearColor(0x000000, q.alpha); r.autoClear = true; r.setRenderTarget(m); r.render(q.scene, q.cam); }
    foto(); r.autoClear = false;
    this.go(this.pHalf, this.half); this.go(this.pDof, this.dof);
    let src = this.dof; const d = this.pDown.uniforms;
    this.mips.forEach((m, i) => { d.c.value = src.texture; d.px.value.set(1/src.width, 1/src.height); d.first.value = i ? 0 : 1; this.go(this.pDown, m); src = m; });
    for (let i = this.mips.length-1; i > 0; i--) { const s = this.mips[i]; this.pUp.uniforms.c.value = s.texture; this.pUp.uniforms.px.value.set(1/s.width, 1/s.height); this.go(this.pUp, this.mips[i-1]); }
    this.go(this.pOut, null);
  }
}

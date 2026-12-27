// Le bâtiment BESI en acier, démonté puis remonté pièce par pièce : au fil du défilement sur ordinateur, en scènes courtes sur téléphone.
// Rien à changer ici pour les textes, le téléphone ou les photos : voir index.html et config.js.
(() => {
const T = window.THREE;                                         // vendor/three.js

/* ------------------------------------------------------------------ outils */
const V = (x, y, z) => new T.Vector3(x, y, z);
const borne = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const mix = (a, b, t) => a + (b - a) * t;
const part = (t, a, b) => borne((t - a) / (b - a));
const doux = t => t * t * t * (t * (t * 6 - 15) + 10);          // démarrage et arrêt progressifs (caméra)
const pose = t => 1 - Math.pow(1 - t, 3);                       // arrivée franche puis nette, sans rebond : de l'acier
const DEG = Math.PI / 180;

// Valeur d'une piste [[p, valeur], …] à la position p du film
function piste(cles, p) {
  if (p <= cles[0][0]) return cles[0][1];
  for (let i = 1; i < cles.length; i++) if (p <= cles[i][0]) {
    const [a, va] = cles[i - 1], [b, vb] = cles[i];
    return mix(va, vb, (p - a) / (b - a));
  }
  return cles[cles.length - 1][1];
}

/* ------------------------------------------------------------------ géométries */
class Tampon {
  constructor() { this.p = []; this.n = []; this.i = []; }
  quad(a, b, c, d) {
    const k = this.p.length / 3, u = b.clone().sub(a), w = d.clone().sub(a), n = u.cross(w).normalize();
    for (const s of [a, b, c, d]) { this.p.push(s.x, s.y, s.z); this.n.push(n.x, n.y, n.z); }
    this.i.push(k, k + 1, k + 2, k, k + 2, k + 3);
  }
  fin() {
    const g = new T.BufferGeometry();
    g.setAttribute('position', new T.BufferAttribute(new Float32Array(this.p), 3));
    g.setAttribute('normal', new T.BufferAttribute(new Float32Array(this.n), 3));
    g.setIndex(this.i);
    return g;
  }
}
// Profil 2D [x, z] tiré sur la longueur (axe y). lisse : les plis sont arrondis à la lumière.
function profil(pts, l, haut, lisse = 0) {
  const t = new Tampon(), h = haut || (() => l), N = [];
  const nor = (a, b) => { const x = -(b[1] - a[1]), z = b[0] - a[0], d = Math.hypot(x, z) || 1; return [x / d, z / d]; };
  for (let i = 0; i < pts.length; i++) {
    const a = nor(pts[Math.max(0, i - 1)], pts[Math.max(1, i)]), b = nor(pts[Math.min(pts.length - 2, i)], pts[Math.min(pts.length - 1, i + 1)]), x = a[0] + b[0], z = a[1] + b[1], d = Math.hypot(x, z) || 1;
    N.push([x / d, z / d]);
  }
  for (let i = 1; i < pts.length; i++) {
    const [x0, z0] = pts[i - 1], [x1, z1] = pts[i];
    if (Math.abs(x1 - x0) + Math.abs(z1 - z0) < 1e-5) continue;
    t.quad(V(x0, 0, z0), V(x1, 0, z1), V(x1, h(x1), z1), V(x0, h(x0), z0));
    if (lisse) { const k = t.n.length - 12, f = nor(pts[i - 1], pts[i]), m = (n) => { const x = mix(f[0], n[0], lisse), z = mix(f[1], n[1], lisse), d = Math.hypot(x, z); return [x / d, z / d]; }, A = m(N[i - 1]), B = m(N[i]);
      [A, B, B, A].forEach((n, j) => { t.n[k + j * 3] = n[0]; t.n[k + j * 3 + 1] = 0; t.n[k + j * 3 + 2] = n[1]; }); }
  }
  return t.fin();
}
// Tôle nervurée (bardage trapézoïdal, bac acier)
function nervures(w, n, h, plat = .5, flanc = .1) {
  const pts = [[-w / 2, 0]], pas = w / n;
  for (let i = 0; i < n; i++) {
    const c = -w / 2 + (i + .5) * pas, a = pas * (1 - plat) / 2 - pas * flanc;
    pts.push([c - a - pas * flanc, 0], [c - a, h], [c + a, h], [c + a + pas * flanc, 0]);
  }
  pts.push([w / 2, 0]);
  return pts;
}
const tole = (w, l, n, h, plat, flanc, haut) => profil(nervures(w, n, h, plat, flanc), l, haut, .75);
// Joint debout : tôle plate, un pli vertical fin de chaque côté
const joint = (w, l) => profil([[-w / 2, 0], [-w / 2 + .012, .055], [-w / 2 + .03, .055], [-w / 2 + .042, 0], [-w / 2 + .16, 0], [w / 2 - .12, 0], [w / 2, 0]], l, null, .5);
// Lame ou cassette : face avant plane, chanfreins qui dessinent le joint creux
function cassette(w, h, d, b) {
  const t = new Tampon(), x = w / 2, X = x - b;
  t.quad(V(-X, b, d), V(X, b, d), V(X, h - b, d), V(-X, h - b, d));
  t.quad(V(-x, 0, d - b), V(x, 0, d - b), V(X, b, d), V(-X, b, d));
  t.quad(V(-X, h - b, d), V(X, h - b, d), V(x, h, d - b), V(-x, h, d - b));
  t.quad(V(-x, 0, d - b), V(-X, b, d), V(-X, h - b, d), V(-x, h, d - b));
  t.quad(V(X, b, d), V(x, 0, d - b), V(x, h, d - b), V(X, h - b, d));
  t.quad(V(-x, 0, 0), V(x, 0, 0), V(x, 0, d - b), V(-x, 0, d - b));
  t.quad(V(-x, h, d - b), V(x, h, d - b), V(x, h, 0), V(-x, h, 0));
  t.quad(V(-x, 0, 0), V(-x, 0, d - b), V(-x, h, d - b), V(-x, h, 0));
  t.quad(V(x, 0, d - b), V(x, 0, 0), V(x, h, 0), V(x, h, d - b));
  t.quad(V(x, 0, 0), V(-x, 0, 0), V(-x, h, 0), V(x, h, 0));
  return t.fin();
}
// Poutrelle en I, longueur 1 selon y
function poutrelle(h = .3, l = .22, a = .03, m = .02) {
  const H = h / 2, L = l / 2, M = m / 2;
  return profil([[-L, H], [L, H], [L, H - a], [M, H - a], [M, -H + a], [L, -H + a], [L, -H], [-L, -H], [-L, -H + a], [-M, -H + a], [-M, H - a], [-L, H - a], [-L, H]], 1);
}
const boite = (w, h, d) => new T.BoxGeometry(w, h, d);

/* Orientation d'une tôle : x = largeur, y = longueur, z = face visible */
const repere = (y, z) => { const Y = y.clone().normalize(), Z = z.clone().normalize(), X = Y.clone().cross(Z); return new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(X, Y, Z)); };
const HAUT = V(0, 1, 0);
const FACE = { sud: repere(HAUT, V(0, 0, 1)), est: repere(HAUT, V(1, 0, 0)), ouest: repere(HAUT, V(-1, 0, 0)), nord: repere(HAUT, V(0, 0, -1)) };

/* ------------------------------------------------------------------ cotes du bâtiment (m) */
const A = { x0: 0, x1: 9, z0: -9, z1: 0, h: 10.4, toit: 9.75 };                // volume haut
const B = { x0: -8.6, x1: -.05, z0: -8.2, z1: .7, h: 7.5, toit: 6.95 };        // volume bas
const C = { x0: -6.7, x1: 6.3, z0: .7, z1: 11.5, egout: 3.1, faitage: 5.5 };   // halle à deux pans
C.cx = (C.x0 + C.x1) / 2; C.demi = (C.x1 - C.x0) / 2; C.pente = Math.atan2(C.faitage - C.egout, C.demi);

/* ------------------------------------------------------------------ une famille de pièces identiques */
const _m = new T.Matrix4(), _p = new T.Vector3(), _s = V(1, 1, 1), _q = new T.Quaternion(), _e = new T.Euler();
class Kit {
  // pieces : { p, q, v: décalage quand la pièce est retirée, d: début, s: durée, r: rotation retirée, t: taille }
  constructor(geo, mat, pieces, ombre = true) {
    this.m = new T.InstancedMesh(geo, mat, pieces.length);
    this.m.instanceMatrix.setUsage(T.DynamicDrawUsage);
    this.m.castShadow = ombre; this.m.receiveShadow = true; this.m.frustumCulled = false;
    this.pieces = pieces; this.etat = -1;
  }
  regle(P) {
    if (P === this.etat) return; this.etat = P;
    this.pieces.forEach((e, i) => {
      const t = part(P, e.d || 0, (e.d || 0) + (e.s || 1));
      // deux temps : la pièce glisse jusqu'en face de sa place, puis se clipse
      const g = pose(part(t, 0, .82)), c = pose(part(t, .7, 1));
      const k = 1 - g * .93 - c * .07;
      _p.copy(e.p); if (e.v) _p.addScaledVector(e.v, k);
      _q.copy(e.q || FACE.sud); if (e.r) { _e.set(e.r.x * (1 - g), e.r.y * (1 - g), e.r.z * (1 - g)); _q.multiply(new T.Quaternion().setFromEuler(_e)); }
      this.m.setMatrixAt(i, _m.compose(_p, _q, e.t || _s));
    });
    this.m.instanceMatrix.needsUpdate = true;
  }
}

/* ------------------------------------------------------------------ studio bleu : ce que l'acier reflète */
// Un dôme bleu entouré de panneaux lumineux aux bords doux, comme sur un plateau de publicité automobile.
function studio(rendu) {
  const s = new T.Scene();
  s.add(new T.Mesh(new T.SphereGeometry(60, 64, 32), new T.ShaderMaterial({
    side: T.BackSide, depthWrite: false,
    vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: `varying vec3 d;
      // panneau : azimut, élévation, demi-largeur, demi-hauteur (degrés), douceur, force
      float pan(float a,float e,float a0,float e0,float w,float h,float k){float x=abs(mod(a-a0+540.,360.)-180.);return smoothstep(w+k,w-k*.2,x)*smoothstep(h+k,h-k*.2,abs(e-e0));}
      void main(){vec3 n=normalize(d);float e=degrees(asin(n.y)),a=degrees(atan(n.x,n.z));
        vec3 c=mix(vec3(.02,.045,.11),vec3(.07,.13,.29),smoothstep(-40.,4.,e));c=mix(c,vec3(.2,.31,.55),smoothstep(0.,70.,e));
        vec3 blanc=vec3(1.),froid=vec3(.72,.85,1.);
        c+=blanc*3.6*smoothstep(46.,82.,e);
        c+=blanc*1.25*pan(a,e,142.,4.,9.,26.,16.);c+=blanc*7.*pan(a,e,116.,10.,1.6,46.,2.6);
        c+=froid*1.1*pan(a,e,84.,12.,8.,26.,12.);c+=blanc*4.5*pan(a,e,50.,14.,2.,44.,3.);
        c+=froid*.8*pan(a,e,8.,16.,12.,22.,12.);c+=blanc*7.*pan(a,e,-28.,8.,1.8,46.,2.6);
        c+=froid*1.1*pan(a,e,-62.,4.,10.,26.,12.);c+=blanc*4.5*pan(a,e,-104.,10.,2.4,44.,3.);
        c+=froid*1.5*pan(a,e,178.,6.,7.,30.,12.);
        gl_FragColor=vec4(c,1.);}`
  })));
  const g = new T.PMREMGenerator(rendu), t = g.fromScene(s, 0, .1, 100, { size: 512 }).texture;
  g.dispose(); return t;
}

/* ------------------------------------------------------------------ matières : ombrage de proximité et tôle vivante */
// ao : assombrit les pieds de murs et les angles entre volumes (distance aux trois volumes du bâtiment)
// vague : très légère ondulation de la tôle, celle qui fait « courir » les reflets sur un vrai bardage
const COMMUN = { ao: { value: 1 } };
function enrichit(m, vague = 0) {
  m.onBeforeCompile = o => {
    o.uniforms.uAo = COMMUN.ao;
    o.vertexShader = o.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;varying float vId;').replace('#include <project_vertex>', `#include <project_vertex>
      vec4 wq=vec4(transformed,1.);
      #ifdef USE_INSTANCING
      wq=instanceMatrix*wq;vId=float(gl_InstanceID);
      #else
      vId=0.;
      #endif
      vW=(modelMatrix*wq).xyz;`);
    const f = v => v.toFixed(2), bo = (b, h) => `bo(p-vec3(${f((b.x0 + b.x1) / 2)},${f(h / 2)},${f((b.z0 + b.z1) / 2)}),vec3(${f((b.x1 - b.x0) / 2)},${f(h / 2)},${f((b.z1 - b.z0) / 2)}))`;
    o.fragmentShader = o.fragmentShader.replace('#include <common>', `#include <common>
      varying vec3 vW;varying float vId;uniform float uAo;
      float bo(vec3 p,vec3 b){vec3 q=abs(p)-b;return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.);}
      float vol(vec3 p){float c=max(${bo(C, C.faitage)},dot(vec2(abs(p.x-(${f(C.cx)})),p.y-${f(C.faitage)}),vec2(${Math.sin(C.pente).toFixed(3)},${Math.cos(C.pente).toFixed(3)})));return min(min(p.y,c),min(${bo(A, A.h)},${bo(B, B.h)}));}
      float prox(vec3 p,vec3 n){float a=0.;a+=(.5-min(.5,max(0.,vol(p+n*.5))))*.7;a+=(1.4-min(1.4,max(0.,vol(p+n*1.4))))*.3;a+=(3.2-min(3.2,max(0.,vol(p+n*3.2))))*.13;return clamp(1.-a,0.,1.);}`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      ${vague ? `{vec3 q=vW*vec3(.9,1.1,.9)+vId*vec3(3.7,1.9,2.3);vec3 g=vec3(sin(q.y*1.3+q.z*2.1)+.5*sin(q.y*3.1-q.x*2.3),sin(q.z*1.7+q.x*1.9)+.6*sin(q.x*2.7+q.z*1.2),sin(q.y*1.1-q.z*1.5)+.5*sin(q.y*2.6+q.x*1.4));g+=(fract(vId*vec3(.618,.755,.569))-.5)*1.7;normal=normalize(normal+(viewMatrix*vec4(g,0.)).xyz*${vague.toFixed(4)});}` : ''}`)
      .replace('#include <aomap_fragment>', `#include <aomap_fragment>
      {float k=mix(1.,prox(vW,normalize((vec4(normal,0.)*viewMatrix).xyz)),uAo);vec3 kb=mix(vec3(.13,.24,.52),vec3(1.),k);reflectedLight.indirectDiffuse*=kb;reflectedLight.indirectSpecular*=mix(vec3(1.),kb,.8);reflectedLight.directDiffuse*=mix(vec3(1.),kb,.45);}`);
  };
  m.customProgramCacheKey = () => 'besi' + vague;
  return m;
}

/* ------------------------------------------------------------------ le film */
// Positions du film : 0 accueil · 1 éclaté · 2 bardage · 3 couverture · 4 étanchéité · 5 service · 6 signature
const PISTES = {
  bard: [[.1, 1], [.86, 0], [1.42, 0], [2.12, 1]],
  couv: [[.14, 1], [.9, 0], [1.15, 0], [1.7, 1], [2.34, 1], [2.64, 0], [2.7, 0], [3.14, 1]],
  etan: [[.18, 1], [.94, 0], [1.2, 0], [1.7, 1], [3.2, 1], [3.54, 0], [3.7, 0], [4.12, 1]],
  pluie: [[4.09, 0], [4.18, 1], [4.6, 1], [4.8, 0]],
  mouille: [[4.1, 0], [4.24, 1], [4.8, 1], [5.4, 0]],
  nuit: [[4.42, 0], [4.8, 1], [5.7, 1], [5.95, 0]],
  repar: [[4.78, 0], [5.2, 1]]
};
// Cadrages : azimut, élévation, cible, rayon à faire tenir à l'image, focale
const PLANS = [
  { az: 33, el: 5, c: [.9, 4.4, 1], r: 9.6, f: 32, e: 1.8 },
  { az: 50, el: 17, c: [1.2, 6.4, 1], r: 14.2, f: 28, e: 1.75 },
  { az: 57, el: 5, c: [5.2, 5.2, -1.8], r: 7.2, f: 28, e: 1.5 },
  { az: 62, el: 29, c: [-.2, 4.1, 6.2], r: 7.6, f: 28, e: 1.3 },
  { az: 33, el: 35, c: [3.6, 8.4, -3.4], r: 7.4, f: 30, e: 1.35 },
  { az: 61, el: 7, c: [6.4, 4.6, -1.4], r: 6.8, f: 28, e: 1.5 },
  { az: 33, el: 6, c: [.9, 4.3, 1], r: 9.6, f: 30, e: 1.8 }
];

// Place du bâtiment à l'écran : décalage (part de l'écran) et part de la largeur / hauteur occupée
const PLACES = [[.205, .04, .5, .94], [.205, .03, .485, .9], [-.22, .02, .66, .96], [.21, .03, .7, .92], [-.18, .03, .66, .9], [-.22, .01, .66, .98], [-.235, .13, .45, .7]];

// Téléphone et tablette : une scène courte par métier, qui se joue seule de u = 0 à u = 1.
// s : durée en secondes · tour : angle parcouru par la caméra · t : ce qui bouge · haut : cadrage au-dessus du texte · cote : place à côté du texte
const SCENES = [
  { s: 2.6, haut: { place: [.03, -.01, .8, .9] }, cote: [.205, .04, .5, .94] },
  { s: 2.3, tour: -18, t: { bard: [[0, 1], [.86, 0]], couv: [[.05, 1], [.93, 0]], etan: [[.1, 1], [1, 0]] }, haut: { place: [-.025, 0, .87, .96] }, cote: [.22, .01, .47, .94] },
  { s: 2.4, tour: 16, t: { bard: [[0, 0], [1, 1]] }, haut: { place: [-.03, .01, .96, .96] }, cote: [-.265, .01, .56, .94] },
  { s: 2.3, tour: -14, t: { couv: [[0, 0], [1, 1]] }, haut: { place: [-.05, .02, .95, .96] }, cote: [.23, .02, .62, .94], nue: true },   // sans enseigne : le bord de l'image la couperait
  { s: 5, tour: 12, t: { etan: [[0, 0], [.54, 1]], pluie: [[.5, 0], [.57, 1], [.84, 1], [1, 0]], mouille: [[.5, 0], [.68, 1]] }, haut: { place: [0, 0, 1.05, .98] }, cote: [-.245, .02, .57, .94] },
  { s: 3, tour: -8, t: { nuit: [[0, 1]], repar: [[.2, 0], [.88, 1]] }, haut: { place: [0, 0, 1, .98], az: 56, r: 5.9, c: [6.6, 5, -1] }, cote: [-.28, .01, .57, .96] },
  { s: 1, haut: { place: [.03, .03, .8, .9] } }
];
const FIN = .36;   // définition du reflet au sol sur ordinateur : il est flou, inutile de le calculer en grand
const FINI = { bard: 1, couv: 1, etan: 1, pluie: 0, mouille: 0, nuit: 0, repar: 1 };

window.Film = class Film {
  constructor(toile, { mobile = false, calme = false } = {}) {
    this.toile = toile; this.mobile = mobile; this.calme = calme;
    this.rendu = new T.WebGLRenderer({ canvas: toile, antialias: true, alpha: true, powerPreference: 'high-performance' });
    const r = this.rendu;
    r.toneMapping = T.NeutralToneMapping; r.toneMappingExposure = 1;
    r.shadowMap.enabled = true; r.shadowMap.type = T.PCFShadowMap; r.shadowMap.autoUpdate = false;
    r.setClearColor(0, 0);
    this.scene = new T.Scene();
    this.scene.environment = studio(r);
    this.cam = new T.PerspectiveCamera(28, 1, 1, 420);
    this.plans = PLANS.map(x => ({ ...x })); this.p = 0; this.cible = 0; this.intro = 1; this.t = 0; this.choix = null; this.lueur = { bard: 0, couv: 0, etan: 0, serv: 0 };
    this.souris = { x: 0, y: 0, cx: 0, cy: 0 };
    this.places = PLACES;
    this.matieres(); this.lumieres(); this.charpente(); this.bardage(); this.enseigne(); this.halle(); this.toiture(); this.volumeBas(); this.sol(); this.averse(); this.fondu();
    this.applique(0);
  }

  rouille() {
    const m = enrichit(new T.MeshStandardMaterial({ color: 0x9aa3ab, metalness: .35, roughness: .7 }), .05), f = m.onBeforeCompile;
    m.onBeforeCompile = o => { f(o); o.fragmentShader = o.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
      {vec2 q=vec2(vW.z*2.3+vW.x*.4,vW.y*2.1);float r=0.,a=.5;vec2 u=q*vec2(3.1,1.1);for(int i=0;i<5;i++){vec2 c=floor(u),d=fract(u);d=d*d*(3.-2.*d);
        #define H(v) fract(sin(dot(v,vec2(127.1,311.7)))*43758.5453)
        r+=a*mix(mix(H(c),H(c+vec2(1.,0.)),d.x),mix(H(c+vec2(0.,1.)),H(c+vec2(1.,1.)),d.x),d.y);u=u*2.07+3.1;a*=.5;}
        float k=smoothstep(.4,.62,r);diffuseColor.rgb=mix(diffuseColor.rgb*(.55+r*.6),mix(vec3(.2,.075,.03),vec3(.42,.17,.06),r),k);}`); };
    m.customProgramCacheKey = () => 'besi-rouille'; return m;
  }

  matieres() {
    const M = (c, metal, rug, o = {}, vague = 0) => enrichit(new T.MeshStandardMaterial({ color: c, metalness: metal, roughness: rug, ...o }), vague);
    const D = { side: T.DoubleSide };
    this.mat = {
      sombre: M(0x2c3843, .7, .36, D, .008), argent: M(0xd6dbe1, 1, .23, { envMapIntensity: .8 }, .024), moyen: M(0x7b8ea1, .72, .36, D, .012), blanc: M(0xd9e1ec, 0, .5, { ...D, shadowSide: T.BackSide }),
      toit: M(0x3a4854, .7, .34, D, .008), bleu: M(0x0a4fd6, 0, .42, D), rive: M(0x4f97ff, .1, .36, D), alu: M(0xf0f3f6, .9, .28, D), galva: M(0x94a4b6, .8, .42, D),
      beton: M(0x8497ae, 0, .9), bac: M(0xd3dae1, .9, .34, D), pare: M(0x6ea6ff, .4, .3, D), isolant: M(0xf6e2a4, 0, .95), membrane: M(0x252f3a, .05, .82, D),
      soudure: M(0x5a6d82, .1, .6), dome: M(0xe8f1fb, .05, .16, { emissive: 0xffe2b0, emissiveIntensity: 0 }), use: this.rouille(),
      jour: M(0xf4f8fc, 0, .3, { ...D, emissive: 0xffdca6, emissiveIntensity: 0 }), vitre: M(0x0b1a30, .6, .1, { emissive: 0xffd596, emissiveIntensity: 0 }),
      enseigne: M(0xffffff, 0, .4, { emissive: 0xffffff, emissiveIntensity: .12 }), enseigneB: M(0x5c9dff, 0, .4, { emissive: 0x3f86ff, emissiveIntensity: .25 })
    };
    this.lueurs = { bard: ['sombre', 'argent', 'moyen', 'blanc'], couv: ['toit', 'rive'], etan: ['membrane'], serv: ['vitre'] };
  }

  lumieres() {
    const L = this.soleil = new T.DirectionalLight(0xffffff, 3.1);
    L.position.set(24, 17, 7.5); L.target.position.set(0, 3, 1); L.castShadow = true;
    const o = L.shadow.camera; o.left = -20; o.right = 20; o.top = 20; o.bottom = -17; o.near = 4; o.far = 66;
    L.shadow.mapSize.setScalar(this.mobile ? 1536 : 3072); L.shadow.bias = -.0007; L.shadow.normalBias = .09; L.shadow.radius = 3;
    const contre = this.contre = new T.DirectionalLight(0x9fc4ff, 1.5); contre.position.set(-16, 12, -14);
    this.dedans = new T.PointLight(0xffd9a0, 0, 26, 1.6); this.dedans.position.set(-1, 2.2, 13.4);
    this.scene.add(L, L.target, contre, this.dedans);
  }

  /* Ossature : visible seulement quand la peau est retirée */
  charpente() {
    const g = poutrelle(), it = [], pose1 = (a, b, k = 1) => {
      const u = b.clone().sub(a), l = u.length(), z = Math.abs(u.y) > .9 * l ? V(0, 0, 1) : V(0, 1, 0);
      const zz = z.clone().addScaledVector(u.clone().normalize(), -z.dot(u.clone().normalize())).normalize();
      it.push({ p: a, q: repere(u, zz), t: V(k, l, k) });
    };
    const etages = (v, xs, zs, ys, pied) => {
      for (const x of xs) for (const z of zs) pose1(V(x, 0, z), V(x, pied, z));
      for (const y of ys) { for (const x of xs) pose1(V(x, y, zs[0]), V(x, y, zs[zs.length - 1]), .9); for (const z of zs) pose1(V(xs[0], y, z), V(xs[xs.length - 1], y, z), .9); }
    };
    etages(A, [.3, 4.5, 8.7], [-8.7, -4.5, -.3], [3.3, 6.5, A.toit - .35], A.toit - .3);
    etages(B, [-8.3, -4.3, -.4], [-7.9, -3.7, .35], [3.3, B.toit - .35], B.toit - .25);
    for (const x of [1.7, 3.1, 5.9, 7.3]) pose1(V(x, A.toit - .33, -8.7), V(x, A.toit - .33, -.3), .6);
    const zs = [.95, 3.5, 6.1, 8.7, 11.2];
    for (const z of zs) {
      pose1(V(C.x0 + .25, 0, z), V(C.x0 + .25, C.egout - .15, z)); pose1(V(C.x1 - .25, 0, z), V(C.x1 - .25, C.egout - .15, z));
      pose1(V(C.x0 + .25, C.egout - .2, z), V(C.cx, C.faitage - .32, z)); pose1(V(C.x1 - .25, C.egout - .2, z), V(C.cx, C.faitage - .32, z));
    }
    for (let k = 0; k < 6; k++) for (const s of [-1, 1]) {
      const f = k / 5, x = C.cx + s * mix(.3, C.demi - .3, f), y = mix(C.faitage, C.egout, f * .955 + .03) - .06;
      pose1(V(x, y, C.z0 + .1), V(x, y, C.z1 - .1), .5);
    }
    for (const s of [C.x0 + .12, C.x1 - .12]) for (const y of [1.1, 2.3]) pose1(V(s, y, C.z0 + .1), V(s, y, C.z1 - .1), .45);
    this.os = new Kit(g, this.mat.galva, it); this.os.regle(1); this.scene.add(this.os.m);
    // contreventements et planchers
    const tige = new T.CylinderGeometry(.035, .035, 1, 6).translate(0, .5, 0), tt = [];
    const croix = (a, b, c, d) => { for (const [u, w] of [[a, c], [b, d]]) tt.push({ p: u, q: repere(w.clone().sub(u), V(.3, .1, 1).cross(w.clone().sub(u)).normalize()), t: V(1, w.distanceTo(u), 1) }); };
    for (const [y0, y1] of [[0, 3.3], [3.3, 6.5], [6.5, A.toit - .35]]) croix(V(8.75, y0, -.3), V(8.75, y0, -4.5), V(8.75, y1, -4.5), V(8.75, y1, -.3));
    const k = new Kit(tige, this.mat.galva, tt); k.regle(1); this.scene.add(k.m);
    const dalle = new T.InstancedMesh(boite(1, 1, 1), this.mat.beton, 5); dalle.castShadow = dalle.receiveShadow = true; dalle.frustumCulled = false;
    [[4.5, 3.46, -4.5, 8.4, .16, 8.4], [4.5, 6.66, -4.5, 8.4, .16, 8.4], [-4.35, 3.46, -3.75, 8, .16, 8.2], [4.5, .06, -4.5, 9.3, .12, 9.3], [C.cx, .05, (C.z0 + C.z1) / 2, 13.4, .1, 11.2]].forEach((d, i) =>
      dalle.setMatrixAt(i, _m.compose(V(d[0], d[1], d[2]), new T.Quaternion(), V(d[3], d[4], d[5]))));
    this.scene.add(dalle);
  }

  /* Bardage : tôles verticales sombres, lames horizontales argent (comme sur le logo) */
  bardage() {
    this.peaux = []; const S = this.scene, m = this.mat, ajoute = k => { this.peaux.push(k); S.add(k.m); return k; };
    const n = 9, soc = .35, hA = A.h - soc, hB = B.h - soc;
    // façade sud du volume haut : descendues dans leur rail
    ajoute(new Kit(tole(1, hA, 3, .06, .42, .1), m.sombre, Array.from({ length: n }, (_, i) => ({ p: V(i + .5, soc, .05), q: FACE.sud, v: V(0, 5.4 + (n - 1 - i) * .34, .9), d: (n - 1 - i) / n * .52, s: .46 }))));
    // façade est : lames horizontales, posées du bas vers le haut
    const rangs = 8, hl = hA / rangs, lames = [];
    for (let r = 0; r < rangs; r++) for (let c = 0; c < 2; c++) lames.push({ p: V(9.02, soc + r * hl, -(c * 4.5 + 2.25)), q: FACE.est, v: V(2.6 + r * .5, 0, c ? -.9 : .35), d: (r + c * .45) / rangs * .56, s: .4 });
    this.lames = ajoute(new Kit(cassette(4.485, hl - .012, .07, .022), m.argent, lames));
    // volume bas : joint debout
    const nb = 9, wb = (B.x1 - B.x0) / nb;
    ajoute(new Kit(joint(wb, hB), m.moyen, Array.from({ length: nb }, (_, i) => ({ p: V(B.x0 + (i + .5) * wb, soc, .74), q: FACE.sud, v: V(-.4, 4.1 + (nb - 1 - i) * .3, .7), d: .1 + (nb - 1 - i) / nb * .48, s: .42 }))));
    ajoute(new Kit(joint(.99, hB), m.moyen, Array.from({ length: 9 }, (_, i) => ({ p: V(B.x0 - .02, soc, B.z0 + .5 + i * .989), q: FACE.ouest, v: V(-2.6 - i * .18, 0, 0), d: i / 9 * .5, s: .45 }))));
    // faces arrière et latérale du volume haut
    const arr = [];
    for (let i = 0; i < 9; i++) { arr.push({ p: V(i + .5, soc, -9.04), q: FACE.nord, v: V(0, 0, -2.4), d: i / 9 * .5, s: .45 }, { p: V(-.03, soc, -(i + .5)), q: FACE.ouest, v: V(-.4, 5 + i * .3, 0), d: i / 9 * .5, s: .45 }); }
    ajoute(new Kit(tole(1, hA, 3, .05, .42, .1), m.sombre, arr));
    ajoute(new Kit(joint(.95, hB), m.moyen, Array.from({ length: 9 }, (_, i) => ({ p: V(B.x0 + .475 + i * .95, soc, B.z0 - .03), q: FACE.nord, v: V(0, 0, -2.4), d: i / 9 * .5, s: .45 }))));
    // profils d'angle, bande argent entre les deux volumes, soubassement
    ajoute(new Kit(boite(.2, hA, .2).translate(0, hA / 2, 0), m.alu, [{ p: V(9.02, soc, .03), v: V(1.6, 1.2, 1.6), d: .62, s: .36 }, { p: V(9.02, soc, -9.03), v: V(1.6, 1.2, -1.6), d: .62, s: .36 }]));
    ajoute(new Kit(boite(.12, hB, .82).translate(0, hB / 2, 0), m.alu, [{ p: V(.02, soc, .38), v: V(.3, 3.4, 1), d: .55, s: .4 }]));
    const so = new T.InstancedMesh(boite(1, 1, 1), m.beton, 4); so.castShadow = so.receiveShadow = true; so.frustumCulled = false;
    [[4.5, .175, .02, 9.1, .35, .12], [9.02, .175, -4.5, .12, .35, 9.1], [B.x0 / 2, .175, .7, 8.6, .35, .1], [B.x0, .175, -3.75, .1, .35, 8.9]].forEach((d, i) => so.setMatrixAt(i, _m.compose(V(d[0], d[1], d[2]), new T.Quaternion(), V(d[3], d[4], d[5]))));
    S.add(so);
    // la lame abîmée que l'on remplace (chapitre service)
    this.abimee = new T.Mesh(cassette(4.485, hl - .012, .07, .022), m.use); this.abimee.quaternion.copy(FACE.est); this.abimee.castShadow = true; this.abimee.visible = false; S.add(this.abimee);
    this.iAbimee = 4 * 2;                                        // rang 4, côté angle
  }

  /* Enseigne : le mot BESI du logo, en lettres relief */
  enseigne() {
    const L = [['M41,48H528C628,48 682,104 682,190V205C682,254 660,288 617,302C668,318 697,354 697,410V424C697,516 645,568 550,568H41Z', 'M176,160V258H505C534,258 546,243 546,214V204C546,174 534,160 505,160Z', 'M176,360V464H518C548,464 561,448 561,419V405C561,375 548,360 518,360Z'],
      ['M1404,48H932C832,48 780,104 780,196V416C780,514 836,568 938,568H1410V462H966C934,462 918,446 918,414V360H1380V258H918V206C918,175 932,160 962,160H1404Z'],
      ['M2138,48H1645C1545,48 1489,108 1489,205C1489,302 1548,360 1655,360H1966C2000,360 2015,377 2015,406V418C2015,448 2000,464 1966,464H1575L1470,568H1985C2090,568 2146,512 2146,414C2146,316 2090,258 1985,258H1668C1636,258 1620,242 1620,212V206C1620,176 1636,160 1668,160H2028Z'],
      ['M2373,92V568H2232V226Z'], ['M2232,48H2373L2232,185Z']];
    const trace = d => { const s = new T.Shape(); let x = 0, y = 0; for (const [, c, a] of d.matchAll(/([MLHVCZ])([^MLHVCZ]*)/g)) { const n = (a.match(/-?[\d.]+/g) || []).map(Number), Y = v => 568 - v;
      if (c === 'M') s.moveTo(x = n[0], Y(y = n[1])); else if (c === 'L') s.lineTo(x = n[0], Y(y = n[1])); else if (c === 'H') s.lineTo(x = n[0], Y(y)); else if (c === 'V') s.lineTo(x, Y(y = n[0]));
      else if (c === 'C') { s.bezierCurveTo(n[0], Y(n[1]), n[2], Y(n[3]), x = n[4], Y(y = n[5])); } } return s; };
    const k = 6.9 / 2332; this.lettres = L.map((ds, i) => {
      const s = trace(ds[0]); s.holes = ds.slice(1).map(trace);
      const g = new T.ExtrudeGeometry(s, { depth: 46, bevelEnabled: true, bevelThickness: 6, bevelSize: 5, bevelOffset: -5, bevelSegments: 2, curveSegments: 14 }).translate(-1207, 0, 0).scale(k, k, k);
      const m = new T.Mesh(g, i === 2 || i === 4 ? this.mat.enseigneB : this.mat.enseigne); m.castShadow = m.receiveShadow = true; m.userData = { x: 4.5, y: 7.35, z: .16, d: i < 3 ? i * .07 : .21 }; this.scene.add(m); return m;
    });
  }

  /* Halle : couverture en bac acier, rives bleues (le chevron du logo), pignon et portes */
  halle() {
    const S = this.scene, m = this.mat; this.toits = []; this.murs = [];
    const c = Math.cos(C.pente), s = Math.sin(C.pente), debord = .3, L = C.demi / c + debord, n = 11, w = (C.z1 - C.z0 + .36) / n;
    const est = repere(V(-c, s, 0), V(s, c, 0)), ouest = repere(V(c, s, 0), V(-s, c, 0));
    const pans = [], clairs = [];
    for (let i = 0; i < n; i++) for (const cote of [1, -1]) {
      const pied = V(C.cx + cote * (C.demi + debord * c), C.egout - debord * s + .06, C.z0 + (i + .5) * w), nor = V(cote * s, c, 0);
      const e = { p: pied, q: cote > 0 ? est : ouest, v: nor.multiplyScalar(2.1 + (n - 1 - i) * .24).add(V(cote * .5, 0, 0)), d: (cote > 0 ? .06 : 0) + i / n * .52, s: .4 };
      (i === 3 || i === 7 ? clairs : pans).push(e);
    }
    const bac = tole(w, L, 4, .055, .5, .09), clair = tole(w, L, 4, .05, .5, .09);
    const ajT = k => { this.toits.push(k); S.add(k.m); return k; };
    ajT(new Kit(bac, m.toit, pans)); ajT(new Kit(clair, m.jour, clairs));
    // faîtière
    const lf = C.z1 - C.z0 + .5, f = new Tampon(), F = .42;
    f.quad(V(0, 0, -lf / 2), V(0, 0, lf / 2), V(-F * c, -F * s, lf / 2), V(-F * c, -F * s, -lf / 2)); f.quad(V(F * c, -F * s, -lf / 2), V(F * c, -F * s, lf / 2), V(0, 0, lf / 2), V(0, 0, -lf / 2));
    for (const k of [1, -1]) f.quad(V(k * F * c, -F * s - .11, -k * lf / 2), V(k * F * c, -F * s - .11, k * lf / 2), V(k * F * c, -F * s, k * lf / 2), V(k * F * c, -F * s, -k * lf / 2));   // retour qui ferme les creux
    ajT(new Kit(f.fin(), m.rive, [{ p: V(C.cx, C.faitage + .19, (C.z0 + C.z1) / 2 + .05), q: new T.Quaternion(), v: V(0, 5.6, 0), d: .62, s: .36 }]));
    // rives bleues : le chevron
    const rive = boite(1, .46, .2).translate(.5, -.02, 0), axe = (q) => new T.Quaternion().setFromAxisAngle(V(0, 0, 1), q);
    ajT(new Kit(rive, m.rive, [
      { p: V(C.cx, C.faitage + .06, C.z1 + .24), q: axe(-C.pente), t: V(L + .02, 1, 1), v: V(1, 2.2, 2.4), d: .56, s: .4 },
      { p: V(C.cx, C.faitage + .06, C.z1 + .24), q: axe(Math.PI + C.pente), t: V(L + .02, 1, 1), v: V(-1, 2.2, 2.4), d: .6, s: .4 }]));
    // chéneaux et descentes
    ajT(new Kit(boite(.24, .2, lf - .1), m.alu, [1, -1].map(k => ({ p: V(C.cx + k * (C.demi + debord + .1), C.egout - .16, (C.z0 + C.z1) / 2 + .05), q: new T.Quaternion(), v: V(k * 2.4, 0, 0), d: .5, s: .4 }))));
    ajT(new Kit(new T.CylinderGeometry(.065, .065, 2.9, 14).translate(0, 1.45, 0), m.alu, [[1, C.z1 - .25], [1, C.z0 + .7]].map(([k, z]) => ({ p: V(C.cx + k * (C.demi + .18), .02, z), q: new T.Quaternion(), v: V(k * 2.4, 0, 0), d: .56, s: .4 }))));
    // murs de la halle
    const ajM = k => { this.murs.push(k); S.add(k.m); return k; }, nm = 10, wm = (C.z1 - C.z0) / nm;
    for (const [q, x, k] of [[FACE.est, C.x1 + .02, 1], [FACE.ouest, C.x0 - .02, -1]])
      ajM(new Kit(tole(wm, C.egout, 4, .03, .5, .08), m.blanc, Array.from({ length: nm }, (_, i) => ({ p: V(x, .02, C.z0 + (i + .5) * wm), q, v: V(k * (1.9 + i * .16), 0, 0), d: i / nm * .5, s: .45 }))));
    const np = 13, wp = (C.x1 - C.x0) / np;
    for (let i = 0; i < np; i++) {
      const x = C.x0 + (i + .5) * wp, haut = u => C.faitage - Math.abs(x + u - C.cx) / C.demi * (C.faitage - C.egout);
      ajM(new Kit(tole(wp, 3, 4, .03, .5, .08, haut), m.blanc, [{ p: V(x, .02, C.z1 + .02), q: FACE.sud, v: V(0, 0, 2 + Math.abs(i - 6) * .2), d: Math.abs(i - 6) / 13 * .5, s: .5 }]));
    }
    // portes sectionnelles, porte piétonne, bandeau vitré
    const sec = [], hub = [], cadre = [];
    for (const x of [-5, -1.1]) {
      for (let r = 0; r < 5; r++) (r === 3 ? hub : sec).push({ p: V(x, .06 + r * .54, C.z1 + .1), q: FACE.sud, v: V(0, 0, 3.4 + r * .12), d: .3 + r * .05, s: .45 });
      cadre.push({ p: V(x - 1.62, 1.4, C.z1 + .12), t: V(.14, 2.84, .16), v: V(0, 0, 3.2), d: .3, s: .5 }, { p: V(x + 1.62, 1.4, C.z1 + .12), t: V(.14, 2.84, .16), v: V(0, 0, 3.2), d: .3, s: .5 }, { p: V(x, 2.84, C.z1 + .12), t: V(3.38, .14, .16), v: V(0, 0, 3.2), d: .3, s: .5 });
    }
    cadre.push({ p: V(2.7, 1.12, C.z1 + .1), t: V(1.12, 2.24, .1), v: V(0, 0, 3), d: .4, s: .5 });
    ajM(new Kit(cassette(3.1, .53, .06, .02), m.bleu, sec)); ajM(new Kit(cassette(3.1, .53, .06, .02), m.vitre, hub)); ajM(new Kit(boite(1, 1, 1), m.alu, cadre));
    ajM(new Kit(cassette(.92, 2.08, .06, .02), m.bleu, [{ p: V(2.7, .06, C.z1 + .12), q: FACE.sud, v: V(0, 0, 3.2), d: .4, s: .5 }]));
    ajM(new Kit(cassette(1.02, .8, .05, .02), m.vitre, Array.from({ length: 8 }, (_, i) => ({ p: V(C.x1 + .07, 1.75, C.z0 + 1.62 + i * 1.08), q: FACE.est, v: V(2.6 + i * .16, 0, 0), d: .34 + i * .02, s: .45 })), false));
  }

  /* Toiture-terrasse : bac support, pare-vapeur, isolant, membrane déroulée, couvertines, lanterneaux */
  toiture() {
    const S = this.scene, m = this.mat; this.couches = [];
    const aj = (k, a, b) => { k.a = a; k.b = b; this.couches.push(k); S.add(k.m); return k; };
    const l = 8.7, cx = 4.5, cz = -4.5, coucher = repere(V(0, 0, -1), V(0, 1, 0)), y = A.toit - .27;
    aj(new Kit(tole(l, l, 26, .06, .5, .1), m.bac, [{ p: V(cx, y, cz + l / 2), q: coucher, v: V(0, 1, 0), s: 1 }]), 0, .24);
    aj(new Kit(boite(l, .02, l), m.pare, [{ p: V(cx, y + .08, cz), q: new T.Quaternion(), v: V(0, 2.1, 0), s: 1 }]), .1, .34);
    const pan = [], nx = 4, nz = 5;
    for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) pan.push({ p: V(cx - l / 2 + (i + .5) * l / nx, y + .2, cz - l / 2 + (j + .5) * l / nz), q: new T.Quaternion(), v: V((i - 1.5) * .16, 3.3 + ((i + j) % 2) * .12, (j - 2) * .14), d: (i * nz + j) / (nx * nz) * .55, s: .45 });
    aj(new Kit(boite(l / nx - .02, .2, l / nz - .02), m.isolant, pan), .24, .62);
    // membrane : neuf lés et leurs rouleaux
    this.les = { n: 9, w: l / 9, l, x0: cx - l / 2, z0: cz - l / 2, y: y + .315 };
    const plan = new T.PlaneGeometry(1, 1).rotateX(-Math.PI / 2).translate(0, 0, .5);
    this.les.nappe = new T.InstancedMesh(boite(1, .016, 1).translate(0, 0, .5), m.membrane, 9);
    this.les.joint = new T.InstancedMesh(boite(.05, .02, 1).translate(0, 0, .5), m.soudure, 9); plan.dispose();
    this.les.rouleau = new T.InstancedMesh(new T.CylinderGeometry(1, 1, .94, 28).rotateZ(Math.PI / 2), m.membrane, 9);
    for (const k of ['nappe', 'joint', 'rouleau']) { const o = this.les[k]; o.castShadow = k !== 'joint'; o.receiveShadow = true; o.frustumCulled = false; S.add(o); }
    // acrotères et couvertines
    const cote = (y, ep, h, rec = 0) => [[cx, -rec, 9 - 2 * rec, 1], [cx, -9 + rec, 9 - 2 * rec, 1], [9 - rec, cz, 9 - 2 * rec, 0], [rec, cz, 9 - 2 * rec, 0]].map(([x, z, L, h1]) => ({ p: V(x, y, z), t: h1 ? V(L + ep, h, ep) : V(ep, h, L - ep) }));
    const mur = new Kit(boite(1, 1, 1), m.membrane, cote(A.h - .36, .14, .7, .09)); mur.regle(1); S.add(mur.m); this.acrotere = mur;
    aj(new Kit(boite(1, 1, 1), m.alu, cote(A.h + .02, .34, .16, .02).map((e, i) => ({ ...e, v: V(0, 5.4, 0), d: i * .1, s: .6 }))), .72, 1);
    // lanterneaux
    const cad = [], dom = [];
    for (const [x, z] of [[2.6, -5.6], [6.2, -5.6]]) { cad.push({ p: V(x, y + .56, z), t: V(1.5, .5, 1.5), v: V(0, 5, 0), d: .1, s: .8 }); dom.push({ p: V(x, y + .8, z), t: V(.74, .42, .74), v: V(0, 5.5, 0), d: .1, s: .8 }); }
    aj(new Kit(boite(1, 1, 1), m.blanc, cad), .66, 1); aj(new Kit(new T.SphereGeometry(1, 24, 10, 0, Math.PI * 2, 0, Math.PI / 2), m.dome, dom), .66, 1);
  }
  deroule(u, h) {
    const o = this.les;
    for (let i = 0; i < o.n; i++) {
      const t = pose(part(u, i / o.n * .5, i / o.n * .5 + .5)), x = o.x0 + (i + .5) * o.w, L = Math.max(.001, t * (o.l - .12)), r = mix(.27, .001, t), sens = i % 2 ? -1 : 1, z = sens > 0 ? o.z0 + .06 : o.z0 + o.l - .06;
      const yy = o.y + h + i * .0016, q = _q.setFromAxisAngle(HAUT, sens > 0 ? 0 : Math.PI);
      o.nappe.setMatrixAt(i, _m.compose(V(x, yy, z), q, V(o.w * 1.04, 1, L)));
      o.joint.setMatrixAt(i, _m.compose(V(x + o.w / 2, yy + .008, z), q, V(i < o.n - 1 ? 1 : .001, .7, L)));
      o.rouleau.setMatrixAt(i, _m.compose(V(x, yy + r, z + sens * Math.min(o.l - .2, L + r)), q, V(1, r, r)));
    }
    for (const k of ['nappe', 'joint', 'rouleau']) o[k].instanceMatrix.needsUpdate = true;
  }

  volumeBas() {
    const S = this.scene, m = this.mat, w = B.x1 - B.x0, d = B.z1 - B.z0, cx = (B.x0 + B.x1) / 2, cz = (B.z0 + B.z1) / 2, it = [];
    it.push([cx, B.toit, cz, w - .1, .1, d - .1, 'membrane']);
    for (const [x, z, a, b] of [[cx, B.z1 - .08, w, .14], [cx, B.z0 + .1, w, .14], [B.x0 + .1, cz, .14, d - .5], [B.x1 - .1, cz, .14, d - .5]]) it.push([x, B.h - .3, z, a, .6, b, 'membrane'], [x, B.h + .04, z, a + (a > 1 ? .2 : .26), .14, b + (b > 1 ? .2 : .26), 'alu']);
    it.push([cx - 1.6, B.toit + .3, cz - .6, 1.5, .5, 1.5, 'blanc'], [cx + 1.8, B.toit + .55, cz - .8, 2, 1, 1.4, 'alu'], [cx + 1.8, B.toit + 1.08, cz - .8, 1.5, .08, 1, 'sombre']);
    this.bas = it.map(([x, y, z, a, b, c, k]) => { const o = new T.Mesh(boite(a, b, c), m[k]); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; o.userData.y = y; S.add(o); return o; });
    const dome = new T.Mesh(new T.SphereGeometry(1, 24, 10, 0, Math.PI * 2, 0, Math.PI / 2), m.dome); dome.scale.set(.74, .4, .74); dome.position.set(cx - 1.6, B.toit + .54, cz - .6); dome.userData.y = dome.position.y; S.add(dome); this.bas.push(dome);
  }

  /* Sol de studio : ombre portée, contact, et reflet du bâtiment */
  sol() {
    const ombre = new T.Mesh(new T.PlaneGeometry(120, 120).rotateX(-Math.PI / 2), new T.ShadowMaterial({ color: 0x010817, opacity: .42 })); ombre.receiveShadow = true; ombre.renderOrder = 2; this.ombre = ombre;
    const c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d'), k = 512 / 44, px = v => 256 + v * k;
    x.shadowColor = '#01081a'; x.shadowOffsetX = 2000; x.fillStyle = '#000';
    for (const [flou, a] of [[90, .5], [36, .65], [12, .8]]) { x.shadowBlur = flou; x.globalAlpha = a; for (const v of [A, B, C]) x.fillRect(px(v.x0) - 2000, px(v.z0), (v.x1 - v.x0) * k, (v.z1 - v.z0) * k); }
    const tex = new T.CanvasTexture(c); tex.colorSpace = T.SRGBColorSpace;
    const contact = this.contact = new T.Mesh(new T.PlaneGeometry(44, 44).rotateX(-Math.PI / 2), new T.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, opacity: .75, toneMapped: false })); contact.position.y = .004; contact.renderOrder = 1;
    this.scene.add(ombre, contact);
    this.miroir = new T.WebGLRenderTarget(4, 4, { type: T.HalfFloatType, samples: this.mobile ? 0 : 2, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter });
    this.camM = new T.PerspectiveCamera(); this.matM = new T.Matrix4();
    const reflet = this.reflet = new T.Mesh(new T.PlaneGeometry(120, 120).rotateX(-Math.PI / 2), new T.ShaderMaterial({
      transparent: true, depthWrite: false, uniforms: { im: { value: this.miroir.texture }, M: { value: this.matM }, force: { value: .34 }, onde: { value: 0 }, t: { value: 0 }, flou: { value: this.mobile ? 1.2 : 1.2 + Math.log2(FIN / .6) } },
      vertexShader: 'uniform mat4 M;varying vec4 u;varying vec3 w;void main(){vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;u=M*p;gl_Position=projectionMatrix*viewMatrix*p;}',
      fragmentShader: `uniform sampler2D im;uniform float force,onde,t,flou;varying vec4 u;varying vec3 w;
        void main(){vec2 q=u.xy/u.w;float d=distance(w.xz,vec2(0.,1.));
        q+=onde*.004*vec2(sin(w.x*9.+t*3.)+sin(w.z*13.-t*4.),cos(w.z*11.+t*3.5));
        float f=flou+d*.03;vec4 c=vec4(0.);
        c+=textureLod(im,q,f)*.4;c+=textureLod(im,q+vec2(.0022,.0),f+.6)*.15;c+=textureLod(im,q-vec2(.0022,.0),f+.6)*.15;c+=textureLod(im,q+vec2(0.,.005),f+.8)*.15;c+=textureLod(im,q-vec2(0.,.005),f+.8)*.15;
        vec3 v=normalize(cameraPosition-w);float fr=mix(.35,1.,pow(1.-clamp(v.y,0.,1.),3.));
        float a=c.a*force*fr*(1.-smoothstep(16.,34.,d));gl_FragColor=vec4(c.rgb/max(c.a,.001),a);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        }` }));
    reflet.position.y = .002; reflet.renderOrder = 0; reflet.frustumCulled = false; this.scene.add(reflet);
  }

  averse() {
    const n = this.mobile ? 1100 : 2600, g = new T.InstancedBufferGeometry();
    g.setAttribute('position', new T.BufferAttribute(new Float32Array([-.5, 0, 0, .5, 0, 0, .5, 1, 0, -.5, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    const s = new Float32Array(n * 4); let a = 7; const h = () => (a = (a * 16807) % 2147483647) / 2147483647;
    for (let i = 0; i < n * 4; i++) s[i] = h();
    g.setAttribute('g', new T.InstancedBufferAttribute(s, 4)); g.instanceCount = n;
    this.pluie = new T.Mesh(g, new T.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { t: { value: 0 }, k: { value: 0 } },
      vertexShader: `attribute vec4 g;uniform float t,k;varying float a;void main(){float H=24.;vec3 b=vec3((g.x-.5)*40.,H-mod(g.y*H+t*(19.+g.w*7.),H),(g.z-.5)*40.);b.x+=(H-b.y)*.05;
        float L=.5+g.w*.55;b.xy+=position.y*vec2(-.05,1.)*L;vec4 v=viewMatrix*vec4(b,1.);v.x+=position.x*(.016+.0007*-v.z);a=(1.-abs(position.y-.5)*1.7)*step(g.w,k)*.62;gl_Position=projectionMatrix*v;}`,
      fragmentShader: 'varying float a;void main(){gl_FragColor=vec4(.84,.92,1.,max(a,0.)*.95);}' }));
    this.pluie.frustumCulled = false; this.pluie.renderOrder = 6; this.scene.add(this.pluie);
    // impacts : petits anneaux sur les terrasses, la couverture et le sol
    const m = this.mobile ? 140 : 320, e = new T.InstancedBufferGeometry(), f = new Float32Array(m * 4);
    e.setAttribute('position', new T.BufferAttribute(new Float32Array([-1, 0, -1, 1, 0, -1, 1, 0, 1, -1, 0, 1]), 3)); e.setIndex([0, 2, 1, 0, 3, 2]);
    for (let i = 0; i < m; i++) { const r = i / m, z = r < .6 ? [A, A.toit + .08] : r < .75 ? [B, B.toit + .07] : [null, .03]; f.set(z[0] ? [mix(z[0].x0 + .5, z[0].x1 - .5, h()), z[1], mix(z[0].z0 + .5, z[0].z1 - .5, h()), h()] : [9.6 + h() * 9, z[1], (h() - .5) * 24, h()], i * 4); }
    e.setAttribute('g', new T.InstancedBufferAttribute(f, 4)); e.instanceCount = m;
    this.impacts = new T.Mesh(e, new T.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: this.pluie.material.uniforms,
      vertexShader: 'attribute vec4 g;uniform float t,k;varying vec2 q;varying float f;void main(){f=fract(t*1.5+g.w*7.);q=position.xz;vec3 b=g.xyz+position*(.04+f*.24);f=(1.-f)*k;gl_Position=projectionMatrix*viewMatrix*vec4(b,1.);}',
      fragmentShader: 'varying vec2 q;varying float f;void main(){float d=length(q);float a=smoothstep(.62,.8,d)*(1.-smoothstep(.84,1.,d));gl_FragColor=vec4(.82,.91,1.,a*f*.85);}' }));
    this.impacts.frustumCulled = false; this.impacts.renderOrder = 5; this.scene.add(this.impacts);
  }

  /* Scènes courtes : le haut et le bas de l'image s'effacent dans la couleur de la page */
  fondu() {
    const m = this.bord = new T.Mesh(new T.PlaneGeometry(2, 2), new T.ShaderMaterial({ transparent: true, depthTest: false, depthWrite: false,
      blending: 5, blendEquation: 100, blendSrc: 200, blendDst: 204, blendSrcAlpha: 200, blendDstAlpha: 204,   // l'image déjà dessinée est multipliée par l'opacité du voile
      vertexShader: 'varying float y;void main(){y=position.y*.5+.5;gl_Position=vec4(position.xy,0.,1.);}',
      fragmentShader: 'varying float y;void main(){gl_FragColor=vec4(0.,0.,0.,smoothstep(0.,.17,y)*smoothstep(0.,.12,1.-y));}' }));
    m.frustumCulled = false; m.renderOrder = 9; m.visible = false; this.scene.add(m);
  }

  /* Place chaque pièce pour la position p du film */
  applique(p) {
    const v = {}; for (const k in PISTES) v[k] = piste(PISTES[k], p);
    this.regle(v, p > 3.7 && p < 4.7, p > 4.55 && p < 5.75, p > 3);
  }
  // seul : on ne pose que l'étanchéité ; service : on remplace la lame abîmée ; clos : les ombres de contact ignorent les couches en vol
  regle(v, seul, service, clos) {
    const I = this.intro;
    const i1 = part(I, .08, .86), i2 = part(I, .3, .95), i3 = part(I, .34, 1);
    if (I < 1) { v.bard = Math.min(v.bard, i1); v.couv = Math.min(v.couv, i2); v.etan = Math.min(v.etan, i3); }
    this.v = v;
    for (const k of this.peaux) k.regle(v.bard);
    for (const k of this.murs) k.regle(v.bard);
    for (const k of this.toits) k.regle(v.couv);
    for (const k of this.couches) k.regle(part(v.etan, k.a, k.b));
    // la membrane descend repliée avec l'isolant, puis se déroule
    const u = seul ? part(v.etan, .55, 1) : 1, h = seul ? (1 - pose(part(v.etan, .24, .6))) * 4.6 : (1 - pose(part(v.etan, .5, 1))) * 4.6;
    this.deroule(u, h);
    for (const o of this.lettres) { const e = o.userData, t = part(v.bard, .68 + e.d, .9 + e.d * .45), g = pose(t); o.position.set(e.x, e.y + (1 - g) * 6.4, e.z + (1 - g) * 2.2); o.visible = t > 0 || v.bard < .02 || this.intro === 1; }
    const hb = (1 - pose(part(v.bard, .3, 1))) * 1.5; for (const o of this.bas) o.position.y = o.userData.y + hb;
    // service : la lame abîmée sort, la neuve prend sa place
    this.abimee.visible = service && v.repar < .62;
    if (service) {
      const e = this.lames.pieces[this.iAbimee], r = v.repar, sort = pose(part(r, 0, .5)), entre = pose(part(r, .4, 1));
      this.abimee.position.set(e.p.x + .015 + sort * 3.4, e.p.y - sort * sort * 1.2, e.p.z + sort * 2.2); this.abimee.rotation.setFromQuaternion(FACE.est); this.abimee.rotateX(-sort * .35);
      _p.copy(e.p); _p.x += (1 - entre) * 3.2 + (r < .4 ? 40 : 0); _p.y += (1 - entre) * 1.6;
      this.lames.m.setMatrixAt(this.iAbimee, _m.compose(_p, e.q, _s)); this.lames.m.instanceMatrix.needsUpdate = true; this.lames.etat = -1;
    }
    // matières et lumières
    const M = this.mat, w = v.mouille, N = v.nuit;
    M.membrane.roughness = mix(.8, .2, w); M.toit.roughness = mix(.38, .22, w); M.sombre.roughness = mix(.4, .3, w);
    M.jour.emissiveIntensity = N * 1.5; M.dome.emissiveIntensity = N * 1.4; M.vitre.emissiveIntensity = N * 1.9 + this.lueur.serv * 1.2; M.enseigne.emissiveIntensity = mix(.12, .95, N); M.enseigneB.emissiveIntensity = mix(.25, 1.3, N); this.dedans.intensity = N * 46;
    const jour = mix(1, .34, N) * mix(1, .62, v.pluie), arr = I < 1 ? doux(part(I, .35, 1)) : 1;
    this.scene.environmentIntensity = mix(.2, 1, arr) * mix(1, .5, N) * mix(1, .72, v.pluie);
    this.soleil.intensity = 3.1 * jour * mix(.04, 1, arr); this.contre.intensity = mix(1.5, 2.6, N) * mix(.7, 1, arr);
    this.pluie.material.uniforms.k.value = v.pluie; this.pluie.visible = this.impacts.visible = v.pluie > .01;
    this.reflet.material.uniforms.force.value = mix(.34, .62, w); this.reflet.material.uniforms.onde.value = v.pluie; this.ombre.material.opacity = .42 * mix(1, .45, N);
    for (const k in this.lueurs) if (k !== 'serv') for (const c of this.lueurs[k]) { const x = M[c]; if (c !== 'jour') { x.emissive.setRGB(.16, .42, 1); x.emissiveIntensity = this.lueur[k] * .55; } }
    COMMUN.ao.value = Math.min(v.bard, v.couv, clos ? 1 : v.etan);
    // les ombres ne changent que si une pièce bouge : la caméra seule ne les recalcule pas
    const o = [v.bard, v.couv, v.etan, v.repar, seul, service, I].join(); if (o !== this.ombres) { this.ombres = o; this.rendu.shadowMap.needsUpdate = true; }
  }

  camera(p) {
    const P = this.plans, k = borne(Math.floor(p), 0, P.length - 2), f = doux(part(p - k, .1, .9)), a = P[k], b = P[k + 1], I = 1 - doux(part(this.intro, 0, 1)), s = this.souris, vit = this.calme ? 0 : 1;
    const lie = (x, y) => mix(x, y, f), liste = (x, y) => x.map((v, i) => lie(v, y[i]));
    this.vise({
      az: lie(a.az, b.az) + (p - k - f) * 5 + I * 26 + s.cx * 3.2 + Math.sin(this.t * .16) * .8 * vit, el: lie(a.el, b.el) - I * 5 + s.cy * 1.6, c: liste(a.c, b.c),
      r: lie(a.r, b.r) * (1 - I * .22), f: lie(a.f, b.f), e: lie(a.e, b.e) + I * 2.4 + Math.sin(this.t * .22) * .14 * vit, place: liste(this.places[k], this.places[k + 1])
    });
  }
  vise({ az, el, c: cible, r, f, e, place: [ox, oy, fw, fh] }) {
    const c = this.cam, tan = Math.tan(f * DEG / 2), asp = this.L / this.H, D = Math.max(r / (tan * fh), r * 1.12 / (tan * asp * fw)), X = V(...cible), a = az * DEG, b = el * DEG;
    c.fov = f; c.aspect = asp; c.position.set(X.x + D * Math.cos(b) * Math.sin(a), Math.max(.6, X.y + D * Math.sin(b)), X.z + D * Math.cos(b) * Math.cos(a)); c.lookAt(X);
    c.setViewOffset(this.L, this.H, -ox * this.L, -oy * this.H, this.L, this.H); c.updateMatrixWorld();
    this.scene.environmentRotation.y = e;
  }

  taille(L, H, dpr, places) {
    if (places) this.places = places;
    if (this.L === L && this.H === H && this.dpr === dpr) return;   // changer la taille efface l'image : seulement si besoin
    this.L = L; this.H = H; this.dpr = dpr;
    this.rendu.setPixelRatio(dpr); this.rendu.setSize(L, H, false);
    const k = this.mobile ? .5 : FIN; this.miroir.setSize(Math.round(L * dpr * k), Math.round(H * dpr * k));
  }

  static get PLACES() { return PLACES; }

  static duree(k) { return SCENES[k].s; }

  /* Prépare les matières sans bloquer la page : certains téléphones mettent plus d'une seconde */
  async prepare() {
    const r = this.rendu; r.setRenderTarget(this.miroir); const a = r.compileAsync(this.scene, this.cam);
    r.setRenderTarget(null); await Promise.all([a, r.compileAsync(this.scene, this.cam)]);
  }

  /* L'ordinateur suivra-t-il ? On chronomètre quelques images complètes (lire un point oblige la carte graphique à tout finir).
     Rend la définition tenable avec une bonne marge, ou 0 si la 3D serait trop lourde. */
  async juge(L, H, max) {
    const g = this.rendu.getContext(), point = new Uint8Array(4), d = Math.min(1, max), temps = [];
    this.taille(L, H, d); this.p = this.cible = 2.3;   // gros plan et pièces en mouvement : le passage le plus lourd
    for (let i = 0; i < 6; i++) {
      await new Promise(requestAnimationFrame); const t = performance.now();
      this.vu = -1; this.ombres = ''; this.image(0); g.readPixels(0, 0, 1, 1, g.RGBA, g.UNSIGNED_BYTE, point);
      const ms = performance.now() - t; if (ms > (i ? 50 : 900) || g.isContextLost()) return 0; if (i > 1) temps.push(ms);   // les deux premières comptent les préparatifs
    }
    const q = (8 / temps.sort((a, b) => a - b)[1] - .25) / .75; return q < .9 ? 0 : Math.min(max, d * Math.sqrt(q));
  }
  libere() { this.rendu.dispose(); this.rendu.forceContextLoss(); }

  /* Éclaire doucement les parties choisies dans le devis ; rend vrai tant que la lumière change */
  eclaire(dt) {
    let bouge = false;
    for (const n in this.lueur) { const c = this.choix && this.choix.includes(n) ? 1 : 0, d = c - this.lueur[n]; if (Math.abs(d) > .002) { this.lueur[n] += d * (1 - Math.exp(-dt * 8)); bouge = true; } }
    return bouge;
  }

  /* Téléphone et tablette : dessine la scène k à l'avancement u. large : le bâtiment se range sur le côté, le texte tient en face */
  vignette(k, u, large) {
    const s = SCENES[k], a = PLANS[k], v = { ...FINI }, I = k ? 1 - doux(u) : 0, J = k ? 0 : 1 - doux(u), tour = s.tour || 0, choix = this.lueur;
    for (const n in s.t) v[n] = piste(s.t[n], u);
    this.intro = k ? 1 : u; this.t = u * s.s; this.vu = -1; this.bord.visible = true;
    if (k < 6) this.lueur = { bard: 0, couv: 0, etan: 0, serv: 0 };   // les travaux choisis ne s'éclairent que dans le devis
    this.regle(v, k === 4, k === 5, k > 2); this.lueur = choix;
    const c = { ...a, ...(large ? { place: s.cote } : s.haut) };
    if (s.nue) { for (const o of this.lettres) o.visible = false; this.ombres = ''; this.rendu.shadowMap.needsUpdate = true; }
    this.vise({ ...c, az: c.az + I * tour + J * 26, el: c.el - J * 5, r: c.r * (1 - I * .06 - J * .22), e: c.e + I * .7 + J * 2.4 });
    this.dessine();
  }

  /* Dessine une image du film ; rend vrai si le film bouge encore */
  image(dt) {
    this.bord.visible = false; this.t += dt; const s = this.souris, k = 1 - Math.exp(-dt * 7), k2 = 1 - Math.exp(-dt * 3);
    const avant = this.p; this.p += (this.cible - this.p) * k; if (Math.abs(this.cible - this.p) < .0004) this.p = this.cible;
    s.cx += (s.x - s.cx) * k2; s.cy += (s.y - s.cy) * k2;
    const bouge = this.eclaire(dt) || this.p !== avant || this.intro < 1 || this.p !== this.vu;
    if (bouge) { this.applique(this.p); this.vu = this.p; }
    this.camera(this.p); this.dessine(); return bouge;
  }
  dessine() {
    const r = this.rendu, u = this.pluie.material.uniforms; u.t.value = this.t; this.reflet.material.uniforms.t.value = this.t;
    // passe miroir
    const c = this.cam, m = this.camM, sc = this.scene, d = new T.Vector3(0, 0, -1).applyQuaternion(c.quaternion), haut = new T.Vector3(0, 1, 0).applyQuaternion(c.quaternion);
    m.position.set(c.position.x, -c.position.y, c.position.z); m.up.set(haut.x, -haut.y, haut.z);
    m.lookAt(m.position.x + d.x, m.position.y - d.y, m.position.z + d.z); m.projectionMatrix.copy(c.projectionMatrix); m.projectionMatrix.elements[8] *= -1; m.projectionMatrixInverse.copy(m.projectionMatrix).invert(); m.updateMatrixWorld();   // vue miroir : gauche et droite s'inversent
    this.matM.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(m.projectionMatrix).multiply(m.matrixWorldInverse);
    const cache = [this.ombre, this.contact, this.reflet, this.pluie, this.impacts, this.bord], vis = cache.map(o => o.visible); cache.forEach(o => o.visible = false);
    r.setRenderTarget(this.miroir); r.clear(); r.render(sc, m); r.setRenderTarget(null); cache.forEach((o, i) => o.visible = vis[i]);
    r.render(sc, c);
  }
};
})();

// La page BESI : coordonnées, bâtiment 3D, avant/après, galerie et demande de devis.
// Les réglages (téléphone, e-mail, photos…) sont dans config.js.
(() => {
const R = window.BESI || {}, $ = (s, d = document) => d.querySelector(s), $$ = (s, d = document) => [...d.querySelectorAll(s)];
const borne = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), mix = (a, b, t) => a + (b - a) * t;
const calme = matchMedia('(prefers-reduced-motion: reduce)').matches, etroit = matchMedia('(max-width: 760px)');
const fil = matchMedia('(max-width: 1020px), (pointer: coarse) and (max-width: 1400px)');   // téléphone et tablette, même condition que dans site.css
const memoire = { lit(k) { try { return sessionStorage.getItem(k); } catch { return null; } }, note(k, v) { try { v === null ? sessionStorage.removeItem(k) : sessionStorage.setItem(k, v); } catch { /* navigation privée */ } } };
const surGithub = /\.github\.io$/.test(location.hostname);   // lien de démonstration : le devis n'y envoie rien, et la page reste hors des moteurs de recherche
if (surGithub) { const m = document.createElement('meta'); m.name = 'robots'; m.content = 'noindex'; document.head.append(m); }

/* ------------------------------------------------------------------ coordonnées, reprises de config.js */
const chiffres = (R.telephone || '').replace(/[^\d+]/g, ''), telReel = chiffres.length > 7 && !/^\+?0+$/.test(chiffres);
const international = chiffres.startsWith('+') ? chiffres.slice(1) : chiffres.startsWith('00') ? chiffres.slice(2) : '33' + chiffres.slice(1);
const COMBINE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 3h4l2 5-2.500 1.800a12 12 0 005.700 5.700L16 13l5 2v4a2 2 0 01-2 2A16 16 0 013 5a2 2 0 012-2z"/></svg>';
for (const a of $$('[data-tel]')) {
  if (telReel) a.href = 'tel:+' + international;
  const texte = a.dataset.icone || R.telephone || 'Nous écrire';
  if (a.dataset.icone !== undefined) { a.innerHTML = COMBINE; a.append(texte); a.setAttribute('aria-label', 'Appeler BESI au ' + R.telephone); } else a.textContent = texte;
}
for (const e of $$('[data-champ]')) {
  const v = R[e.dataset.champ]; e.hidden = !v; if (!v) continue;
  e.textContent = v; if (e.dataset.champ === 'email') e.href = 'mailto:' + v;
}
{
  const s = R.societe || {}, dl = $('#mentions dl');
  const lignes = [['Société', ['BESI', s.forme, s.capital && 'au capital de ' + s.capital].filter(Boolean).join(', ')], ['Adresse', R.adresse], ['Téléphone', telReel && R.telephone], ['E-mail', R.email], ['SIRET', s.siret], ['TVA', s.tva], ['Assurance', R.assurance], ['Responsable de la publication', s.responsable], ['Hébergeur', s.hebergeur]];
  for (const [t, v] of lignes) { const dt = document.createElement('dt'), dd = document.createElement('dd'); dt.textContent = t; dd.textContent = v || 'À compléter'; dd.classList.toggle('vide', !v); dl.append(dt, dd); }
  $('#ouvre-mentions').onclick = () => $('#mentions').showModal(); $('#ferme-mentions').onclick = () => $('#mentions').close();
  $('#mentions').addEventListener('click', e => { if (e.target === e.currentTarget) e.currentTarget.close(); });
  if (telReel) { // fiche entreprise pour les moteurs de recherche
    const j = document.createElement('script'); j.type = 'application/ld+json';
    j.textContent = JSON.stringify({ '@context': 'https://schema.org', '@type': 'RoofingContractor', name: 'BESI', telephone: '+' + international, email: R.email || undefined, address: R.adresse || undefined, areaServed: R.zone || undefined, openingHours: undefined, description: $('meta[name=description]').content });
    document.head.append(j);
  }
}

/* ------------------------------------------------------------------ menu du téléphone */
const menu = $('#menu'), burger = $('#burger');
const bascule = o => { menu.classList.toggle('ouvert', o); burger.setAttribute('aria-expanded', o); document.documentElement.style.overflow = o ? 'hidden' : ''; };
burger.onclick = () => bascule(!menu.classList.contains('ouvert'));
menu.addEventListener('click', e => e.target.closest('a') && bascule(false));
addEventListener('keydown', e => { if (e.key === 'Escape' && menu.classList.contains('ouvert')) { bascule(false); burger.focus(); } });
etroit.addEventListener('change', () => bascule(false));

/* ------------------------------------------------------------------ ordinateur : le film suit le défilement */
const plateau = $('#plateau'), filmEl = $('#film'), chapitres = $$('.chapitre'), textes = chapitres.map(c => $('.legende', c)), devis = $('#devis'), mots = $$('.mots span'), tete = $('#tete');
let toile = $('#toile'), film = null, H = 1, L = 1, bornes = [], finFilm = 0, hautDevis = 0, dernierP = -1, visible = true;

function mesure() {
  H = innerHeight; if (fil.matches) return;
  L = plateau.clientWidth; const y = scrollY;
  bornes = chapitres.map((c, k) => { const r = c.getBoundingClientRect(), t = r.top + y; return { t, b: t + r.height - H, k }; });
  mots.forEach(m => { m.style.fontSize = '100px'; m.style.fontSize = (100 * L * 1.06 / m.offsetWidth).toFixed(1) + 'px'; });
  finFilm = filmEl.getBoundingClientRect().bottom + y; hautDevis = $('#realisations').getBoundingClientRect().bottom + y; dernierP = -1;
}
// Dans la partie devis, le bâtiment prend la place libre sous le numéro, quelle que soit la hauteur de l'écran
function places() {
  const P = window.Film.PLACES, [ox, , fw, max] = P[6], d = [...$('.appel').children].filter(e => e.offsetHeight).pop(), h = plateau.clientHeight;
  const a = parseFloat(getComputedStyle(devis).paddingTop) + d.offsetTop + d.offsetHeight + 16, b = H - 24, f = borne((b - a) / h / .65, .2, max), e = Math.min(f, L / h * fw / 1.12);
  return [...P.slice(0, 6), [ox, (a + b) / 2 / h + .025 * e - .5, fw, f]];
}
// Pendant qu'un texte est à l'écran, le film avance de k-0,3 à k+0,3 ; entre deux textes, la caméra voyage.
// Après le dernier chapitre, la scène reste de nuit : la photo de nuit qui suit prend le relais.
function position(y) {
  if (y > finFilm) return 6;
  let p = 0;
  for (const { t, b, k } of bornes) {
    const a = k ? k - .3 : 0;
    if (y < t) { if (k && y > t - H) p = mix(k - .7, a, (y - t + H) / H); break; }
    p = mix(a, k + .3, borne((y - t) / Math.max(1, b - t)));
  }
  return p;
}
const DECORS = [['#2f78e6', '#0f4bb0', '#052560', 66], ['#3b86f2', '#1456c4', '#062a6b', 62], ['#4a93f7', '#1a5fd0', '#083180', 38], ['#3f8bf5', '#1558c8', '#072c72', 64], ['#3f69ad', '#1a3f7e', '#071f47', 40], ['#153d90', '#08235c', '#020d27', 36], ['#2f78e6', '#0f4bb0', '#052560', 30]]
  .map(([a, b, c, x]) => [...[a, b, c].map(h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16))), x]);
function decor(p) {
  const k = borne(Math.floor(p), 0, 5), f = borne((p - k - .2) / .6), A = DECORS[k], B = DECORS[k + 1];
  for (let i = 0; i < 3; i++) plateau.style.setProperty('--c' + (i + 1), `rgb(${A[i].map((v, j) => Math.round(mix(v, B[i][j], f))).join()})`);
  plateau.style.setProperty('--fx', mix(A[3], B[3], f).toFixed(1) + '%');
  // entre deux chapitres, le nom du suivant traverse l'écran derrière le bâtiment
  if (!calme) mots.forEach((m, j) => {
    const i = j % 4, d = (p - (i + 1.5)) / .15, o = borne((1 - Math.abs(d)) * 3.2);
    m.style.opacity = o.toFixed(3); if (o) m.style.transform = `translate3d(${(-50 - d * 30).toFixed(2)}%,-50%,0)`;
  });
}
function legendes(y) {
  for (const { t, b, k } of bornes) {
    const e = borne((y - t + H * .2) / (H * .16)), s = borne((y - b - H * .01) / (H * .12)), l = textes[k];
    if (k) chapitres[k].classList.toggle('la', y > t - H * .2);
    l.style.opacity = (k ? Math.min(e, 1 - s) : 1 - s).toFixed(3); l.style.visibility = y > b + H || y < t - H ? 'hidden' : '';
  }
}

function defile() {
  const y = scrollY;
  if (fil.matches) { tete.classList.toggle('pose', y > 24); return; }
  const surScene = y < finFilm - 1 || y + H > hautDevis;
  tete.classList.toggle('pose', y > finFilm - 90);
  if (surScene !== visible) { visible = surScene; plateau.classList.toggle('cache', !visible); }
  if (!visible) return;
  const p = position(y);
  if (p !== dernierP) {
    if (film) { film.cible = calme ? (p >= 5.95 ? 6 : Math.round(p) + (p > .5 ? .16 : 0)) : p; if (Math.abs(p - dernierP) > 2 || dernierP < 0 || calme) film.p = film.cible; }
    decor(p); plateau.style.setProperty('--voile', borne((p - .45) / .3) * (p > 5.9 ? 0 : 1)); dernierP = p;
  }
  legendes(y); reveille();
}

// boucle d'images : seulement quand la scène est visible
let boucle = 0, avant = 0, dpr = 1, cadence = 16, compte = 0, debutIntro = 0, essai = null, stable = false;
const plafond = () => Math.min(devicePixelRatio || 1, 2, fil.matches ? 2 : Math.sqrt(8.3e6 / (L * plateau.clientHeight)));
const cadre = () => film && !fil.matches && film.taille(L, plateau.clientHeight, dpr, places());
// qualité adaptée à l'appareil : si les images traînent, on baisse la définition
function adapte(ms) {
  if (ms >= 100) return;
  cadence += (ms - cadence) * (fil.matches ? .16 : .06); if (++compte <= (fil.matches ? 14 : 50)) return; compte = 0;
  if (essai && cadence < essai.cadence * .85) essai = null;   // la baisse a servi
  if (stable) return;
  if (essai && (essai.n > 1 || dpr <= .8)) { dpr = essai.dpr; essai = null; stable = true; }   // deux baisses sans effet : c'est l'appareil qui limite les images (économie d'énergie), on remonte et on n'y touche plus
  else if (cadence > 25 && dpr > .8) { essai ||= { dpr, cadence, n: 0 }; essai.n++; dpr = Math.max(.8, dpr * .82); }
  else if (cadence < 12 && dpr < plafond() * .98) dpr = Math.min(plafond(), dpr * 1.1);
  else return;
  cadre();
}
function reveille() { if (film && !boucle && visible && !fil.matches) { avant = performance.now(); boucle = requestAnimationFrame(image); } }
function image(t) {
  boucle = 0; if (!film || !visible || fil.matches) return;
  const ms = Math.min(100, t - avant); avant = t;
  if (film.intro < 1) film.intro = borne((t - (debutIntro ||= t)) / 2600);
  const bouge = film.image(ms / 1000); if (bouge) adapte(ms);
  if (calme && !bouge) return;
  boucle = requestAnimationFrame(image);
}

/* ------------------------------------------------------------------ téléphone et tablette : une scène courte par métier */
// La page défile normalement. Quand une image arrive à l'écran, sa scène se joue une fois toute seule, puis reste posée.
// Un seul moteur 3D passe d'une image à l'autre ; chaque scène terminée est gardée en photo, donc rien ne tourne pendant la lecture.
// Sur téléphone, le début de chaque scène est une image du dossier img : elle est là tout de suite, même si le réseau est lent.
const vues = $$('.vue').map(e => ({ e, k: +e.dataset.vue, debut: $('.debut', e), photo: e.appendChild(document.createElement('canvas')), part: 0, depuis: 0, faite: calme || e.dataset.vue === '6', etat: -1 }));   // etat de la photo : -1 vide, 0 début, 1 fin
const libre = window.requestIdleCallback ? f => requestIdleCallback(f, { timeout: 120 }) : f => setTimeout(f, 24);
let enCours = null, depart = 0, attente = 0, lueur = 0, pretDepuis = 0;

function pose(v, u, def) { film.taille(v.e.clientWidth, v.e.clientHeight, def); film.vignette(v.k, u, v.large); }
function photographie(v, u) {   // la dernière image est tirée à la définition réelle de l'écran
  if (v.k > 5) film.eclaire(9);
  pose(v, u, u ? Math.min(devicePixelRatio || 1, 3, Math.sqrt(5e6 / (v.e.clientWidth * v.e.clientHeight))) : dpr);
  v.photo.width = toile.width; v.photo.height = toile.height; v.photo.getContext('2d').drawImage(toile, 0, 0); v.etat = u; v.e.classList.add('pleine'); v.e.classList.toggle('faite', !!u);
}
function joue(v) { enCours = v; depart = 0; pose(v, 0, dpr); v.e.append(toile); v.e.classList.add('pleine', 'joue'); requestAnimationFrame(anime); }
function anime(t) {
  const v = enCours; if (!v || !film || !fil.matches) return;
  if (!depart) depart = avant = t;
  const u = borne((t - depart) / 1000 / window.Film.duree(v.k)), ms = t - avant; avant = t;
  if (u < 1 && v.part > .03) { pose(v, u, dpr); if (ms) adapte(ms); requestAnimationFrame(anime); return; }
  enCours = null; v.faite = true; photographie(v, 1); toile.remove(); v.e.classList.remove('joue'); suivant();
}
function suivant() {
  if (!film || !fil.matches || enCours || lueur) return;
  const la = vues.filter(v => v.e.clientWidth), reste = la.filter(v => v.etat !== +v.faite && (v.faite || v.k && (v.large || !v.debut))), prete = la.filter(v => !v.faite && v.depuis).sort((a, b) => b.part - a.part)[0];
  // l'ouverture attend que les autres images soient prêtes : on peut ensuite descendre aussi vite qu'on veut, rien n'est vide
  if (prete && (prete.k || !reste.length || performance.now() - pretDepuis > 900)) {
    // une image traversée à toute vitesse ne démarre pas : on attend que le doigt ralentisse
    if (performance.now() - prete.depuis > 140) joue(prete); else if (!attente) attente = setTimeout(() => { attente = 0; suivant(); }, 150);
    return;
  }
  if (attente || !reste.length) return;
  attente = -1; libre(() => {
    attente = 0; if (!film || !fil.matches || enCours || lueur) return;
    const loin = v => { const r = v.e.getBoundingClientRect(); return Math.abs(r.top + r.height / 2 - H / 2); }, v = reste.filter(v => v.e.clientWidth && v.etat !== +v.faite).sort((a, b) => loin(a) - loin(b))[0];
    if (v) photographie(v, +v.faite); suivant();
  });
}
// tablette : à côté du formulaire, le bâtiment éclaire les travaux choisis
function eclaire() {
  const v = vues[6]; if (enCours || lueur || v.etat < 0 || !v.e.clientWidth) return;
  let t0 = performance.now(); v.e.append(toile); v.e.classList.add('joue');
  const pas = t => { lueur = 0; if (!film || !fil.matches || enCours) return; const encore = film.eclaire(Math.min(.1, (t - t0) / 1000)); t0 = t; if (encore) { pose(v, 1, dpr); lueur = requestAnimationFrame(pas); } else { photographie(v, 1); toile.remove(); v.e.classList.remove('joue'); suivant(); } };
  pose(v, 1, dpr); lueur = requestAnimationFrame(pas);
}
const pas20 = Array.from({ length: 21 }, (_, i) => i / 20);
const oeil = new IntersectionObserver(l => {
  for (const { target, boundingClientRect: r, intersectionRect: i } of l) {
    // l'en-tête et la barre du bas cachent un peu d'image : on ne compte que ce qui se voit vraiment
    const v = vues[target.dataset.vue], h = Math.min(r.height, innerHeight - 118), net = Math.min(i.height, Math.min(r.bottom, innerHeight - 62) - Math.max(r.top, 56));
    v.part = h > 0 ? borne(net / h) : 0; v.depuis = v.part > .55 ? v.depuis || performance.now() : 0;
  }
  suivant();
}, { threshold: pas20 });
const lecteur = new IntersectionObserver(l => { for (const e of l) if (e.isIntersecting && fil.matches) e.target.closest('.chapitre').classList.add('la'); });
const formats = new ResizeObserver(l => { for (const e of l) { const v = vues[e.target.dataset.vue], f = e.contentRect.width + 'x' + e.contentRect.height; if (v.f && v.f !== f) v.etat = -1; v.f = f; v.large = getComputedStyle(v.e).position === 'absolute'; } suivant(); });

/* ------------------------------------------------------------------ mise en route, et passage d'un mode à l'autre */
function installe() {
  cancelAnimationFrame(boucle); boucle = 0; enCours = null;
  for (const o of [oeil, lecteur, formats]) o.disconnect();
  if (fil.matches) {
    for (const t of textes) t.style.opacity = t.style.visibility = '';
    if (film) toile.remove();
    for (const v of vues) { v.part = v.depuis = 0; v.large = getComputedStyle(v.e).position === 'absolute'; if (v.debut && !v.large) v.debut.loading = 'eager'; v.e.classList.remove('joue'); oeil.observe(v.e); formats.observe(v.e); } for (const t of textes) lecteur.observe(t);
  } else if (film) { if (toile.parentElement !== plateau) plateau.insertBefore(toile, $('#secours')); if (vues[0].faite) film.intro = 1; film.vu = -1; }
  mesure(); dpr = plafond(); cadre(); defile(); suivant();
}
function secours() {   // pas de 3D sur cet appareil : des images fixes prennent la place
  film = null; toile.remove();
  if (!fil.matches) { const i = $('#secours'); i.src = i.dataset.src; i.hidden = false; return; }
  for (const v of vues) if (v.etat < 1 && v.e.clientWidth) { const i = new Image(); i.src = v.e.dataset.secours; i.alt = ''; v.e.replaceChildren(i); v.e.classList.add('pleine'); v.etat = 1; }
}
let essais = 0;
function perdu() {   // le téléphone a repris la mémoire graphique : les images déjà posées restent, le reste repart d'un moteur neuf
  film = null; enCours = null; lueur = 0; const t = toile.cloneNode(); toile.replaceWith(t); toile = t; if (fil.matches) toile.remove();
  if (essais++ < 2) setTimeout(lance, 400); else secours();
}

const charge = src => new Promise((oui, non) => { const s = document.createElement('script'); s.src = src; s.onload = oui; s.onerror = () => non(new Error(src)); document.head.append(s); });
async function lance() {
  try {
    if (!window.Film) { await charge('js/vendor/three.js'); await charge('js/scene.js'); }
    const f = new window.Film(toile, { mobile: etroit.matches || matchMedia('(pointer: coarse)').matches, calme });
    toile.addEventListener('webglcontextlost', perdu);
    if (fil.matches) await f.prepare();
    const vu = calme || scrollY > 200 || memoire.lit('besi-vu'); memoire.note('besi-vu', '1');
    film = f; pretDepuis = performance.now(); film.intro = vu ? 1 : 0; vues[0].faite ||= !!vu; dernierP = -1; installe();
    if (!fil.matches) { film.image(0); vues[0].faite = true; }
    toile.classList.add('prete'); surligne(); reveille();
  } catch (e) { console.warn('Affichage 3D indisponible, images fixes à la place.', e); secours(); }
}

{ // trame très fine : évite les bandes visibles dans les grands dégradés bleus
  const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'), d = x.createImageData(128, 128);
  for (let i = 0; i < d.data.length; i += 4) { d.data[i] = d.data[i + 1] = d.data[i + 2] = Math.random() * 255; d.data[i + 3] = 5; }
  x.putImageData(d, 0, 0); document.documentElement.style.setProperty('--trame', `url(${c.toDataURL()})`);
}
installe();
addEventListener('scroll', defile, { passive: true });
fil.addEventListener('change', () => { installe(); if (!film) { if (window.Film) secours(); } else { toile.classList.add('prete'); surligne(); reveille(); } });
// au clavier, le numéro peut recevoir le focus alors que la page blanche le cache encore : on la lève
$('.appel').addEventListener('focusin', e => { if (!fil.matches && scrollY < hautDevis - 1 && e.target.matches(':focus-visible')) scrollTo({ top: hautDevis, behavior: 'instant' }); });
const remesure = () => { mesure(); if (film && !fil.matches) { dpr = Math.min(dpr, plafond()); cadre(); film.vu = -1; } defile(); };
new ResizeObserver(remesure).observe(plateau); new ResizeObserver(remesure).observe($('#contenu'));
if (matchMedia('(hover: hover)').matches && !calme) addEventListener('pointermove', e => { if (film) { film.souris.x = e.clientX / innerWidth * 2 - 1; film.souris.y = e.clientY / innerHeight * 2 - 1; } }, { passive: true });
if (document.fonts) document.fonts.ready.then(remesure);
Promise.race([document.fonts ? document.fonts.load('700 40px Anybody') : 0, new Promise(r => setTimeout(r, 900))]).finally(() => requestAnimationFrame(() => document.body.classList.remove('attend')));
lance();

/* ------------------------------------------------------------------ apparitions : les panneaux coulissent dans leur rail */
if (!calme && 'IntersectionObserver' in window) {
  const o = new IntersectionObserver(l => l.forEach(e => { if (e.isIntersecting) { e.target.classList.add('vu'); o.unobserve(e.target); } }), { threshold: .12, rootMargin: '0px 0px -6% 0px' });
  $$('.facade li').forEach((e, i) => { e.style.setProperty('--i', i); e.classList.add('volet'); o.observe(e); });
}

/* ------------------------------------------------------------------ avant / après */
{
  const f = $('.compare'), c = $('#curseur'); let touche = false;
  const regle = v => f.style.setProperty('--x', v + '%'), dit = () => c.setAttribute('aria-valuetext', `${Math.round(c.value)} % avant, ${100 - Math.round(c.value)} % après`);
  c.addEventListener('input', () => { touche = true; regle(c.value); dit(); }); dit();
  c.addEventListener('keydown', () => f.classList.remove('souris'));   // le contour de repérage ne sert qu'au clavier
  // au doigt ou à la souris, n'importe où sur l'image ; un geste vertical fait défiler la page normalement
  let depart = null; const pose = x => { const r = f.getBoundingClientRect(); touche = true; c.value = borne((x - r.left) / r.width) * 100; regle(c.value); dit(); };
  f.addEventListener('pointerdown', e => { if (e.button) return; depart = [e.clientX, e.clientY]; f.classList.add('tire', 'souris'); f.setPointerCapture(e.pointerId); if (e.pointerType === 'mouse') { pose(e.clientX); e.preventDefault(); c.focus({ preventScroll: true }); } });
  f.addEventListener('pointermove', e => { if (!depart) return; const [x, y] = depart, dx = Math.abs(e.clientX - x); if (e.pointerType === 'mouse' || dx > 8 && dx > Math.abs(e.clientY - y) * 1.3) { depart = [-99, y]; pose(e.clientX); } });
  for (const n of ['pointerup', 'pointercancel']) f.addEventListener(n, e => { if (depart && n === 'pointerup') pose(e.clientX); depart = null; f.classList.remove('tire'); });
  // à la première apparition, la peau neuve recouvre l'ancienne, puis la main revient au visiteur
  if (!calme && 'IntersectionObserver' in window) {
    regle(c.value = 94); const o = new IntersectionObserver(([e]) => {
      if (!e.isIntersecting) return; o.disconnect(); const t0 = performance.now();
      const pas = t => { if (touche) return; const k = borne((t - t0 - 250) / 1500), v = mix(94, 50, 1 - Math.pow(1 - k, 4)); c.value = v; regle(v); if (k < 1) requestAnimationFrame(pas); else dit(); }; requestAnimationFrame(pas);
    }, { threshold: .55 }); o.observe(f);
  }
}

/* ------------------------------------------------------------------ réalisations */
{
  const g = $('#galerie');
  if (R.photos && R.photos.length) {
    g.replaceChildren(...R.photos.map(p => { const f = document.createElement('figure'), i = new Image(), l = document.createElement('figcaption'); i.src = p.image; i.alt = p.titre || 'Chantier BESI'; i.loading = 'lazy'; l.textContent = p.titre || ''; if (p.lieu) { const s = document.createElement('small'); s.textContent = p.lieu; l.append(s); } f.append(i, l); return f; }));
    $('#note-photos').hidden = true;
  }
  const b = $$('.fleches button'), etat = () => { b[0].disabled = g.scrollLeft < 8; b[1].disabled = g.scrollLeft > g.scrollWidth - g.clientWidth - 8; };
  b.forEach(x => x.onclick = () => g.scrollBy({ left: x.dataset.pas * (g.firstElementChild.offsetWidth + 6), behavior: calme ? 'auto' : 'smooth' }));
  g.addEventListener('scroll', etat, { passive: true }); new ResizeObserver(etat).observe(g); etat();
}

/* ------------------------------------------------------------------ demande de devis */
const F = $('#formulaire'), etapes = $$('[data-etape]', F), fin = $('.fin', F), suite = $('#suite'), retour = $('#retour'), rail = $$('.rail li', F);
let etape = 0;
const surfaceM2 = v => { const m = 20 * Math.pow(500, v / 100), pas = m < 100 ? 10 : m < 1000 ? 50 : m < 3000 ? 100 : 500; return Math.round(m / pas) * pas; };
const surfaceTexte = () => (+F.surface.value >= 100 ? 'plus de ' : '') + surfaceM2(+F.surface.value).toLocaleString('fr-FR') + '\u00a0m²';
function surligne() {
  const v = $$('[name=travaux]:checked', F).map(e => e.dataset.vue); if (film) { film.choix = v.length ? v : null; fil.matches ? eclaire() : reveille(); }
}
const litSurface = () => { $('#surface-lue').textContent = surfaceTexte(); F.surface.style.setProperty('--s', F.surface.value + '%'); F.surface.setAttribute('aria-valuetext', surfaceTexte()); };
const erreur = (champ, oui) => { const e = champ.parentElement.querySelector('.erreur') || champ.closest('fieldset').querySelector('.erreur'); if (e) e.hidden = !oui; if (champ.type !== 'checkbox') { oui ? champ.setAttribute('aria-invalid', 'true') : champ.removeAttribute('aria-invalid'); } return !oui; };
const juste = {
  travaux: () => $$('[name=travaux]:checked', F).length > 0, ville: () => F.ville.value.trim().length > 1, nom: () => F.nom.value.trim().length > 1,
  // mêmes règles que devis.php : ce que la page accepte, le serveur doit l'accepter
  tel: () => /^\+?\d{10,15}$/.test(F.tel.value.replace(/[^\d+]/g, '')),
  mel: () => /^[\w!#$%&'*+/=?^`{|}~-]+(\.[\w!#$%&'*+/=?^`{|}~-]+)*@([a-z\d]([a-z\d-]*[a-z\d])?\.)+[a-z]{2,}$/i.test(F.mel.value.trim())
};
const CONTROLES = [['travaux'], ['ville'], ['nom', 'tel', 'mel']];
function verifie(k) {
  let premier = null;
  for (const n of CONTROLES[k]) { const c = n === 'travaux' ? $('#t-bardage') : F[n], ok = juste[n](); erreur(c, !ok); if (!ok) premier ||= c; }
  if (premier) {   // le champ à corriger et son message doivent se voir, pas rester sous l'en-tête
    const e = $('.erreur:not([hidden])', etapes[k]); premier.focus({ preventScroll: true });
    if (premier.getBoundingClientRect().top < 110 || e.getBoundingClientRect().bottom > innerHeight - 80) e.scrollIntoView({ block: 'center', behavior: calme ? 'auto' : 'smooth' });
    F.classList.remove('secoue'); void F.offsetWidth; F.classList.add('secoue');
  }
  return !premier;
}
function montre(k, sens = 1, silencieux) {
  etape = k; etapes.forEach((f, i) => { f.hidden = i !== k; f.classList.remove('entre', 'revient'); if (i === k && !silencieux) f.classList.add(sens > 0 ? 'entre' : 'revient'); });
  fin.hidden = k < 3; rail.forEach((l, i) => { l.classList.toggle('fait', i <= k); i === k ? l.setAttribute('aria-current', 'step') : l.removeAttribute('aria-current'); });
  retour.hidden = !k; retour.textContent = k > 2 ? 'Modifier' : 'Retour'; suite.hidden = k > 2; suite.textContent = k < 2 ? 'Continuer' : R.envoi ? 'Envoyer ma demande' : 'Préparer ma demande';
  if (silencieux) return;
  const l = k < 3 ? etapes[k].querySelector('legend') : fin; l.tabIndex = -1; l.focus({ preventScroll: true });
  const y = F.getBoundingClientRect().top; if (y < 60 || y > H * .5) scrollTo({ top: scrollY + y - (etroit.matches ? 76 : 100), behavior: calme ? 'auto' : 'smooth' });
}
const valeurs = () => ({ travaux: $$('[name=travaux]:checked', F).map(e => e.value), batiment: ($('[name=batiment]:checked', F) || {}).value || '', surface: F.surface.value, ville: F.ville.value, delai: F.delai.value, nom: F.nom.value, tel: F.tel.value, mel: F.mel.value, message: F.message.value });
const garde = () => memoire.note('besi-devis', JSON.stringify({ etape: Math.min(etape, 2), v: valeurs(), photos: photos.length }));

/* photos du client : réduites sur son appareil (envoi rapide, sans le lieu de la prise de vue), puis jointes au mail */
const MAX_PHOTOS = 6, album = $('#vignettes'), entree = $('#photos'), photos = [];
let atelier = Promise.resolve();   // elles se préparent une par une, pour ne pas saturer un téléphone
const pl = (n, un, des) => n > 1 ? des : un;
const ditPhotos = t => { const e = $('.photos .erreur', F); e.textContent = t; e.hidden = !t; };
async function reduit(f) {
  const u = URL.createObjectURL(f), i = new Image();
  try {
    await new Promise((oui, non) => { i.onload = oui; i.onerror = () => non(new Error('photo illisible')); i.src = u; });
    const k = Math.min(1, 1920 / Math.max(i.naturalWidth, i.naturalHeight)), c = document.createElement('canvas'), x = c.getContext('2d');
    c.width = Math.round(i.naturalWidth * k); c.height = Math.round(i.naturalHeight * k);
    x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); x.imageSmoothingQuality = 'high'; x.drawImage(i, 0, 0, c.width, c.height);
    let jpeg; for (const q of [.82, .68, .5]) { jpeg = await new Promise(r => c.toBlob(r, 'image/jpeg', q)); if (!jpeg || jpeg.size < 8e5) break; }
    if (!jpeg) throw new Error('photo illisible');
    return [jpeg, c];
  } finally { URL.revokeObjectURL(u); }
}
function comptePhotos() {
  const n = photos.length; $('#nb-photos').textContent = n ? `${n} sur ${MAX_PHOTOS}` : ''; album.lastElementChild.hidden = n >= MAX_PHOTOS;
  photos.forEach((p, i) => { p.toile.setAttribute('aria-label', `Photo ${i + 1}`); p.croix.setAttribute('aria-label', `Retirer la photo ${i + 1}`); });
}
function retirePhoto(p) {
  const i = photos.indexOf(p); if (i < 0) return;
  const actif = p.boite.contains(document.activeElement); photos.splice(i, 1); p.boite.remove(); comptePhotos(); garde();
  if (actif) (photos[Math.min(i, photos.length - 1)] || { croix: entree }).croix.focus();
}
function ajoutePhotos(fichiers) {
  const place = MAX_PHOTOS - photos.length; ditPhotos(fichiers.length > place ? `${MAX_PHOTOS} photos au plus : les autres n’ont pas été ajoutées.` : '');
  for (const f of fichiers.slice(0, place)) {
    const p = { boite: document.createElement('div'), toile: document.createElement('canvas'), croix: document.createElement('button'), jpeg: null };
    p.boite.className = 'vignette attend'; p.toile.setAttribute('role', 'img'); p.croix.type = 'button'; p.croix.onclick = () => { ditPhotos(''); retirePhoto(p); };
    p.boite.append(p.toile, p.croix); album.insertBefore(p.boite, album.lastElementChild); photos.push(p);
    atelier = atelier.then(async () => {
      if (!photos.includes(p)) return;   // retirée avant d'être prête
      try {
        const [jpeg, c] = await reduit(f), m = Math.min(c.width, c.height); p.jpeg = jpeg; p.toile.width = p.toile.height = 264;
        p.toile.getContext('2d').drawImage(c, (c.width - m) / 2, (c.height - m) / 2, m, m, 0, 0, 264, 264); c.width = c.height = 0; p.boite.classList.remove('attend');
      } catch (e) { retirePhoto(p); ditPhotos(`«\u00a0${f.name}\u00a0» ne peut pas être lue. Choisissez une photo en JPEG ou PNG.`); }
    });
  }
  comptePhotos(); garde();
}
entree.addEventListener('click', () => { entree.value = ''; });   // la même photo peut être choisie à nouveau
entree.addEventListener('change', () => ajoutePhotos([...entree.files]));
const nomPhoto = i => (F.nom.value.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 40) || 'photo') + `-${i + 1}.jpg`;
const LIGNE_PHOTOS = {
  jointes: n => `Photos : ${n} en ${pl(n, 'pièce jointe', 'pièces jointes')}`,
  ajouter: n => `Photos : ${n} à ajouter à ce message`,
  perdues: n => `Photos : ${n}, qui ${pl(n, 'n’a pas pu partir. Demandez-la', 'n’ont pas pu partir. Demandez-les')} en répondant à ce mail.`
};

// Un seul texte et un seul objet, que la demande parte toute seule, par la messagerie du client ou par WhatsApp
const simple = s => s.replace(/[\u200e\u200f\u202a-\u202e\u2066-\u2069]/g, '').replace(/[\u00a0\u202f]/g, ' ');   // un numéro copié depuis des contacts contient des caractères invisibles
const objet = () => { const v = valeurs(); return simple(`Devis : ${v.travaux.join(', ')}, ${v.ville.trim()}, ${surfaceTexte()}`); };
function texte(sort) {   // sort : ce que deviennent les photos
  const v = valeurs();
  return simple(['Bonjour, je souhaite un devis gratuit.', '', 'Travaux : ' + v.travaux.join(', '), v.batiment ? 'Bâtiment : ' + v.batiment : null, 'Surface : environ ' + surfaceTexte(), 'Ville : ' + v.ville.trim(), 'Délai : ' + v.delai, v.message.trim() ? 'Précisions : ' + v.message.trim() : null, photos.length ? LIGNE_PHOTOS[sort](photos.length) : null, '', 'Nom : ' + v.nom.trim(), 'Téléphone : ' + v.tel.trim(), v.mel.trim() ? 'E-mail : ' + v.mel.trim() : null].filter(l => l !== null).join('\n'));
}
function moyens() {
  const t = texte('ajouter'), e = encodeURIComponent(t), l = [];
  if (R.email) l.push(['E-mail', `mailto:${R.email}?subject=${encodeURIComponent(objet())}&body=${e}`]);
  if (telReel && R.whatsapp) l.push(['WhatsApp', `https://wa.me/${international}?text=${e}`]);
  if (telReel && R.sms) l.push(['SMS', `sms:+${international}?&body=${e}`]);
  const ecrit = l.length; if (telReel && !ecrit) l.push(['Appeler le ' + R.telephone, 'tel:+' + international]);
  const b = l.map(([n, h], i) => { const a = document.createElement('a'); a.className = 'bouton ' + (i ? 'trait sombre' : 'plein'); a.href = h; a.textContent = n; if (h.startsWith('https')) { a.target = '_blank'; a.rel = 'noopener'; } return a; });
  const c = document.createElement('button'); c.type = 'button'; c.className = 'bouton ' + (l.length ? 'trait sombre' : 'plein'); c.textContent = 'Copier le texte';
  c.onclick = async () => { try { await navigator.clipboard.writeText(t); } catch { const s = getSelection(), r = document.createRange(); r.selectNodeContents($('#recap')); s.removeAllRanges(); s.addRange(r); try { if (!document.execCommand('copy')) { c.textContent = 'Texte sélectionné'; return; } } catch { return; } s.removeAllRanges(); } c.textContent = 'Texte copié'; setTimeout(() => c.textContent = 'Copier le texte', 2500); };
  $('.envois', F).replaceChildren(...b, c); $('.envois', F).hidden = false; $('#recap').textContent = t; $('#recap').hidden = false; $('.coche', F).style.display = 'none';
  return ecrit ? 'Il ne reste qu’à l’envoyer : choisissez comment, le message est déjà rédigé.' + (photos.length ? pl(photos.length, ' Ajoutez-y votre photo.', ' Ajoutez-y vos photos.') : '') : telReel ? `Appelez-nous au ${R.telephone} : vos réponses sont résumées ci-dessous.` : 'Le numéro et l’e-mail de BESI ne sont pas encore renseignés sur ce site : la demande ne peut pas encore partir. Vous pouvez copier le texte.';
}
function conclut(titre, mot) { $('h3', fin).textContent = titre; $('p', fin).textContent = mot; montre(3); }
// aperçu, lien de démonstration, ou site ouvert par double-clic : rien ne peut partir, on montre le mail que l'entreprise recevra
function demontre() {
  const b = document.createElement('b'); b.textContent = `${F.nom.value.trim()} (site BESI)\n${objet()}`;
  const j = document.createElement('span'); j.className = 'jointes'; j.append(...photos.map(p => { const c = document.createElement('canvas'); c.width = c.height = 264; c.getContext('2d').drawImage(p.toile, 0, 0); return c; }));
  $('#recap').replaceChildren(b, texte('jointes'), ...photos.length ? [j] : []); $('#recap').hidden = false; $('.envois', F).hidden = true; $('.coche', F).style.display = 'none';
  conclut('Le mail que vous recevrez', 'Ceci est un aperçu\u00a0: rien n’est parti. Sur le site en ligne, le client voit «\u00a0Demande envoyée\u00a0» et ce message arrive dans votre boîte. «\u00a0Répondre\u00a0» lui écrit directement.');
}
// envoi avec avancement ; quand plus rien ne passe (réseau trop faible), on n'attend pas sans fin
const poste = (d, patience, avance) => new Promise((oui, non) => {
  const x = new XMLHttpRequest(); let t; const vit = () => { clearTimeout(t); t = setTimeout(() => x.abort(), patience); };
  x.open('POST', R.envoi); x.setRequestHeader('Accept', 'application/json'); x.responseType = 'json';
  x.upload.onprogress = e => { vit(); if (e.lengthComputable) avance(e.loaded / e.total); };
  x.onload = () => x.status === 200 && x.response && x.response.ok ? oui() : non(new Error((x.response || {}).erreur || x.status));
  x.onerror = x.onabort = () => non(new Error('réseau')); x.onloadend = () => clearTimeout(t); vit(); x.send(d);
});
async function envoie() {
  const attente = p => { suite.textContent = 'Envoi en cours…' + (p > 0 && p < 1 ? ` ${Math.round(p * 100)}\u00a0%` : ''); };
  suite.disabled = true; attente(); await atelier; const n = photos.length;
  try {
    if (R.envoi === 'apercu' || R.envoi && (surGithub || location.protocol === 'file:')) return demontre();
    for (const avec of !R.envoi ? [] : n ? [true, false] : [false]) {   // si les photos ne passent pas, la demande part quand même
      const d = new FormData(F); d.set('objet', objet()); d.set('texte', texte(avec ? 'jointes' : 'perdues')); d.set('nb_photos', avec ? n : 0);
      if (avec) photos.forEach((p, i) => d.append('photos[]', p.jpeg, nomPhoto(i)));
      attente(); try { await poste(d, avec ? 20000 : 12000, avec ? attente : () => {}); } catch (e) { console.warn('Envoi du devis :', e); continue; }
      const reponse = `Nous vous répondons par e-mail à ${F.mel.value.trim()}, ou par téléphone au ${F.tel.value.trim()}.`;
      $('#recap').hidden = $('.envois', F).hidden = true; $('.coche', F).style.display = '';
      conclut('Demande envoyée', !n ? `Merci. ${reponse}` : avec ? `Merci, votre demande et ${pl(n, 'votre photo', `vos ${n} photos`)} sont bien parties. ${reponse}` : `Merci. ${reponse} ${pl(n, 'Votre photo n’a pas pu partir : envoyez-la', 'Vos photos n’ont pas pu partir : envoyez-les')} en répondant à notre e-mail.`);
      retour.hidden = true; F.reset(); [...photos].forEach(retirePhoto); ditPhotos(''); litSurface(); surligne(); memoire.note('besi-devis', null); return;
    }
    conclut('Votre demande est prête', moyens());   // pas de PHP ou panne : le client envoie sa demande avec sa messagerie
  } finally { suite.disabled = false; }
}
F.addEventListener('submit', e => { e.preventDefault(); if (etape > 2 || !verifie(etape)) return; if (etape < 2) { montre(etape + 1); garde(); } else envoie(); });
retour.onclick = () => { montre(etape > 2 ? 0 : etape - 1, -1); garde(); };
F.addEventListener('input', e => {
  if (e.target.name === 'surface') litSurface(); if (e.target.name === 'travaux') surligne();
  if (juste[e.target.name] && juste[e.target.name]()) erreur(e.target, false); garde();
});
F.tel.addEventListener('blur', () => { const n = F.tel.value.replace(/\D/g, ''); if (/^0\d{9}$/.test(n)) F.tel.value = n.replace(/(\d\d)(?=\d)/g, '$1 '); });
{ // on retrouve sa saisie après un rechargement
  let d = null; try { d = JSON.parse(memoire.lit('besi-devis')); } catch { /* rien à reprendre */ }
  if (d && d.v) { for (const e of $$('[name=travaux]', F)) e.checked = d.v.travaux.includes(e.value); for (const e of $$('[name=batiment]', F)) e.checked = e.value === d.v.batiment; for (const k of ['surface', 'ville', 'delai', 'nom', 'tel', 'mel', 'message']) if (d.v[k]) F[k].value = d.v[k]; montre(d.photos ? 1 : d.etape || 0, 1, true); if (d.photos) ditPhotos('La page s’est rechargée : ajoutez à nouveau vos photos.'); } else montre(0, 1, true);
  litSurface(); surligne();
}
})();

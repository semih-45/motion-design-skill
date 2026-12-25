// La page BESI : coordonnées, film au défilement, avant/après, galerie et demande de devis.
// Les réglages (téléphone, e-mail, photos…) sont dans config.js.
(() => {
const R = window.BESI || {}, $ = (s, d = document) => d.querySelector(s), $$ = (s, d = document) => [...d.querySelectorAll(s)];
const borne = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), mix = (a, b, t) => a + (b - a) * t;
const calme = matchMedia('(prefers-reduced-motion: reduce)').matches, etroit = matchMedia('(max-width: 760px)'), haute = matchMedia('(max-width: 1020px) and (orientation: portrait), (max-width: 620px)');
const memoire = { lit(k) { try { return sessionStorage.getItem(k); } catch { return null; } }, note(k, v) { try { v === null ? sessionStorage.removeItem(k) : sessionStorage.setItem(k, v); } catch { /* navigation privée */ } } };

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

/* ------------------------------------------------------------------ le film suit le défilement */
const plateau = $('#plateau'), filmEl = $('#film'), chapitres = $$('.chapitre'), devis = $('#devis'), mots = $$('.mots span'), tete = $('#tete');
let film = null, H = 1, L = 1, bornes = [], zones = [], finFilm = 0, hautDevis = 0, dernierP = -1, visible = true;

function mesure() {
  L = plateau.clientWidth; H = innerHeight; const y = scrollY;
  bornes = chapitres.map((c, k) => { const r = c.getBoundingClientRect(), t = r.top + y; return { t, b: t + r.height - H, k }; });
  mots.forEach(m => { m.style.fontSize = '100px'; m.style.fontSize = (100 * L * (haute.matches ? 2.1 : 1.06) / m.offsetWidth).toFixed(1) + 'px'; });
  finFilm = filmEl.getBoundingClientRect().bottom + y; hautDevis = $('#realisations').getBoundingClientRect().bottom + y; dernierP = -1; zones = libres();
}
// Place laissée libre par le texte, chapitre par chapitre : [haut, bas] en pixels. Le bâtiment vient s'y caler, quel que soit le téléphone.
function libres() {
  const bas = etroit.matches ? $('#barre').offsetHeight : 0, z = chapitres.map((c, k) => { const t = c.firstElementChild, l = t.firstElementChild, y = l.offsetTop; return k ? [tete.offsetHeight * .7, y - 8] : [y + l.offsetHeight + 14, t.clientHeight - bas - 14]; });
  const a = $('.appel'), d = [...a.children].filter(e => !e.hidden).pop(), y = parseFloat(getComputedStyle(devis).paddingTop);
  return [...z, [y + d.offsetTop + d.offsetHeight + 16, haute.matches ? Math.min(y + a.offsetHeight, H - bas - 10) : H - 24]];
}
const ETENDUE = [[.34, .3], [.45, .36], [.39, .41], [.42, .5], [.37, .5], [.47, .37], [.35, .3]];   // hauteur du bâtiment au-dessus et au-dessous du point visé
const CADRE = [[0, .89], [0, 1.1], [.05, 1.45], [0, 1.25], [.02, 1.35], [.03, 1.45], [0, .95]];       // décalage et largeur, écran haut
function cale(k, ox, fw, max) {
  const h = plateau.clientHeight, [a, b] = zones[k], [u, d] = ETENDUE[k], f = borne((b - a) / h / (u + d), .2, max), e = Math.min(f, L / h * fw / 1.12);
  return [ox, (a + b) / 2 / h + (u - d) / 2 * e - .5, fw, f];
}
function places() {
  if (haute.matches) return CADRE.map(([ox, fw], k) => cale(k, ox, fw, k > 1 && k < 6 ? .6 : .8));
  const P = window.Film.PLACES; return L < 1021 ? P.moyenne : [...P.large.slice(0, 6), cale(6, P.large[6][0], P.large[6][2], P.large[6][3])];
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
  plateau.style.setProperty('--fx', (haute.matches ? 50 : mix(A[3], k > 4 && L < 1021 ? 70 : B[3], f)).toFixed(1) + '%');
  if (haute.matches) plateau.style.setProperty('--vt', (mix(zones[k][1], zones[k + 1][1], f) / plateau.clientHeight * 100).toFixed(1) + '%');
  // entre deux chapitres, le nom du suivant traverse l'écran derrière le bâtiment
  if (!calme) mots.forEach((m, j) => {
    const i = j % 4, d = (p - (i + 1.5)) / .15, o = borne((1 - Math.abs(d)) * 3.2);
    m.style.opacity = o.toFixed(3); if (o) m.style.transform = `translate3d(${(-50 - d * (haute.matches ? 62 : 30)).toFixed(2)}%,-50%,0)`;
  });
}
function legendes(y) {
  for (const { t, b, k } of bornes) {
    const c = chapitres[k], e = borne((y - t + H * .2) / (H * .16)), s = borne((y - b - H * .01) / (H * .12)), l = c.firstElementChild.firstElementChild;
    if (k) c.classList.toggle('la', y > t - H * .2);
    l.style.opacity = (k ? Math.min(e, 1 - s) : 1 - s).toFixed(3); l.style.visibility = y > b + H || y < t - H ? 'hidden' : '';
  }
}

function defile() {
  const y = scrollY, surScene = y < finFilm - 1 || y + H > hautDevis;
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

/* ------------------------------------------------------------------ boucle d'images : seulement quand la scène est visible */
let boucle = 0, avant = 0, repos = 0, dpr = 1, cadence = 16, compte = 0, debutIntro = 0;
const plafond = () => Math.min(devicePixelRatio || 1, 2, Math.sqrt((etroit.matches ? 2.6e6 : 8.3e6) / (L * plateau.clientHeight)));
const cadre = () => film && film.taille(L, plateau.clientHeight, dpr, places());
function reveille() { if (film && !boucle && visible) { avant = performance.now(); boucle = requestAnimationFrame(image); } }
function image(t) {
  boucle = 0; if (!film || !visible) return;
  const ms = Math.min(100, t - avant), dt = ms / 1000; avant = t;
  if (film.intro < 1) film.intro = borne((t - (debutIntro ||= t)) / 2600);
  const bouge = film.image(dt);
  // qualité adaptée à l'appareil : si les images traînent, on baisse un peu la définition
  if (bouge && ms < 100) { cadence += (ms - cadence) * .06; if (++compte > 50) { if (cadence > 25 && dpr > .8) { dpr = Math.max(.8, dpr * .85); cadre(); compte = 0; } else if (cadence < 12 && dpr < plafond() * .98) { dpr = Math.min(plafond(), dpr * 1.1); cadre(); compte = 0; } } }
  if (calme && !bouge) return;
  boucle = requestAnimationFrame(image);
}
function secours() { film = null; $('#toile').hidden = true; const i = $('#secours'); i.src = i.dataset.src; i.hidden = false; }

const charge = src => new Promise((oui, non) => { const s = document.createElement('script'); s.src = src; s.onload = oui; s.onerror = () => non(new Error(src)); document.head.append(s); });
async function lance() {
  const toile = $('#toile');
  try {
    await charge('js/vendor/three.js'); await charge('js/scene.js');
    film = new window.Film(toile, { mobile: etroit.matches || matchMedia('(pointer: coarse)').matches, calme });
    toile.addEventListener('webglcontextlost', secours);
    dpr = plafond(); cadre();
    film.intro = calme || scrollY > 200 || memoire.lit('besi-vu') ? 1 : 0; memoire.note('besi-vu', '1');
    dernierP = -1; defile(); film.image(0); toile.classList.add('prete'); surligne(); reveille();
  } catch (e) { console.warn('Affichage 3D indisponible, image fixe à la place.', e); secours(); }
}

{ // trame très fine : évite les bandes visibles dans les grands dégradés bleus
  const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'), d = x.createImageData(128, 128);
  for (let i = 0; i < d.data.length; i += 4) { d.data[i] = d.data[i + 1] = d.data[i + 2] = Math.random() * 255; d.data[i + 3] = 5; }
  x.putImageData(d, 0, 0); plateau.style.setProperty('--trame', `url(${c.toDataURL()})`);
}
mesure(); defile();
addEventListener('scroll', defile, { passive: true });
// au clavier, le numéro peut recevoir le focus alors que la page blanche le cache encore : on la lève
$('.appel').addEventListener('focusin', e => { if (scrollY < hautDevis - 1 && e.target.matches(':focus-visible')) scrollTo({ top: hautDevis, behavior: 'instant' }); });
new ResizeObserver(() => { mesure(); if (film) { dpr = Math.min(dpr, plafond()); cadre(); film.vu = -1; } defile(); }).observe(plateau);
new ResizeObserver(() => { mesure(); if (film) { cadre(); film.vu = -1; } defile(); }).observe($('#contenu'));
if (matchMedia('(hover: hover)').matches && !calme) addEventListener('pointermove', e => { if (film) { film.souris.x = e.clientX / innerWidth * 2 - 1; film.souris.y = e.clientY / innerHeight * 2 - 1; } }, { passive: true });
if (document.fonts) document.fonts.ready.then(() => { mesure(); if (film) { cadre(); film.vu = -1; } defile(); });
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
  // au doigt ou à la souris, n'importe où sur l'image ; un geste vertical fait défiler la page normalement
  let depart = null; const pose = x => { const r = f.getBoundingClientRect(); touche = true; c.value = borne((x - r.left) / r.width) * 100; regle(c.value); dit(); };
  f.addEventListener('pointerdown', e => { if (e.button) return; depart = e.clientX; f.classList.add('tire'); f.setPointerCapture(e.pointerId); if (e.pointerType === 'mouse') { pose(e.clientX); e.preventDefault(); c.focus({ preventScroll: true }); } });
  f.addEventListener('pointermove', e => { if (depart !== null && (e.pointerType === 'mouse' || Math.abs(e.clientX - depart) > 3)) { depart = -99; pose(e.clientX); } });
  for (const n of ['pointerup', 'pointercancel']) f.addEventListener(n, e => { if (depart !== null && n === 'pointerup') pose(e.clientX); depart = null; f.classList.remove('tire'); });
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
  const v = $$('[name=travaux]:checked', F).map(e => e.dataset.vue); if (film) { film.choix = v.length ? v : null; reveille(); }
}
const litSurface = () => { $('#surface-lue').textContent = surfaceTexte(); F.surface.style.setProperty('--s', F.surface.value + '%'); F.surface.setAttribute('aria-valuetext', surfaceTexte()); };
const erreur = (champ, oui) => { const e = champ.parentElement.querySelector('.erreur') || champ.closest('fieldset').querySelector('.erreur'); if (e) e.hidden = !oui; if (champ.type !== 'checkbox') { oui ? champ.setAttribute('aria-invalid', 'true') : champ.removeAttribute('aria-invalid'); } return !oui; };
const juste = {
  travaux: () => $$('[name=travaux]:checked', F).length > 0, ville: () => F.ville.value.trim().length > 1, nom: () => F.nom.value.trim().length > 1,
  tel: () => /^\+?\d{10,15}$/.test(F.tel.value.replace(/[\s.\-()/]/g, '')), mel: () => !F.mel.value.trim() || /^\S+@\S+\.\S{2,}$/.test(F.mel.value.trim())
};
const CONTROLES = [['travaux'], ['ville'], ['nom', 'tel', 'mel']];
function verifie(k) {
  let premier = null;
  for (const n of CONTROLES[k]) { const c = n === 'travaux' ? $('#t-bardage') : F[n], ok = juste[n](); erreur(c, !ok); if (!ok) premier ||= c; }
  if (premier) { premier.focus(); F.classList.remove('secoue'); void F.offsetWidth; F.classList.add('secoue'); }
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
const garde = () => memoire.note('besi-devis', JSON.stringify({ etape: Math.min(etape, 2), v: valeurs() }));
function texte() {
  const v = valeurs();
  return ['Bonjour, je souhaite un devis gratuit.', '', 'Travaux : ' + v.travaux.join(', '), v.batiment && 'Bâtiment : ' + v.batiment, 'Surface : environ ' + surfaceTexte().replace('\u00a0', ' ').replace(/\u202f/g, ' '), 'Ville : ' + v.ville.trim(), 'Délai : ' + v.delai, v.message.trim() && 'Précisions : ' + v.message.trim(), '', 'Nom : ' + v.nom.trim(), 'Téléphone : ' + v.tel.trim(), v.mel.trim() && 'E-mail : ' + v.mel.trim()].filter(l => l !== false && l !== undefined && l !== '' || l === '').join('\n').replace(/\n{3,}/g, '\n\n');
}
function moyens() {
  const t = texte(), e = encodeURIComponent(t), l = [];
  if (telReel && R.whatsapp) l.push(['WhatsApp', `https://wa.me/${international}?text=${e}`]);
  if (telReel && R.sms) l.push(['SMS', `sms:+${international}?&body=${e}`]);
  if (R.email) l.push(['E-mail', `mailto:${R.email}?subject=${encodeURIComponent('Demande de devis')}&body=${e}`]);
  const ecrit = l.length; if (telReel && !ecrit) l.push(['Appeler le ' + R.telephone, 'tel:+' + international]);
  const b = l.map(([n, h], i) => { const a = document.createElement('a'); a.className = 'bouton ' + (i ? 'trait sombre' : 'plein'); a.href = h; a.textContent = n; if (h.startsWith('https')) { a.target = '_blank'; a.rel = 'noopener'; } return a; });
  const c = document.createElement('button'); c.type = 'button'; c.className = 'bouton ' + (l.length ? 'trait sombre' : 'plein'); c.textContent = 'Copier le texte';
  c.onclick = async () => { try { await navigator.clipboard.writeText(t); } catch { const s = getSelection(), r = document.createRange(); r.selectNodeContents($('#recap')); s.removeAllRanges(); s.addRange(r); try { if (!document.execCommand('copy')) { c.textContent = 'Texte sélectionné'; return; } } catch { return; } s.removeAllRanges(); } c.textContent = 'Texte copié'; setTimeout(() => c.textContent = 'Copier le texte', 2500); };
  $('.envois', F).replaceChildren(...b, c); $('.envois', F).hidden = false; $('#recap').textContent = t; $('#recap').hidden = false; $('.coche', F).style.display = 'none';
  return ecrit ? 'Il ne reste qu’à l’envoyer : choisissez comment, le message est déjà rédigé.' : telReel ? `Appelez-nous au ${R.telephone} : vos réponses sont résumées ci-dessous.` : 'Le numéro et l’e-mail de BESI ne sont pas encore renseignés sur ce site : la demande ne peut pas encore partir. Vous pouvez copier le texte.';
}
function conclut(titre, mot) { $('h3', fin).textContent = titre; $('p', fin).textContent = mot; montre(3); }
async function envoie() {
  if (R.envoi) {
    suite.disabled = true; suite.textContent = 'Envoi en cours…';
    try {
      const d = new FormData(F); d.set('surface', surfaceTexte()); d.set('travaux', valeurs().travaux.join(', ')); d.set('texte', texte());
      const r = await fetch(R.envoi, { method: 'POST', body: d, headers: { Accept: 'application/json' } }), j = await r.json();
      if (!r.ok || !j.ok) throw new Error(j.erreur || r.status);
      const n = F.tel.value.trim(); memoire.note('besi-devis', null);
      $('#recap').hidden = $('.envois', F).hidden = true; $('.coche', F).style.display = ''; conclut('Demande envoyée', `Merci. Nous vous rappelons au ${n} pour en parler et fixer une visite.`); retour.hidden = true; F.reset(); litSurface(); surligne();
    } catch (e) { console.warn('Envoi du devis :', e); conclut('L’envoi automatique n’a pas abouti', moyens()); }
    finally { suite.disabled = false; }
  } else conclut('Votre demande est prête', moyens());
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
  if (d && d.v) { for (const e of $$('[name=travaux]', F)) e.checked = d.v.travaux.includes(e.value); for (const e of $$('[name=batiment]', F)) e.checked = e.value === d.v.batiment; for (const k of ['surface', 'ville', 'delai', 'nom', 'tel', 'mel', 'message']) if (d.v[k]) F[k].value = d.v[k]; montre(d.etape || 0, 1, true); } else montre(0, 1, true);
  litSurface(); surligne();
}
})();

// Le bâtiment en version légère, pour ordinateur : une photo très nette par chapitre, un court film déjà calculé entre deux.
// L'ordinateur n'a rien à calculer, il affiche : c'est fluide même sur une machine ancienne ou sans carte graphique.
// Les fichiers de img/film/ sont tirés de la 3D (scene.js) : si le bâtiment change, il faut les refaire.
(() => {
const borne = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), mix = (a, b, t) => a + (b - a) * t;
const doux = t => t * t * t * (t * (t * 6 - 15) + 10), course = u => 1 - Math.pow(1 - u, 1.7);   // course : départ franc, arrivée en douceur (rythme des films)
const attends = ms => new Promise(r => setTimeout(r, ms)), fini = a => a.finished.catch(() => {});

// Place du bâtiment à l'écran (même tableau que dans scene.js) et moment du film où chaque chapitre s'arrête
const PLACES = [[.205, .04, .5, .94], [.205, .03, .485, .9], [-.22, .02, .66, .96], [.21, .03, .7, .92], [-.18, .03, .66, .9], [-.22, .01, .66, .98], [-.235, .13, .45, .7]];
const ARRETS = [0, 1, 2.15, 3.15, 4.25, 5.22, 6];
// Cadres autour du point visé : gauche, haut, largeur, hauteur. 1 = la taille du bâtiment à l'écran.
const PHOTOS = [[-1.09, -.34883, 2.00011, 1.2075], [-.67201, -.44863, 1.34107, 1.25687], [-.84879, -.41891, 1.81267, 1.04114], [-.83318, -.5544, 1.75008, 1.18098], [-1.0204, -.35194, 1.80883, .94596], [-.83373, -.47415, 1.80454, 1.09461], [-1.034, -.35, 1.95, 1.18571]];
const FILMS = {   // durée en secondes, puis le cadre ; le film n va de l'arrêt n à l'arrêt n + 1
  ouverture: [2.4, -1.29788, -.99546, 2.14522, 1.85413], 0: [1.3, -.98437, -.64547, 1.81245, 1.53149], 1: [1.5, -1.095, -.73565, 2.07941, 1.57264],
  2: [1.5, -1.21914, -.55911, 2.45457, 1.18578], 3: [1.5, -1.23368, -.70136, 2.3756, 1.32795], 4: [1.5, -.95003, -.47928, 1.80459, 1.09974]
};
const PLUIE = 4, DEVIS = 6;
// Safari ne sait pas afficher ces films sur fond transparent : les photos s'y succèdent en fondu
const LISIBLES = !('GestureEvent' in window) && !!document.createElement('video').canPlayType('video/webm; codecs="vp9"');

window.Album = class Album {
  // avant : l'élément devant lequel l'album se glisse
  // decor(chapitre, millisecondes, durée du film) : le fond doit changer · libere() : la place du texte est dégagée (voir « libre »)
  constructor(avant, { calme = false, source = n => 'img/film/' + n, decor = () => {}, libere = () => {} } = {}) {
    Object.assign(this, { calme, source, decor, libere, places: PLACES, L: 1, H: 1, photos: [], films: {}, lueurs: {}, choix: [], sorties: [], vue: null });
    this.but = -1;     // chapitre voulu
    this.k = -1;       // chapitre affiché ; -1 : rien encore, ou entre deux
    this.libre = -1;   // chapitre dont le texte peut arriver : le bâtiment ne passe plus dessus
    this.sansFilm = calme || !LISIBLES;
    this.e = document.createElement('div'); this.e.className = 'album'; avant.before(this.e);
  }
  static get LISIBLES() { return LISIBLES; }
  static get PLACES() { return PLACES; }
  static get ARRETS() { return ARRETS; }

  /* ---------------------------------------------------------------- mise en place */
  regard(p) {   // point visé à l'écran, et taille du bâtiment en pixels
    const k = borne(Math.floor(p), 0, 5), f = doux(borne((p - k - .1) / .8)), [x, y, l, h] = this.places[k].map((v, i) => mix(v, this.places[k + 1][i], f));
    return { x: this.L * (.5 + x), y: this.H * (.5 + y), s: Math.min(this.H * h, this.L * l / 1.12) };
  }
  cale(e, [x, y, l, h], p) { const r = this.regard(p), s = e.style; s.left = r.x + x * r.s + 'px'; s.top = r.y + y * r.s + 'px'; s.width = l * r.s + 'px'; s.height = h * r.s + 'px'; }
  depart(c) {   // un film se place à son point de départ ; c'est ensuite une seule transformation qui le déplace
    const [, x, y, l, h] = FILMS[c], r = this.regard(+c ? ARRETS[c] : 0);
    this.films[c].e.style.cssText = `width:${l * r.s}px;height:${h * r.s}px;transform:translate(${r.x + x * r.s}px,${r.y + y * r.s}px)`; return r.s;
  }
  taille(L, H, places = PLACES) {
    const autre = L !== this.L || H !== this.H; this.L = L; this.H = H; this.places = places; if (autre && this.lecture) this.lecture.coupe();
    this.photos.forEach((o, k) => this.cale(o.e, PHOTOS[k], ARRETS[k])); for (const n in this.lueurs) this.cale(this.lueurs[n], PHOTOS[DEVIS], DEVIS);
    for (const c in this.films) if (!this.films[c].joue) this.depart(c);
  }

  /* ---------------------------------------------------------------- chargement : seulement ce qui sert bientôt */
  photo(k) {
    if (this.photos[k]) return this.photos[k];
    const e = new Image(), o = this.photos[k] = { e, bonne: false }; e.alt = ''; e.decoding = 'sync'; e.src = this.source(k + '.webp'); this.cale(e, PHOTOS[k], ARRETS[k]);
    o.prete = e.decode().then(() => { if (this.photos[k] === o) { o.bonne = true; this.e.append(e); } }, () => { if (this.photos[k] === o) delete this.photos[k]; });
    return o;
  }
  film(c) {
    if (this.sansFilm || !FILMS[c] || this.films[c]) return this.films[c];
    const e = document.createElement('video'), o = this.films[c] = { e, bon: false }; e.muted = e.playsInline = e.disablePictureInPicture = e.disableRemotePlayback = true; e.preload = 'auto'; e.tabIndex = -1;
    o.pret = new Promise(r => {
      e.onerror = () => r(false);
      e.oncanplaythrough = () => { e.oncanplaythrough = null; if (!this.transparent(e)) { this.sansFilm = true; return r(false); } this.depart(c); this.e.append(e); o.bon = true; r(true); };
    });
    e.src = this.source(c + '.webm'); e.load(); return o;
  }
  // Un navigateur qui remplirait le fond en noir ? On regarde la première image une fois ; dans ce cas, de simples fondus.
  transparent(v) {
    if (this.verifie) return true; this.verifie = true;
    try { const c = document.createElement('canvas'), x = c.getContext('2d'); c.width = c.height = 12; x.drawImage(v, 0, 0, 12, 12); return x.getImageData(0, 0, 12, 12).data.some((a, i) => i % 4 === 3 && a < 200); } catch { return true; }   // page ouverte sans serveur : lecture interdite, on fait confiance
  }
  oublie(c) { const o = this.films[c]; if (!o) return; delete this.films[c]; o.e.remove(); o.e.onerror = o.e.oncanplaythrough = null; o.e.removeAttribute('src'); o.e.load(); }
  // la photo et le film du chapitre suivant, puis la photo du précédent ; le reste quitte la mémoire
  async avance(k) {
    const utile = () => this.but === k && !this.repose; if (k < 0 || !utile()) return;
    this.photos.forEach((o, i) => { if (Math.abs(i - k) > 1 && o.e !== this.vue) { delete this.photos[i]; o.e.remove(); } });
    for (const c in this.films) if (+c !== k && !this.films[c].joue) this.oublie(c);
    if (k === DEVIS) return; await this.photo(k + 1).prete; if (!utile()) return;
    const f = this.film(k); if (f) await f.pret; if (!utile()) return; if (k === PLUIE - 1) this.nuage(); if (k) this.photo(k - 1);
  }

  /* ---------------------------------------------------------------- lecture */
  // k : chapitre à montrer · net : tout de suite, sans transition (la scène était cachée)
  va(k, net = false) {
    if (k === this.but && !net) return; this.but = k; this.net = net; this.libre = -1; const l = this.lecture; if (this.change) this.change();
    if (l) { if (net || k < l.vers || k > l.vers + 1) l.coupe(); else if (k > l.vers) l.presse(); }   // on remonte ou on saute loin : le film s'arrête ; on va juste plus loin : il se dépêche
    return this.suite();
  }
  async suite() {
    if (this.occupe || this.repose) return; this.occupe = true;
    while (this.k !== this.but && !this.repose) {
      const k = this.but, net = this.net; this.net = false;
      if ((net || k !== this.k + 1 || !await this.joue(this.k, k)) && this.but === k) await this.passe(k, net);
    }
    this.occupe = false; if (!this.repose) { this.degage(this.k); this.avance(this.k); }
  }
  degage(k) { if (k === this.but && k !== this.libre) { this.libre = k; this.libere(); } }

  // ouverture : le bâtiment s'assemble. Si le film tarde trop (réseau lent), la photo apparaît simplement.
  async ouvre(patience = 2200) {
    this.but = 0; this.occupe = true; this.libre = 0; this.decor(0, 0); const o = this.film('ouverture'); this.photo(0);
    const parti = new Promise(r => this.change = () => r(false));   // le visiteur descend déjà : on n'attend plus
    if (o && await Promise.race([o.pret, attends(patience), parti]) && this.but === 0 && !this.repose) await this.joue('ouverture', 0);
    this.change = null; this.occupe = false; return this.suite();
  }

  // un film, puis la photo nette de l'arrivée. Rend faux si le film n'est pas prêt.
  async joue(c, vers) {
    const o = this.films[c]; if (this.sansFilm || !o || !o.bon || o.joue) return false; if (c !== 'ouverture' && !this.photo(vers).bonne) return false;
    // le film se glisse d'abord sous la photo, à l'image près ; elle disparaît quand il tourne vraiment
    const v = o.e, [s, x, y] = FILMS[c], T = s * 1000, de = ARRETS[c], taille = this.depart(c); let arrete; o.joue = true; v.classList.add('la');
    const fin = new Promise(r => arrete = r), l = this.lecture = { vers, vite: 1, coupe: () => arrete(false), presse: () => { l.vite = v.playbackRate = 1.9; if (l.bouge) l.bouge.playbackRate = 1.9; } }; v.onended = () => arrete(true);
    const vue = new Promise(r => v.requestVideoFrameCallback ? v.requestVideoFrameCallback(() => r(true)) : v.onplaying = () => requestAnimationFrame(() => requestAnimationFrame(() => r(true))));
    const parti = await Promise.race([v.play().then(() => vue, () => false), fin.then(() => false), attends(700)]);
    if (!parti) { this.lecture = null; this.oublie(c); return false; }
    if (de !== undefined) {
      const chemin = Array.from({ length: 31 }, (_, i) => { const r = this.regard(mix(de, ARRETS[vers], course(i / 30))); return { transform: `translate(${(r.x + x * r.s).toFixed(2)}px,${(r.y + y * r.s).toFixed(2)}px) scale(${(r.s / taille).toFixed(5)})` }; });
      l.bouge = v.animate(chemin, { duration: T, fill: 'both' }); l.bouge.playbackRate = l.vite; l.bouge.currentTime = v.currentTime * 1000; this.decor(vers, 700 / l.vite, T / l.vite);
    }
    this.montre(v); this.pleut(false); const quand = (part, f) => setTimeout(() => this.lecture === l && f(), T * part / l.vite);
    quand(.45, () => this.degage(vers)); quand(.6, () => this.avance(vers)); if (vers === PLUIE) quand(.8, () => this.pleut(true));
    const entier = await Promise.race([fin, attends(T + 1500).then(() => true)]); this.lecture = null;
    if (!entier) { v.pause(); this.k = -1; return true; }   // interrompu : le fondu qui suit part de l'image en cours
    const p = this.photo(vers); await p.prete; if (p.bonne) { await this.montre(p.e, 160); this.oublie(c); } this.k = vers; return true;
  }

  // sans film : l'ancienne image s'efface, la nouvelle arrive
  async passe(k, net) {
    const o = this.photo(k), vieux = this.vue, fondu = !net || !o.bonne; this.k = -1; this.pleut(false); this.decor(k, fondu ? 460 : 0);
    if (vieux && fondu && vieux !== o.e) { const a = vieux.animate({ opacity: 0 }, { duration: net ? 1 : 170, fill: 'forwards' }); this.sorties.push(a); await fini(a); }
    await o.prete; if (this.but !== k) return; const arrive = this.montre(o.bonne ? o.e : vieux, fondu ? 300 : 0); this.k = k; this.degage(k); await arrive;
    for (const c in this.films) if (+c !== k || this.films[c].joue) this.oublie(c);
    if (k === PLUIE) this.pleut(true); if (k === DEVIS) this.choisis(this.choix);
  }
  // e devient l'image visible, les autres se cachent
  montre(e, ms = 0) {
    const vieux = this.vue; if (!e) return; this.vue = e; for (const s of this.sorties) if (s.effect.target === e) s.cancel(); e.classList.add('la'); const a = ms && e.animate({ opacity: [0, 1] }, ms);
    const cache = () => { if (vieux && vieux !== this.vue) vieux.classList.remove('la'); this.sorties.splice(0).forEach(s => s.cancel()); };
    if (a) return fini(a).then(cache); cache();
  }

  /* ---------------------------------------------------------------- pluie sur le toit terminé, puis elle s'arrête */
  nuage() {
    if (this.pluie || this.calme) return; this.pluie = document.createElement('div'); this.pluie.className = 'pluie'; const W = 480, H = 720; let a = 7; const h = () => (a = a * 16807 % 2147483647) / 2147483647;
    for (const [n, force, long] of [[52, .42, 40], [64, .26, 24]]) {
      const c = document.createElement('canvas'), x = c.getContext('2d'), i = document.createElement('i'); c.width = W; c.height = H; x.lineCap = 'round';
      for (let j = 0; j < n; j++) { const X = h() * W, Y = h() * H, l = long * (.7 + h() * .8); x.strokeStyle = `rgba(214,235,255,${(force * (.5 + h() * .5)).toFixed(2)})`; x.lineWidth = .7 + h() * .5; for (const [dx, dy] of [[0, 0], [W, 0], [-W, 0], [0, H], [0, -H]]) { x.beginPath(); x.moveTo(X + dx, Y + dy); x.lineTo(X + dx - l * .05, Y + dy + l); x.stroke(); } }
      i.style.backgroundImage = `url(${c.toDataURL()})`; this.pluie.append(i);
    }
    this.e.append(this.pluie);
  }
  pleut(oui) {
    clearTimeout(this.averse); if (oui) this.nuage(); if (!this.pluie) return;
    if (oui) { this.pluie.offsetWidth; this.averse = setTimeout(() => this.pluie.classList.remove('tombe'), 6500); } this.pluie.classList.toggle('tombe', oui);
  }

  /* ---------------------------------------------------------------- devis : les travaux choisis s'éclairent */
  choisis(noms) {
    this.choix = noms; const la = this.k === DEVIS && this.but === DEVIS;
    for (const n of la ? noms : []) if (!this.lueurs[n]) { const e = this.lueurs[n] = new Image(); e.alt = ''; e.className = 'lueur'; this.cale(e, PHOTOS[DEVIS], DEVIS); e.onload = () => { this.e.append(e); e.offsetWidth; this.choisis(this.choix); }; e.src = this.source('lueur-' + n + '.webp'); }
    for (const n in this.lueurs) this.lueurs[n].classList.toggle('vive', la && noms.includes(n));
  }

  /* ---------------------------------------------------------------- la 3D prend le relais, ou le rend */
  cache() { this.repose = true; if (this.lecture) this.lecture.coupe(); this.pleut(false); this.e.classList.add('range'); for (const c in this.films) this.oublie(c); }
  reprend(k) { this.repose = false; this.k = -1; this.e.classList.remove('range'); return this.va(k, true); }
};
})();

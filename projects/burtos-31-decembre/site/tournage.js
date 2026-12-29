// filme le vrai site : bande complète de la page, barre du haut, puis les passages animés image par image. usage : node tournage.js bande|carrousel|carte|commande
const { ouvrir } = require('./horloge.js'); const fs = require('fs'); const P = JSON.parse(fs.readFileSync(__dirname + '/../b3d/visite.json')); const D = __dirname + '/film/'; const BT = .569925 * 30;
const vit = (T, b) => { let v = T[0][1]; for (const [t, k] of T) if (b >= t) v = k; return v; };
(async () => {
  const quoi = process.argv[2], S = await ouvrir(), { p, pas, va } = S; const photo = (f, clip) => p.screenshot({ path: D + f, scale: 'device', animations: 'allow', ...(clip ? { clip } : {}) });
  await p.addStyleTag({ content: '*{-webkit-tap-highlight-color:transparent!important}' + (quoi === 'entier' ? '' : '#nav{visibility:hidden!important}') }); await pas(100, 40);
  const H = await p.evaluate(() => document.documentElement.scrollHeight), haut = P.hauteur; let n = 0;
  if (quoi === 'bande') {
    // premier passage : tout faire apparaître ; second passage : photographier
    for (let y = 0; y < H; y += 300) { await va(y); await pas(60, 2); } await p.waitForTimeout(400); await pas(100, 25); const L = [];
    const Y = []; for (let y = 0; y < H - haut; y += 780) Y.push(y); Y.push(H - haut); for (const k of ['desserts', 'carte', 'commande']) Y.push(P[k].y);
    for (const y of Y) { await va(y); await pas(60, 3); await p.waitForTimeout(60); const f = `bande_${String(n++).padStart(2, '0')}.png`; await photo(f); L.push([f, await p.evaluate(() => scrollY)]); }
    // la barre du haut, seule, sur fond transparent
    await va(900); await pas(60, 8); await p.addStyleTag({ content: '#nav{visibility:visible!important;background:none!important;backdrop-filter:none!important;box-shadow:none!important} html,body{background:transparent!important} body>*:not(#nav),main,main *,footer{visibility:hidden!important}' }); await pas(400, 3);
    await p.screenshot({ path: D + 'nav.png', scale: 'device', omitBackground: true, clip: { x: 0, y: 0, width: P.largeur, height: 74 } });
    fs.writeFileSync(D + 'bande.json', JSON.stringify({ H, L, nav: await p.evaluate(() => document.querySelector('#nav').getBoundingClientRect().height), carte: await p.evaluate(() => { const r = document.querySelector('#map').getBoundingClientRect(); return [r.top + scrollY, r.height]; }) }));
  } else if (quoi === 'carrousel') {
    const C = P.carrousel; await va(C.y); await pas(60, 4); await p.evaluate(() => document.querySelector('#stage').dispatchEvent(new PointerEvent('pointerleave'))); const A = [...C.actions];      // le carrousel attend nos gestes
    for (let f = C.images[0]; f < C.images[1]; f++) {
      const b = f / BT; while (A.length && b >= A[0][0]) { const a = A.shift()[1]; if (a === 'suivant') await p.evaluate(() => document.querySelector('#next').click()); else { const r = await p.evaluate(() => { const q = document.querySelector('#stage').getBoundingClientRect(); return [q.left + q.width / 2, q.top + q.height * .5]; }); await p.touchscreen.tap(r[0], r[1]); } console.log(f, b.toFixed(2), a); }
      await photo(`car_${f}.png`); await pas(1000 / 30 * vit(C.vitesse, b)); n++;
    }
  } else if (quoi === 'carte') {
    const C = P.carte; await va(C.y - 760); await pas(60, 3); for (let i = 0; i < 60 && !(await p.evaluate(() => !!window.THREE)); i++) await p.waitForTimeout(100); await p.waitForTimeout(500); await va(C.y); await p.waitForTimeout(300); await pas(33, 2); await p.waitForTimeout(200); await pas(C.depart / 20, 20); console.log('trois', await p.evaluate(() => !!window.THREE), 'erreur visible', await p.evaluate(() => !document.querySelector('#mapmsg').hidden));
    const r = await p.evaluate(() => { const q = document.querySelector('#map').getBoundingClientRect(); return { x: 0, y: q.top, width: q.width, height: q.height }; });
    for (let f = C.images[0]; f < C.images[1]; f++) { await photo(`carte_${f}.png`, r); await pas(1000 / 30 * C.vitesse); n++; }
  } else if (quoi === 'commande') {
    const C = P.commande; for (let y = C.y - 900; y <= C.y; y += 300) { await va(y); await pas(60, 3); } await va(C.y); await p.waitForTimeout(200); await pas(100, 20);
    for (let f = C.images[0]; f < C.images[1]; f++) { await photo(`com_${f}.png`); await pas(1000 / 30 * C.vitesse); n++; }
  } else { for (const [k, y] of [['carrousel', P.carrousel.y], ['desserts', P.desserts.y], ['carte', P.carte.y], ['commande', P.commande.y]]) { await va(y); await pas(60, 25); await p.waitForTimeout(300); await pas(60, 10); await photo(`entier_${k}.png`); n++; } }
  console.log(quoi, n, 'images, page de', H, 'points'); await S.b.close();
})().catch(e => { console.log('ECHEC', e.message); process.exit(1); });

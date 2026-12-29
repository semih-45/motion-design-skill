// pilote le vrai site image par image : l'horloge de la page (Date, performance.now, minuteries, requestAnimationFrame) et les animations CSS n'avancent que sur commande
const { chromium } = require('playwright');
const DSF = +(process.env.DSF || 4), LARG = 402, HAUT = 823;          // écran du téléphone du film : 402 x 871 points, dont 48 de barre d'état
async function ouvrir(opts = {}) {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const c = await b.newContext({ viewport: { width: LARG, height: HAUT }, deviceScaleFactor: DSF, isMobile: true, hasTouch: true, locale: 'fr-FR', timezoneId: 'Europe/Paris' });
  const p = await c.newPage(); p.on('pageerror', e => console.log('erreur page', e.message));
  // la carte 3D est calculée à la même finesse que le reste de l'écran (même contenu, plus net)
  await p.route(u => u.hostname.endsWith('burtos.fr') && u.pathname === '/', async r => { const q = await r.fetch(); let t = await q.text(); const n = t.length; t = t.replace('mob ? 1.6 : 2', 'mob ? 4 : 4'); if (t.length === n) console.log('finesse de la carte : inchangée'); await r.fulfill({ response: q, body: t }); });
  await p.clock.install({ time: new Date('2026-12-31T22:30:00+01:00') });
  await p.goto('https://www.burtos.fr/', { waitUntil: 'networkidle', timeout: 60000 });
  await p.clock.pauseAt(new Date('2026-12-31T22:30:40+01:00'));       // à partir d'ici, plus rien n'avance tout seul
  const cdp = await c.newCDPSession(p); await cdp.send('Animation.enable');
  const css = dt => p.evaluate(d => { for (const a of document.getAnimations()) { if (a.playState === 'finished') continue; a.pause(); const e = a.effect && a.effect.getComputedTiming(), fin = e ? e.endTime : Infinity, t = (+a.currentTime || 0) + d; if (t >= fin && isFinite(fin)) a.finish(); else a.currentTime = t; } }, dt);
  const pas = async (dt, n = 1) => { for (let i = 0; i < n; i++) { await p.clock.runFor(Math.round(dt)); await css(dt); } };
  const vue = async f => { const { data } = await cdp.send('Page.captureScreenshot', { format: 'png', optimizeForSpeed: true }); if (f) require('fs').writeFileSync(f, Buffer.from(data, 'base64')); return data.length; };
  const va = y => p.evaluate(v => window.scrollTo({ top: v, behavior: 'instant' }), y);
  return { b, c, p, cdp, pas, vue, va, css };
}
module.exports = { ouvrir, DSF, LARG, HAUT };

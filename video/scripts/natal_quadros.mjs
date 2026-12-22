// Tira vários quadros com UM navegador só (muito mais rápido que chamar "remotion still" para cada um) e mede s/quadro.
// uso (em video/remotion): node ../scripts/natal_quadros.mjs <bundle> <lista.json> <saida>   lista: [{id, comp, frame, props, escala, seq}]
import {createRequire} from 'module'; import fs from 'fs'; import path from 'path';
const req = createRequire(path.join(process.cwd(), 'package.json')); const {openBrowser, selectComposition, renderStill} = req('@remotion/renderer');
const [bundle, lista, saida] = process.argv.slice(2); const L = JSON.parse(fs.readFileSync(lista, 'utf8')); fs.mkdirSync(saida, {recursive: true});
const chromiumOptions = {gl: process.env.GL || 'swangle'}; const N = Number(process.env.ABAS || 2); let falhou = 0;
await Promise.all(Array.from({length: N}, async (_, k) => {
  const b = await openBrowser('chrome', {chromiumOptions});
  for (let i = k; i < L.length; i += N) { const s = L[i]; const t0 = Date.now();
    try { const inputProps = s.props || {}; const c = await selectComposition({serveUrl: bundle, id: s.comp, inputProps, puppeteerInstance: b, chromiumOptions, timeoutInMilliseconds: 240000}); await renderStill({serveUrl: bundle, composition: c, frame: s.frame || 0, inputProps, output: path.join(saida, `${s.id}.jpg`), imageFormat: 'jpeg', jpegQuality: 88, scale: s.escala || 0.5, puppeteerInstance: b, chromiumOptions, timeoutInMilliseconds: 240000, onBrowserLog: (l) => { if ((l.type === 'error' || l.type === 'warning') && !/sigmaRadians|GroupMarker|GPU stall/.test(l.text)) console.log('  [nav]', s.id, l.text.slice(0, 600)); }}); console.log(s.id, ((Date.now() - t0) / 1000).toFixed(1) + 's'); } catch (e) { falhou++; console.log('FALHOU', s.id, String(e.stack || e).slice(0, 1500)); } }
  await b.close({silent: true}).catch(() => {});
})); process.exit(falhou ? 1 : 0);

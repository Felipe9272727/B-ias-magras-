// Quadros soltos para olhar antes de render: node nuvem/fotos.mjs <pasta de saída> <lista de segundos ou "auto"> [quantos por máquina: i/n]
import {bundle} from '@remotion/bundler';
import {ensureBrowser, openBrowser, renderStill, selectComposition} from '@remotion/renderer';
import fs from 'node:fs';
import path from 'node:path';
const [saida, lista = 'auto', fatia = '0/1'] = process.argv.slice(2), t0 = Date.now(), seg = () => ((Date.now() - t0) / 1000).toFixed(0) + ' s'; fs.mkdirSync(saida, {recursive: true});
const L = JSON.parse(fs.readFileSync('public/insumos/linha.json', 'utf8')), [fi, fn] = fatia.split('/').map(Number);
let T = lista === 'auto' ? L.planos.flatMap((p) => [p.ini + 0.35, (p.ini + p.fim) / 2, p.fim - 0.25]) : lista.split(',').map(Number); T = T.filter((_, i) => i % fn === fi);
await ensureBrowser(); const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts'), publicDir: path.resolve('public')}); console.log('pacote', seg());
const chromiumOptions = {gl: process.env.GL ?? 'swangle'}, vistos = new Set(), onBrowserLog = (l) => { if (['error', 'warning'].includes(l.type) && !vistos.has(l.text)) { vistos.add(l.text); console.log('  navegador:', l.text.slice(0, 900)); } };
const comp = await selectComposition({serveUrl, id: 'Filme', inputProps: {}, chromiumOptions, onBrowserLog, timeoutInMilliseconds: 90000}); let erros = 0;
const fila = [...T], um = async () => { const br = await openBrowser('chrome', {chromiumOptions}); while (fila.length) { const t = fila.shift(), f = Math.min(comp.durationInFrames - 1, Math.max(0, Math.round(t * comp.fps))), q = Date.now(); const p = L.planos.find((x) => f >= x.q0 && f < x.q1);
  try { await renderStill({composition: comp, serveUrl, output: `${saida}/q${String(f).padStart(6, '0')}_${p?.id}.jpg`, frame: f, inputProps: {}, imageFormat: 'jpeg', jpegQuality: 92, chromiumOptions, puppeteerInstance: br, onBrowserLog, timeoutInMilliseconds: 120000}); console.log(`  ${p?.id} ${t.toFixed(2)} s: ${((Date.now() - q) / 1000).toFixed(1)} s`); }
  catch (e) { erros++; console.log('  ERRO em', t, String(e.stack ?? e).slice(0, 1500)); if (erros > 5) break; } } await br.close({silent: true}); };
await Promise.all([um(), um(), um()]); console.log('fotos prontas', seg(), 'erros', erros); process.exit(erros ? 3 : 0);

// PAREDAO DAS IAS (Temporada 1): quadros de conferencia visual em 540p sem render completo.
// Uso (de video/remotion ou humano_local): node paredao_stills.mjs <pasta_saida> <quadro|idCena[+segundos]> ...
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';
import {execSync} from 'child_process';
import fs from 'fs';
import path from 'path';

const [saida, ...alvos] = process.argv.slice(2);
const PUB = path.resolve('public');
const LEVE = path.resolve('out/paredao_public');
fs.rmSync(LEVE, {recursive: true, force: true});
fs.mkdirSync(LEVE, {recursive: true});
for (const d of ['paredao', 'gifs', 'fonts', 'sfx', 'sfx_au2', 'sfx_au4', 'sfx_jogo', 'timeline_paredao.json']) {
  const src = path.join(PUB, d);
  if (!fs.existsSync(src)) continue;
  try {
    execSync(`cp -al "${fs.realpathSync(src)}" "${path.join(LEVE, d)}"`);
  } catch {
    fs.symlinkSync(fs.realpathSync(src), path.join(LEVE, d));
  }
}

const tl = JSON.parse(fs.readFileSync(path.join(PUB, 'timeline_paredao.json'), 'utf8'));
const inicio = {};
let ini = 0;
for (const c of tl.cenas) {
  inicio[c.id] = [ini, c.dur];
  ini += c.dur;
}
const quadro = (a) => {
  if (/^\d+$/.test(a)) return Number(a);
  const [id, seg] = a.split('+');
  if (!inicio[id]) throw new Error(`cena ${id} nao existe`);
  return Math.min(inicio[id][0] + inicio[id][1] - 1, inicio[id][0] + Math.round(Number(seg ?? 1) * 30));
};

const CHROME_CANDIDATES = [
  '/data/data/com.termux/files/usr/bin/chromium-browser',
  '/data/data/com.termux/files/usr/bin/chromium',
  '/opt/pw-browsers/chromium_headless_shell-1243/chrome-linux/headless_shell',
  '/opt/pw-browsers/chromium_headless_shell-1194/chrome-linux/headless_shell',
];
const browserExecutable = CHROME_CANDIDATES.find((p) => fs.existsSync(p));
console.log('browserExecutable:', browserExecutable || '(default remotion)');

const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts'), publicDir: LEVE});
const gl = process.env.REMOTION_GL || (browserExecutable?.includes('termux') ? 'swangle' : undefined);
const chromiumOptions = gl ? {gl} : {};
const composition = await selectComposition({serveUrl, id: 'ParedaoVideo', browserExecutable, chromiumOptions, timeoutInMilliseconds: 240000});

fs.mkdirSync(saida, {recursive: true});
for (const a of alvos) {
  const f = quadro(a);
  const out = path.join(saida, `${a.replace(/[^a-zA-Z0-9_]+/g, '_')}.png`);
  await renderStill({composition, serveUrl, output: out, frame: f, scale: 0.5, browserExecutable, chromiumOptions, timeoutInMilliseconds: 240000});
  console.log(a, '-> quadro', f, out);
}
fs.rmSync(serveUrl, {recursive: true, force: true});
fs.rmSync(LEVE, {recursive: true, force: true});
process.exit(0);

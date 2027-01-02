// Render de um pedaço do filme. Uso: node nuvem/rende.mjs <primeiro quadro> <último quadro> <saida.mp4>
// Sem áudio (o som é feito à parte). Sem quadro B: assim os pedaços se juntam sem recomprimir e sem quadro fora de hora.
import {bundle} from '@remotion/bundler';
import {ensureBrowser, renderMedia, selectComposition} from '@remotion/renderer';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
const [a, b, saida] = [+process.argv[2], +process.argv[3], process.argv[4]], t0 = Date.now(), seg = () => ((Date.now() - t0) / 1000).toFixed(0) + ' s', conc = +(process.env.ABAS ?? os.cpus().length);
await ensureBrowser(); const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts'), publicDir: path.resolve('public')}); console.log('pacote pronto', seg());
const props = process.env.PROVA ? {prova: true} : {}, chromiumOptions = {gl: process.env.GL ?? 'swangle', ignoreCertificateErrors: false}, logs = new Set(), onBrowserLog = (l) => { if (['error', 'warning'].includes(l.type) && !logs.has(l.text)) { logs.add(l.text); console.log('  navegador:', l.text.slice(0, 400)); } };
const comp = await selectComposition({serveUrl, id: 'Filme', inputProps: props, chromiumOptions, onBrowserLog, timeoutInMilliseconds: 120000}); console.log(`${comp.width}x${comp.height} a ${comp.fps} qps, filme de ${comp.durationInFrames} quadros; aqui ${a} a ${b}; ${conc} abas`);
const q = comp.height <= 720 ? {crf: 19, max: '9M', buf: '18M'} : {crf: 19, max: '16M', buf: '32M'}; let u = 0; if (process.env.PROVA) Object.assign(q, {crf: 5, max: '200M', buf: '200M'});
await renderMedia({composition: comp, serveUrl, codec: 'h264', outputLocation: saida, inputProps: props, frameRange: [a, b], concurrency: conc, muted: true, imageFormat: process.env.PROVA ? 'png' : 'jpeg', jpegQuality: process.env.PROVA ? undefined : 96, pixelFormat: 'yuv420p', colorSpace: 'bt709', crf: null, x264Preset: 'medium',
  chromiumOptions, timeoutInMilliseconds: 180000, onBrowserLog, offthreadVideoCacheSizeInBytes: 1200 * 1024 * 1024,
  ffmpegOverride: ({type, args}) => { if (type !== 'stitcher' && type !== 'pre-stitcher') return args; const i = args.length - 1; return args.includes('-c:v') || args.includes('-vcodec') ? [...args.slice(0, i), '-crf', String(q.crf), '-maxrate', q.max, '-bufsize', q.buf, '-bf', '0', '-g', String(comp.fps * 2), args[i]] : args; },
  onProgress: ({renderedFrames}) => { if (renderedFrames - u >= 150) { u = renderedFrames; console.log(`  ${renderedFrames} de ${b - a + 1}, ${(renderedFrames / ((Date.now() - t0) / 1000)).toFixed(2)} quadros por segundo, ${seg()}`); } }});
fs.writeFileSync(saida + '.json', JSON.stringify({a, b, seg: (Date.now() - t0) / 1000, abas: conc})); console.log('pronto', seg(), (fs.statSync(saida).size / 1e6).toFixed(1), 'MB'); process.exit(0);

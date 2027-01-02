import React, {useCallback, useLayoutEffect, useMemo, useRef} from 'react';
import {continueRender, delayRender, OffthreadVideo, Sequence, staticFile, cancelRender} from 'remotion';
import {Linha, Plano} from './tipos';
import {Motor} from './motor';
import {vista} from './camera';
import {DEUSA, pr, sobe} from './tema';
import SEC from '../dados/seculos.json';
import CORPOS from '../dados/corpos.json';

const ins = (pasta: string, arq: string) => staticFile(`insumos/${pasta}/${arq}`);
const semExt = (a: string) => a.replace(/\.[^.]+$/, '');
export const ativos = (L: Linha, t: number) => L.planos.filter((p) => t >= p.ini - 1e-6 && t < p.fim + p.cauda - 1e-6);
const AR: Record<string, number> = {neve: 1, cinza: 2, poeira: 3, faisca: 4, maresia: 5, fundo_do_mar: 6};
const AR_COR = [1, 1, 1, ...DEUSA.gpt.rgb, ...DEUSA.gemini.rgb, ...DEUSA.claude.rgb];

/** fundo sai de foco e escurece quando entra texto por cima */
export function fundoEm(L: Linha, t: number) {
  let desfoque = 0, escuro = 0, pensa = 0;
  for (const f of L.fundo) { if (t < f.a - 0.1 || t > f.b + 0.3) continue; const k = sobe((t - f.a + 0.1) / 0.7) * (1 - sobe((t - f.b + 0.45) / 0.6)); desfoque = Math.max(desfoque, k * f.desfoque); escuro = Math.max(escuro, k * f.escuro); pensa = Math.max(pensa, k * f.pensa); }
  return {desfoque, escuro, pensa};
}
/** como o plano entra, de 0 a 1, e o escurecimento do corte pelo preto ou pela pálpebra */
export const entrada = (p: Plano, t: number) => (p.passagem.seg > 0 ? pr((t - p.ini) / p.passagem.seg) : 1);

export type VistaMapa = {c: [number, number]; z: number; pitch: number};
export function vistaMapa(p: Plano, t: number): VistaMapa {
  const f = p.fonte, [de, ate] = p.camera ? [p.camera.de, p.camera.ate] : [[0.5, 0.5, 1.0], [0.5, 0.49, 1.09]], dur = p.fim - p.ini + p.cauda, u = pr((t - p.ini) / dur), k = f.reta ? u : 0.3 * u + 0.7 * sobe(u), i0 = f.inclina_de ?? f.inclina ?? 0.62, i1 = f.inclina_ate ?? f.inclina ?? 0.78;
  return {c: [de[0] + (ate[0] - de[0]) * k, de[1] + (ate[1] - de[1]) * k], z: de[2] * Math.pow(ate[2] / de[2], k), pitch: i0 + (i1 - i0) * k};
}
/** ponto do mapa (em regiões: x 0 a 7, y 0 a 5) para a tela de 1920 x 1080 */
export function noMapa(v: VistaMapa, x: number, y: number, h = 0.1): [number, number, number] {
  const th = 0.42, sp = Math.sin(v.pitch), cp = Math.cos(v.pitch), D = 5.35 / v.z, r = [x - v.c[0] * 7, y - (v.c[1] * 5 + D * sp), h - 0.08 - D * cp], prof = -r[1] * sp - r[2] * cp, baixo = r[1] * cp - r[2] * sp;
  return [960 + (r[0] / prof) / (2 * th) * 1080, 540 + (baixo / prof) / (2 * th) * 1080, prof];
}
const DN: Record<string, number> = {'.': 0, K: 1, N: 2, O: 3};
/** quem é dono de cada região agora: século "de" virando século "seculo", região por região */
export function estadoMapa(p: Plano, t: number) {
  const f = p.fonte, ox = Float32Array.from({length: 35}, (_, i) => (i % 7) + 0.5), oy = Float32Array.from({length: 35}, (_, i) => Math.floor(i / 7) + 0.5);
  if (f.dono) {                                                           // mapa do filme: um mundo só; cada região guarda o dono e só muda quando um evento manda
    const de = Float32Array.from([...f.dono].map((c: string) => DN[c])), para = de.slice(), prog = new Float32Array(35).fill(1), dest = new Float32Array(35);
    for (const e of f.eventos ?? []) e.regioes.forEach((r: number, n: number) => {
      const t1 = p.ini + e.ini + n * (e.passo ?? 0.25), o = e.origem?.[n], tl = t - t1; dest[r] = Math.max(dest[r], sobe((tl + 0.55) / 0.4) * (1 - sobe((t - p.ini - (e.fim ?? e.ini + n * (e.passo ?? 0.25) + 2.0)) / 0.7)));
      if (tl < 0) return; if (o) { ox[r] = o[0]; oy[r] = o[1]; }
      if (e.tipo === 'pisca') { const x = tl / 1.7, vai = t - p.ini < e.fim ? 0.5 - 0.5 * Math.cos(Math.PI * 2 * x) : 0; para[r] = DN[e.para]; prog[r] = 0.62 * vai; return; }
      de[r] = para[r]; para[r] = DN[e.para]; prog[r] = pr(tl / (e.seg ?? 1.5));
    });
    if (f.grade != null) for (let i = 0; i < 35; i++) { const x = (t - p.ini - f.grade - 0.10 * ((i % 7) + Math.floor(i / 7))) / 1.1; if (x > 0 && x < 1) dest[i] = Math.max(dest[i], Math.sin(Math.PI * x)); }
    for (const q of f.acende ?? []) for (let i = 0; i < 35; i++) if (para[i] === DN[q.quem]) dest[i] = Math.max(dest[i], 0.8 * sobe((t - p.ini - q.ini) / 0.4) * (1 - sobe((t - p.ini - q.ini - (q.dur ?? 1.4)) / 0.5)));
    return {de, para, prog, dest, ox, oy, muda: [] as number[], a: null, b: SEC[f.seculo ?? 0], t0: p.ini + (f.muda ?? 1.2), passo: 0, alc: 1.9};
  }
  const b = SEC[f.seculo ?? 0], a = f.de != null ? SEC[f.de] : f.nasce ? null : b, de = new Float32Array(35), para = new Float32Array(35), prog = new Float32Array(35), dest = new Float32Array(35);
  const t0 = p.ini + (f.muda ?? 1.2), muda: number[] = []; for (let i = 0; i < 35; i++) { de[i] = a ? DN[a.mapa[i]] : 0; para[i] = DN[b.mapa[i]]; if (f.apaga) para[i] = 0; if (de[i] !== para[i]) muda.push(i); }
  const passo = muda.length > 1 ? Math.min(0.32, (f.muda_seg ?? 3) / muda.length) : 0; muda.sort((x, y) => (para[x] - para[y]) || (x % 7) - (y % 7)); muda.forEach((i, n) => { prog[i] = pr((t - t0 - n * passo) / 1.15); });
  for (const r of f.destaque ?? []) dest[Array.isArray(r) ? r[0] * 7 + r[1] : r] = sobe((t - p.ini - (f.destaque_ini ?? 0.6)) / 0.6);
  if (f.grade != null) for (let i = 0; i < 35; i++) { const x = (t - p.ini - f.grade - 0.10 * ((i % 7) + Math.floor(i / 7))) / 1.1; if (x > 0 && x < 1) dest[i] = Math.max(dest[i], Math.sin(Math.PI * x)); }
  return {de, para, prog, dest, ox, oy, muda, a, b, t0, passo, alc: 1.35};
}

/** EVOLUÇÃO: de onde a onde cada marco do corpo viaja, em partes da tela, e em que ponto está a troca */
export const VIRA = 0.75;
const parCorpo = (p: Plano) => { const r = (CORPOS as any).pares[`${p.fonte.de}>${p.fonte.para}`]; if (!r) throw new Error(`corpos.json não tem a passagem ${p.fonte.de} > ${p.fonte.para}`); return {...r, A: (CORPOS as any).fotos[r.a], B: (CORPOS as any).fotos[r.b]}; };
function corpoEm(p: Plano, t: number) {
  const r = parCorpo(p), pos = (q: number[], j: number[]) => [(q[0] - j[0]) * j[2] + 0.5, (q[1] - j[1]) * j[2] + 0.5], N = Object.keys(r.A.pontos).filter((k) => r.B.pontos[k]), v4 = new Float32Array(28 * 4), M: Record<string, number[][]> = {};
  N.forEach((k, i) => { const a = pos(r.A.pontos[k], r.ja), b = pos(r.B.pontos[k], r.jb); v4.set([...a, ...b], i * 4); M[k] = [a, b]; });
  const eixo = N.filter((k) => ['bc', 'ct', 'be', 'sh', 'mu', 'ey'].includes(k)), meio = (n: number) => [0, 1].map((c) => eixo.reduce((s, k) => s + M[k][n][c], 0) / eixo.length), T = t - p.ini - (p.fonte.vira ?? VIRA), D = p.fim - p.ini, x = pr((T - 0.10) / 1.15);
  return {r, n: N.length, v4, ca: meio(0), cb: meio(1), m: sobe(x), f: T <= 0 ? 0 : 1.75 * (0.35 * pr(T / 1.35) + 0.65 * sobe(T / 1.35)), fb: pr((T - 0.12) / 1.25), zg: 1 + 0.045 * pr((t - p.ini) / (D + p.cauda)) + 0.014 * Math.sin(Math.PI * x), varre: -0.25 + 1.5 * sobe((T - 1.15) / 1.0)};
}
const JAN = (w: number, h: number, W: number, H: number) => (w / h > W / H ? [W / H / (w / h), 1] : [1, w / h / (W / H)]);

const Video: React.FC<{p: Plano; L: Linha; f: number; quadro: (id: string, img: CanvasImageSource) => void}> = ({p, L, quadro}) => (
  <Sequence from={p.q0} durationInFrames={p.q1 - p.q0 + Math.ceil(p.cauda * L.fps) + 1} layout="none">
    <OffthreadVideo src={ins('videos', p.fonte.arq!)} muted startFrom={Math.round((p.fonte.ini ?? 0) * L.fps)} playbackRate={p.fonte.vel ?? 1} toneMapped={false} style={{position: 'absolute', opacity: 0, width: 8, height: 8}} onVideoFrame={(im) => quadro(p.id, im)} />
  </Sequence>
);

export const Palco: React.FC<{linha: Linha; f: number; W: number; H: number; prova?: boolean}> = ({linha: L, f, W, H, prova}) => {
  const ref = useRef<HTMLCanvasElement>(null), motor = useRef<Motor | null>(null), t = f / L.fps, P = ativos(L, t), vids = P.filter((p) => p.fonte.tipo === 'video'), chegou = useRef<Map<string, number>>(new Map()), agora = useRef(f); agora.current = f;
  const pede = useMemo(() => {
    const r: {url: string; modo: 'foto' | 'dado' | 'id'}[] = [];
    for (const p of P) {
      if (p.fonte.tela === 'corpo') { const c = parCorpo(p); for (const x of [c.A.arq, c.B.arq]) { r.push({url: ins('imagens', x), modo: 'foto'}); if (L.prof?.[x]) r.push({url: ins('prof', semExt(x) + '.png'), modo: 'dado'}); } continue; }
      const img = p.fonte.tipo === 'imagem' ? p.fonte.arq : p.fonte.tipo === 'tela' && p.fonte.tela !== 'mapa' ? p.fonte.fundo : null;
      if (img) { r.push({url: ins('imagens', img), modo: 'foto'}); if (L.prof?.[img]) r.push({url: ins('prof', semExt(img) + '.png'), modo: 'dado'}); }
      if (p.fonte.tela === 'mapa') { const e = mapaIdx(L, p); for (const k of new Set([e[0], e[1]])) { r.push({url: ins('mapa', `relevo_${k}.jpg`), modo: 'dado'}, {url: ins('mapa', `altura_${k}.png`), modo: 'dado'}); } r.push({url: ins('mapa', 'regioes.png'), modo: 'id'}); }
    }
    return r;
  }, [P.map((p) => p.id).join()]);
  const pinta = useCallback(() => {
    const m = motor.current!; m.apaga(); const fu = fundoEm(L, t);
    for (const p of P) {
      const e = entrada(p, t), tipo = p.passagem.tipo; if ((tipo === 'escuro' || tipo === 'palpebra' || tipo === 'varre') && e < 0.5) continue;
      // a passagem do plano seguinte também age sobre este (ciclo de dias na elipse, arrasto no movimento)
      const prox = P.find((x) => x.ini >= p.fim - 1e-6 && x !== p), el = [p, prox].find((x) => x && x.passagem.tipo === 'elipse' && entrada(x, t) < 1), ee = el ? entrada(el, t) : 0, ciclo = el ? sobe(ee / 0.14) * (1 - sobe((ee - 0.78) / 0.22)) : 0;
      const va = [p, prox].find((x) => x && x.passagem.tipo === 'varre' && entrada(x, t) < 1), ev = va ? entrada(va, t) : 0, arr = va ? (va === p ? 0.20 * Math.pow(1 - sobe((ev - 0.5) * 2), 2) : 0.20 * Math.pow(sobe(ev * 2), 2)) : 0;
      const base = {uT: t, uSem: f % 997, uGrao: prova ? 0 : 1, uVin: prova ? 0 : 0.34, uEnt: e, uEscuro: fu.escuro, uPensa: fu.pensa, uDesf: fu.desfoque, uLuzT: p.acaso * 20}, ent = {uTipoEnt: e < 1 ? (tipo === 'fusao' ? 1 : tipo === 'elipse' ? 2 : 0) : 0};
      if (p.fonte.tipo === 'tela' && p.fonte.tela === 'mapa') {
        const [ra, rb] = mapaIdx(L, p), v = vistaMapa(p, t), s = estadoMapa(p, t), mi = ra === rb ? 0 : sobe((t - s.t0) / 2.2), g = m.tex.get(ins('mapa', 'regioes.png'))!;
        m.desenha('mapa', {uRelA: ins('mapa', `relevo_${ra}.jpg`), uRelB: ins('mapa', `relevo_${rb}.jpg`), uAltA: ins('mapa', `altura_${ra}.png`), uAltB: ins('mapa', `altura_${rb}.png`), uReg: ins('mapa', 'regioes.png')},
          {...base, uMist: mi, uZ: v.z, uPitch: v.pitch, uC: v.c, uRegTam: [g.w, g.h], uDe: s.de, uPara: s.para, uProg: s.prog, uDest: s.dest, uOx: s.ox, uOy: s.oy, uAlc: s.alc, uCasa: Float32Array.from(p.fonte.casas?.onde ?? [-1, -1, -1]), uCasaF: p.fonte.casas ? sobe((t - p.ini - p.fonte.casas.ini) / 0.9) * (0.62 + 0.38 * Math.sin((t - p.ini - p.fonte.casas.ini) * 2.9 - 1.2)) : 0, uCor: AR_COR, uForca: p.fonte.forca ?? 1, uNuvem: (p.fonte.nuvem ?? 0.8) + ((p.fonte.nuvem_ate ?? p.fonte.nuvem ?? 0.8) - (p.fonte.nuvem ?? 0.8)) * sobe((t - p.ini) / (p.fim - p.ini))}, ent); continue;
      }
      if (p.fonte.tela === 'corpo') {
        const c = corpoEm(p, t), [ua, ub] = [c.r.A.arq, c.r.B.arq].map((x) => ins('imagens', x)), ta = m.tex.get(ua)!, tb = m.tex.get(ub)!, mk = (x: string) => (L.prof?.[x] ? ins('prof', semExt(x) + '.png') : null), bi = p.fonte.bicho;
        m.desenha('corpo', {uA: ua, uB: ub, uMA: mk(c.r.A.arq), uMB: mk(c.r.B.arq)}, {...base, uGrao: 1, uTamA: [ta.w, ta.h], uTamB: [tb.w, tb.h], uCen: c.ca, uCenB: c.cb, uJanA: JAN(ta.w, ta.h, W, H), uJanB: JAN(tb.w, tb.h, W, H), uJA: c.r.ja, uJB: c.r.jb, uCorP: DEUSA[bi === 'caranguejo' ? 'gpt' : bi === 'pinguim' ? 'gemini' : 'claude'].rgb, uPt: {v4: c.v4}, uM: c.m, uF: c.f, uFB: c.fb, uZg: c.zg, uVarre: c.varre}, {...ent, uN: c.n, uTipo: bi === 'caranguejo' ? 1 : bi === 'pinguim' ? 2 : 3}); continue;
      }
      const img = p.fonte.tipo === 'imagem' ? p.fonte.arq : p.fonte.tipo === 'tela' ? p.fonte.fundo : null, url = img ? ins('imagens', img) : p.fonte.tipo === 'video' ? 'video:' + p.id : null, x = url ? m.tex.get(url) : null; if (!url || !x) continue;
      const pf = img && p.fonte.tipo === 'imagem' ? L.prof?.[img] : undefined, tela = p.fonte.tipo === 'tela', q: Plano = p.fonte.tipo === 'video' ? {...p, camera: p.camera ?? {de: [0.5, 0.5, 1], ate: [0.5, 0.5, 1]}, profundidade: 0} : tela ? {...p, camera: {de: [0.46, 0.5, 1.22], ate: [0.54, 0.5, 1.3]}, profundidade: 0} : pf ? p : {...p, profundidade: 0};
      const v = vista(q, t, x.w, x.h, W, H), ar = typeof p.ar === 'string' ? {tipo: p.ar, forca: 1} : p.ar, lz = typeof p.luz === 'string' ? {tipo: p.luz, forca: 1} : p.luz, sent = (prox ?? p).acaso < 0.5 ? 1 : -1;
      const T = {uImg: url, uProf: pf ? ins('prof', semExt(img!) + '.png') : null}, U = {
        ...base, uTam: [x.w, x.h], uC: [v.c[0] + sent * (va === p ? -1 : 1) * arr * 0.5, v.c[1]], uJan: v.jan, uZ: v.z, uPar: v.par, uDolly: v.dolly, uFoco: pf?.foco ?? 0.5, uTemProf: pf ? 1 : 0, uArrasto: [arr * 0.55, 0],
        uDesf: tela ? 1 : fu.desfoque, uEscuro: tela ? (p.fonte.escuro ?? 0.74) : fu.escuro, uCiclo: ciclo, uFase: ee * Math.max(2, Math.round((el?.passagem.seg ?? 3) * 0.95)), uNuvem: lz?.tipo === 'nuvem' ? lz.forca ?? 1 : 0, uFogo: lz?.tipo === 'fogo' ? lz.forca ?? 1 : 0, uArF: ar?.forca ?? 1,
      }, I = {...ent, uAr: ar && !tela ? AR[ar.tipo] ?? 0 : 0}; if (U.uDesf > 0.4) m.suave(T, U, I); else m.desenha('foto', T, U, I);
    }
  }, [f, L]);
  const quadro = useCallback((id: string, img: any) => {
    if (!motor.current) motor.current = new Motor(ref.current!);
    const w = img.naturalWidth ?? img.videoWidth ?? img.width, h = img.naturalHeight ?? img.videoHeight ?? img.height; motor.current.sobe('video:' + id, img, w, h, 'video'); chegou.current.set(id, agora.current);
    solta.current?.();
  }, []);
  const solta = useRef<(() => void) | null>(null);
  useLayoutEffect(() => {
    if (!motor.current) motor.current = new Motor(ref.current!);
    const carga = motor.current.garante(pede); const tem = () => vids.every((p) => chegou.current.get(p.id) === f);
    if (!carga && tem()) { pinta(); return; }
    const h = delayRender(`quadro ${f}`, {timeoutInMilliseconds: 150000}); let vivo = true, pronto = !carga;
    const fim = () => { if (vivo && pronto && tem()) { vivo = false; solta.current = null; pinta(); continueRender(h); } };
    solta.current = fim; if (carga) carga.then(() => { pronto = true; fim(); }).catch((e) => cancelRender(e)); else fim();
    return () => { if (vivo) { vivo = false; continueRender(h); } solta.current = null; };
  }, [f, L]);
  return <>
    <canvas ref={ref} width={W} height={H} style={{position: 'absolute', left: 0, top: 0, width: W, height: H}} />
    {vids.map((p) => <Video key={p.id} p={p} L={L} f={f} quadro={quadro} />)}
  </>;
};
const mapaIdx = (L: Linha, p: Plano): [number, number] => { const m = L.mapas ?? [], b = m[p.fonte.seculo ?? 0] ?? 0, a = p.fonte.de != null ? m[p.fonte.de] ?? b : b; return [a, b]; };

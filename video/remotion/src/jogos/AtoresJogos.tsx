// Peças comuns das cenas de "OS JOGOS DA INFÂNCIA": estado e reações das personagens (respiram, pulam quando alguém fala,
// levam susto, se inclinam para quem fala), eliminação animada (alçapão ou silhueta cinza), câmera que voa até quem fala
// com deriva lenta, kick nos selos e punch-in nas falas. A câmera em si (camFinal/Mundo/focoVivo) vem do Porão, sem edição.
import React from 'react';
import {camFinal, Cam, CaixaMundo, EventoFoco, Foco, focoVivo, montaChaves, naTela, pulso} from '../porao/AtoresPorao';
import {Jogador, larguraJogador} from './Jogador';
import {corJogo, nomeJogo} from './elenco';
import {clamp, Estado, OverJogos, prog, Pt, suave, TINTA_J} from './tiposJogos';
import type {RotuloPosJ} from './OverlaysJogos';

export type {Cam, Foco, EventoFoco, CaixaMundo};
export {camFinal, naTela, focoVivo, montaChaves};

// ================= estado =================
export const estadoBase = (id: string, inicial: Estado | undefined, over: OverJogos[], f: number): Estado => {
  let e: Estado = inicial ?? 'normal';
  let melhor = -1;
  for (const o of over)
    if (o.tipo === 'acao' && o.ia === id && o.at <= f && o.at >= melhor) {
      e = o.estado;
      melhor = o.at;
    }
  return e;
};

export type FalaAtivaJ = {ia: string; tipo: 'fala' | 'pensa'; at: number; dur: number} | null;
export const falaAtiva = (over: OverJogos[], f: number): FalaAtivaJ => {
  let r: FalaAtivaJ = null;
  for (const o of over) if ((o.tipo === 'fala' || o.tipo === 'pensa') && f >= o.at && f < o.at + o.dur && (!r || o.at >= r.at)) r = {ia: o.ia, tipo: o.tipo, at: o.at, dur: o.dur};
  return r;
};
export const elimDe = (id: string, over: OverJogos[]) => {
  let at: number | null = null;
  for (const o of over) if (o.tipo === 'elimina' && o.ia === id && (at === null || o.at < at)) at = o.at;
  return at;
};
export const efeitoAt = (over: OverJogos[], nome: string): number | null => {
  let at: number | null = null;
  for (const o of over) if (o.tipo === 'efeito' && o.nome === nome && (at === null || o.at < at)) at = o.at;
  return at;
};

const ACUSA = /(!|\bvoc[êe]\b|mentir|mentiu|mentira|trai|suspeit|culpad|acus|elimin|perde|burr|idiot|covard)/i;
const SUSTO_EF = ['tremor', 'flash', 'vira', 'quebra', 'queda', 'apito'];

const falandoAgora = (id: string, over: OverJogos[], f: number) => over.some((o) => (o.tipo === 'fala' || o.tipo === 'pensa') && o.ia === id && f >= o.at && f < o.at + o.dur);

// pulinho de quem escuta, susto com tremidinha (fala acusatória, selo, efeito, eliminação), squash quando muda de ação
export const reacao = (id: string, over: OverJogos[], f: number, k: number) => {
  let dy = 0;
  let sy = 1;
  let susto = false;
  let treme = 0;
  const fala = falandoAgora(id, over, f);
  for (const o of over) {
    if (o.tipo === 'fala' && o.ia !== id) {
      const d = f - o.at - 2 - k * 2;
      if (d >= 0 && d < 11) dy = Math.min(dy, -20 * Math.sin((Math.PI * d) / 11));
      if (ACUSA.test(o.texto) && !fala) {
        const e = f - o.at - k;
        if (e >= 0 && e < 26) {
          susto = true;
          treme = Math.max(treme, 1 - e / 26);
        }
      }
    }
    if ((o.tipo === 'selo' || o.tipo === 'numero') && !fala) {
      const d = f - o.at - k;
      if (d >= 0 && d < 10) dy = Math.min(dy, -14 * Math.sin((Math.PI * d) / 10));
      if (d >= 0 && d < 20) {
        susto = true;
        treme = Math.max(treme, 1 - d / 20);
      }
    }
    if (o.tipo === 'efeito' && SUSTO_EF.includes(o.nome)) {
      const d = f - o.at - k;
      if (d >= 0 && d < 12) dy = Math.min(dy, -22 * Math.sin((Math.PI * d) / 12));
      if (f >= o.at && f < o.at + 36) susto = true;
      if (d >= 0 && d < 28) treme = Math.max(treme, 1 - d / 28);
    }
    if (o.tipo === 'elimina' && o.ia !== id) {
      const d = f - o.at - k;
      if (d >= 0 && d < 12) dy = Math.min(dy, -18 * Math.sin((Math.PI * d) / 12));
      if (d >= 0 && d < 40) susto = true;
    }
    if (o.tipo === 'acao' && o.ia === id) {
      const d = f - o.at;
      if (d >= 0 && d < 14) sy = 1 - 0.09 * Math.sin((d / 14) * Math.PI * 2) * (1 - d / 14);
    }
  }
  const dx = treme > 0 ? Math.sin(f * 2.9 + k * 1.7) * 5 * treme : 0;
  return {dy, sy, sx: 1 / Math.sqrt(sy), susto, dx};
};

export const pesoFala = (id: string, over: OverJogos[], f: number) => {
  let w = 0;
  for (const o of over) {
    if ((o.tipo !== 'fala' && o.tipo !== 'pensa') || o.ia !== id) continue;
    w = Math.max(w, Math.min(prog(f, o.at - 2, o.at + 8), 1 - prog(f, o.at + o.dur, o.at + o.dur + 10)));
  }
  return suave(w);
};

const olharOcioso = (f: number, i: number) => {
  const r = Math.sin((Math.floor((f + i * 37) / 75) + i * 11) * 12.9898) * 43758.5453;
  const v = r - Math.floor(r);
  return v < 0.33 ? -1 : v < 0.66 ? 0 : 1;
};

// ================= atores =================
export type BaseAtor = {id: string; x: number; chao: number; altura: number; estado?: Estado; cinza?: boolean; virada?: boolean; semRotulo?: boolean; olhar?: number};
export type ModoElim = 'alcapao' | 'cinza' | 'nada';
export type AtorJ = BaseAtor & {
  estado: Estado;
  fala: boolean;
  olhar: number;
  dy: number;
  dx: number;
  rot: number;
  sx: number;
  sy: number;
  visivel: boolean;
  semente: number;
  foco: boolean;
  cinza: boolean;
  afunda: number; // 0..1 (some pelo alçapão)
  buraco: number; // 0..1 (alçapão aberto embaixo)
};

export const animaAtores = (bases: BaseAtor[], over: OverJogos[], f: number, modo: ModoElim = 'cinza', cresce = 0.04): AtorJ[] => {
  const fa = falaAtiva(over, f);
  const falante = fa ? bases.find((b) => b.id === fa.ia) ?? null : null;
  const xs = bases.map((b) => b.x);
  const centro = xs.length ? xs.reduce((s, x) => s + x, 0) / xs.length : 960;
  return bases.map((b, i) => {
    const base = estadoBase(b.id, b.estado, over, f);
    const r = reacao(b.id, over, f, i);
    const ehFalante = !!falante && falante.id === b.id;
    let estado: Estado = base;
    let fala = false;
    if (ehFalante && fa) {
      if (fa.tipo === 'fala') {
        fala = true;
        if (base === 'normal') estado = 'falando';
      } else if (base === 'normal') estado = 'pensando';
    } else if (r.susto && base === 'normal') estado = 'susto';
    let olhar = b.olhar ?? olharOcioso(f, i);
    if (ehFalante) olhar = Math.abs(centro - b.x) < 40 ? 0 : Math.sign(centro - b.x);
    else if (falante && fa?.tipo === 'fala') olhar = Math.abs(falante.x - b.x) < 20 ? 0 : Math.sign(falante.x - b.x);
    // quem escuta se inclina um pouco para quem fala
    let rot = 0;
    if (falante && fa?.tipo === 'fala' && !ehFalante) {
      const w = Math.min(prog(f, fa.at, fa.at + 8), 1 - prog(f, fa.at + fa.dur - 6, fa.at + fa.dur + 4));
      rot = suave(w) * (Math.abs(falante.x - b.x) < 20 ? 0 : Math.sign(falante.x - b.x)) * 2.4;
    }
    const pf = pesoFala(b.id, over, f);
    let cinza = !!b.cinza;
    let afunda = 0;
    let buraco = 0;
    let dy = r.dy;
    let dx = r.dx;
    const tE = elimDe(b.id, over);
    if (tE !== null && f >= tE) {
      const d = f - tE;
      if (d < 10) {
        estado = 'susto';
        dx += Math.sin(f * 3.1) * 4;
      }
      if (modo === 'alcapao') {
        buraco = suave(prog(d, 4, 12));
        afunda = Math.pow(prog(d, 10, 26), 2);
        if (d >= 10) dy = 0;
      } else if (modo === 'cinza' && d >= 8) {
        cinza = true;
        estado = 'chorando';
      }
    }
    return {
      ...b, estado, fala, olhar, dy, dx, rot, sx: r.sx, sy: r.sy, visivel: afunda < 1, semente: i * 7 + 3, foco: ehFalante || pf > 0.5,
      cinza, afunda, buraco, altura: b.altura * (1 + cresce * pf),
    };
  });
};

// cabeça (para o rabinho do balão) e topo da cabeça (rótulo)
export const cabecaAtor = (a: {x: number; chao: number; altura: number; dy?: number; dx?: number}): Pt => ({x: a.x + (a.dx ?? 0), y: a.chao + (a.dy ?? 0) - a.altura * 0.84});
export const topoAtor = (a: {x: number; chao: number; altura: number; dy?: number; dx?: number}): Pt => ({x: a.x + (a.dx ?? 0), y: a.chao + (a.dy ?? 0) - a.altura * 0.99});

export const rotulosDeJ = (atores: AtorJ[], cam: Cam, so?: Set<string>): RotuloPosJ[] =>
  atores
    .filter((a) => a.visivel && !a.cinza && a.afunda <= 0 && !a.semRotulo && (!so || so.has(a.id)))
    .map((a) => {
      const pt = naTela(cam, topoAtor(a));
      const queixo = naTela(cam, {x: a.x, y: a.chao + a.dy - a.altura * 0.6});
      return {id: a.id, nome: nomeJogo(a.id), cor: corJogo(a.id), x: pt.x, y: pt.y, y2: queixo.y};
    });

// Ator dentro de um <svg> do mundo (pés em x, chao). Alçapão: buraco no chão + a pessoa afunda recortada pelo piso.
export const AtorSvg: React.FC<{a: AtorJ; frame: number; pre: string}> = ({a, frame, pre}) => {
  if (!a.visivel && a.buraco <= 0) return null;
  const w = larguraJogador(a.altura);
  const cid = `${pre}-cl-${a.id}`;
  const cor = corJogo(a.id);
  const tampa = a.buraco;
  return (
    <g transform={`translate(${a.x} ${a.chao})`}>
      {a.buraco > 0 ? (
        <g>
          <ellipse cx={0} cy={4} rx={w * 0.62 * tampa + 1} ry={w * 0.2 * tampa + 1} fill="#120812" stroke={TINTA_J} strokeWidth={5} />
          <ellipse cx={0} cy={8} rx={w * 0.45 * tampa} ry={w * 0.12 * tampa} fill="#000" opacity={0.6} />
          {/* tampa do alçapão balançando aberta */}
          <path
            d={`M${-w * 0.62 * tampa} 4 L${-w * 0.62 * tampa - w * 0.12} ${-w * 0.5 * tampa + Math.sin(frame / 4) * 3} L${-w * 0.62 * tampa + w * 0.3} ${-w * 0.42 * tampa + Math.sin(frame / 4) * 3} L${-w * 0.62 * tampa + w * 0.42} 2 Z`}
            fill="#8a5530" stroke={TINTA_J} strokeWidth={4} strokeLinejoin="round"
          />
        </g>
      ) : null}
      {a.visivel ? (
        <>
          {a.foco && !a.cinza ? <ellipse cx={0} cy={2} rx={w * 0.62} ry={a.altura * 0.045} fill={cor} opacity={0.55} /> : null}
          {a.afunda > 0 ? (
            <defs>
              <clipPath id={cid}>
                <rect x={-w * 2} y={-a.altura * 2} width={w * 4} height={a.altura * 2 + 2} />
              </clipPath>
            </defs>
          ) : null}
          <g clipPath={a.afunda > 0 ? `url(#${cid})` : undefined}>
            <g transform={`translate(${a.dx} ${a.dy + a.afunda * a.altura * 1.05}) rotate(${a.rot}) scale(${a.sx} ${a.sy})`}>
              <Jogador id={a.id} estado={a.estado} frame={frame} semente={a.semente} olhar={a.olhar} altura={a.altura} x={-w / 2} y={-a.altura} virada={a.virada} fala={a.fala} cinza={a.cinza} />
            </g>
          </g>
        </>
      ) : null}
    </g>
  );
};

// ================= câmera =================
// zoom extra: narração (empurrão leve), kicks (selo/número/efeito/eliminação) e punch-in nas falas
export const zExtraJ = (over: OverJogos[], f: number, punch = 0.035) => {
  let n = 0;
  let k = 0;
  let p = 0;
  for (const o of over) {
    const d = f - o.at;
    if (o.tipo === 'narra' && d >= 0 && d <= o.dur) n = Math.max(n, Math.min(1, d / 30, (o.dur - d) / 30));
    if (o.tipo === 'selo' || o.tipo === 'numero' || o.tipo === 'efeito' || o.tipo === 'elimina' || o.tipo === 'inscrito') k = Math.max(k, pulso(d, 2, 8));
    if (o.tipo === 'fala' || o.tipo === 'pensa') p = Math.max(p, pulso(d - 4, 4, 12));
  }
  return (1 + 0.025 * suave(n)) * (1 + 0.04 * k) * (1 + punch * p);
};

export type OptCam = {
  atores: AtorJ[];
  over: OverJogos[];
  f: number;
  dur: number;
  seed: number;
  base: (fr: number) => Foco; // plano geral vivo (passeio)
  alvoTela?: number; // altura (px de tela) de quem fala no close
  zMax?: number;
  extras?: EventoFoco[];
  zMin?: number;
  deriva?: number;
  passeio?: number;
  cy?: number;
  posEm?: (id: string, fr: number) => {x: number; chao: number; altura: number} | null;
  falas?: boolean; // false: a cena já mandou os eventos de fala (com zoom sem cortar cabeça) em `extras`
};

// alvo da câmera para alguém (cabeça um pouco acima do centro: sobra espaço para o balão em cima)
export const focoEm = (p: {x: number; chao: number; altura: number}, alvoTela = 560, zMax = 2.5): Foco => ({
  x: p.x, y: p.chao - p.altura * 0.62, z: clamp(alvoTela / Math.max(60, p.altura) / 1.1, 1.05, zMax),
});

export const camJogo = (o: OptCam): Cam => {
  const {atores, over, f, dur, seed} = o;
  const pos = (id: string, fr: number) => (o.posEm ? o.posEm(id, fr) : atores.find((a) => a.id === id) ?? null);
  const ev: EventoFoco[] = [...(o.extras ?? [])];
  for (const q of over) {
    if ((q.tipo === 'fala' || q.tipo === 'pensa') && o.falas !== false) {
      const p = pos(q.ia, Math.min(q.at + 12, dur - 1));
      if (p) ev.push({at: q.at, dur: q.dur, alvo: focoEm(p, o.alvoTela, o.zMax)});
    }
    if (q.tipo === 'elimina') {
      const p = pos(q.ia, Math.min(q.at, dur - 1));
      if (p) {
        // quem cai fica à esquerda do centro: a placa do Inspetor entra à direita
        const fz = focoEm(p, (o.alvoTela ?? 560) * 0.8, o.zMax);
        ev.push({at: q.at - 4, dur: Math.max(40, q.dur), alvo: {x: fz.x + 260 / fz.z, y: fz.y + 30 / fz.z, z: fz.z}});
      }
    }
  }
  ev.sort((a, b) => a.at - b.at);
  ev.forEach((e, k) => {
    const de = k > 0 ? ev[k - 1].alvo.x : o.base(Math.max(0, e.at - 6)).x;
    e.T = e.T ?? clamp(Math.round((Math.abs(e.alvo.x - de) * 1.3) / 45), 11, 18);
  });
  const foco = focoVivo(o.base, montaChaves(ev, o.base(0), 12, 6, 20), f);
  const fa = falaAtiva(over, f);
  const af = fa ? atores.find((a) => a.id === fa.ia) : undefined;
  const peso = fa ? prog(f, fa.at + 8, fa.at + 20) : 0;
  const seguro: CaixaMundo[] =
    af && af.visivel && peso > 0 ? [{x0: af.x - af.altura * 0.28, x1: af.x + af.altura * 0.28, y0: af.chao + af.dy - af.altura * 1.12, y1: af.chao - af.altura * 0.45, peso}] : [];
  return camFinal(foco, f, dur, seed, {zMin: o.zMin ?? 1.06, deriva: o.deriva ?? 0.07, extraZ: zExtraJ(over, f), passeio: o.passeio ?? 24, respira: 0.012, seguro, cy: o.cy});
};

// passeio padrão: vai de um ponto a outro de uma lista a cada `per` quadros (deslize suave)
export const passeioEntre = (alvos: Foco[], seed: number, per = 110) => (fr: number): Foco => {
  if (!alvos.length) return {x: 960, y: 540, z: 1};
  const n = alvos.length;
  const desl = Math.round(seed * 37);
  const fase = fr + desl;
  const k = Math.floor(fase / per);
  const a = alvos[(((k - 1) % n) + n) % n];
  const b = alvos[((k % n) + n) % n];
  const e = suave(clamp((fase - k * per) / 40, 0, 1));
  return {x: a.x + (b.x - a.x) * e, y: a.y + (b.y - a.y) * e, z: a.z + (b.z - a.z) * e};
};

// AMONG US HUMANO VS 9 IAS (The Skeld): motor de mapa baseado no Jogo8, adaptado para o formato protagonista
// (Roxo = Felipe, ehHumano: true). Quando Roxo esta VIVO, a camera segue Roxo suavemente (Catmull-Rom) com aura
// roxa discreta no chao e cracha SVG limpo "VOCE". No instante em que Roxo MORRE ou e EJETADO, a aura e o foco
// padrao desligam automaticamente e a camera passa a acompanhar jogadores VIVOS falando/agindo (modo espectador).
// ZERO emojis: todos os icones sao SVG inline.
import React, {useId} from 'react';
import {ArteSkeld, pontoV5} from '../amongus/nave/ArteSkeld';
import {NAVE, caminho, centroSala, salaEm} from '../amongus/nave/mapa';
import {TILE, type Sala} from '../amongus/nave/spec';
import {relogio, type Relogio} from '../zumbi/Jogo';
import {Crewmate4} from '../amongus/Crewmate4';

export {relogio, type Relogio};
type Pt = {x: number; y: number};

export type EstadoJ = {
  cor: string;
  sala: Sala;
  p: [number, number];
  vivo: boolean;
  corpo: boolean;
  papel: string;
  time: string;
  ejetado?: boolean;
  salto?: 'duto';
  poca?: boolean;
  ap?: string;
  inv?: boolean;
  esc?: boolean;
  ehHumano?: boolean;
};

export type Jogador = {
  cor: string;
  modelo: string;
  papel: string;
  time: string;
  ehHumano?: boolean;
};

export type Tique = {
  tique: number;
  tarefas: number;
  total: number;
  sab: string | null;
  portas?: string[];
  estados: EstadoJ[];
};

export type Evento = {tique: number; tipo: string; [k: string]: unknown};

export type Reuniao = {
  tique: number;
  tipo: string;
  chamador: string;
  corpo?: string | null;
  sala: string;
  votos: Record<string, string>;
  expulso: string | null;
  empate: boolean;
  eraImpostor?: boolean | null;
  papelExpulso?: string | null;
  motivos?: {cor: string; alvo: string; texto: string}[];
};

export type Log = {
  inicio?: Record<string, [number, number]>; // tique 0: todos no Refeitorio (so na partida 5)
  partida: number;
  humano?: string | {cor: string; nome?: string; papel?: string; time?: string};
  jogadores: Jogador[];
  tiques: Tique[];
  eventos: Evento[];
  reunioes: Reuniao[];
  cfg: {limite: number; revelarExpulso?: boolean; nImpostores?: number};
  resultado: {time: string; motivo: string; tique?: number};
};

export type Cam = {sala?: Sala; cor?: string; mapa?: boolean; zoom?: number; seguirFala?: boolean};
export type CamKey = {at: number; cam: Cam; etiqueta?: string};

export const MUNDO = {w: NAVE.cols * TILE, h: NAVE.rows * TILE};
export const nomeSala = (s: string) => NAVE.salas[s as Sala]?.nome ?? s;
export const corHumano = (log: Log): string => {
  if (typeof log.humano === 'string' && log.humano) return log.humano;
  if (log.humano && typeof log.humano === 'object' && typeof log.humano.cor === 'string' && log.humano.cor) return log.humano.cor;
  return log.jogadores.find((j) => j.ehHumano)?.cor ?? 'Roxo';
};

let W = 1920, H = 1080;
const estadosEm = (log: Log, n: number) => log.tiques[Math.max(0, Math.min(log.tiques.length - 1, n - 1))].estados;

const hash = (s: string, k = 0) => {
  let h = 2166136261 ^ k;
  for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619);
  h = Math.imul(h ^ (h >>> 13), 0x5bd1e995);
  return ((h ^ (h >>> 15)) >>> 0) / 4294967296;
};
const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));

function aoLongo(pts: Pt[], k: number): Pt {
  if (pts.length < 2) return pts[0];
  const seg = pts.slice(1).map((q, j) => Math.hypot(q.x - pts[j].x, q.y - pts[j].y));
  const tot = seg.reduce((a, b) => a + b, 0);
  let alvo = clamp(k) * tot;
  for (let j = 0; j < seg.length; j++) {
    if (alvo <= seg[j] || j === seg.length - 1) {
      const u = seg[j] ? clamp(alvo / seg[j]) : 1;
      return {x: pts[j].x + (pts[j + 1].x - pts[j].x) * u, y: pts[j].y + (pts[j + 1].y - pts[j].y) * u};
    }
    alvo -= seg[j];
  }
  return pts[pts.length - 1];
}

const lugarEm = (log: Log, n: number, i: number): Pt => {
  const e = estadosEm(log, n)[i];
  return pontoV5(e.sala, {x: e.p[0], y: e.p[1]});
};

type Plano = {a: EstadoJ; b: EstadoJ; pts: Pt[]; len: number};
const PLANOS = new WeakMap<Log, Map<number, Plano[]>>();

function plano(log: Log, n: number): Plano[] {
  let m = PLANOS.get(log);
  if (!m) PLANOS.set(log, (m = new Map()));
  const nn = Math.max(1, Math.min(log.tiques.length, n));
  let p = m.get(nn);
  if (p) return p;
  const A = nn <= 1 ? estadosEm(log, 1) : estadosEm(log, nn - 1);
  const B = estadosEm(log, nn);
  p = B.map((b, i) => {
    const a = A[i] ?? b;
    const ini0 = nn <= 1 ? log.inicio?.[b.cor] : undefined;
    const duto0 = NAVE.salas.Refeitorio.duto;
    const pa = ini0 ? pontoV5('Refeitorio', b.salto && duto0 ? duto0 : {x: ini0[0], y: ini0[1]}) : lugarEm(log, nn <= 1 ? 1 : nn - 1, i);
    const pb = lugarEm(log, nn, i);
    const longe = Math.hypot(pb.x - pa.x, pb.y - pa.y) > 2;
    const pts = !longe ? [pa, pb] : b.salto || !a.vivo ? [pa, pb] : (ini0 ? 'Refeitorio' : a.sala) !== b.sala ? caminho(pa, pb) : [pa, pb];
    const len = pts.slice(1).reduce((s, q, j) => s + Math.hypot(q.x - pts[j].x, q.y - pts[j].y), 0);
    return {a, b, pts, len};
  });
  m.set(nn, p);
  return p;
}

const INICIO_DUTO = 272;
const VEL = 15; // px do mundo por quadro (~450 px/s)

function janela(log: Log, R: Relogio, n: number, i: number) {
  const pl = plano(log, n)[i];
  const fs = R.fDe(n - 1), fe = R.fDe(n);
  const D = Math.max(1, fe - fs);
  if (pl.len < 2) return {pl, fs, fe, D, ws: fs, wd: 0};
  const atraso = Math.min(0.3 * D, 10 + hash(pl.b.cor, 1) * 14);
  // Abertura da partida 5: Roxo desce primeiro, depois o Ciano pula no duto na frente do Verde e do Preto
  const ws = n <= 1 && log.inicio ? fs + (pl.b.salto ? INICIO_DUTO : pl.b.cor === corHumano(log) ? 150 : INICIO_DUTO + 22) : fs + atraso;
  const wd = pl.b.salto ? Math.max(1, Math.min(18, (fe - ws) * 0.94)) : Math.max(1, Math.min(pl.len / VEL, (fe - ws) * 0.94));
  return {pl, fs, fe, D, ws, wd};
}

function passeio(cor: string, f: number, raio: number): Pt {
  if (raio <= 0) return {x: 0, y: 0};
  const per = 84, fase = hash(cor, 2) * per;
  const g = f + fase, k = Math.floor(g / per), u = (g - k * per) / per;
  const alvo = (j: number) => {
    const a = hash(cor, 10 + j) * Math.PI * 2;
    const r = raio * Math.sqrt(hash(cor, 50 + j));
    return {x: r * Math.cos(a), y: 0.55 * r * Math.sin(a)};
  };
  const p0 = alvo(k - 1), p1 = alvo(k);
  const m = clamp(u / 0.42), e = m * m * (3 - 2 * m);
  return {x: p0.x + (p1.x - p0.x) * e, y: p0.y + (p1.y - p0.y) * e};
}

export type Pos = {cor: string; e: EstadoJ; morto: boolean; ejetado: boolean; k: number; p: Pt; rastro?: Pt[]; andando: boolean; virado: boolean};

function posBase(log: Log, R: Relogio, i: number, f: number): Pos {
  const T = R.T(f);
  const n = Math.max(1, Math.ceil(T));
  const J = janela(log, R, n, i);
  const {pl, fs, D, ws, wd} = J;
  const {a, b} = pl;
  let base: Pt = pl.pts[0], m = 0, kEsc = 1;
  if (pl.len >= 2 && b.salto) {
    m = clamp((f - ws) / wd);
    base = m < 0.5 ? pl.pts[0] : pl.pts[pl.pts.length - 1];
    kEsc = Math.abs(1 - 2 * m);
  } else if (pl.len >= 2) {
    m = clamp((f - ws) / wd);
    const e = 0.7 * m + 0.3 * m * m * (3 - 2 * m);
    base = aoLongo(pl.pts, e);
    if (a.sala !== b.sala && m > 0 && m < 1) {
      const q = aoLongo(pl.pts, Math.min(1, e + 0.01));
      const dx = q.x - base.x, dy = q.y - base.y, d = Math.hypot(dx, dy) || 1;
      const lado = (hash(b.cor, 3) - 0.5) * 50 * Math.min(1, m * 5, (1 - m) * 5);
      base = {x: base.x - (dy / d) * lado, y: base.y + (dx / d) * lado};
    }
  } else {
    base = pl.pts[pl.pts.length - 1];
  }
  let dist = Infinity;
  for (const nn of [n - 1, n, n + 1]) {
    if (nn < 1 || nn > log.tiques.length) continue;
    const j = nn === n ? J : janela(log, R, nn, i);
    if (j.wd <= 0) continue;
    dist = Math.min(dist, f < j.ws ? j.ws - f : f > j.ws + j.wd ? f - j.ws - j.wd : 0);
  }
  const dentro = f - fs;
  const muda = Math.min(0.3 * D, 12);
  const cai = Math.max(muda, pl.len >= 2 ? ws + wd - fs : 0);
  const morto = !b.vivo && (!a.vivo || dentro >= cai);
  const ejetado = Boolean(b.ejetado) && (!a.vivo || dentro >= muda);
  const eAgora: EstadoJ = dentro < muda ? {...b, ap: a.ap, inv: a.inv, esc: a.esc, poca: a.poca, ejetado: a.ejetado} : b;
  const w = clamp(dist / 12);
  const o = passeio(b.cor, f, morto || ejetado ? 0 : 24);
  return {cor: b.cor, e: eAgora, morto: morto || ejetado, ejetado, k: kEsc, p: {x: base.x + o.x * w, y: base.y + o.y * w}, andando: false, virado: false};
}

function separa(ps: Pos[], R0 = 132) {
  for (let it = 0; it < 4; it++) {
    for (let i = 0; i < ps.length; i++) {
      for (let j = i + 1; j < ps.length; j++) {
        if (ps[i].morto !== ps[j].morto) continue;
        const A = ps[i].p, B = ps[j].p;
        const dx = B.x - A.x, dy = (B.y - A.y) * 1.6;
        let d = Math.hypot(dx, dy);
        if (d >= R0) continue;
        if (d < 0.5) d = 0.5;
        const k = ((R0 - d) / R0) * 18;
        const sx = Math.abs(dx) < 3 ? (hash(ps[i].cor + ps[j].cor) < 0.5 ? -3 : 3) : dx;
        const sy = dy * 0.25;
        const n = Math.hypot(sx, sy) || 1;
        const ux = sx / n, uy = sy / n / 1.6;
        ps[i].p = {x: A.x - ux * k, y: A.y - uy * k};
        ps[j].p = {x: B.x + ux * k, y: B.y + uy * k};
      }
    }
  }
  return ps;
}

export function posicoes(log: Log, R: Relogio, f: number, lado = false): Pos[] {
  const n = estadosEm(log, Math.max(1, Math.ceil(R.T(f)))).length;
  const ps: Pos[] = [];
  for (let i = 0; i < n; i++) {
    const p = posBase(log, R, i, f);
    if (lado) {
      const x = (g: number) => posBase(log, R, i, g).p;
      const a = x(f - 2), b = x(f + 2);
      const v = Math.hypot(b.x - a.x, b.y - a.y) / 4;
      p.andando = v > 0.9 && !p.morto;
      if (v > 55 && !p.morto) p.rastro = [x(f - 2), x(f - 4), x(f - 6)];
      let vx = b.x - a.x, achou = Math.abs(vx) > 4;
      const g0 = Math.floor(f / 4) * 4;
      for (let k = 0; !achou && k < 30; k++) {
        const q = x(g0 - 4 * k - 6), q2 = x(g0 - 4 * k);
        vx = q2.x - q.x;
        achou = Math.abs(vx) > 4;
      }
      p.virado = achou ? vx < 0 : hash(p.cor, 4) < 0.5;
    }
    ps.push(p);
  }
  return separa(ps);
}

// Estado exato do humano (Roxo) no quadro f: usado para sincronizar aura, camera e indicador MODO ESPECTADOR.
export function estaHumanoVivo(log: Log, R: Relogio, f: number): {cor: string; vivo: boolean; ejetado: boolean} {
  const hCor = corHumano(log);
  const ests = estadosEm(log, Math.max(1, Math.ceil(R.T(f))));
  const idx = ests.findIndex((e) => e.cor === hCor);
  if (idx < 0) return {cor: hCor, vivo: false, ejetado: false};
  const p = posBase(log, R, idx, f);
  const vivo = !p.morto && !p.ejetado && p.e.vivo && !p.e.ejetado;
  return {cor: hCor, vivo, ejetado: p.ejetado || Boolean(p.e.ejetado)};
}

export type AlvoFala = {cor: string; peso: number};

const lim = (c: number, vis: number, tot: number, folga: number) =>
  vis >= tot + 2 * folga ? tot / 2 : clamp(c, vis / 2 - folga, tot - vis / 2 + folga);

function enquadraGrupo(ps: Pos[], sMin: number, sMax: number): {x: number; y: number; s: number} {
  if (!ps.length) return {x: MUNDO.w / 2, y: MUNDO.h / 2, s: sMin};
  const xs = ps.map((q) => q.p.x), ys = ps.map((q) => q.p.y);
  const cx = (Math.min(...xs) + Math.max(...xs)) / 2;
  const cy = (Math.min(...ys) + Math.max(...ys)) / 2 - 40;
  const s = clamp(Math.min(W / (Math.max(...xs) - Math.min(...xs) + 1500), H / (Math.max(...ys) - Math.min(...ys) + 1000)), sMin, sMax);
  return {x: lim(cx, W / s, MUNDO.w, 120), y: lim(cy, H / s, MUNDO.h, 160), s};
}

function atorEventoVivo(log: Log, n: number, vivos: Pos[]): Pos | undefined {
  const evs = log.eventos.filter((e) => e.tique === n);
  for (const e of evs) {
    const candidatos = [e.assassino, e.cor, e.chamador, e.vitima].filter((v): v is string => typeof v === 'string');
    for (const cor of candidatos) {
      const achou = vivos.find((p) => p.cor === cor);
      if (achou) return achou;
    }
  }
  return undefined;
}

function alvoCam(log: Log, R: Relogio, f: number, cam: Cam, falas: AlvoFala[], focos: string[] = []): {x: number; y: number; s: number} {
  const fit = Math.min(W / MUNDO.w, H / MUNDO.h);
  const hCor = corHumano(log);
  const ps = posicoes(log, R, f);
  const vivos = ps.filter((x) => !x.morto && !x.ejetado && x.e.vivo);
  const hPos = ps.find((x) => x.cor === hCor);
  const humanoVivo = !!hPos && !hPos.morto && !hPos.ejetado && hPos.e.vivo;
  const nT = Math.max(1, Math.ceil(R.T(f)));

  // Mapa aberto explicito
  if (cam.mapa) {
    const s0 = fit * (cam.zoom ?? 1);
    const focosVivos = focos.length ? vivos.filter((x) => focos.includes(x.cor)) : [];
    const grupo = focosVivos.length ? focosVivos : vivos.length ? vivos : ps;
    return enquadraGrupo(grupo, s0, 0.62);
  }

  const querHumano = !cam.sala && (!cam.cor || cam.cor === hCor);
  const s = 0.62 * (cam.zoom ?? (querHumano ? 1.55 : 1.6));

  // Caso 1: protagonista (Roxo) VIVO e cena pede Roxo ou nao especificou alvo
  if (querHumano && humanoVivo && hPos) {
    let alvo: Pt = {x: hPos.p.x, y: hPos.p.y - 60};
    if (cam.seguirFala === true && falas.length) {
      let wx = 0, wy = 0, W0 = 0;
      for (const a of falas) {
        const p = vivos.find((x) => x.cor === a.cor)?.p;
        if (!p || a.peso <= 0) continue;
        wx += a.peso * p.x; wy += a.peso * (p.y - 60); W0 += a.peso;
      }
      if (W0 > 0) {
        const k = Math.min(1, W0) * 0.65;
        alvo = {x: alvo.x + (wx / W0 - alvo.x) * k, y: alvo.y + (wy / W0 - alvo.y) * k};
      }
    }
    return {x: lim(alvo.x, W / s, MUNDO.w, 120), y: lim(alvo.y, H / s, MUNDO.h, 160), s};
  }

  // Caso 2: protagonista (Roxo) MORTO ou EJETADO e cena nao fixou outra sala/cor viva -> MODO ESPECTADOR
  if (querHumano && !humanoVivo) {
    // Prioridade 1: jogadores VIVOS falando/pensando na cena
    let wx = 0, wy = 0, W0 = 0;
    for (const a of falas) {
      const p = vivos.find((x) => x.cor === a.cor)?.p;
      if (!p || a.peso <= 0) continue;
      wx += a.peso * p.x; wy += a.peso * (p.y - 60); W0 += a.peso;
    }
    if (W0 > 0) {
      const ax = wx / W0, ay = wy / W0;
      return {x: lim(ax, W / s, MUNDO.w, 120), y: lim(ay, H / s, MUNDO.h, 160), s};
    }
    // Prioridade 2: focos VIVOS da cena (excluindo Roxo morto)
    const focosVivos = focos.length ? vivos.filter((x) => focos.includes(x.cor)) : [];
    if (focosVivos.length === 1) {
      const p = focosVivos[0].p;
      return {x: lim(p.x, W / s, MUNDO.w, 120), y: lim(p.y - 60, H / s, MUNDO.h, 160), s};
    }
    if (focosVivos.length > 1) {
      return enquadraGrupo(focosVivos, fit * 1.1, Math.min(s, 0.82));
    }
    // Prioridade 3: jogador VIVO protagonizando evento no tique atual (assassino, duto, sabotagem, reporte)
    const ator = atorEventoVivo(log, nT, vivos);
    if (ator) {
      return {x: lim(ator.p.x, W / s, MUNDO.w, 120), y: lim(ator.p.y - 60, H / s, MUNDO.h, 160), s};
    }
    // Prioridade 4: enquadrar jogadores vivos restantes (nunca ficar preso no corpo/lugar do Roxo!)
    return enquadraGrupo(vivos, fit * 1.05, Math.min(s, 0.72));
  }

  // Caso 3: sala especifica ou outra cor especifica
  let alvo: Pt;
  if (cam.sala) {
    alvo = centroSala(cam.sala);
  } else {
    const alvoCor = ps.find((x) => x.cor === cam.cor);
    if (alvoCor && (!alvoCor.morto || alvoCor.e.corpo)) {
      alvo = {x: alvoCor.p.x, y: alvoCor.p.y - 60};
    } else if (vivos.length) {
      const g = enquadraGrupo(vivos, fit * 1.05, Math.min(s, 0.78));
      alvo = {x: g.x, y: g.y};
    } else {
      alvo = {x: MUNDO.w / 2, y: MUNDO.h / 2};
    }
  }

  if (cam.seguirFala !== false && falas.length) {
    let wx = 0, wy = 0, W0 = 0;
    for (const a of falas) {
      const p = vivos.find((x) => x.cor === a.cor)?.p;
      if (!p || a.peso <= 0) continue;
      wx += a.peso * p.x; wy += a.peso * (p.y - 60); W0 += a.peso;
    }
    if (W0 > 0) {
      const k = Math.min(1, W0) * (cam.sala ? 0.45 : 0.7);
      alvo = {x: alvo.x + (wx / W0 - alvo.x) * k, y: alvo.y + (wy / W0 - alvo.y) * k};
    }
  }
  return {x: lim(alvo.x, W / s, MUNDO.w, 120), y: lim(alvo.y, H / s, MUNDO.h, 160), s};
}

// Portas trancadas (compatibilidade caso algum log futuro use)
const PORTAS: Record<string, Pt[]> = (() => {
  const r: Record<string, Pt[]> = {};
  const g = NAVE.grid;
  for (let y = 0; y < NAVE.rows; y++) {
    for (let x = 0; x < NAVE.cols; x++) {
      if (g[y][x] !== 'D') continue;
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
        if (g[y + dy]?.[x + dx] !== '.') continue;
        const s = salaEm({x: (x + dx + 0.5) * TILE, y: (y + dy + 0.5) * TILE});
        if (s) (r[s] ??= []).push({x: x * TILE, y: y * TILE});
      }
    }
  }
  return r;
})();

const FONTE = "'Poppins', 'Inter', Arial, sans-serif";

const FX: Record<string, [string, string, string]> = {
  morte: ['vitima', 'ELIMINADO!', '#ff2a2a'],
  duto: ['cor', 'DUTO!', '#6dff8a'],
  sabotagem: ['cor', 'SABOTAGEM!', '#ff5a4a'],
  portas: ['sala', 'PORTAS TRANCADAS', '#ffd23a'],
};
const chaveFx = (e: Evento) => (e.tipo === 'poder' ? String(e.poder) : e.tipo);

const Fx: React.FC<{log: Log; R: Relogio; f: number; ps: Pos[]; segredo?: boolean}> = ({log, R, f, ps, segredo}) => {
  const n = Math.max(1, Math.ceil(R.T(f)));
  const fs = n <= 1 && log.inicio ? INICIO_DUTO : R.fDe(n - 1), D = Math.max(1, R.fDe(n) - fs);
  const temMorte = log.eventos.some((e) => e.tique === n && e.tipo === 'morte');
  const L = clamp(0.7 * D, 10, temMorte ? 56 : 40);
  const vida = (f - fs - Math.min(0.06 * D, 3)) / L;
  if (vida <= 0 || vida >= 1) return null;
  const a = 1 - vida * vida;
  const pos = (e: Evento, quem: string): Pt | undefined => (quem === 'sala' ? centroSala(e.sala as Sala) : ps.find((x) => x.cor === e[quem])?.p);
  const evs = log.eventos.filter((e) => e.tique === n && FX[chaveFx(e)] && !(segredo && e.tipo === 'sabotagem'));
  return (
    <>
      {evs.map((e, i) => {
        const [quem, txt, cor] = FX[chaveFx(e)];
        const p = pos(e, quem);
        if (!p) return null;
        const q = e.tipo === 'morte' ? ps.find((x) => x.cor === e.assassino)?.p : null;
        const sala = quem === 'sala';
        return (
          <React.Fragment key={i}>
            {q ? (
              <svg width={MUNDO.w} height={MUNDO.h} style={{position: 'absolute', left: 0, top: 0, opacity: a}}>
                <line x1={q.x} y1={q.y - 60} x2={p.x} y2={p.y - 60} stroke={cor} strokeWidth={9} strokeDasharray="18 14" opacity={0.75} />
              </svg>
            ) : null}
            <svg width={360} height={360} viewBox="-100 -100 200 200" style={{position: 'absolute', left: p.x - 180, top: p.y - 60 - 180, opacity: sala ? 0 : a, overflow: 'visible'}}>
              <circle r={20 + vida * 70} fill={cor} opacity={0.22} />
              <circle r={14 + vida * 78} fill="none" stroke={cor} strokeWidth={9 * (1 - vida) + 2} />
              {e.tipo === 'morte' ? (
                <g>
                  <path d="M-70 -50 Q0 -90 70 40" fill="none" stroke="#fff" strokeWidth={14 * Math.max(0, 1 - vida * 3)} strokeLinecap="round" strokeDasharray="260" strokeDashoffset={260 * (1 - Math.min(1, vida * 5))} />
                  <path d="M-34 -34 L34 34 M34 -34 L-34 34" stroke="#ff2a2a" strokeWidth={13} strokeLinecap="round" transform={`scale(${Math.min(1, vida * 4)})`} />
                  {Array.from({length: 14}).map((_, j) => {
                    const an = (j / 14) * Math.PI * 2 + 0.3;
                    const r = 18 + Math.min(1, vida * 2.2) * (40 + (j % 4) * 14);
                    const y0 = vida * vida * 40;
                    return <circle key={j} cx={r * Math.cos(an)} cy={r * Math.sin(an) + y0} r={(7 - (j % 3) * 2) * (1 - vida * 0.6)} fill="#c80000" stroke="#000" strokeWidth={1.5} />;
                  })}
                </g>
              ) : null}
            </svg>
            <div style={{position: 'absolute', left: p.x - 400, width: 800, top: (sala ? p.y - 60 : p.y - 265) - vida * 30, textAlign: 'center', fontFamily: FONTE, fontWeight: 900, fontSize: sala ? 64 : 48, color: cor, WebkitTextStroke: '9px #000', paintOrder: 'stroke fill', opacity: a, transform: `scale(${0.7 + Math.min(1, vida * 4) * 0.4})`}}>{txt}</div>
          </React.Fragment>
        );
      })}
    </>
  );
};

// ---------- nomes das funcoes e cores de time ----------
export const PAPEL_HUMANO: Record<string, string> = {
  Palhaco: 'Palhaço',
  Engenheiro: 'Engenheiro',
  Cientista: 'Cientista',
  Tripulante: 'Tripulante',
  Impostor: 'Impostor',
};
export const papelNome = (p: string) => PAPEL_HUMANO[p] ?? p;
export const corTime = (t: string) => (t === 'impostor' ? '#e01818' : t === 'tripulante' ? '#1f6fd1' : '#8a3fd1');

// Icone SVG limpo do cracha "VOCE" (silhueta de jogador + estrela minima, ZERO emojis)
const IconeVoceSvg: React.FC<{size: number}> = ({size}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" style={{flex: 'none'}}>
    <circle cx={12} cy={8} r={4.2} fill="#fff" stroke="#1e0b38" strokeWidth={1.8} />
    <path d="M4.5 20c0-3.8 3.4-6.4 7.5-6.4s7.5 2.6 7.5 6.4" fill="#fff" stroke="#1e0b38" strokeWidth={1.8} strokeLinecap="round" />
  </svg>
);

const Boneco: React.FC<{
  p: Pos;
  modelo: string;
  ehHumano: boolean;
  f: number;
  destaque: boolean;
  papeis: boolean;
  ui: number;
  mascara?: string;
}> = ({p, modelo, ehHumano, f, destaque, papeis, ui, mascara}) => {
  const s = 122;
  const e = p.e;
  const imp = e.time === 'impostor' && !mascara;
  const aparente = mascara ?? e.ap ?? p.cor;
  const nomeFs = Math.max(38, 36 * ui);
  const strokePx = Math.max(5.5, 4.8 * ui);

  if (p.morto) {
    return e.corpo ? (
      <div style={{position: 'absolute', left: -s / 2, top: -s * 0.9, width: s, height: s * 1.2}}>
        <svg width={s * 1.65} height={s * 0.72} viewBox="-80 -35 160 70" style={{position: 'absolute', left: -s * 0.32, top: s * 0.62}}>
          <path d="M-62 0 C-60 -22 -20 -30 6 -24 C40 -30 70 -14 64 4 C60 22 20 28 -6 22 C-36 30 -64 20 -62 0 Z" fill="#a80000" opacity={0.85} />
        </svg>
        <Crewmate4 cor={p.cor} size={s} morto t={f} />
        <div style={{position: 'absolute', left: '50%', top: s * 1.02, transform: 'translateX(-50%)', whiteSpace: 'nowrap', background: 'rgba(10,12,22,0.82)', borderRadius: 8, padding: '1px 10px', border: '2px solid rgba(255,90,90,0.45)', fontFamily: FONTE, fontWeight: 900, fontSize: Math.max(26, 24 * ui), color: '#ffb8b8', WebkitTextStroke: '4px #000', paintOrder: 'stroke fill'}}>
          corpo: {p.cor}
        </div>
      </div>
    ) : null;
  }

  // Aura roxa discreta e cracha "VOCE" existem APENAS enquanto o humano (Roxo) esta VIVO e nao ejetado
  const protagonistaVivo = ehHumano && !p.morto && !p.ejetado && e.vivo && !e.ejetado;
  const auraOp = 0.34 + 0.14 * Math.sin(f / 8);
  const mostraModelo = !ehHumano && !mascara && Boolean(modelo) && (ui <= 1.35 || destaque);
  const filtroBoneco = protagonistaVivo
    ? 'drop-shadow(0 0 9px rgba(168,85,247,0.82)) drop-shadow(0 0 3px rgba(233,213,255,0.75))'
    : destaque
      ? 'drop-shadow(0 0 8px #fff) drop-shadow(0 0 3px #fff)'
      : undefined;

  return (
    <div style={{position: 'absolute', left: -s / 2, top: -s * 1.1, width: s, height: s * 1.2, transform: `scale(${p.k})`, transformOrigin: '50% 95%', filter: filtroBoneco}}>
      {protagonistaVivo ? (
        <svg width={s * 1.9} height={s * 0.85} viewBox="-95 -42 190 84" style={{position: 'absolute', left: -s * 0.45, top: s * 0.72, pointerEvents: 'none', overflow: 'visible'}}>
          <ellipse cx={0} cy={6} rx={78 + Math.sin(f / 8) * 4} ry={28 + Math.sin(f / 8) * 2} fill="#a855f7" opacity={auraOp * 0.48} />
          <ellipse cx={0} cy={6} rx={64} ry={22} fill="none" stroke="#d8b4fe" strokeWidth={4} opacity={auraOp + 0.25} />
        </svg>
      ) : null}

      <Crewmate4 cor={aparente} size={s} passo={p.andando ? f / 12 : 0} virado={p.virado} t={f} />

      <div style={{position: 'absolute', left: '50%', bottom: s * 1.18 + 6, transform: 'translateX(-50%)', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 3, whiteSpace: 'nowrap'}}>
        {protagonistaVivo ? (
          <div style={{display: 'inline-flex', alignItems: 'center', gap: 6, fontFamily: FONTE, fontWeight: 900, fontSize: Math.max(20, 19 * Math.min(ui, 1.65)), letterSpacing: 1.5, color: '#fff', background: 'linear-gradient(180deg, #8b5cf6, #6d28d9)', border: '3px solid #e9d5ff', boxShadow: '0 3px 0 #000', borderRadius: 10, padding: '1px 10px'}}>
            <IconeVoceSvg size={Math.max(18, 17 * Math.min(ui, 1.65))} />
            <span>VOCÊ</span>
          </div>
        ) : null}

        {(papeis || destaque || protagonistaVivo) && !mascara ? (
          <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: Math.max(20, 19 * Math.min(ui, 1.7)), color: '#fff', background: corTime(e.time), border: '3px solid #000', borderRadius: 8, padding: '0 9px', lineHeight: 1.2}}>
            {papelNome(e.papel)}
          </div>
        ) : null}

        <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', background: 'rgba(8, 12, 24, 0.80)', border: protagonistaVivo ? '2.5px solid rgba(192,132,252,0.75)' : '2px solid rgba(255,255,255,0.16)', borderRadius: 10, padding: '1px 12px 2px'}}>
          <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: nomeFs, lineHeight: 1.06, color: imp ? '#ff7466' : protagonistaVivo ? '#f3e8ff' : '#fff', WebkitTextStroke: `${strokePx}px #000`, paintOrder: 'stroke fill'}}>
            {mascara ?? p.cor}
          </div>
          {mostraModelo ? (
            <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: Math.max(18, 17 * Math.min(ui, 1.25)), lineHeight: 1.08, color: '#dbeafe', letterSpacing: 0.2}}>
              {modelo}
            </div>
          ) : null}
        </div>
      </div>
    </div>
  );
};

export const JogoHumano: React.FC<{
  log: Log;
  R: Relogio;
  cam: Cam;
  camKeys?: CamKey[];
  f: number;
  foco?: string;
  falas?: (g: number) => AlvoFala[];
  zoomDe?: (g: number, camAtiva: Cam) => number;
  papeis?: boolean;
  mascara?: Record<string, string>;
  segredo?: boolean;
  w?: number;
  h?: number;
}> = ({log, R, cam, camKeys, f, foco, falas, zoomDe, papeis, mascara, segredo, w = 1920, h = 1080}) => {
  W = w;
  H = h;
  const maskUid = useId().replace(/[^a-zA-Z0-9]/g, '');
  const hCor = corHumano(log);
  const modelos = Object.fromEntries(log.jogadores.map((j) => [j.cor, j.modelo]));
  const focos = (foco ?? '').split(',').filter(Boolean);

  const camNoQuadro = (g: number): Cam => {
    if (!camKeys || !camKeys.length) return cam;
    let ativa = cam;
    for (const ck of camKeys) {
      if (ck.at <= g) ativa = ck.cam;
    }
    return ativa;
  };

  // Suavizacao Catmull-Rom sobre grade fixa S = 6 + filtro gaussiano (sem saltos)
  const S = 6, K = 8, SIG = 4.2;
  const base = Math.floor(f / S) * S, fr = (f - base) / S;
  const amostra = new Map<number, {x: number; y: number; s: number}>();
  const alvoEm = (g: number) => {
    const gg = Math.max(0, g);
    let v = amostra.get(gg);
    if (!v) {
      const camBase = camNoQuadro(gg);
      const camG = zoomDe ? {...camBase, zoom: zoomDe(gg, camBase)} : camBase;
      v = alvoCam(log, R, gg, camG, falas ? falas(gg) : [], focos);
      amostra.set(gg, v);
    }
    return v;
  };
  const media = (b: number) => {
    let x = 0, y = 0, s = 0, W0 = 0;
    for (let k = -K; k <= K; k++) {
      const wk = Math.exp(-(k * k) / (2 * SIG * SIG));
      const a = alvoEm(b + k * S);
      x += wk * a.x; y += wk * a.y; s += wk * a.s; W0 += wk;
    }
    return {x: x / W0, y: y / W0, s: s / W0};
  };
  const mA = media(base - S), m0 = media(base), m1 = media(base + S), mB = media(base + 2 * S);
  const cr = (a: number, b: number, c2: number, d: number) =>
    0.5 * (2 * b + (-a + c2) * fr + (2 * a - 5 * b + 4 * c2 - d) * fr * fr + (-a + 3 * b - 3 * c2 + d) * fr * fr * fr);
  const c = {x: cr(mA.x, m0.x, m1.x, mB.x), y: cr(mA.y, m0.y, m1.y, mB.y), s: cr(mA.s, m0.s, m1.s, mB.s)};

  const ui = Math.max(1, 0.62 / c.s);
  const ps0 = posicoes(log, R, f, true);
  const ps = ui > 1.05 ? separa(ps0.map((q) => ({...q})), 132 * Math.min(1.7, 1 + (ui - 1) * 0.6)) : ps0;
  const vis = [...ps].sort((a, b) => (a.morto ? -1e6 + a.p.y : a.p.y) - (b.morto ? -1e6 + b.p.y : b.p.y));
  const tq = log.tiques[Math.max(0, Math.min(log.tiques.length - 1, Math.ceil(R.T(f)) - 1))];
  const camAtual = camNoQuadro(f);
  const verPapeis = papeis ?? !camAtual.mapa;
  const nT = Math.max(1, Math.ceil(R.T(f))), fsT = R.fDe(nT - 1);
  const morteAgora = log.eventos.some((e) => e.tique === nT && e.tipo === 'morte');
  const dM = f - fsT - 2;
  const flash = morteAgora && dM >= 0 && dM < 14 ? 1 - dM / 14 : 0;
  const tremor = flash > 0 ? {x: Math.sin(f * 2.7) * 9 * flash, y: Math.cos(f * 3.1) * 7 * flash} : {x: 0, y: 0};

  // Sabotagens: Reator (alarme critico vermelho) e Luzes (vinheta escura com halo de visao ao redor dos vivos)
  const alarmeReator = tq.sab === 'Reator' || tq.sab === 'O2' || tq.sab === 'Sismografo';
  const luzesApagadas = tq.sab === 'Luzes';
  const portas = tq.portas ?? [];
  const vivos = ps.filter((p) => !p.morto && !p.ejetado && p.e.vivo);

  const tx = W / 2 - c.x * c.s + tremor.x;
  const ty = H / 2 - c.y * c.s + tremor.y;

  return (
    <div style={{position: 'absolute', inset: 0, overflow: 'hidden', background: '#050913'}}>
      <div style={{position: 'absolute', left: 0, top: 0, width: MUNDO.w, height: MUNDO.h, transformOrigin: '0 0', transform: `translate(${tx}px, ${ty}px) scale(${c.s})`}}>
        <ArteSkeld alertaReator={alarmeReator ? 0.1 + 0.08 * Math.sin(f / 4) : 0} />
        {portas.flatMap((s) => (PORTAS[s] ?? []).map((q, i) => (
          <svg key={`${s}${i}`} width={TILE} height={TILE} viewBox="0 0 48 48" style={{position: 'absolute', left: q.x, top: q.y}}>
            <rect x={1} y={1} width={46} height={46} fill="#2a2f3a" stroke="#000" strokeWidth={3} />
            <path d="M0 12 L12 0 M0 30 L30 0 M0 48 L48 0 M18 48 L48 18 M36 48 L48 36" stroke="#ffd23a" strokeWidth={7} />
          </svg>
        )))}
        {vis.map((p) => (
          <div key={p.cor} style={{position: 'absolute', left: p.p.x, top: p.p.y}}>
            <div style={{position: 'absolute', left: 0, top: 0, transform: `scale(${ui > 1 && !p.morto ? Math.min(1.65, 1 + (ui - 1) * 0.55) : 1})`, transformOrigin: '0 0'}}>
              <Boneco
                p={p}
                modelo={modelos[p.cor] ?? ''}
                ehHumano={p.cor === hCor || Boolean(p.e.ehHumano)}
                f={f + p.cor.length * 7}
                destaque={focos.includes(p.cor)}
                papeis={verPapeis}
                ui={ui}
                mascara={mascara?.[p.cor] ?? (segredo ? p.e.ap ?? p.cor : undefined)}
              />
            </div>
          </div>
        ))}
        <Fx log={log} R={R} f={f} ps={ps} segredo={segredo} />
      </div>

      {/* Sabotagem de Luzes: vinheta escura suave com halo de visao ao redor dos vivos e do centro da camera */}
      {luzesApagadas ? (
        <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{position: 'absolute', inset: 0, pointerEvents: 'none'}}>
          <defs>
            <radialGradient id={`halo_${maskUid}`}>
              <stop offset="0%" stopColor="#000" stopOpacity={1} />
              <stop offset="52%" stopColor="#000" stopOpacity={0.85} />
              <stop offset="100%" stopColor="#000" stopOpacity={0} />
            </radialGradient>
            <mask id={`luz_${maskUid}`}>
              <rect x={0} y={0} width={W} height={H} fill="#fff" />
              {/* Halo suave no centro da camera para nunca ficar totalmente cego */}
              <circle cx={W / 2} cy={H / 2} r={Math.max(260, 340 * c.s)} fill={`url(#halo_${maskUid})`} opacity={0.65} />
              {/* Halo de visao ao redor de cada jogador vivo */}
              {vivos.map((p) => {
                const sx = tx + p.p.x * c.s;
                const sy = ty + (p.p.y - 52) * c.s;
                const r = (p.cor === hCor ? 360 : 250) * Math.max(0.55, c.s);
                return <circle key={p.cor} cx={sx} cy={sy} r={r} fill={`url(#halo_${maskUid})`} />;
              })}
            </mask>
          </defs>
          <rect x={0} y={0} width={W} height={H} fill="#020512" fillOpacity={0.58} mask={`url(#luz_${maskUid})`} />
        </svg>
      ) : null}

      {/* Alarme critico de Reator nas bordas */}
      {alarmeReator ? (
        <div style={{position: 'absolute', inset: 0, boxShadow: `inset 0 0 ${110 + 55 * Math.sin(f / 4)}px rgba(255, 24, 34, ${0.42 + 0.18 * Math.sin(f / 4)})`, pointerEvents: 'none'}} />
      ) : null}

      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at center, transparent 62%, #0a183066 100%)', pointerEvents: 'none'}} />
      {flash > 0 ? (
        <div style={{position: 'absolute', inset: 0, background: `radial-gradient(ellipse at center, #ff000000 35%, #c00000${Math.round(flash * 170).toString(16).padStart(2, '0')} 100%)`, pointerEvents: 'none'}} />
      ) : null}
    </div>
  );
};

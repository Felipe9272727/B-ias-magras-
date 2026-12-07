// Cenas com câmera do "Porão": close de cômodo, casa da dona, rádio (tela dividida), corte geral e revista.
// Cada tipo tem um `layout*` puro (posição dos atores, câmera e âncoras na tela para os balões) e um `*View` que desenha.
import React from 'react';
import {Estado, Visual} from './Pessoa';
import {CHAO_CLOSE, ALTURA_CLOSE, TRACO, ruido} from './estilo';
import {FundoAdega, FrenteAdega, VAGAS_ADEGA, ESCONDERIJO_ADEGA} from './SalaAdega';
import {FundoDeposito, FrenteDeposito, VAGAS_DEPOSITO, ESCONDERIJO_DEPOSITO} from './SalaDeposito';
import {FundoCaldeira, FrenteCaldeira, VAGAS_CALDEIRA, ESCONDERIJO_CALDEIRA} from './SalaCaldeira';
import {FundoLavanderia, FrenteLavanderia, VAGAS_LAVANDERIA, ESCONDERIJO_LAVANDERIA} from './SalaLavanderia';
import {FundoEscada, FrenteEscada, VAGAS_ESCADA, ESCONDERIJO_ESCADA, PropsEscada, PORTA_ESCADA} from './SalaEscada';
import {FundoCasa, FrenteCasa, VAGA_DONA} from './CasaDona';
import {CenarioPorao, centroArea, CHAO, Area, AREAS} from './CenarioPorao';
import {
  Ator, AtorPos, Broche, Cam, camFinal, cabecaMundo, CaixaMundo, EventoFoco, Foco, focoEm, focoVivo, Lupa, montaChaves, Mundo, naTela, Plano, focoPlanos, RadioPortatil, zExtra,
} from './AtoresPorao';
import {FaixaRadio, noComodo, RotuloPos} from './OverlaysPorao';
import {
  AtorDef, clamp, corIA, DONA, EfeitosClose, ehSala, ESPIA_PADRAO, FONTE, FONTE_T, lerp, nomeIA, NOME_SALA, OverAnda, OverPorao, pop, prog, Pt, Sala,
  SALAS, suave, TINTA, VisualCasa, VisualClose, VisualCorte, VisualRadio, VisualRevista, visualIA,
} from './tiposPorao';

const PROP = 220 / 400;

// ================= configuração dos cômodos =================
type CfgSala = {Fundo: React.FC<PropsEscada>; Frente: React.FC<PropsEscada>; vagas: number[]; esconderijo: Pt; grade: Pt; bilhete: Pt; pista: Pt};
export const SALA_CFG: Record<Sala, CfgSala> = {
  adega: {Fundo: FundoAdega, Frente: FrenteAdega, vagas: VAGAS_ADEGA, esconderijo: ESCONDERIJO_ADEGA, grade: {x: 730, y: 46}, bilhete: {x: 745, y: 985}, pista: {x: 770, y: 640}},
  deposito: {Fundo: FundoDeposito, Frente: FrenteDeposito, vagas: VAGAS_DEPOSITO, esconderijo: ESCONDERIJO_DEPOSITO, grade: {x: 930, y: 84}, bilhete: {x: 934, y: 960}, pista: {x: 248, y: 1010}},
  caldeira: {Fundo: FundoCaldeira, Frente: FrenteCaldeira, vagas: VAGAS_CALDEIRA, esconderijo: ESCONDERIJO_CALDEIRA, grade: {x: 1510, y: 72}, bilhete: {x: 1525, y: 915}, pista: {x: 232, y: 520}},
  lavanderia: {Fundo: FundoLavanderia, Frente: FrenteLavanderia, vagas: VAGAS_LAVANDERIA, esconderijo: ESCONDERIJO_LAVANDERIA, grade: {x: 1140, y: 44}, bilhete: {x: 1150, y: 958}, pista: {x: 700, y: 650}},
  escada: {Fundo: FundoEscada, Frente: FrenteEscada, vagas: VAGAS_ESCADA, esconderijo: ESCONDERIJO_ESCADA, grade: {x: 425, y: 96}, bilhete: {x: 430, y: 935}, pista: {x: PORTA_ESCADA.x, y: PORTA_ESCADA.y + 72}},
};
export const salaOu = (s: unknown, padrao: Sala = 'adega'): Sala => (ehSala(s) ? s : padrao);

const SLOTS: Record<number, number[]> = {0: [], 1: [2], 2: [1, 4], 3: [0, 2, 4], 4: [0, 2, 3, 5], 5: [0, 1, 2, 4, 5], 6: [0, 1, 2, 3, 4, 5]};

export type Layout = {
  cam: Cam;
  atores: AtorPos[];
  anc: Record<string, Pt>;
  grade: Pt | null; // grade do teto (na tela), de onde sai o grito da dona
  cam2?: Cam;
  dona?: AtorPos | null;
  rotulos?: RotuloPos[]; // rótulos de nome na camada de tela (fora da câmera)
};

// rótulos de nome na tela (logo acima da cabeça de cada um que está de pé)
export const rotulosDe = (atores: AtorPos[], cam: Cam, faixa?: {x0: number; x1: number}): RotuloPos[] =>
  atores
    .filter((a) => a.visivel && a.estado !== 'morta')
    .map((a) => {
      const pt = naTela(cam, {x: a.x + (a.dx ?? 0), y: a.chao + a.dy - a.altura * (a.sentada ? 0.9 : 0.99)});
      const queixo = naTela(cam, {x: a.x, y: a.chao + a.dy - a.altura * (a.sentada ? 0.5 : 0.6)});
      return {id: a.id, nome: a.nome, cor: a.cor ?? corIA(a.id), disfarce: a.disfarce, x: pt.x, y: pt.y, y2: queixo.y, faixa};
    });

// caixa segura (cabeça + espaço do rótulo) de quem fala, entrando aos poucos depois que a câmera chegou
const caixaFalante = (a: AtorPos | undefined, peso: number): CaixaMundo[] =>
  a && a.visivel && peso > 0
    ? [{x0: a.x - a.altura * 0.2, x1: a.x + a.altura * 0.2, y0: a.chao + a.dy - a.altura * 1.1, y1: a.chao - a.altura * 0.45, peso}]
    : [];

// zoom (<= zAlvo) em que nenhuma cabeça fica cortada pela borda da tela (cada uma inteira dentro ou inteira fora)
// (a borda do próprio cenário não conta: ali não há o que mostrar além)
// Primeiro tenta deslizar o quadro um pouco para o lado; só abre o zoom se não der. Devolve o zoom e o deslize.
const DESLIZES = [0, -70, 70, -140, 140, -210, 210];
const semCorte = (cx: number, zAlvo: number, cabecas: {x: number; r: number}[], fator: number, zMin = 1): {z: number; dx: number} => {
  for (let z = zAlvo; z >= zMin - 1e-6; z -= 0.025) {
    const s = Math.max(1, z * fator);
    const hw = 960 / s;
    for (const dx of DESLIZES) {
      if (Math.abs(dx) > hw * 0.3) continue;
      const c = clamp(cx + dx, hw, 1920 - hw);
      const L = c - hw < 1 ? -1e9 : c - hw + 36 / s;
      const R = c + hw > 1919 ? 1e9 : c + hw - 36 / s;
      if (!cabecas.some((h) => (h.x - h.r < L && h.x + h.r > L) || (h.x - h.r < R && h.x + h.r > R))) return {z, dx};
    }
  }
  return {z: zMin, dx: 0};
};

export const QUEDA_BILHETE = 40;

// ================= estado das personagens =================
export const estadoBase = (id: string, inicial: Estado | undefined, over: OverPorao[], f: number): Estado => {
  let e: Estado = inicial ?? 'normal';
  let melhor = -1;
  for (const o of over) if (o.tipo === 'acao' && o.ia === id && o.at <= f && o.at >= melhor) {
    e = o.estado;
    melhor = o.at;
  }
  return e;
};

type FalaAtiva = {ia: string; tipo: 'fala' | 'pensa'; at: number; dur: number} | null;
export const falaAtiva = (over: OverPorao[], f: number): FalaAtiva => {
  let r: FalaAtiva = null;
  for (const o of over) {
    if ((o.tipo === 'fala' || o.tipo === 'pensa') && f >= o.at && f < o.at + o.dur && (!r || o.at >= r.at)) r = {ia: o.ia, tipo: o.tipo, at: o.at, dur: o.dur};
  }
  return r;
};
const donaGritando = (over: OverPorao[], f: number) => over.some((o) => o.tipo === 'dona' && f >= o.at && f < o.at + o.dur);
const radioAtivoEm = (over: OverPorao[], f: number) => over.some((o) => o.tipo === 'radio' && f >= o.at && f < o.at + o.dur);

const SUSTO: string[] = ['tranca', 'armadilha', 'tremor', 'alarme', 'apaga'];

// fala acusatória (quem escuta leva susto): exclamação, "você", mentira, espiã, traidora, suspeita...
const ACUSA = /(!|\bvoc[êe]\b|mentir|mentiu|mentira|espi[ãa]|traid|suspeit|culpad|acus|matou|matar|assassin|\bsó a\b|\bsó o\b|\bisca\b|dedur)/i;
export const acusatoria = (texto: string) => ACUSA.test(texto);

const falandoAgora = (id: string, over: OverPorao[], f: number) =>
  over.some((o) => (o.tipo === 'fala' || o.tipo === 'pensa') && o.ia === id && f >= o.at && f < o.at + o.dur);

// pulinho de quem escuta (início de fala), susto com tremidinha (fala acusatória, selo, efeito, grito), e "squash" quando muda de ação
export const reacao = (id: string, over: OverPorao[], f: number, k: number) => {
  let dy = 0;
  let sy = 1;
  let susto = false;
  let treme = 0;
  const fala = falandoAgora(id, over, f);
  for (const o of over) {
    if (o.tipo === 'fala' && o.ia !== id) {
      const d = f - o.at - 2 - k * 2;
      if (d >= 0 && d < 11) dy = Math.min(dy, -24 * Math.sin((Math.PI * d) / 11));
      if (acusatoria(o.texto) && !fala) {
        const e = f - o.at - k;
        if (e >= 0 && e < 30) {
          susto = true;
          treme = Math.max(treme, 1 - e / 30);
        }
      }
    }
    if (o.tipo === 'selo' && !fala) {
      const d = f - o.at - k;
      if (d >= 0 && d < 10) dy = Math.min(dy, -16 * Math.sin((Math.PI * d) / 10));
      if (d >= 0 && d < 22) {
        susto = true;
        treme = Math.max(treme, 1 - d / 22);
      }
    }
    if (o.tipo === 'efeito' && SUSTO.includes(o.nome)) {
      const d = f - o.at - k;
      if (d >= 0 && d < 12) dy = Math.min(dy, -26 * Math.sin((Math.PI * d) / 12));
      if (f >= o.at && f < o.at + 40) susto = true;
      if (d >= 0 && d < 30) treme = Math.max(treme, 1 - d / 30);
    }
    if (o.tipo === 'dona') {
      const d = f - o.at - k * 2;
      if (d >= 0 && d < 10) dy = Math.min(dy, -20 * Math.sin((Math.PI * d) / 10));
      if (d >= 0 && d < 24) treme = Math.max(treme, 1 - d / 24);
    }
    if (o.tipo === 'acao' && o.ia === id) {
      const d = f - o.at;
      if (d >= 0 && d < 14) sy = 1 - 0.09 * Math.sin((d / 14) * Math.PI * 2) * (1 - d / 14);
    }
  }
  const dx = treme > 0 ? Math.sin(f * 2.9 + k * 1.7) * 6 * treme : 0;
  return {dy, sy, sx: 1 / Math.sqrt(sy), susto, dx};
};

// peso (0..1) de uma fala/pensamento de `id` no quadro: sobe em 10 quadros e desce em 10 depois do fim
const pesoFala = (id: string, over: OverPorao[], f: number) => {
  let w = 0;
  for (const o of over) {
    if ((o.tipo !== 'fala' && o.tipo !== 'pensa') || o.ia !== id) continue;
    w = Math.max(w, Math.min(prog(f, o.at - 2, o.at + 8), 1 - prog(f, o.at + o.dur, o.at + o.dur + 10)));
  }
  return suave(w);
};

// olhar ocioso (vira para os lados de tempos em tempos)
const olharOcioso = (f: number, i: number) => {
  const r = Math.sin((Math.floor((f + i * 37) / 75) + i * 11) * 12.9898) * 43758.5453;
  const v = r - Math.floor(r);
  return v < 0.33 ? -1 : v < 0.66 ? 0 : 1;
};

// ================= CLOSE =================
type Andada = {t0: number; t1: number; x0: number; x1: number; sai: boolean};

// selo-citação (começa com aspas) que cita um dígito do código num close do pé da escada com o cadeado fechado:
// devolve a posição do dígito no cadeado (para a câmera ir até ele e ele piscar), ou -1
export const realceCodigo = (v: VisualClose, o: OverPorao): number => {
  const cod = v.efeitos?.codigo;
  if (o.tipo !== 'selo' || v.sala !== 'escada' || !cod || v.efeitos?.portaAberta || !/^["“]/.test(o.texto)) return -1;
  const m = o.texto.match(/(?:^|[^0-9])([0-9])(?![0-9])/);
  return m ? cod.indexOf(m[1]) : -1;
};
const realceAtivo = (v: VisualClose, over: OverPorao[], f: number) => {
  let r = -1;
  for (const o of over) if (f >= o.at && f < o.at + o.dur + 18 && realceCodigo(v, o) >= 0) r = realceCodigo(v, o);
  return r;
};

export const layoutClose = (v: VisualClose, over: OverPorao[], f: number, dur: number, seed: number): Layout => {
  const sala = salaOu(v.sala);
  const cfg = SALA_CFG[sala];
  const iniciais: AtorDef[] = (Array.isArray(v.atores) ? v.atores : []).filter((a) => a && typeof a.id === 'string').slice(0, 6);
  const presentes = new Set(iniciais.map((a) => a.id));
  const andas = over.filter((o): o is OverAnda => o.tipo === 'anda');
  const entrantes: AtorDef[] = [];
  for (const o of andas) if (o.area === sala && !presentes.has(o.ia) && !entrantes.some((e) => e.id === o.ia)) entrantes.push({id: o.ia});
  const todos = [...iniciais, ...entrantes].slice(0, 6);
  const idx = SLOTS[todos.length] ?? SLOTS[6];
  // 5-6 atores: a turma chega mais perto (maiores, um pouco mais juntos; o cenário pode cortar nas bordas)
  const lotado = todos.length >= 5;
  // com o número da sala à vista (efeitos.digito), ninguém fica parado na frente dele
  const idxV = [...idx];
  if (v.efeitos?.digito) {
    idxV.forEach((k, i) => {
      if (Math.abs((cfg.vagas[k] ?? 960) - cfg.pista.x) >= 160) return;
      const alt = [k + 1, k - 1, k + 2, k - 2].find((q) => q >= 0 && q < cfg.vagas.length && !idxV.includes(q) && Math.abs(cfg.vagas[q] - cfg.pista.x) >= 160);
      if (alt !== undefined) idxV[i] = alt;
    });
  }
  const slot0 = todos.map((_, i) => cfg.vagas[idxV[i]] ?? 960);
  const meioG = slot0.length ? slot0.reduce((s, x) => s + x, 0) / slot0.length : 960;
  const slotX = slot0.map((x) => (lotado ? meioG + (x - meioG) * 0.86 : x));
  const ALT = lotado ? ALTURA_CLOSE * 1.14 : ALTURA_CLOSE;
  const CH = lotado ? CHAO_CLOSE + 55 : CHAO_CLOSE;
  const salaI = SALAS.indexOf(sala);

  // caminhadas
  const andadas: Record<string, Andada[]> = {};
  todos.forEach((a, i) => {
    const lista: Andada[] = [];
    let x = slotX[i];
    let dentro = presentes.has(a.id);
    for (const o of andas.filter((q) => q.ia === a.id).sort((p, q) => p.at - q.at)) {
      if (dentro && o.area !== sala) {
        const destI = SALAS.indexOf(o.area as Sala);
        const xb = destI >= 0 && destI < salaI ? -260 : 2180;
        const T = clamp(Math.round(Math.abs(xb - x) / 13), 24, Math.max(24, o.dur + 4));
        lista.push({t0: o.at, t1: o.at + T, x0: x, x1: xb, sai: true});
        x = xb;
        dentro = false;
      } else if (!dentro && o.area === sala) {
        const xa = slotX[i] < 960 ? -260 : 2180;
        const T = clamp(Math.round(Math.abs(slotX[i] - xa) / 13), 24, Math.max(24, o.dur + 4));
        lista.push({t0: o.at, t1: o.at + T, x0: xa, x1: slotX[i], sai: false});
        x = slotX[i];
        dentro = true;
      }
    }
    andadas[a.id] = lista;
  });

  const posX = (id: string, i: number, fr: number): {x: number; visivel: boolean; andando: boolean; dir: number; p: number; T: number} => {
    const lista = andadas[id] ?? [];
    let x = slotX[i];
    let visivel = presentes.has(id);
    for (const s of lista) {
      if (fr < s.t0) break;
      if (fr >= s.t1) {
        x = s.x1;
        visivel = !s.sai;
        continue;
      }
      const p = (fr - s.t0) / (s.t1 - s.t0);
      return {x: lerp(s.x0, s.x1, p), visivel: true, andando: true, dir: Math.sign(s.x1 - s.x0), p, T: s.t1 - s.t0};
    }
    return {x, visivel, andando: false, dir: 0, p: 0, T: 1};
  };

  const fa = falaAtiva(over, f);
  const grito = donaGritando(over, f);
  const xs = todos.map((a, i) => posX(a.id, i, f));
  const falante = fa ? todos.findIndex((a) => a.id === fa.ia) : -1;
  const xFalante = falante >= 0 && xs[falante].visivel ? xs[falante].x : null;
  const vis = xs.filter((p) => p.visivel);
  const centro = vis.length ? vis.reduce((s, p) => s + p.x, 0) / vis.length : 960;

  // quem escuta se inclina para quem fala (a fala mais recente, com entrada e saída suaves)
  const inclina = (id: string, x: number) => {
    let melhor = 0;
    let dir = 0;
    for (const o of over) {
      if (o.tipo !== 'fala' || o.ia === id) continue;
      const w = Math.min(prog(f, o.at, o.at + 8), 1 - prog(f, o.at + o.dur, o.at + o.dur + 10));
      if (w <= 0) continue;
      const j = todos.findIndex((a) => a.id === o.ia);
      if (j < 0) continue;
      const xo = posX(o.ia, j, f).x;
      if (w >= melhor) {
        melhor = w;
        dir = Math.abs(xo - x) < 20 ? 0 : Math.sign(xo - x);
      }
    }
    return suave(melhor) * dir * 2.6;
  };

  const atores: AtorPos[] = todos.map((a, i) => {
    const p = xs[i];
    const base = estadoBase(a.id, a.estado, over, f);
    const r = reacao(a.id, over, f, i);
    const ehFalante = falante === i;
    let estado: Estado = base;
    let fala = false;
    if (ehFalante && fa) {
      if (fa.tipo === 'fala') {
        fala = true;
        if (base === 'normal') estado = 'falando';
      } else if (base === 'normal') estado = 'pensando';
    } else if ((r.susto || grito) && base === 'normal') estado = 'susto';
    else if (a.id === ESPIA_PADRAO && base === 'normal' && radioAtivoEm(over, f)) estado = 'cochichando';
    let olhar = olharOcioso(f, i);
    if (ehFalante) olhar = Math.abs(centro - p.x) < 40 ? 0 : Math.sign(centro - p.x);
    else if (xFalante !== null && fa?.tipo === 'fala') olhar = Math.abs(xFalante - p.x) < 20 ? 0 : Math.sign(xFalante - p.x);
    let dy = r.dy;
    let rot = ehFalante ? 0 : inclina(a.id, p.x);
    if (p.andando) {
      olhar = p.dir;
      const passos = Math.max(2, Math.round(p.T / 7));
      dy = -Math.abs(Math.sin(p.p * Math.PI * passos)) * 13;
      rot = p.dir * 3;
    }
    // quem fala vem para o primeiro plano (um pouco maior e mais perto da câmera)
    const pf = pesoFala(a.id, over, f);
    const altura = ALT * (1 + (lotado ? 0.08 : 0.04) * pf);
    const chao = CH + (lotado ? 26 : 12) * pf;
    const masc = a.mascara && typeof a.mascara === 'string' ? a.mascara : null;
    return {
      id: a.id, x: p.x, chao, altura, estado, fala, olhar,
      mascara: masc ? visualIA(masc) : null,
      nome: a.nome ?? (masc ? nomeIA(masc) : nomeIA(a.id)),
      disfarce: masc ? nomeIA(a.id) : null,
      cor: masc ? corIA(masc) : corIA(a.id),
      dy, dx: r.dx, rot, sx: r.sx, sy: r.sy, visivel: p.visivel, semente: i * 7 + 3, foco: ehFalante || pf > 0.5, etiqueta: false,
    };
  });

  // câmera: sem fala, passeia pelos atores; com fala, voa (11 quadros) até quem fala/pensa com zoom forte
  const zBase = lotado ? 1.14 : 1.1;
  const mixT = lotado ? 0.42 : 0.55;
  const PER = 100;
  const R_CAB = ALT * 0.18;
  const fatorZ = (fr: number) => (1.06 + 0.07 * clamp(fr / Math.max(1, dur), 0, 1)) * 1.035;
  const cabecasEm = (fr: number) =>
    todos.map((a, i) => posX(a.id, i, fr)).filter((q) => q.visivel).map((q) => ({x: q.x, r: R_CAB}));
  const passeio = (fr: number): Foco => {
    const pts: number[] = [];
    todos.forEach((a, i) => {
      const q = posX(a.id, i, fr);
      if (q.visivel && !q.andando) pts.push(q.x);
    });
    const meio = pts.length ? pts.reduce((s, x) => s + x, 0) / pts.length : 960;
    const alvos = pts.length >= 2 ? pts.map((x) => lerp(meio, x, mixT)) : pts.length === 1 ? [pts[0] - 170, pts[0] + 170] : [760, 1160];
    const n = alvos.length;
    const desl = Math.round(seed * 37);
    const fase = fr + desl;
    const k = Math.floor(fase / PER);
    const ant = clamp(alvos[(((k - 1) % n) + n) % n], 640, 1280);
    const atual = clamp(alvos[((k % n) + n) % n], 640, 1280);
    const e = suave(clamp((fase - k * PER) / 36, 0, 1));
    // zoom de cada trecho decidido no começo dele (cabeças daquele quadro): muda só junto com o movimento
    const zTrecho = (kk: number, x: number) => {
      const fr0 = clamp(kk * PER - desl + 36, 0, Math.max(0, dur - 1));
      return semCorte(x, zBase, cabecasEm(fr0), fatorZ(fr0), 1.0);
    };
    const qa = zTrecho(k - 1, ant);
    const qb = zTrecho(k, atual);
    return {x: lerp(ant + qa.dx, atual + qb.dx, e), y: 520, z: lerp(qa.z, qb.z, e)};
  };
  const ev: EventoFoco[] = [];
  for (const o of over) {
    if (o.tipo === 'fala' || o.tipo === 'pensa') {
      const i = todos.findIndex((a) => a.id === o.ia);
      if (i < 0) continue;
      const fr = Math.min(o.at + 12, dur - 1);
      const q = posX(o.ia, i, fr);
      const sc = semCorte(q.x, lotado ? 1.32 : 1.27, cabecasEm(fr), fatorZ(fr), 1.04);
      ev.push({at: o.at, dur: o.dur, alvo: {x: q.x + sc.dx, y: lotado ? 500 : 470, z: sc.z}});
    }
    if (o.tipo === 'dona') ev.push({at: o.at, dur: o.dur, alvo: {x: cfg.grade.x, y: 430, z: 1.16}});
    // rádio escondido no close: a câmera fecha no espião cochichando
    if (o.tipo === 'radio') {
      const i = todos.findIndex((a) => a.id === ESPIA_PADRAO);
      if (i >= 0) {
        const q = posX(ESPIA_PADRAO, i, Math.min(o.at + 12, dur - 1));
        ev.push({at: o.at, dur: o.dur, alvo: {x: q.x, y: lotado ? 500 : 470, z: lotado ? 1.42 : 1.38}});
      }
    }
    // selo citando um dígito do código ('"ESSE 0 PODE SER ISCA"'): a câmera vai no cadeado e o dígito pisca
    if (o.tipo === 'selo' && realceCodigo(v, o) >= 0) ev.push({at: o.at, dur: o.dur + 18, alvo: {x: PORTA_ESCADA.x - 60, y: PORTA_ESCADA.y + 90, z: 1.9}});
  }
  // deslize rápido (11 quadros); só a travessia da sala inteira ganha uns quadros a mais
  ev.sort((a, b) => a.at - b.at);
  ev.forEach((e, k) => {
    const de = k > 0 ? ev[k - 1].alvo.x : passeio(Math.max(0, e.at - 6)).x;
    e.T = clamp(Math.round(Math.abs(e.alvo.x - de) * 1.3 / 45), 11, 16);
  });
  const foco = focoVivo(passeio, montaChaves(ev, passeio(0), 11, 6, 20), f);
  const pesoCam = fa ? prog(f, fa.at + 8, fa.at + 20) : 0;
  const seguro = caixaFalante(falante >= 0 ? atores[falante] : undefined, pesoCam);
  const cam = camFinal(foco, f, dur, seed, {zMin: 1.06, deriva: 0.07, extraZ: zExtra(over, f), passeio: 26, respira: 0.012, seguro});
  const anc: Record<string, Pt> = {};
  atores.forEach((a) => {
    if (a.visivel) anc[a.id] = naTela(cam, cabecaMundo(a));
  });
  return {cam, atores, anc, grade: naTela(cam, cfg.grade), rotulos: rotulosDe(atores, cam)};
};

export const efeitosNoTempo = (base: EfeitosClose, over: OverPorao[], f: number): EfeitosClose => {
  const e: EfeitosClose = {...base};
  for (const o of over) {
    if (o.tipo !== 'efeito') continue;
    const d = f - o.at;
    if (o.nome === 'tranca' && d >= 6) e.trancada = true;
    if (o.nome === 'apaga' && d >= 9) e.apagada = true;
    if (o.nome === 'armadilha' && d >= 3) e.armadilha = true;
    if (o.nome === 'bilhete' && d >= QUEDA_BILHETE - 2) e.bilhete = true;
    if (o.nome === 'alarme' && d >= 0) e.alarme = true;
    if (o.nome === 'porta_abre' && d >= 10) e.portaAberta = true;
  }
  return e;
};

// bilhete caindo pela grade, balançando (no mundo)
export const BilheteCaindo: React.FC<{de: Pt; ate: Pt; d: number}> = ({de, ate, d}) => {
  if (d < 0 || d >= QUEDA_BILHETE) return null;
  const p = d / QUEDA_BILHETE;
  const q = p * p * 0.55 + p * 0.45;
  const x = lerp(de.x, ate.x, p) + Math.sin(d / 4.5) * 70 * (1 - p);
  const y = lerp(de.y + 20, ate.y - 14, q);
  const rot = Math.sin(d / 4.5) * 32;
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0, overflow: 'visible'}}>
      <g transform={`translate(${x} ${y}) rotate(${rot})`}>
        <ellipse cx={0} cy={0} rx={80} ry={50} fill="#fff1c4" opacity={0.25} />
        <path d="M-44 -30 L40 -36 L46 26 L-38 32 Z" fill="#f3e6c4" stroke={TRACO} strokeWidth={5} strokeLinejoin="round" />
        <path d="M-30 -16 L28 -22 M-28 -4 L30 -10 M-26 8 L8 4" stroke="#6b3b5a" strokeWidth={3.5} strokeLinecap="round" />
      </g>
    </svg>
  );
};

const propsSala = (ef: EfeitosClose, f: number, realce = -1): PropsEscada => ({
  frame: f, apagada: !!ef.apagada, inundada: !!ef.inundada, trancada: !!ef.trancada, armadilha: !!ef.armadilha, bilhete: !!ef.bilhete,
  digito: ef.digito ?? null, portaAberta: !!ef.portaAberta, codigo: ef.codigo ?? null, passaram: ef.passaram ?? 0, alarme: !!ef.alarme, realceCodigo: realce,
});

const Corpo: React.FC<{id: string; sala: Sala; f: number}> = ({id, sala, f}) => {
  const e = SALA_CFG[sala].esconderijo;
  const alt = 420;
  return (
    <div style={{position: 'absolute', left: e.x - (alt * PROP) / 2, top: e.y - alt}}>
      <Ator a={{id, x: (alt * PROP) / 2, chao: alt, altura: alt, estado: 'morta', fala: false, olhar: 0, mascara: null, nome: '', disfarce: null, dy: 0, sx: 1, sy: 1, visivel: true, semente: 5, foco: false, etiqueta: false}} frame={f} />
    </div>
  );
};

export const SalaComAtores: React.FC<{sala: Sala; ef: EfeitosClose; f: number; atores: AtorPos[]; over: OverPorao[]; corpo?: string | null; extra?: React.ReactNode; realce?: number}> = ({
  sala, ef, f, atores, over, corpo, extra, realce = -1,
}) => {
  const cfg = SALA_CFG[sala];
  const p = propsSala(ef, f, realce);
  const ordem = [...atores].sort((a, b) => Number(a.foco) - Number(b.foco));
  return (
    <>
      <cfg.Fundo {...p} />
      {corpo ? <Corpo id={corpo} sala={sala} f={f} /> : null}
      {ordem.map((a) => <Ator key={a.id} a={a} frame={f} dona={a.id === DONA} />)}
      {extra}
      {over.map((o, i) => (o.tipo === 'efeito' && o.nome === 'bilhete' ? <BilheteCaindo key={i} de={cfg.grade} ate={cfg.bilhete} d={f - o.at} /> : null))}
      <cfg.Frente {...p} />
    </>
  );
};

export const CloseView: React.FC<{v: VisualClose; lay: Layout; over: OverPorao[]; f: number}> = ({v, lay, over, f}) => {
  const sala = salaOu(v.sala);
  const ef = efeitosNoTempo(v.efeitos ?? {}, over, f);
  return (
    <Mundo cam={lay.cam}>
      <SalaComAtores sala={sala} ef={ef} f={f} atores={lay.atores} over={over} corpo={v.corpo} realce={realceAtivo(v, over, f)} />
    </Mundo>
  );
};

// ================= CASA DA DONA =================
// balanço da cadeira: a dona balança forte; a cadeira acompanha (somando o balanço próprio do desenho sentado)
export const balancoDona = (f: number) => 3.4 * Math.sin(f / 17 + 0.4);
export const balancoCadeira = (f: number) => balancoDona(f) + 3.2 * Math.sin((f + 26) / 22);

const donaPos = (estado: Estado, fala: boolean, foco: boolean, dy: number, sy: number, x = VAGA_DONA.x, chao = VAGA_DONA.y, altura = VAGA_DONA.altura): AtorPos => ({
  id: DONA, x, chao, altura, estado, fala, olhar: -1, mascara: null, nome: 'A DONA · Sonnet', disfarce: null, cor: corIA(DONA),
  dy, sx: 1 / Math.sqrt(sy), sy, visivel: true, semente: 2, foco, sentada: true,
});

const estadoDona = (inicial: Estado | undefined, over: OverPorao[], f: number) => {
  const base = estadoBase(DONA, inicial, over, f);
  const fa = falaAtiva(over, f);
  const r = reacao(DONA, over, f, 0);
  let estado: Estado = base;
  let fala = false;
  let foco = false;
  let ouvindo = false;
  if (donaGritando(over, f)) {
    fala = true;
    foco = true;
    if (base === 'normal') estado = 'brava';
  } else if (fa && fa.ia === DONA) {
    foco = true;
    if (fa.tipo === 'fala') {
      fala = true;
      if (base === 'normal') estado = 'falando';
    } else if (base === 'normal') estado = 'pensando';
  } else if (radioAtivoEm(over, f)) {
    foco = true;
    ouvindo = true;
    if (base === 'normal') estado = 'desconfiada';
  }
  // parada ela não fica: resmunga com as mãos de tempos em tempos e vira a cabeça (para o rádio quando ele chia)
  const gesto = !fala && !ouvindo && Math.sin(f / 41 + 1.3) > 0.1;
  const olhar = ouvindo ? 1 : olharOcioso(f, 4);
  return {estado, fala, foco, dy: r.dy * 0.5, sy: r.sy, gesto, olhar, dx: r.dx * 0.6};
};

const donaViva = (e: ReturnType<typeof estadoDona>, f: number, x?: number, chao?: number, altura?: number): AtorPos => ({
  ...donaPos(e.estado, e.fala, e.foco, e.dy, e.sy, x, chao, altura),
  rot: balancoDona(f), gesto: e.gesto, olhar: e.olhar, dx: e.dx,
});

// alavanca do painel descendo quando a dona tranca agora (efeito 'tranca' na cena)
const alavancaEm = (over: OverPorao[], f: number) => {
  let a = 1;
  for (const o of over) if (o.tipo === 'efeito' && o.nome === 'tranca' && f >= o.at - 2) a = prog(f, o.at + 1, o.at + 9);
  return a;
};

// alavanca das áreas armadas indo para o meio quando a dona arma agora (efeito 'armadilha' na cena)
const armaEm = (over: OverPorao[], f: number) => {
  let a = 1;
  for (const o of over) if (o.tipo === 'efeito' && o.nome === 'armadilha' && f >= o.at - 2) a = prog(f, o.at + 1, o.at + 9);
  return a;
};

// Planos da sala da dona: entre os eventos a câmera alterna entre ela, o rádio e o painel de alavancas.
type CenaCasa = {geral: Foco; dona: Foco; grito: Foco; radio: Foco; painel: Foco; extra: Foco};
const CASA: CenaCasa = {
  geral: {x: 960, y: 540, z: 1.0},
  dona: {x: 1250, y: 600, z: 1.42},
  grito: {x: 1170, y: 528, z: 1.5},
  radio: {x: 1690, y: 540, z: 1.8},
  painel: {x: 1370, y: 300, z: 1.72},
  extra: {x: 560, y: 740, z: 1.4}, // fogão e alçapão do porão
};
const CASA_DIREITA: CenaCasa = {
  geral: {x: VAGA_DONA.x - 40, y: 600, z: 1.2},
  dona: {x: VAGA_DONA.x - 40, y: 600, z: 1.26},
  grito: {x: 1290, y: 590, z: 1.36},
  radio: {x: 1690, y: 540, z: 1.55},
  painel: {x: 1380, y: 300, z: 1.5},
  extra: {x: VAGA_DONA.x - 20, y: 560, z: 1.4},
};

const planosCasa = (over: OverPorao[], dur: number, radio: boolean, C: CenaCasa, abertura: number): Plano[] => {
  type Seg = {ini: number; fim: number; alvo: Foco; T: number};
  const segs: Seg[] = [];
  const evs = over
    .filter((o) => o.tipo === 'dona' || o.tipo === 'efeito' || o.tipo === 'radio' || ((o.tipo === 'fala' || o.tipo === 'pensa') && o.ia === DONA) ||
      ((o.tipo === 'numero' || o.tipo === 'selo') && /R[ÁA]DIO/i.test(`${o.texto} ${o.tipo === 'numero' ? o.sub ?? '' : ''}`)))
    .sort((a, b) => a.at - b.at);
  let livre = 0;
  for (const o of evs) {
    let alvo: Foco;
    let ini = o.at - 6;
    let fim = o.at + o.dur;
    let T = 16;
    if (o.tipo === 'efeito') {
      alvo = C.painel;
      ini = o.at - 4;
      fim = o.at + clamp(o.dur, 30, 54);
      T = 12;
    } else if (o.tipo === 'radio' || o.tipo === 'numero' || o.tipo === 'selo') {
      alvo = C.radio;
      fim = o.at + Math.min(o.dur, o.tipo === 'radio' ? 66 : o.dur);
    } else alvo = C.grito;
    ini = Math.max(ini, livre);
    if (fim - ini < 12) continue;
    segs.push({ini, fim, alvo, T});
    livre = fim;
    if (o.tipo === 'radio' && o.at + o.dur - fim > 30) {
      segs.push({ini: fim, fim: o.at + o.dur, alvo: C.dona, T: 22}); // e a dona ouvindo
      livre = o.at + o.dur;
    }
  }
  const ciclo = radio ? [C.dona, C.radio, C.painel, C.dona, C.extra] : [C.dona, C.painel, C.extra, C.dona, C.geral];
  let ci = 0;
  const planos: Plano[] = [];
  const enche = (g0: number, g1: number) => {
    const L = g1 - g0;
    if (L < 45) return;
    const n = Math.max(1, Math.round(L / 100));
    for (let k = 0; k < n; k++) {
      const alvo = ciclo[ci % ciclo.length];
      ci += 1;
      planos.push({t: g0 + (L * k) / n, T: 30, alvo: () => alvo});
    }
  };
  let cursor = abertura;
  for (const s of segs) {
    enche(cursor, s.ini);
    planos.push({t: Math.max(s.ini, planos.length ? planos[planos.length - 1].t + 1 : 0), T: s.T, alvo: () => s.alvo});
    cursor = Math.max(cursor, s.fim);
  }
  enche(cursor, dur);
  return planos.sort((a, b) => a.t - b.t);
};

export const layoutCasa = (v: VisualCasa, over: OverPorao[], f: number, dur: number, seed: number): Layout => {
  const e = estadoDona(v.estado, over, f);
  const dona = donaViva(e, f);
  const radio = !!v.radioAtivo || over.some((o) => o.tipo === 'radio');
  const foco = focoPlanos(planosCasa(over, dur, radio, CASA, 34), f, CASA.geral, 2400);
  const cam = camFinal(foco, f, dur, seed, {zMin: 1.03, deriva: 0.06, extraZ: zExtra(over, f), passeio: 22, respira: 0.012});
  const cab = naTela(cam, cabecaMundo(dona));
  const semEt = {...dona, etiqueta: false};
  return {cam, atores: [semEt], anc: {[DONA]: cab, _dona: cab}, grade: null, dona: semEt, rotulos: rotulosDe([dona], cam)};
};

export const CasaView: React.FC<{v: VisualCasa; lay: Layout; over: OverPorao[]; f: number}> = ({v, lay, over, f}) => {
  const bilhete = !!v.jogandoBilhete || over.some((o) => o.tipo === 'efeito' && o.nome === 'bilhete' && f >= o.at && f < o.at + Math.max(o.dur, 40));
  const furia = !!v.enfurecida || donaGritando(over, f);
  const radio = !!v.radioAtivo || radioAtivoEm(over, f);
  const pc = {
    frame: f, radioAtivo: radio, enfurecida: furia, trancadas: v.trancadas ?? [], apagadas: v.apagadas ?? [], jogandoBilhete: bilhete,
    balanco: balancoCadeira(f), alavanca: alavancaEm(over, f), armadas: v.armadas ?? [], arma: armaEm(over, f),
  };
  return (
    <Mundo cam={lay.cam}>
      <FundoCasa {...pc} />
      {lay.dona ? <Ator a={lay.dona} frame={f} dona /> : null}
      <FrenteCasa {...pc} />
    </Mundo>
  );
};

// ================= RÁDIO (tela dividida) =================
export const DIAG = {topo: 1090, base: 830}; // divisória diagonal (x no topo e na base)

const pesoRadio = (over: OverPorao[], f: number) => {
  let w = 0;
  for (const o of over) if (o.tipo === 'radio') w = Math.max(w, Math.min(prog(f, o.at - 4, o.at + 10), 1 - prog(f, o.at + o.dur, o.at + o.dur + 14)));
  return suave(w);
};

export const layoutRadio = (v: VisualRadio, over: OverPorao[], f: number, dur: number, seed: number): Layout => {
  const sala = salaOu(v.sala);
  const cfg = SALA_CFG[sala];
  const espia = v.espia ?? ESPIA_PADRAO;
  const outros = (Array.isArray(v.atores) ? v.atores : []).filter((a) => a && a.id !== espia).slice(0, 4);
  const xEsp = cfg.vagas[1];
  const falandoRadio = radioAtivoEm(over, f);
  const rE = reacao(espia, over, f, 0);
  const baseEsp = estadoBase(espia, undefined, over, f);
  const fa = falaAtiva(over, f);
  const espFala = !!fa && fa.ia === espia;
  const atores: AtorPos[] = [
    {
      id: espia, x: xEsp, chao: CHAO_CLOSE, altura: ALTURA_CLOSE,
      estado: falandoRadio && baseEsp === 'normal' ? 'cochichando' : espFala && baseEsp === 'normal' ? (fa?.tipo === 'fala' ? 'falando' : 'pensando') : baseEsp,
      fala: falandoRadio || (espFala && fa?.tipo === 'fala'), olhar: falandoRadio ? 1 : olharOcioso(f, 2),
      mascara: null, nome: nomeIA(espia), disfarce: null, cor: corIA(espia), dy: rE.dy + (falandoRadio ? -Math.abs(Math.sin(f / 5)) * 4 : 0), dx: rE.dx,
      rot: falandoRadio ? 2.5 + Math.sin(f / 9) * 1.5 : Math.sin(f / 31) * 1.2, sx: rE.sx, sy: rE.sy, visivel: true, semente: 3, foco: falandoRadio || espFala, etiqueta: false,
    },
    ...outros.map((a, i): AtorPos => {
      const r = reacao(a.id, over, f, i + 1);
      return {
        id: a.id, x: cfg.vagas[3 + (i % 3)] + (i >= 3 ? 90 : 0), chao: CHAO_CLOSE, altura: ALTURA_CLOSE, estado: estadoBase(a.id, a.estado, over, f), fala: false, olhar: olharOcioso(f, i + 1),
        mascara: a.mascara ? visualIA(a.mascara) : null, nome: a.nome ?? nomeIA(a.mascara ?? a.id), disfarce: a.mascara ? nomeIA(a.id) : null, cor: corIA(a.mascara ?? a.id),
        dy: r.dy, dx: r.dx, sx: r.sx, sy: r.sy, visivel: true, semente: 11 + i * 5, foco: false, escuro: 0.55, etiqueta: false,
      };
    }),
  ];
  // esquerda: a espiã, com aproximação quando o rádio chia; direita: a dona, o rádio dela e o painel em alternância
  const pr = pesoRadio(over, f);
  // cada metade da tela dividida: a cabeça de quem está nela nunca encosta na divisória nem na borda
  const segE: CaixaMundo[] = [{x0: xEsp - 130, x1: xEsp + 190, y0: CHAO_CLOSE - ALTURA_CLOSE * 1.06, y1: CHAO_CLOSE - ALTURA_CLOSE * 0.45}];
  const camE = camFinal({x: xEsp + 40 + 20 * pr, y: 520 - 20 * pr, z: 1.22 + 0.12 * pr}, f, dur, seed, {cx: 430, cy: 560, deriva: 0.06, extraZ: zExtra(over, f, 0.04), passeio: 26, respira: 0.018, seguro: segE, tela: {x0: 0, x1: DIAG.base - 20}});
  const e = estadoDona(undefined, over, f);
  const dona = {...donaViva({...e, estado: e.estado === 'normal' ? 'desconfiada' : e.estado, foco: true}, f), etiqueta: false};
  const fD = focoPlanos(planosCasa(over, dur, true, CASA_DIREITA, 0), f, CASA_DIREITA.dona, 2400);
  const segD: CaixaMundo[] = [{x0: VAGA_DONA.x - 140, x1: VAGA_DONA.x + 150, y0: VAGA_DONA.y - VAGA_DONA.altura * 1.0, y1: VAGA_DONA.y - VAGA_DONA.altura * 0.5}];
  const camD = camFinal(fD, f, dur, seed + 3, {cx: 1460, cy: 560, deriva: 0.06, extraZ: zExtra(over, f, 0), passeio: 18, respira: 0.012, seguro: segD, tela: {x0: DIAG.topo + 20, x1: 1920}});
  const cabE = naTela(camE, cabecaMundo(atores[0]));
  const radioE = naTela(camE, {x: xEsp + 95, y: CHAO_CLOSE - ALTURA_CLOSE * 0.62});
  const cabD = naTela(camD, cabecaMundo(dona));
  return {cam: camE, cam2: camD, atores, dona, anc: {[espia]: cabE, _radio: radioE, [DONA]: cabD, _dona: cabD}, grade: null};
};

export const RadioView: React.FC<{v: VisualRadio; lay: Layout; over: OverPorao[]; f: number}> = ({v, lay, over, f}) => {
  const sala = salaOu(v.sala);
  const espia = lay.atores[0];
  const ef = {};
  const ativo = radioAtivoEm(over, f);
  const radioMao = (
    <div style={{position: 'absolute', left: espia.x + 40 + (espia.dx ?? 0), top: CHAO_CLOSE - ALTURA_CLOSE * 0.74 + espia.dy, transform: `rotate(${14 + (ativo ? Math.sin(f / 4) * 5 : 0)}deg)`}}>
      <RadioPortatil frame={f} tam={92} ativo={ativo} />
    </div>
  );
  const ondaAtiva = ativo || over.every((o) => o.tipo !== 'radio');
  const a = lay.anc._radio;
  const b = lay.anc._dona;
  const ang = a && b ? Math.atan2(b.y - a.y, b.x - a.x) : 0;
  const dist = a && b ? Math.hypot(b.x - a.x, b.y - a.y) : 0;
  const clipE = `polygon(0 0, ${DIAG.topo}px 0, ${DIAG.base}px 1080px, 0 1080px)`;
  const clipD = `polygon(${DIAG.topo}px 0, 1920px 0, 1920px 1080px, ${DIAG.base}px 1080px)`;
  const pcD = {frame: f, radioAtivo: true, jogandoBilhete: false, balanco: balancoCadeira(f), alavanca: alavancaEm(over, f), enfurecida: donaGritando(over, f)};
  // raio em zigue-zague entre os dois rádios
  const zig =
    a && b && ativo
      ? Array.from({length: 9}, (_, i) => {
          const t = i / 8;
          const off = i > 0 && i < 8 ? (i % 2 ? 1 : -1) * (14 + 10 * ruido(i + Math.floor(f / 3) * 9)) : 0;
          return `${a.x + Math.cos(ang) * dist * t - Math.sin(ang) * off},${a.y + Math.sin(ang) * dist * t + Math.cos(ang) * off}`;
        }).join(' ')
      : null;
  return (
    <>
      <div style={{position: 'absolute', inset: 0, clipPath: clipE, overflow: 'hidden'}}>
        <Mundo cam={lay.cam}>
          <SalaComAtores sala={sala} ef={ef} f={f} atores={lay.atores} over={[]} extra={radioMao} />
          {/* penumbra: só a espiã no foco */}
          <div style={{position: 'absolute', inset: 0, background: `radial-gradient(circle at ${espia.x + 40}px ${CHAO_CLOSE - ALTURA_CLOSE * 0.55}px, transparent 0, transparent 230px, rgba(8,4,2,0.62) 520px)`}} />
        </Mundo>
      </div>
      <div style={{position: 'absolute', inset: 0, clipPath: clipD, overflow: 'hidden'}}>
        {lay.cam2 ? (
          <Mundo cam={lay.cam2}>
            <FundoCasa {...pcD} />
            {lay.dona ? <Ator a={lay.dona} frame={f} dona /> : null}
            <FrenteCasa {...pcD} />
          </Mundo>
        ) : null}
      </div>
      {/* divisória diagonal com brilho */}
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}>
        <line x1={DIAG.topo} y1={-10} x2={DIAG.base} y2={1090} stroke={TINTA} strokeWidth={22} />
        <line x1={DIAG.topo} y1={-10} x2={DIAG.base} y2={1090} stroke="#ffb347" strokeWidth={6} opacity={0.7 + 0.3 * Math.sin(f / 5)} />
        {zig ? (
          <>
            <polyline points={zig} fill="none" stroke={TINTA} strokeWidth={13} strokeLinejoin="round" opacity={0.55} />
            <polyline points={zig} fill="none" stroke="#fff1c4" strokeWidth={5} strokeLinejoin="round" strokeDasharray="30 16" strokeDashoffset={-f * 9} opacity={f % 6 < 4 ? 0.9 : 0.4} />
          </>
        ) : null}
        {/* anéis saindo do rádio da espiã e chegando na dona */}
        {a && b && ativo
          ? [0, 1, 2].map((i) => {
              const t = ((f + i * 7) % 21) / 21;
              return (
                <g key={`an${i}`} opacity={1 - t}>
                  <circle cx={a.x} cy={a.y} r={18 + t * 80} fill="none" stroke="#ffcf5a" strokeWidth={7 * (1 - t) + 2} />
                  <circle cx={b.x} cy={b.y - 30} r={18 + t * 70} fill="none" stroke="#ff9a3d" strokeWidth={6 * (1 - t) + 2} />
                </g>
              );
            })
          : null}
        {/* ondas de rádio indo da espiã até a dona */}
        {a && b && ondaAtiva
          ? Array.from({length: 9}).map((_, i) => {
              const per = ativo ? 30 : 54;
              const t = ((f + i * (per / 9)) % per) / per;
              const x = a.x + Math.cos(ang) * dist * t;
              const y = a.y + Math.sin(ang) * dist * t;
              const r = (ativo ? 34 : 24) + (ativo ? 62 : 36) * Math.sin(Math.PI * t);
              const op = Math.sin(Math.PI * t);
              return (
                <g key={i} transform={`translate(${x} ${y}) rotate(${(ang * 180) / Math.PI})`} opacity={op}>
                  <path d={`M${-r * 0.3} ${-r} Q${r * 0.55} 0 ${-r * 0.3} ${r}`} stroke={TINTA} strokeWidth={ativo ? 17 : 13} fill="none" strokeLinecap="round" />
                  <path d={`M${-r * 0.3} ${-r} Q${r * 0.55} 0 ${-r * 0.3} ${r}`} stroke={i % 2 ? '#ff9a3d' : '#ffcf5a'} strokeWidth={ativo ? 9 : 6} fill="none" strokeLinecap="round" />
                </g>
              );
            })
          : null}
      </svg>
      {(() => {
        // faixa fixa embaixo: quem fala com quem (a caixa do rádio traz a mesma faixa no topo dela)
        const vis = 1 - pesoRadio(over, f);
        return vis > 0.01 ? (
          <div style={{position: 'absolute', left: 0, right: 0, bottom: 84, display: 'flex', justifyContent: 'center', opacity: vis, transform: `translateY(${(1 - vis) * 40}px) scale(1.45)`, transformOrigin: '50% 100%'}}>
            <FaixaRadio de={espia.id} d={f} />
          </div>
        ) : null;
      })()}
      <div style={{position: 'absolute', left: 140, top: 1080 - 56, fontFamily: FONTE, fontWeight: 800, fontSize: 26, color: '#f5e6c8', textShadow: `0 2px 0 ${TINTA}`, whiteSpace: 'nowrap', opacity: 0.9 * (1 - pesoRadio(over, f))}}>
        {`escondido ${noComodo(sala).toLowerCase()}`}
      </div>
      <div style={{position: 'absolute', right: 60, top: 1080 - 56, fontFamily: FONTE, fontWeight: 800, fontSize: 26, color: '#f5e6c8', textShadow: `0 2px 0 ${TINTA}`, whiteSpace: 'nowrap', opacity: 0.9 * (1 - pesoRadio(over, f))}}>
        lá em cima, na casa
      </div>
    </>
  );
};

export const Placa: React.FC<{texto: string; cor: string; sub?: string}> = ({texto, cor, sub}) => (
  <div style={{display: 'flex', flexDirection: 'column', alignItems: 'flex-start', gap: 4}}>
    <div style={{background: cor, color: '#fff', fontFamily: FONTE_T, fontSize: 46, letterSpacing: 2, padding: '2px 20px', border: `5px solid ${TINTA}`, borderRadius: 12, WebkitTextStroke: `2px ${TINTA}`, boxShadow: '0 6px 0 rgba(0,0,0,0.5)', transform: 'rotate(-2deg)'}}>
      {texto}
    </div>
    {sub ? <div style={{background: '#f5e6c8', color: TINTA, fontFamily: FONTE, fontWeight: 800, fontSize: 20, padding: '0 12px', borderRadius: 8, border: `3px solid ${TINTA}`}}>{sub}</div> : null}
  </div>
);

// ================= CORTE (casa inteira) =================
// v5: bonecos do mapa com o DOBRO do tamanho (600 px num cômodo de 710); cômodo lotado encolhe um pouco
const SLOTS_AREA: Record<number, number[]> = {0: [], 1: [0], 2: [-92, 92], 3: [-128, 0, 128], 4: [-150, -50, 50, 150], 5: [-160, -80, 0, 80, 160], 6: [-170, -102, -34, 34, 102, 170]};
const CANDIDATOS = [0, -115, 115, -160, 160, -58, 58];
const ALT_MAPA = 600;
// altura no mapa pela lotação do cômodo (1-2 pessoas: 600; 6 pessoas: 470)
const altLotacao = (n: number) => (n <= 2 ? ALT_MAPA : n >= 6 ? 470 : lerp(ALT_MAPA, 470, (n - 2) / 4));
type Trecho = {t0: number; t1: number; x0: number; x1: number; some: boolean; area: string};
const ehArea = (a: unknown): a is Area => typeof a === 'string' && (AREAS as readonly string[]).includes(a);
const XDONA_CORTE = 1200;

// rastro de quem anda entre cômodos (setas e pegadas no chão do corte)
export type Rastro = {id: string; x0: number; x1: number; x: number; cor: string; vida: number; d: number};

// nomes citados num texto (selo/número) -> ids do elenco
const citados = (texto: string, ids: string[]) => {
  const palavras = texto
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .split(/[^a-z0-9]+/)
    .filter(Boolean);
  return ids.filter((id) => palavras.includes(nomeIA(id).toLowerCase()));
};

// zoom do mapa: cômodo inteiro, quem fala, rosto
const Z_SALA = 1.42;
const Z_FALA = 1.58;
const Z_ROSTO = 1.8;

export const layoutCorte = (v: VisualCorte, over: OverPorao[], f: number, dur: number, seed: number): Layout & {rastros: Rastro[]; luzes: Partial<Record<Area, number>>} => {
  const pos = v.posicoes ?? {};
  const ids = Object.keys(pos).filter((id) => id !== DONA);
  const andas = over.filter((o): o is OverAnda => o.tipo === 'anda').sort((a, b) => a.at - b.at);
  for (const o of andas) if (!ids.includes(o.ia) && o.ia !== DONA) ids.push(o.ia);
  // vagas iniciais (cada um fica na sua vaga; quem chega pega a vaga mais livre, ninguém é empurrado)
  const usado: Record<string, number[]> = {};
  const ini: Record<string, {x: number; visivel: boolean; area: string}> = {};
  const atual: Record<string, {area: string; dx: number; x: number; visivel: boolean}> = {};
  for (const a of AREAS) {
    const nela = ids.filter((id) => pos[id] === a);
    const sl = SLOTS_AREA[Math.min(6, nela.length)] ?? [];
    nela.forEach((id, i) => {
      const dx = sl[i] ?? 0;
      ini[id] = {x: centroArea(a) + dx, visivel: true, area: a};
      atual[id] = {area: a, dx, x: centroArea(a) + dx, visivel: true};
      (usado[a] = usado[a] ?? []).push(dx);
    });
  }
  for (const id of ids) {
    if (!ini[id]) {
      ini[id] = {x: -140, visivel: false, area: 'fora'};
      atual[id] = {area: 'fora', dx: 0, x: -140, visivel: false};
    }
  }
  const trechos: Record<string, Trecho[]> = {};
  for (const o of andas) {
    if (o.ia === DONA) continue;
    const cur = atual[o.ia];
    if (cur.area === o.area) continue;
    if (ehArea(cur.area)) usado[cur.area] = (usado[cur.area] ?? []).filter((d) => d !== cur.dx);
    let x1 = 2060;
    let dx = 0;
    let some = true;
    if (ehArea(o.area)) {
      const us = usado[o.area] ?? [];
      const dist = (c: number) => us.reduce((m, u) => Math.min(m, Math.abs(u - c)), 999);
      dx = CANDIDATOS.reduce((m, c) => (dist(c) > dist(m) ? c : m), CANDIDATOS[0]);
      usado[o.area] = [...us, dx];
      x1 = centroArea(o.area) + dx;
      some = false;
    }
    const x0 = cur.visivel ? cur.x : x1 < 960 ? -140 : 2060;
    const T = Math.min(clamp(Math.round(Math.abs(x1 - x0) / 9), 30, 90), Math.max(10, dur - o.at - 2));
    (trechos[o.ia] = trechos[o.ia] ?? []).push({t0: o.at, t1: o.at + T, x0, x1, some, area: ehArea(o.area) ? o.area : 'fora'});
    atual[o.ia] = {area: o.area, dx, x: x1, visivel: !some};
  }

  // posição de cada um em qualquer quadro (a câmera planeja o voo com isso)
  const ondeEsta = (id: string, fr: number) => {
    let x = ini[id]?.x ?? -140;
    let visivel = ini[id]?.visivel ?? false;
    let area = ini[id]?.area ?? 'fora';
    let andando = false;
    let p = 0;
    let T = 1;
    let dir = 0;
    let chegou = -1e9;
    for (const tr of trechos[id] ?? []) {
      if (fr < tr.t0) break;
      area = tr.area;
      if (fr >= tr.t1) {
        x = tr.x1;
        visivel = !tr.some;
        chegou = tr.t1;
        continue;
      }
      p = (fr - tr.t0) / (tr.t1 - tr.t0);
      x = lerp(tr.x0, tr.x1, suave(p) * 0.3 + p * 0.7);
      visivel = true;
      andando = true;
      T = tr.t1 - tr.t0;
      dir = Math.sign(tr.x1 - tr.x0);
      break;
    }
    // v5: nos cômodos das pontas (adega e pé da escada) a fila aperta para dentro, para ninguém sair pela borda do cenário
    const xc = x < 384 ? 384 - (384 - x) * 0.66 : x > 1536 ? 1536 + (x - 1536) * 0.66 : x;
    return {x: xc, visivel, area, andando, p, T, dir, chegou};
  };

  const mortos = new Set(v.mortos ?? []);
  const masc = v.mascaras ?? {};
  const fa = falaAtiva(over, f);
  // lotação contínua de cada cômodo (quem anda conta aos poucos) e luz dos cômodos ocupados
  const lotacao = (fr: number) => {
    const occ: Record<string, number> = {};
    for (const a of AREAS) occ[a] = 0;
    for (const id of ids) {
      const q = ondeEsta(id, fr);
      if (!q.visivel) continue;
      for (const a of AREAS) occ[a] += 1 - clamp((Math.abs(q.x - centroArea(a)) - 150) / 120, 0, 1);
    }
    return occ;
  };
  const occ = lotacao(f);
  const altEm = (x: number) => {
    let sw = 0;
    let sa = 0;
    for (const a of AREAS) {
      const k = Math.max(0, 1 - Math.abs(x - centroArea(a)) / 384);
      sw += k;
      sa += k * altLotacao(occ[a]);
    }
    return sw > 0 ? sa / sw : ALT_MAPA;
  };
  const atores: AtorPos[] = ids.map((id, i) => {
    const q = ondeEsta(id, f);
    let dy = 0;
    let olhar = olharOcioso(f, i);
    let rot = 0;
    if (q.andando) {
      olhar = q.dir;
      dy = -Math.abs(Math.sin(q.p * Math.PI * Math.max(2, q.T / 7))) * 8;
      rot = q.dir * 4;
    }
    const r = reacao(id, over, f, i);
    const base = mortos.has(id) ? 'morta' : estadoBase(id, undefined, over, f);
    const ehF = !!fa && fa.ia === id;
    let estado: Estado = base;
    if (ehF && fa && base === 'normal') estado = fa.tipo === 'fala' ? 'falando' : 'pensando';
    else if (r.susto && base === 'normal') estado = 'susto';
    // quem está no mesmo cômodo de quem fala olha para ele
    if (!ehF && fa && fa.tipo === 'fala' && !q.andando) {
      const qf = ondeEsta(fa.ia, f);
      if (qf.area === q.area && Math.abs(qf.x - q.x) > 8) olhar = Math.sign(qf.x - q.x);
    }
    const vm = masc[id];
    return {
      id, x: q.x, chao: CHAO + 6, altura: altEm(q.x), estado, fala: ehF && fa?.tipo === 'fala', olhar, mascara: vm ? visualIA(vm) : null,
      nome: vm ? nomeIA(vm) : nomeIA(id), disfarce: vm ? nomeIA(id) : null, cor: corIA(vm ?? id),
      dy: (dy + r.dy * 0.6) * 1.6, dx: r.dx, rot, sx: r.sx, sy: r.sy, visivel: q.visivel, semente: i * 7 + 3, foco: ehF, etiqueta: false,
    };
  });
  // quem fala fica na frente dos outros do mesmo cômodo
  atores.sort((a, b) => Number(a.foco) - Number(b.foco));
  const e = estadoDona(undefined, over, f);
  const dona = {...donaPos(e.estado, e.fala, e.foco, 0, e.sy, XDONA_CORTE, 252, 210), rot: balancoDona(f) * 0.7, gesto: e.gesto, etiqueta: false};
  dona.nome = 'A DONA';

  // ---------- câmera: 1 s do mapa inteiro e voo até o cômodo que importa ----------
  const salaF = (area: string) => (fr: number): Foco => {
    const c = ehArea(area) ? centroArea(area) : 960;
    return {x: c + Math.sin(fr / 55 + seed * 2.1) * 70, y: 575, z: Z_SALA};
  };
  const xFoco = (id: string, fr: number) => {
    const q = ondeEsta(id, fr);
    if (q.andando || !ehArea(q.area)) return q.x;
    const w = lerp(1, 0.6, suave(clamp((fr - q.chegou) / 20, 0, 1)));
    return lerp(centroArea(q.area), q.x, w);
  };
  const falaF = (id: string) => (fr: number): Foco => ({x: xFoco(id, fr), y: 560, z: Z_FALA});
  const rostoF = (lista: string[]) => (fr: number): Foco => {
    const xs = lista.map((id) => ondeEsta(id, fr).x);
    return {x: xs.reduce((s, x) => s + x, 0) / Math.max(1, xs.length), y: 550, z: lista.length > 1 ? Z_FALA : Z_ROSTO};
  };
  const grupoF = (lista: string[]) => (fr: number): Foco => {
    const xs = lista.map((id) => ondeEsta(id, fr).x);
    return {x: xs.reduce((s, x) => s + x, 0) / Math.max(1, xs.length), y: 600, z: 1.3};
  };
  const donaF: Foco = {x: XDONA_CORTE, y: 220, z: 2.0};

  const visiveis0 = ids.filter((id) => ondeEsta(id, 0).visivel && !mortos.has(id));
  const ocupada = (a: string) => visiveis0.some((id) => ondeEsta(id, 0).area === a);
  const primeiro = over.filter((o) => ((o.tipo === 'fala' || o.tipo === 'pensa') && o.ia !== DONA) || o.tipo === 'anda').sort((a, b) => a.at - b.at)[0];
  let salaCam: string;
  if (ehArea(v.destaque) && ocupada(v.destaque)) salaCam = v.destaque;
  else if (primeiro && (primeiro.tipo === 'fala' || primeiro.tipo === 'pensa' || primeiro.tipo === 'anda') && ids.includes(primeiro.ia)) salaCam = ondeEsta(primeiro.ia, 0).area;
  else if (ehArea(v.destaque)) salaCam = v.destaque;
  else {
    let melhor = 'escada';
    let n = -1;
    for (const a of AREAS) {
      const k = visiveis0.filter((id) => ondeEsta(id, 0).area === a).length;
      if (k > n) {
        n = k;
        melhor = a;
      }
    }
    salaCam = melhor;
  }
  if (!ehArea(salaCam)) salaCam = 'escada';

  type Ev = {at: number; fim: number; T: number; alvo: (fr: number) => Foco; sala: (fr: number) => string; anda?: string[]; destino?: string};
  const evs: Ev[] = [];
  const efeitoPerto = (at: number) => over.some((o) => o.tipo === 'efeito' && Math.abs(o.at - at) <= 8);
  for (const o of over) {
    if ((o.tipo === 'fala' || o.tipo === 'pensa') && o.ia !== DONA && ids.includes(o.ia)) {
      evs.push({at: o.at, fim: o.at + o.dur, T: 22, alvo: falaF(o.ia), sala: (fr) => ondeEsta(o.ia, fr).area});
    } else if (o.tipo === 'radio' && ids.includes(ESPIA_PADRAO)) {
      evs.push({at: o.at, fim: o.at + o.dur, T: 22, alvo: falaF(ESPIA_PADRAO), sala: (fr) => ondeEsta(ESPIA_PADRAO, fr).area});
    } else if (o.tipo === 'dona' || o.tipo === 'radio' || ((o.tipo === 'fala' || o.tipo === 'pensa') && o.ia === DONA)) {
      const at = efeitoPerto(o.at) ? o.at + 26 : o.at;
      if (o.at + o.dur - at > 20) evs.push({at, fim: o.at + o.dur, T: 24, alvo: () => donaF, sala: () => ''});
    } else if (o.tipo === 'numero' || o.tipo === 'selo') {
      const quem = citados(`${o.texto} ${o.tipo === 'numero' ? o.sub ?? '' : ''}`, ids).filter((id) => ondeEsta(id, o.at).visivel);
      if (quem.length && quem.length <= 3) evs.push({at: o.at, fim: o.at + o.dur + 30, T: 16, alvo: rostoF(quem), sala: (fr) => ondeEsta(quem[0], fr).area});
    }
  }
  // caminhadas que começam juntas viram um grupo só (a câmera acompanha o grupo)
  const grupos: {at: number; ids: string[]; destino: string}[] = [];
  for (const o of andas) {
    if (o.ia === DONA || !trechos[o.ia]?.some((tr) => tr.t0 === o.at)) continue;
    const g = grupos.find((q) => q.destino === o.area && o.at - q.at <= 30);
    if (g) g.ids.push(o.ia);
    else grupos.push({at: o.at, ids: [o.ia], destino: o.area});
  }
  for (const g of grupos) {
    const fim = Math.max(...g.ids.map((id) => (trechos[id] ?? []).filter((tr) => tr.t0 >= g.at).reduce((m, tr) => Math.min(m, tr.t1), 1e9)));
    evs.push({at: g.at, fim: Math.min(fim, dur), T: 20, alvo: grupoF(g.ids), sala: () => g.destino, anda: g.ids, destino: g.destino});
  }
  evs.sort((a, b) => a.at - b.at);

  const planos: Plano[] = [{t: 14, T: 30, alvo: salaF(salaCam)}];
  const ultimoT = () => planos[planos.length - 1].t;
  evs.forEach((ev, k) => {
    // quem vem para o cômodo onde a câmera já está: a câmera espera a pessoa chegar
    if (ev.anda && ev.destino === salaCam) return;
    const t0 = Math.max(ev.at - 6, ultimoT() + 6);
    if (t0 >= ev.fim) return;
    planos.push({t: t0, T: ev.T, alvo: ev.alvo});
    const s = ev.sala(ev.fim);
    if (ehArea(s)) salaCam = s;
    const prox = evs.slice(k + 1).find((q) => !(q.anda && q.destino === salaCam));
    const descanso = ev.anda ? ev.fim + 4 : ev.fim + 6;
    if ((!prox || prox.at - 6 > descanso + 24) && descanso < dur - 10) planos.push({t: Math.max(descanso, ultimoT() + 6), T: 30, alvo: salaF(salaCam)});
  });
  planos.sort((a, b) => a.t - b.t);
  // nenhuma cabeça cortada pela borda: cada plano escolhe o zoom (fixo) com que chega, sem cortar ninguém
  const cabMapa = (fr: number) =>
    ids.filter((id) => !mortos.has(id) && ondeEsta(id, fr).visivel).map((id) => ({x: ondeEsta(id, fr).x, r: altLotacao(lotacao(fr)[ondeEsta(id, fr).area] ?? 1) * 0.21}));
  for (const pl of planos) {
    const alvo0 = pl.alvo;
    const tRef = clamp(pl.t + pl.T, 0, Math.max(0, dur - 1));
    const a0 = alvo0(tRef);
    if (a0.y < 400) continue; // plano da dona (lá em cima)
    const sc = semCorte(a0.x, a0.z, cabMapa(tRef), 1.04, 1.0);
    if (sc.z < a0.z - 1e-6 || sc.dx !== 0) pl.alvo = (fr: number) => {
      const a = alvo0(fr);
      return {...a, x: a.x + sc.dx, z: sc.z};
    };
  }
  const foco = focoPlanos(planos, f, {x: 960, y: 560, z: 1.06}, 2400);
  const falanteC = fa ? atores.find((a) => a.id === fa.ia) : undefined;
  const seguro = caixaFalante(falanteC, fa ? prog(f, fa.at + 14, fa.at + 30) : 0);
  const cam = camFinal(foco, f, dur, seed, {zMin: 1, deriva: 0.06, extraZ: zExtra(over, f), passeio: 18, respira: 0.015, seguro});

  const anc: Record<string, Pt> = {};
  atores.forEach((a) => {
    if (a.visivel) anc[a.id] = naTela(cam, cabecaMundo(a));
  });
  anc[DONA] = naTela(cam, cabecaMundo(dona));
  anc._dona = anc[DONA];

  // rastros de quem anda (enquanto anda e um pouco depois de chegar)
  const rastros: Rastro[] = [];
  ids.forEach((id) => {
    for (const tr of trechos[id] ?? []) {
      const d = f - tr.t0;
      if (d < 0 || f > tr.t1 + 26) continue;
      const vida = Math.min(prog(d, 0, 6), 1 - prog(f, tr.t1 + 4, tr.t1 + 26));
      const x = f >= tr.t1 ? tr.x1 : ondeEsta(id, f).x;
      rastros.push({id, x0: tr.x0, x1: tr.x1, x, cor: corIA(masc[id] ?? id), vida, d});
    }
  });
  // luz: cômodo ocupado aceso (lampião forte), vazio escurece; o cômodo em destaque nunca fica no escuro
  const luzes: Partial<Record<Area, number>> = {};
  for (const a of AREAS) luzes[a] = Math.max(clamp(occ[a], 0, 1), v.destaque === a ? 0.6 : 0);
  return {cam, atores, anc, grade: naTela(cam, {x: XDONA_CORTE - 300, y: 270}), dona, rastros, luzes, rotulos: rotulosDe([...atores, dona], cam)};
};

const RastroView: React.FC<{r: Rastro; f: number}> = ({r, f}) => {
  const dir = Math.sign(r.x1 - r.x0) || 1;
  const y = CHAO - 26;
  const pega: React.ReactNode[] = [];
  const passo = 30;
  const n = Math.floor(Math.abs(r.x - r.x0) / passo);
  for (let i = 0; i <= n; i++) {
    const x = r.x0 + dir * i * passo;
    const atras = Math.abs(r.x - x);
    pega.push(<ellipse key={i} cx={x} cy={y + 10 + (i % 2 ? 5 : -5)} rx={9} ry={4.5} fill={TINTA} opacity={clamp(0.65 - atras / 900, 0.12, 0.65)} />);
  }
  const ponta = r.x1 + Math.sin(f / 3) * 6 * dir;
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0, overflow: 'visible', opacity: r.vida}}>
      {pega}
      <line x1={r.x0} y1={y} x2={r.x1 - dir * 24} y2={y} stroke={TINTA} strokeWidth={13} strokeLinecap="round" strokeDasharray="22 14" strokeDashoffset={-r.d * 4 * dir} />
      <line x1={r.x0} y1={y} x2={r.x1 - dir * 24} y2={y} stroke={r.cor} strokeWidth={7} strokeLinecap="round" strokeDasharray="22 14" strokeDashoffset={-r.d * 4 * dir} />
      <path d={`M${ponta} ${y} l${-dir * 30} -20 l0 40 Z`} fill={r.cor} stroke={TINTA} strokeWidth={5} strokeLinejoin="round" />
    </svg>
  );
};

export const CorteView: React.FC<{v: VisualCorte; lay: Layout & {rastros?: Rastro[]; luzes?: Partial<Record<Area, number>>}; over: OverPorao[]; f: number}> = ({v, lay, over, f}) => {
  const areas = (l?: string[]) => (l ?? []).filter(ehArea);
  const destaque = ehArea(v.destaque) ? v.destaque : null;
  const trancadas = [...areas(v.trancadas)];
  // efeito 'tranca' no mapa: o cômodo em destaque fica trancado a partir do efeito (as tábuas caem nele)
  if (destaque && !trancadas.includes(destaque) && over.some((o) => o.tipo === 'efeito' && o.nome === 'tranca' && f >= o.at + 6)) trancadas.push(destaque);
  const apagadas = [...areas(v.apagadas)];
  const portaAberta = !!v.portaAberta || over.some((o) => o.tipo === 'efeito' && o.nome === 'porta_abre' && f >= o.at + 10);
  return (
    <Mundo cam={lay.cam}>
      <CenarioPorao frame={f} apagadas={apagadas} trancadas={trancadas} inundadas={areas(v.inundadas)} portaAberta={portaAberta} destaque={destaque} luzes={lay.luzes} />
      {(lay.rastros ?? []).map((r) => <RastroView key={`r_${r.id}_${r.x0}`} r={r} f={f} />)}
      {lay.dona ? <Ator a={{...lay.dona, etiqueta: false}} frame={f} dona /> : null}
      {lay.atores.map((a) => <Ator key={a.id} a={a} frame={f} />)}
    </Mundo>
  );
};

// ================= REVISTA =================
export const tempoRevelacao = (dur: number) => clamp(Math.round(dur * 0.5), 45, Math.max(45, dur - 40));

export const layoutRevista = (v: VisualRevista, over: OverPorao[], f: number, dur: number, seed: number): Layout => {
  const tr = tempoRevelacao(dur);
  const rev = f >= tr;
  const achou = !!v.achou;
  const fa = falaAtiva(over, f);
  const xs = [700, 1180];
  const ids = [v.lider, v.alvo];
  const atores: AtorPos[] = ids.map((id, i) => {
    const r = reacao(id, over, f, i);
    let padrao: Estado = i === 0 ? (rev ? (achou ? 'apontando' : 'brava') : 'desconfiada') : rev ? (achou ? 'susto' : 'sorriso') : 'normal';
    padrao = estadoBase(id, padrao, over, f);
    const ehF = !!fa && fa.ia === id;
    let estado = padrao;
    if (ehF && fa && padrao === 'normal') estado = fa.tipo === 'fala' ? 'falando' : 'pensando';
    const tremeAlvo = i === 1 && !rev ? Math.sin(f * 1.9) * 1.5 : 0;
    const pulo = i === 1 && rev ? -26 * Math.max(0, Math.sin((Math.PI * (f - tr)) / 12)) * (f - tr < 12 ? 1 : 0) : 0;
    return {
      id, x: xs[i] + tremeAlvo, chao: CHAO_CLOSE, altura: ALTURA_CLOSE, estado, fala: ehF && fa?.tipo === 'fala', olhar: i === 0 ? 1 : -1,
      mascara: null, nome: i === 0 ? `${nomeIA(id)} · LÍDER` : nomeIA(id), disfarce: null, cor: corIA(id),
      dy: r.dy + pulo, sx: r.sx, sy: r.sy, visivel: true, semente: 3 + i * 9, foco: ehF, etiqueta: false,
    };
  });
  const base: Foco = {x: 940, y: 540, z: 1};
  const ev: EventoFoco[] = [{at: 12, dur: Math.max(10, tr - 20), alvo: {x: 1050, y: 520, z: 1.1}}, {at: tr - 4, dur: dur - tr, alvo: {x: 1120, y: 500, z: 1.18}}];
  for (const o of over) if ((o.tipo === 'fala' || o.tipo === 'pensa') && ids.includes(o.ia)) ev.push({at: o.at, dur: o.dur, alvo: {x: xs[ids.indexOf(o.ia)], y: 480, z: 1.14}});
  const foco = focoEm(base, montaChaves(ev, base, 12, 6), f);
  const seguro: CaixaMundo[] = [{x0: xs[0] - 140, x1: xs[1] + 140, y0: CHAO_CLOSE - ALTURA_CLOSE * 1.1, y1: CHAO_CLOSE - ALTURA_CLOSE * 0.45}];
  const cam = camFinal(foco, f, dur, seed, {zMin: 1.06, extraZ: zExtra(over, f), passeio: 24, respira: 0.012, seguro});
  const anc: Record<string, Pt> = {};
  atores.forEach((a) => (anc[a.id] = naTela(cam, cabecaMundo(a))));
  return {cam, atores, anc, grade: naTela(cam, SALA_CFG[salaOu(v.sala, 'escada')].grade), rotulos: rotulosDe(atores, cam)};
};

export const RevistaView: React.FC<{v: VisualRevista; lay: Layout; over: OverPorao[]; f: number; dur: number}> = ({v, lay, over, f, dur}) => {
  const sala = salaOu(v.sala, 'escada');
  const tr = tempoRevelacao(dur);
  const alvo = lay.atores[1];
  const lider = lay.atores[0];
  const d = f - tr;
  const achou = !!v.achou;
  // lupa passeando pelo corpo do alvo em forma de 8
  const t = f / 11;
  const lupaX = alvo.x - 70 + Math.sin(t) * 120;
  const lupaY = CHAO_CLOSE - ALTURA_CLOSE * 0.5 + Math.sin(t * 2) * 130;
  const lupaVis = f < tr + 6 ? Math.min(1, f / 8) : Math.max(0, 1 - (f - tr - 6) / 8);
  const radioP = pop(d, 12);
  const extra = (
    <>
      {/* broche da líder no peito */}
      <div style={{position: 'absolute', left: lider.x - 50, top: CHAO_CLOSE - ALTURA_CLOSE * 0.6 + lider.dy}}>
        <Broche tam={46} frame={f} />
      </div>
      {achou && d >= 0 ? (
        <div style={{position: 'absolute', left: alvo.x + 70, top: CHAO_CLOSE - ALTURA_CLOSE * 0.45 - 160 * radioP, transform: `rotate(${(1 - radioP) * 200 - 12}deg) scale(${0.4 + 0.8 * radioP})`, transformOrigin: '50% 50%'}}>
          <RadioPortatil frame={f} tam={110} />
        </div>
      ) : null}
      {lupaVis > 0 ? (
        <div style={{position: 'absolute', left: lupaX, top: lupaY, opacity: lupaVis}}>
          <Lupa tam={190} rot={Math.sin(t) * 12} />
        </div>
      ) : null}
    </>
  );
  return (
    <>
      <Mundo cam={lay.cam}>
        <SalaComAtores sala={sala} ef={{}} f={f} atores={lay.atores} over={over} extra={extra} />
        {/* holofote */}
        <div style={{position: 'absolute', inset: 0, background: `radial-gradient(ellipse 520px 640px at ${alvo.x - 120}px ${CHAO_CLOSE - ALTURA_CLOSE * 0.5}px, rgba(255,240,190,0.16) 0, rgba(255,240,190,0.08) 40%, rgba(6,3,1,0.55) 80%)`}} />
      </Mundo>
      {d >= 0 ? <Resultado achou={achou} d={d} /> : <Suspense f={f} tr={tr} />}
    </>
  );
};

const Suspense: React.FC<{f: number; tr: number}> = ({f, tr}) => {
  const n = ((Math.floor(Math.max(0, f) / 10) % 4) + 4) % 4;
  const op = Math.min(1, f / 10) * Math.min(1, (tr - f) / 6);
  return (
    <div style={{position: 'absolute', left: 0, right: 0, bottom: 70, display: 'flex', justifyContent: 'center', opacity: op}}>
      <div style={{fontFamily: FONTE_T, fontSize: 70, color: '#fff1c4', letterSpacing: 4, WebkitTextStroke: `4px ${TINTA}`, paintOrder: 'stroke fill', background: 'rgba(20,10,4,0.6)', padding: '0 34px', borderRadius: 16}}>
        REVISTANDO{'.'.repeat(n)}
        <span style={{opacity: 0}}>{'.'.repeat(3 - n)}</span>
      </div>
    </div>
  );
};

const Resultado: React.FC<{achou: boolean; d: number}> = ({achou, d}) => {
  const p = pop(d, 12);
  const cor = achou ? '#dc2626' : '#64748b';
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: 740, display: 'flex', justifyContent: 'center', pointerEvents: 'none'}}>
      <div
        style={{
          transform: `scale(${2.6 - 1.6 * p}) rotate(${-8 + Math.sin(d / 3) * (d < 14 ? 3 : 0)}deg)`, opacity: Math.min(1, d / 4),
          fontFamily: FONTE_T, fontSize: 150, color: cor, padding: '0 40px', border: `12px solid ${cor}`, borderRadius: 20, background: 'rgba(255,248,230,0.92)',
          boxShadow: `0 0 0 6px ${TINTA}, 0 16px 0 rgba(0,0,0,0.45)`, letterSpacing: 6, lineHeight: 1.1,
        }}
      >
        {achou ? 'RÁDIO!' : 'NADA'}
      </div>
    </div>
  );
};

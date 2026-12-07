// Cenas com câmera do "Porão": close de cômodo, casa da dona, rádio (tela dividida), corte geral e revista.
// Cada tipo tem um `layout*` puro (posição dos atores, câmera e âncoras na tela para os balões) e um `*View` que desenha.
import React from 'react';
import {Estado, Visual} from './Pessoa';
import {CHAO_CLOSE, ALTURA_CLOSE, TRACO} from './estilo';
import {FundoAdega, FrenteAdega, VAGAS_ADEGA, ESCONDERIJO_ADEGA} from './SalaAdega';
import {FundoDeposito, FrenteDeposito, VAGAS_DEPOSITO, ESCONDERIJO_DEPOSITO} from './SalaDeposito';
import {FundoCaldeira, FrenteCaldeira, VAGAS_CALDEIRA, ESCONDERIJO_CALDEIRA} from './SalaCaldeira';
import {FundoLavanderia, FrenteLavanderia, VAGAS_LAVANDERIA, ESCONDERIJO_LAVANDERIA} from './SalaLavanderia';
import {FundoEscada, FrenteEscada, VAGAS_ESCADA, ESCONDERIJO_ESCADA, PropsEscada, PORTA_ESCADA} from './SalaEscada';
import {FundoCasa, FrenteCasa, VAGA_DONA} from './CasaDona';
import {CenarioPorao, centroArea, CHAO, Area, AREAS} from './CenarioPorao';
import {
  Ator, AtorPos, Broche, Cam, camFinal, cabecaMundo, EventoFoco, Foco, focoEm, Lupa, montaChaves, Mundo, naTela, RadioPortatil, zNarra,
} from './AtoresPorao';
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

// pulinho de quem escuta (início de fala), susto com efeito, e "squash" quando muda de ação
const reacao = (id: string, over: OverPorao[], f: number, k: number) => {
  let dy = 0;
  let sy = 1;
  let susto = false;
  for (const o of over) {
    if (o.tipo === 'fala' && o.ia !== id) {
      const d = f - o.at - 2 - k * 2;
      if (d >= 0 && d < 10) dy = Math.min(dy, -16 * Math.sin((Math.PI * d) / 10));
    }
    if (o.tipo === 'efeito' && SUSTO.includes(o.nome)) {
      const d = f - o.at - k;
      if (d >= 0 && d < 12) dy = Math.min(dy, -24 * Math.sin((Math.PI * d) / 12));
      if (f >= o.at && f < o.at + 40) susto = true;
    }
    if (o.tipo === 'dona') {
      const d = f - o.at - k * 2;
      if (d >= 0 && d < 10) dy = Math.min(dy, -18 * Math.sin((Math.PI * d) / 10));
    }
    if (o.tipo === 'acao' && o.ia === id) {
      const d = f - o.at;
      if (d >= 0 && d < 14) sy = 1 - 0.09 * Math.sin((d / 14) * Math.PI * 2) * (1 - d / 14);
    }
  }
  return {dy, sy, sx: 1 / Math.sqrt(sy), susto};
};

// olhar ocioso (vira para os lados de tempos em tempos)
const olharOcioso = (f: number, i: number) => {
  const r = Math.sin((Math.floor((f + i * 37) / 75) + i * 11) * 12.9898) * 43758.5453;
  const v = r - Math.floor(r);
  return v < 0.33 ? -1 : v < 0.66 ? 0 : 1;
};

// ================= CLOSE =================
type Andada = {t0: number; t1: number; x0: number; x1: number; sai: boolean};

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
  const slotX = todos.map((_, i) => cfg.vagas[idx[i]] ?? 960);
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

  const posX = (id: string, i: number): {x: number; visivel: boolean; andando: boolean; dir: number; p: number; T: number} => {
    const lista = andadas[id] ?? [];
    let x = slotX[i];
    let visivel = presentes.has(id);
    for (const s of lista) {
      if (f < s.t0) break;
      if (f >= s.t1) {
        x = s.x1;
        visivel = !s.sai;
        continue;
      }
      const p = (f - s.t0) / (s.t1 - s.t0);
      return {x: lerp(s.x0, s.x1, p), visivel: true, andando: true, dir: Math.sign(s.x1 - s.x0), p, T: s.t1 - s.t0};
    }
    return {x, visivel, andando: false, dir: 0, p: 0, T: 1};
  };

  const fa = falaAtiva(over, f);
  const grito = donaGritando(over, f);
  const xs = todos.map((a, i) => posX(a.id, i));
  const falante = fa ? todos.findIndex((a) => a.id === fa.ia) : -1;
  const xFalante = falante >= 0 && xs[falante].visivel ? xs[falante].x : null;
  const vis = xs.filter((p) => p.visivel);
  const centro = vis.length ? vis.reduce((s, p) => s + p.x, 0) / vis.length : 960;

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
    let olhar = olharOcioso(f, i);
    if (ehFalante) olhar = Math.abs(centro - p.x) < 40 ? 0 : Math.sign(centro - p.x);
    else if (xFalante !== null && fa?.tipo === 'fala') olhar = Math.abs(xFalante - p.x) < 20 ? 0 : Math.sign(xFalante - p.x);
    let dy = r.dy;
    if (p.andando) {
      olhar = p.dir;
      const passos = Math.max(2, Math.round(p.T / 7));
      dy = -Math.abs(Math.sin(p.p * Math.PI * passos)) * 13;
    }
    const masc = a.mascara && typeof a.mascara === 'string' ? a.mascara : null;
    return {
      id: a.id, x: p.x, chao: CHAO_CLOSE, altura: ALTURA_CLOSE, estado, fala, olhar,
      mascara: masc ? visualIA(masc) : null,
      nome: a.nome ?? (masc ? nomeIA(masc) : nomeIA(a.id)),
      disfarce: masc ? nomeIA(a.id) : null,
      cor: masc ? corIA(masc) : corIA(a.id),
      dy, sx: r.sx, sy: r.sy, visivel: p.visivel, semente: i * 7 + 3, foco: ehFalante,
    };
  });

  // câmera: desliza até quem fala/pensa e dá zoom; volta ao plano geral nas pausas
  const base: Foco = {x: clamp(centro, 700, 1220), y: 540, z: 1};
  const ev: EventoFoco[] = [];
  for (const o of over) {
    if ((o.tipo === 'fala' || o.tipo === 'pensa')) {
      const i = todos.findIndex((a) => a.id === o.ia);
      if (i < 0) continue;
      ev.push({at: o.at, dur: o.dur, alvo: {x: slotX[i], y: 470, z: 1.13}});
    }
    if (o.tipo === 'dona') ev.push({at: o.at, dur: o.dur, alvo: {x: cfg.grade.x, y: 420, z: 1.06}});
  }
  const foco = focoEm(base, montaChaves(ev, base), f);
  const cam = camFinal(foco, f, dur, seed, {extraZ: zNarra(over, f)});
  const anc: Record<string, Pt> = {};
  atores.forEach((a) => {
    if (a.visivel) anc[a.id] = naTela(cam, cabecaMundo(a));
  });
  return {cam, atores, anc, grade: naTela(cam, cfg.grade)};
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

const propsSala = (ef: EfeitosClose, f: number): PropsEscada => ({
  frame: f, apagada: !!ef.apagada, inundada: !!ef.inundada, trancada: !!ef.trancada, armadilha: !!ef.armadilha, bilhete: !!ef.bilhete,
  digito: ef.digito ?? null, portaAberta: !!ef.portaAberta, codigo: ef.codigo ?? null, passaram: ef.passaram ?? 0, alarme: !!ef.alarme,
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

export const SalaComAtores: React.FC<{sala: Sala; ef: EfeitosClose; f: number; atores: AtorPos[]; over: OverPorao[]; corpo?: string | null; extra?: React.ReactNode}> = ({sala, ef, f, atores, over, corpo, extra}) => {
  const cfg = SALA_CFG[sala];
  const p = propsSala(ef, f);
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
      <SalaComAtores sala={sala} ef={ef} f={f} atores={lay.atores} over={over} corpo={v.corpo} />
    </Mundo>
  );
};

// ================= CASA DA DONA =================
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
    if (base === 'normal') estado = 'desconfiada';
  }
  return {estado, fala, foco, dy: r.dy * 0.5, sy: r.sy};
};

export const layoutCasa = (v: VisualCasa, over: OverPorao[], f: number, dur: number, seed: number): Layout => {
  const e = estadoDona(v.estado, over, f);
  const dona = donaPos(e.estado, e.fala, e.foco, e.dy, e.sy);
  const base: Foco = {x: 960, y: 540, z: 1};
  const ev: EventoFoco[] = [];
  for (const o of over) {
    if (o.tipo === 'dona' || o.tipo === 'radio' || ((o.tipo === 'fala' || o.tipo === 'pensa') && o.ia === DONA)) {
      ev.push({at: o.at, dur: o.dur, alvo: {x: VAGA_DONA.x - 60, y: 560, z: 1.16}});
    }
  }
  const foco = focoEm(base, montaChaves(ev, base), f);
  const cam = camFinal(foco, f, dur, seed, {extraZ: zNarra(over, f)});
  const cab = naTela(cam, cabecaMundo(dona));
  return {cam, atores: [dona], anc: {[DONA]: cab, _dona: cab}, grade: null, dona};
};

export const CasaView: React.FC<{v: VisualCasa; lay: Layout; over: OverPorao[]; f: number}> = ({v, lay, over, f}) => {
  const bilhete = !!v.jogandoBilhete || over.some((o) => o.tipo === 'efeito' && o.nome === 'bilhete' && f >= o.at && f < o.at + Math.max(o.dur, 40));
  const furia = !!v.enfurecida || donaGritando(over, f);
  const radio = !!v.radioAtivo || radioAtivoEm(over, f);
  const pc = {frame: f, radioAtivo: radio, enfurecida: furia, trancadas: v.trancadas ?? [], apagadas: v.apagadas ?? [], jogandoBilhete: bilhete};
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

export const layoutRadio = (v: VisualRadio, over: OverPorao[], f: number, dur: number, seed: number): Layout => {
  const sala = salaOu(v.sala);
  const cfg = SALA_CFG[sala];
  const espia = v.espia ?? ESPIA_PADRAO;
  const outros = (Array.isArray(v.atores) ? v.atores : []).filter((a) => a && a.id !== espia).slice(0, 4);
  const xEsp = cfg.vagas[1];
  const falandoRadio = radioAtivoEm(over, f);
  const rE = reacao(espia, over, f, 0);
  const baseEsp = estadoBase(espia, undefined, over, f);
  const atores: AtorPos[] = [
    {
      id: espia, x: xEsp, chao: CHAO_CLOSE, altura: ALTURA_CLOSE, estado: falandoRadio && baseEsp === 'normal' ? 'cochichando' : baseEsp, fala: falandoRadio, olhar: 1,
      mascara: null, nome: nomeIA(espia), disfarce: null, cor: corIA(espia), dy: rE.dy, sx: rE.sx, sy: rE.sy, visivel: true, semente: 3, foco: falandoRadio,
    },
    ...outros.map((a, i): AtorPos => {
      const r = reacao(a.id, over, f, i + 1);
      return {
        id: a.id, x: cfg.vagas[3 + (i % 3)] + (i >= 3 ? 90 : 0), chao: CHAO_CLOSE, altura: ALTURA_CLOSE, estado: estadoBase(a.id, a.estado, over, f), fala: false, olhar: 1,
        mascara: a.mascara ? visualIA(a.mascara) : null, nome: a.nome ?? nomeIA(a.mascara ?? a.id), disfarce: a.mascara ? nomeIA(a.id) : null, cor: corIA(a.mascara ?? a.id),
        dy: r.dy, sx: r.sx, sy: r.sy, visivel: true, semente: 11 + i * 5, foco: false, escuro: 0.55,
      };
    }),
  ];
  const prog01 = f / Math.max(1, dur);
  const camE = camFinal({x: xEsp + 40, y: 520, z: 1.26}, f, dur, seed, {cx: 430, cy: 560, deriva: 0.06});
  const e = estadoDona(undefined, over, f);
  const dona = donaPos(e.estado === 'normal' ? 'desconfiada' : e.estado, e.fala, true, e.dy, e.sy);
  const camD = camFinal({x: VAGA_DONA.x - 40, y: 600, z: 1.24 + 0.02 * prog01}, f, dur, seed + 3, {cx: 1460, cy: 560, deriva: 0.06});
  const cabE = naTela(camE, cabecaMundo(atores[0]));
  const radioE = naTela(camE, {x: xEsp + 95, y: CHAO_CLOSE - ALTURA_CLOSE * 0.62});
  const cabD = naTela(camD, cabecaMundo(dona));
  return {cam: camE, cam2: camD, atores, dona, anc: {[espia]: cabE, _radio: radioE, [DONA]: cabD, _dona: cabD}, grade: null};
};

export const RadioView: React.FC<{v: VisualRadio; lay: Layout; over: OverPorao[]; f: number}> = ({v, lay, over, f}) => {
  const sala = salaOu(v.sala);
  const espia = lay.atores[0];
  const ef = {};
  const radioMao = (
    <div style={{position: 'absolute', left: espia.x + 40, top: CHAO_CLOSE - ALTURA_CLOSE * 0.74 + espia.dy, transform: 'rotate(14deg)'}}>
      <RadioPortatil frame={f} tam={92} ativo={radioAtivoEm(over, f)} />
    </div>
  );
  const ondaAtiva = radioAtivoEm(over, f) || over.every((o) => o.tipo !== 'radio');
  const a = lay.anc._radio;
  const b = lay.anc._dona;
  const ang = a && b ? Math.atan2(b.y - a.y, b.x - a.x) : 0;
  const dist = a && b ? Math.hypot(b.x - a.x, b.y - a.y) : 0;
  const clipE = `polygon(0 0, ${DIAG.topo}px 0, ${DIAG.base}px 1080px, 0 1080px)`;
  const clipD = `polygon(${DIAG.topo}px 0, 1920px 0, 1920px 1080px, ${DIAG.base}px 1080px)`;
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
            <FundoCasa frame={f} radioAtivo jogandoBilhete={false} />
            {lay.dona ? <Ator a={lay.dona} frame={f} dona /> : null}
            <FrenteCasa frame={f} radioAtivo />
          </Mundo>
        ) : null}
      </div>
      {/* divisória diagonal com brilho */}
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}>
        <line x1={DIAG.topo} y1={-10} x2={DIAG.base} y2={1090} stroke={TINTA} strokeWidth={22} />
        <line x1={DIAG.topo} y1={-10} x2={DIAG.base} y2={1090} stroke="#ffb347" strokeWidth={6} opacity={0.7 + 0.3 * Math.sin(f / 5)} />
        {/* ondas de rádio indo da espiã até a dona */}
        {a && b && ondaAtiva
          ? Array.from({length: 6}).map((_, i) => {
              const t = ((f + i * 9) % 54) / 54;
              const x = a.x + Math.cos(ang) * dist * t;
              const y = a.y + Math.sin(ang) * dist * t;
              const r = 26 + 40 * Math.sin(Math.PI * t);
              const op = Math.sin(Math.PI * t);
              return (
                <g key={i} transform={`translate(${x} ${y}) rotate(${(ang * 180) / Math.PI})`} opacity={op}>
                  <path d={`M${-r * 0.3} ${-r} Q${r * 0.55} 0 ${-r * 0.3} ${r}`} stroke={TINTA} strokeWidth={14} fill="none" strokeLinecap="round" />
                  <path d={`M${-r * 0.3} ${-r} Q${r * 0.55} 0 ${-r * 0.3} ${r}`} stroke="#ffcf5a" strokeWidth={7} fill="none" strokeLinecap="round" />
                </g>
              );
            })
          : null}
      </svg>
      <div style={{position: 'absolute', left: 40, bottom: 40}}>
        <Placa texto={`ESPIÃ · ${nomeIA(espia.id)}`} cor={corIA(espia.id)} sub={NOME_SALA[sala]} />
      </div>
      <div style={{position: 'absolute', right: 40, bottom: 40}}>
        <Placa texto="A DONA · Sonnet" cor={corIA(DONA)} sub="LÁ EM CIMA" />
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
const SLOTS_AREA: Record<number, number[]> = {0: [], 1: [0], 2: [-70, 70], 3: [-100, 0, 100], 4: [-120, -40, 40, 120], 5: [-130, -65, 0, 65, 130], 6: [-140, -84, -28, 28, 84, 140]};
const CANDIDATOS = [0, -90, 90, -130, 130, -45, 45];
type Trecho = {t0: number; t1: number; x0: number; x1: number; some: boolean};
const ehArea = (a: unknown): a is Area => typeof a === 'string' && (AREAS as readonly string[]).includes(a);
const XDONA_CORTE = 1200;

export const layoutCorte = (v: VisualCorte, over: OverPorao[], f: number, dur: number, seed: number): Layout => {
  const pos = v.posicoes ?? {};
  const ids = Object.keys(pos).filter((id) => id !== DONA);
  const andas = over.filter((o): o is OverAnda => o.tipo === 'anda').sort((a, b) => a.at - b.at);
  for (const o of andas) if (!ids.includes(o.ia) && o.ia !== DONA) ids.push(o.ia);
  // vagas iniciais (cada um fica na sua vaga; quem chega pega a vaga mais livre, ninguém é empurrado)
  const usado: Record<string, number[]> = {};
  const ini: Record<string, {x: number; visivel: boolean}> = {};
  const atual: Record<string, {area: string; dx: number; x: number; visivel: boolean}> = {};
  for (const a of AREAS) {
    const nela = ids.filter((id) => pos[id] === a);
    const sl = SLOTS_AREA[Math.min(6, nela.length)] ?? [];
    nela.forEach((id, i) => {
      const dx = sl[i] ?? 0;
      ini[id] = {x: centroArea(a) + dx, visivel: true};
      atual[id] = {area: a, dx, x: centroArea(a) + dx, visivel: true};
      (usado[a] = usado[a] ?? []).push(dx);
    });
  }
  for (const id of ids) {
    if (!ini[id]) {
      ini[id] = {x: -140, visivel: false};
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
    (trechos[o.ia] = trechos[o.ia] ?? []).push({t0: o.at, t1: o.at + T, x0, x1, some});
    atual[o.ia] = {area: o.area, dx, x: x1, visivel: !some};
  }
  const mortos = new Set(v.mortos ?? []);
  const masc = v.mascaras ?? {};
  const fa = falaAtiva(over, f);
  const atores: AtorPos[] = ids.map((id, i) => {
    let x = ini[id].x;
    let visivel = ini[id].visivel;
    let dy = 0;
    let olhar = olharOcioso(f, i);
    const tr = trechos[id] ?? [];
    for (const t of tr) {
      if (f < t.t0) break;
      if (f >= t.t1) {
        x = t.x1;
        visivel = !t.some;
        continue;
      }
      const p = (f - t.t0) / (t.t1 - t.t0);
      x = lerp(t.x0, t.x1, suave(p) * 0.3 + p * 0.7);
      visivel = true;
      olhar = Math.sign(t.x1 - t.x0);
      dy = -Math.abs(Math.sin(p * Math.PI * Math.max(2, (t.t1 - t.t0) / 7))) * 8;
      break;
    }
    const r = reacao(id, over, f, i);
    const base = mortos.has(id) ? 'morta' : estadoBase(id, undefined, over, f);
    const ehF = !!fa && fa.ia === id;
    let estado: Estado = base;
    if (ehF && fa && base === 'normal') estado = fa.tipo === 'fala' ? 'falando' : 'pensando';
    else if (r.susto && base === 'normal') estado = 'susto';
    const vm = masc[id];
    return {
      id, x, chao: CHAO, altura: 300, estado, fala: ehF && fa?.tipo === 'fala', olhar, mascara: vm ? visualIA(vm) : null,
      nome: vm ? nomeIA(vm) : nomeIA(id), disfarce: vm ? nomeIA(id) : null, cor: corIA(vm ?? id),
      dy: dy + r.dy * 0.6, sx: r.sx, sy: r.sy, visivel, semente: i * 7 + 3, foco: ehF,
    };
  });
  const e = estadoDona(undefined, over, f);
  const dona = donaPos(e.estado, e.fala, e.foco, 0, e.sy, XDONA_CORTE, 252, 200);
  dona.nome = 'A DONA';
  const base: Foco = ehArea(v.destaque) ? {x: centroArea(v.destaque), y: 640, z: 1.32} : {x: 960, y: 540, z: 1};
  const ev: EventoFoco[] = [];
  for (const o of over) {
    if ((o.tipo === 'fala' || o.tipo === 'pensa') && o.ia !== DONA) {
      const a = atores.find((q) => q.id === o.ia);
      if (a) ev.push({at: o.at, dur: o.dur, alvo: {x: a.x, y: 800, z: 1.5}});
    }
    if (o.tipo === 'dona' || o.tipo === 'radio' || ((o.tipo === 'fala' || o.tipo === 'pensa') && o.ia === DONA)) ev.push({at: o.at, dur: o.dur, alvo: {x: XDONA_CORTE, y: 200, z: 1.5}});
  }
  const foco = focoEm(base, montaChaves(ev, base), f);
  const cam = camFinal(foco, f, dur, seed, {extraZ: zNarra(over, f)});
  const anc: Record<string, Pt> = {};
  atores.forEach((a) => {
    if (a.visivel) anc[a.id] = naTela(cam, cabecaMundo(a));
  });
  anc[DONA] = naTela(cam, cabecaMundo(dona));
  anc._dona = anc[DONA];
  return {cam, atores, anc, grade: naTela(cam, {x: XDONA_CORTE - 300, y: 270}), dona};
};

export const CorteView: React.FC<{v: VisualCorte; lay: Layout; over: OverPorao[]; f: number}> = ({v, lay, over, f}) => {
  const areas = (l?: string[]) => (l ?? []).filter(ehArea);
  const trancadas = [...areas(v.trancadas)];
  const apagadas = [...areas(v.apagadas)];
  const portaAberta = !!v.portaAberta || over.some((o) => o.tipo === 'efeito' && o.nome === 'porta_abre' && f >= o.at + 10);
  const destaque = ehArea(v.destaque) ? v.destaque : null;
  return (
    <Mundo cam={lay.cam}>
      <CenarioPorao frame={f} apagadas={apagadas} trancadas={trancadas} inundadas={areas(v.inundadas)} portaAberta={portaAberta} destaque={destaque} />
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
      dy: r.dy + pulo, sx: r.sx, sy: r.sy, visivel: true, semente: 3 + i * 9, foco: ehF,
    };
  });
  const base: Foco = {x: 940, y: 540, z: 1};
  const ev: EventoFoco[] = [{at: 12, dur: Math.max(10, tr - 20), alvo: {x: 1050, y: 520, z: 1.1}}, {at: tr - 4, dur: dur - tr, alvo: {x: 1120, y: 500, z: 1.18}}];
  for (const o of over) if ((o.tipo === 'fala' || o.tipo === 'pensa') && ids.includes(o.ia)) ev.push({at: o.at, dur: o.dur, alvo: {x: xs[ids.indexOf(o.ia)], y: 480, z: 1.14}});
  const foco = focoEm(base, montaChaves(ev, base), f);
  const cam = camFinal(foco, f, dur, seed, {extraZ: zNarra(over, f)});
  const anc: Record<string, Pt> = {};
  atores.forEach((a) => (anc[a.id] = naTela(cam, cabecaMundo(a))));
  return {cam, atores, anc, grade: naTela(cam, SALA_CFG[salaOu(v.sala, 'escada')].grade)};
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
  const n = Math.floor(f / 10) % 4;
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

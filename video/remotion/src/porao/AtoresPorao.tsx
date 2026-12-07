// Peças comuns da composição do "Porão": câmera fluida, atores (com passinhos, pulinhos e etiqueta),
// óculos escuros da dona cega, rosto recortado (HUD/placar), silhueta, rádio portátil, broche da líder.
import React from 'react';
import {Pessoa, Estado, Visual} from './Pessoa';
import {TRACO} from './estilo';
import {clamp, corIA, FONTE, FONTE_T, lerp, OverPorao, Pt, suave, TINTA, visualIA} from './tiposPorao';

const PROP = 220 / 400;

// ================= CÂMERA =================
export type Cam = {s: number; tx: number; ty: number};
export type Foco = {x: number; y: number; z: number};
export type ChaveCam = {t0: number; t1: number; alvo: Foco; volta?: boolean};
export type EventoFoco = {at: number; dur: number; alvo: Foco; T?: number}; // T: quadros do deslize (padrão: `desliza`)

export const mixFoco = (a: Foco, b: Foco, t: number): Foco => ({x: lerp(a.x, b.x, t), y: lerp(a.y, b.y, t), z: lerp(a.z, b.z, t)});

// Chaves de câmera: desliza até o foco (`desliza` quadros, easing, começando `antes` quadros antes do evento)
// e volta ao plano geral (chave com `volta`) se houver folga até o próximo evento.
export const montaChaves = (eventos: EventoFoco[], base: Foco, desliza = 18, antes = 8, folga = 26): ChaveCam[] => {
  const ev = [...eventos].sort((a, b) => a.at - b.at);
  const chaves: ChaveCam[] = [];
  let livre = -1e9;
  ev.forEach((e, i) => {
    const t0 = Math.max(e.at - antes, livre);
    const t1 = t0 + (e.T ?? desliza);
    chaves.push({t0, t1, alvo: e.alvo});
    livre = t1;
    const fim = e.at + e.dur;
    const prox = ev[i + 1];
    if (!prox || prox.at > fim + folga) {
      const r0 = Math.max(fim, livre);
      chaves.push({t0: r0, t1: r0 + 26, alvo: base, volta: true});
      livre = r0 + 26;
    }
  });
  return chaves;
};

export const focoEm = (base: Foco, chaves: ChaveCam[], f: number): Foco => focoVivo(() => base, chaves, f);

// Igual a focoEm, mas o plano geral é vivo (função do quadro): a câmera passeia quando não há foco.
export const focoVivo = (base: (fr: number) => Foco, chaves: ChaveCam[], f: number): Foco => {
  let cur = base(f);
  for (const k of chaves) {
    if (f <= k.t0) break;
    const alvo = k.volta ? base(f) : k.alvo;
    if (f >= k.t1) {
      cur = alvo;
      continue;
    }
    return mixFoco(cur, alvo, suave((f - k.t0) / (k.t1 - k.t0)));
  }
  return cur;
};

// Planos de câmera: cada plano começa em `t` e voa (`T` quadros, easing) da posição em que a câmera estava até o
// seu alvo (que pode andar junto com alguém). Em voo longo, a câmera abre um pouco no meio (sensação de viagem).
export type Plano = {t: number; T: number; alvo: (fr: number) => Foco};
export const focoPlanos = (planos: Plano[], f: number, inicial: Foco, abre = 1800): Foco => {
  let pos = inicial;
  for (let i = 0; i < planos.length; i++) {
    const pl = planos[i];
    if (pl.t > f) break;
    const prox = planos[i + 1];
    const fr = prox && prox.t <= f ? prox.t : f;
    // voo longo ganha mais quadros (velocidade de pico na tela limitada), sempre decidido no início do plano
    const to0 = pl.alvo(pl.t);
    const tela = (Math.abs(to0.x - pos.x) + Math.abs(to0.y - pos.y)) * ((pos.z + to0.z) / 2) * 0.75;
    const T = clamp(tela / 38, pl.T, 54);
    const e = suave((fr - pl.t) / Math.max(1, T));
    const to = pl.alvo(fr);
    const dist = Math.abs(to.x - pos.x) + Math.abs(to.y - pos.y);
    const dip = clamp(dist / abre, 0, 0.32) * Math.sin(Math.PI * e);
    pos = {x: lerp(pos.x, to.x, e), y: lerp(pos.y, to.y, e), z: Math.max(1, lerp(pos.z, to.z, e) * (1 - dip))};
  }
  return pos;
};

// pulso rápido 0 -> 1 -> 0 (sobe em `sobe` quadros, volta em `desce`)
export const pulso = (d: number, sobe: number, desce: number) => {
  if (d < 0) return 0;
  if (d < sobe) return suave(d / Math.max(1, sobe));
  if (d < sobe + desce) return 1 - suave((d - sobe) / Math.max(1, desce));
  return 0;
};

// empurrão suave enquanto o narrador fala (itens 'narra')
export const zNarra = (over: OverPorao[], f: number) => {
  let z = 0;
  for (const o of over) {
    if (o.tipo !== 'narra') continue;
    const d = f - o.at;
    if (d < 0 || d > o.dur) continue;
    z = Math.max(z, Math.min(1, d / 30, (o.dur - d) / 30));
  }
  return 1 + 0.025 * suave(z);
};

// "kick" de câmera: cada selo/número/efeito dá +4% de zoom (força ajustável) que volta em ~8 quadros
export const zKick = (over: OverPorao[], f: number, forca = 0.04) => {
  let k = 0;
  for (const o of over) if (o.tipo === 'selo' || o.tipo === 'numero' || o.tipo === 'efeito') k = Math.max(k, pulso(f - o.at, 2, 8));
  return 1 + forca * k;
};

// "punch-in" leve quando entra uma fala/pensamento/rádio/grito
export const zPunch = (over: OverPorao[], f: number, forca = 0.035) => {
  let k = 0;
  for (const o of over) if (o.tipo === 'fala' || o.tipo === 'pensa' || o.tipo === 'radio' || o.tipo === 'dona') k = Math.max(k, pulso(f - o.at - 4, 4, 12));
  return 1 + forca * k;
};

// zoom extra somado de narração + kicks (+ punch-in nas falas)
export const zExtra = (over: OverPorao[], f: number, punch = 0.035) => zNarra(over, f) * zKick(over, f) * (punch > 0 ? zPunch(over, f, punch) : 1);

// Câmera final: deriva lenta (+8% ao longo da cena), passeio e foco (z) num ponto do mundo 1920x1080.
// `passeio` (px de tela): passeio lateral de ~2x esse valor ao longo da cena + balanço; `respira`: zoom que respira (fração).
// Caixa no mundo que tem de ficar inteira dentro da margem segura da tela (cabeça + rótulo de quem fala, etc.)
export type CaixaMundo = {x0: number; y0: number; x1: number; y1: number; peso?: number}; // peso 0..1: entra aos poucos
export const MARGEM_CAM = 60;

export const camFinal = (
  foco: Foco, f: number, dur: number, seed: number,
  opt: {zMin?: number; deriva?: number; cx?: number; cy?: number; extraZ?: number; passeio?: number; respira?: number; seguro?: CaixaMundo[]; tela?: {x0: number; x1: number}} = {},
): Cam => {
  const zMin = opt.zMin ?? 1.04;
  const deriva = opt.deriva ?? 0.08;
  const p = clamp(f / Math.max(1, dur), 0, 1);
  const resp = 1 + (opt.respira ?? 0) * Math.sin(f / 43 + seed * 1.3);
  let s = Math.max(1, (zMin + deriva * p) * Math.max(1, foco.z) * (opt.extraZ ?? 1) * resp);
  // zoom/kick/deriva limitados: a caixa segura sempre cabe na tela (com margem)
  const X0 = opt.tela?.x0 ?? 0;
  const X1 = opt.tela?.x1 ?? 1920;
  const M = MARGEM_CAM;
  for (const b of opt.seguro ?? []) {
    const sx = (X1 - X0 - 2 * M) / Math.max(1, b.x1 - b.x0);
    const sy = (1080 - 2 * M) / Math.max(1, b.y1 - b.y0);
    s = Math.max(1, lerp(s, Math.min(s, sx, sy), clamp(b.peso ?? 1, 0, 1)));
  }
  const cx = opt.cx ?? 960;
  const cy = opt.cy ?? 540;
  const A = opt.passeio ?? 0;
  let wx: number;
  let wy: number;
  let Wx: number;
  let Wy: number;
  if (A > 0) {
    const dir = Math.sin(seed * 3.7 + 1) >= 0 ? 1 : -1;
    wx = dir * A * (2 * p - 1) + Math.sin(f / 53 + seed * 1.7) * A * 0.3;
    wy = Math.cos(f / 67 + seed * 2.3) * A * 0.25;
    Wx = A * 1.3;
    Wy = A * 0.25;
  } else {
    wx = Math.sin(f / 71 + seed * 1.7) * 12.6;
    wy = Math.cos(f / 89 + seed * 2.3) * 9;
    Wx = 14;
    Wy = 10;
  }
  // a borda do mundo nunca aparece: o passeio encolhe se faltar folga
  const mx = Math.max(0, Math.min(Wx, (s * 1920 - 1920) / 2 - 1));
  const my = Math.max(0, Math.min(Wy, (s * 1080 - 1080) / 2 - 1));
  let tx = clamp(cx - s * foco.x, 1920 - s * 1920 + mx, -mx);
  let ty = clamp(cy - s * foco.y, 1080 - s * 1080 + my, -my);
  tx += wx * (mx / Wx);
  ty += wy * (my / Wy);
  // empurra a câmera para a caixa segura caber na margem (sem nunca mostrar fora do mundo)
  for (const b of opt.seguro ?? []) {
    const w = clamp(b.peso ?? 1, 0, 1);
    const l = s * b.x0 + tx;
    const r = s * b.x1 + tx;
    const t = s * b.y0 + ty;
    const u = s * b.y1 + ty;
    if (l < X0 + M) tx += (X0 + M - l) * w;
    else if (r > X1 - M) tx -= (r - (X1 - M)) * w;
    if (t < M) ty += (M - t) * w;
    else if (u > 1080 - M) ty -= (u - (1080 - M)) * w;
  }
  tx = clamp(tx, 1920 - s * 1920, 0);
  ty = clamp(ty, 1080 - s * 1080, 0);
  return {s, tx, ty};
};

export const naTela = (c: Cam, p: Pt): Pt => ({x: c.s * p.x + c.tx, y: c.s * p.y + c.ty});

export const Mundo: React.FC<{cam: Cam; children: React.ReactNode; tremor?: Pt}> = ({cam, children, tremor}) => (
  <div
    style={{
      position: 'absolute', left: 0, top: 0, width: 1920, height: 1080, transformOrigin: '0 0',
      transform: `translate(${cam.tx + (tremor?.x ?? 0)}px, ${cam.ty + (tremor?.y ?? 0)}px) scale(${cam.s})`,
    }}
  >
    {children}
  </div>
);

// ================= ATORES =================
export type AtorPos = {
  id: string;
  x: number;
  chao: number;
  altura: number;
  estado: Estado;
  fala: boolean;
  olhar: number;
  mascara: Visual | null;
  nome: string;
  disfarce: string | null; // nome real quando está com máscara
  cor?: string; // cor da etiqueta (da vítima, se disfarçada)
  dy: number;
  sx: number;
  sy: number;
  visivel: boolean;
  semente: number;
  foco: boolean; // está falando/pensando agora
  sentada?: boolean;
  etiqueta?: boolean;
  escuro?: number; // 0..1 (personagem na penumbra)
  dx?: number; // tremidinha / empurrão lateral (px)
  rot?: number; // inclinação (graus), pivô nos pés (balanço da cadeira, corpo inclinado para quem fala)
  gesto?: boolean; // gesticula com os braços sem mexer a boca
  etiquetaDy?: number; // desloca a etiqueta (fileiras alternadas quando o cômodo está cheio)
};

// ponto para onde aponta o rabinho do balão (testa), no mundo
export const cabecaMundo = (a: AtorPos): Pt => ({x: a.x + (a.sentada ? 6 : 0) * (a.altura / 400), y: a.chao + a.dy - a.altura * (a.sentada ? 0.78 : 0.84)});

// óculos escuros da dona cega: replica as transformações da cabeça da Pessoa
export const OculosDona: React.FC<{frame: number; semente: number; estado: Estado; sentada: boolean; fala: boolean; brilho?: number}> = ({frame, semente, estado, sentada, fala, brilho = 0}) => {
  const t = frame + semente * 13;
  const falando = estado === 'falando' || fala;
  const resp = Math.sin(t / 16) * 1.6;
  const tremor = estado === 'susto' ? Math.sin(frame * 2.7 + semente) * 1.5 : 0;
  const b0 = Math.sin(t / 31) * 1.2;
  const inclina = (() => {
    switch (estado) {
      case 'pensando': return -6 + b0;
      case 'desconfiada': return 4 + b0 * 0.3;
      case 'cochichando': return 8 + b0 * 0.3;
      case 'chorando': return -4 + Math.sin(t / 3) * 0.8;
      case 'susto': return tremor;
      case 'brava': return 2;
      case 'apontando': return 3;
      case 'morta': return 0;
      default: return b0 + (falando ? Math.sin(t / 5.5) * 1.4 : 0);
    }
  })();
  const rot = sentada ? Math.sin(t / 22) * 3.2 : Math.sin(t / 40) * 0.7;
  const dy = (sentada ? 22 : 0) - resp * 0.8;
  const headT = `translate(${tremor * 0.5} ${-Math.abs(resp) * 0.5 + (falando ? Math.abs(Math.sin(t / 2.1)) * 1.2 : 0)}) rotate(${inclina} 110 172)`;
  const gl = ((frame % 70) / 70) * 60 - 20;
  return (
    <g transform={`rotate(${rot} 110 392)`}>
      <g transform={`translate(0 ${dy})`}>
        <g transform={headT}>
          <path d="M66 108 L44 102 M154 108 L176 102" stroke="#111" strokeWidth={5} strokeLinecap="round" />
          <path d="M84 112 Q110 102 136 112" stroke="#111" strokeWidth={5} fill="none" strokeLinecap="round" />
          <ellipse cx={86} cy={116} rx={23} ry={18} fill="#14100e" stroke={TRACO} strokeWidth={4} />
          <ellipse cx={134} cy={116} rx={23} ry={18} fill="#14100e" stroke={TRACO} strokeWidth={4} />
          <path d={`M${72 + gl * 0.3} 108 l10 -4`} stroke="#ffffff" strokeWidth={4} strokeLinecap="round" opacity={0.55} />
          <path d={`M${120 + gl * 0.3} 108 l10 -4`} stroke="#ffffff" strokeWidth={4} strokeLinecap="round" opacity={0.55} />
          {brilho > 0 ? (
            <g opacity={brilho}>
              <path d="M150 96 l6 -16 l6 16 l16 6 l-16 6 l-6 16 l-6 -16 l-16 -6 Z" fill="#fff6c8" stroke={TRACO} strokeWidth={2} />
            </g>
          ) : null}
        </g>
      </g>
    </g>
  );
};

export const Etiqueta: React.FC<{nome: string; cor: string; disfarce?: string | null; pequena?: boolean}> = ({nome, cor, disfarce, pequena}) => (
  <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 2}}>
    <div
      style={{
        background: '#f5e6c8', border: `${pequena ? 3 : 5}px solid ${cor}`, outline: `${pequena ? 2 : 3}px solid ${TINTA}`, borderRadius: 10,
        padding: pequena ? '0px 10px' : '1px 13px', fontFamily: FONTE, fontWeight: 800, fontSize: pequena ? 23 : 35, lineHeight: 1.2, color: '#2a1a0e',
        whiteSpace: 'nowrap', boxShadow: '0 5px 0 rgba(0,0,0,0.45)',
      }}
    >
      {nome}
    </div>
    {disfarce ? (
      <div style={{background: '#b91c1c', color: '#fff', fontFamily: FONTE, fontWeight: 800, fontSize: pequena ? 17 : 23, padding: '1px 10px', borderRadius: 8, border: `2px solid ${TINTA}`, whiteSpace: 'nowrap'}}>
        na verdade: {disfarce}
      </div>
    ) : null}
  </div>
);

export const Ator: React.FC<{a: AtorPos; frame: number; dona?: boolean; silhueta?: boolean; extraAtras?: React.ReactNode; extraFrente?: React.ReactNode}> = ({a, frame, dona, silhueta, extraAtras, extraFrente}) => {
  if (!a.visivel) return null;
  const w = a.altura * PROP;
  const v = visualIA(a.id);
  const cor = corIA(a.id);
  return (
    <div style={{position: 'absolute', left: a.x - w / 2, top: a.chao - a.altura, width: w, height: a.altura}}>
      {/* aro de luz no chão de quem fala */}
      {a.foco && !silhueta ? (
        <div
          style={{
            position: 'absolute', left: w * 0.5 - w * 0.62, top: a.altura - a.altura * 0.05, width: w * 1.24, height: a.altura * 0.09, borderRadius: '50%',
            background: `radial-gradient(ellipse at center, ${cor}cc 0%, ${cor}55 45%, transparent 72%)`,
          }}
        />
      ) : null}
      <div
        style={{
          position: 'absolute', inset: 0, transformOrigin: '50% 100%',
          transform: `translate(${a.dx ?? 0}px, ${a.dy}px) rotate(${a.rot ?? 0}deg) scale(${a.sx}, ${a.sy})`,
          filter: silhueta ? 'brightness(0)' : a.escuro ? `brightness(${1 - 0.6 * a.escuro})` : undefined,
        }}
      >
        {extraAtras}
        <Pessoa v={v} estado={a.estado} frame={frame} semente={a.semente} altura={a.altura} olhar={a.olhar} mascara={a.mascara} fala={a.fala} sentada={a.sentada} gesto={a.gesto} />
        {dona ? (
          <svg width={w} height={a.altura} viewBox="0 0 220 400" style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
            <OculosDona frame={frame} semente={a.semente} estado={a.estado} sentada={!!a.sentada} fala={a.fala} />
          </svg>
        ) : null}
        {extraFrente}
      </div>
      {a.etiqueta !== false && a.estado !== 'morta' && !silhueta ? (
        <div style={{position: 'absolute', left: w / 2 + (a.dx ?? 0), top: a.dy - (a.altura > 400 ? 70 : 46) + (a.etiquetaDy ?? 0), transform: 'translateX(-50%)'}}>
          <Etiqueta nome={a.nome} cor={a.cor ?? cor} disfarce={a.disfarce} pequena={a.altura < 400} />
        </div>
      ) : null}
    </div>
  );
};

// Rosto recortado (cabeça da Pessoa num círculo) — HUD, eleição, placar
export const Rosto: React.FC<{id: string; tam: number; estado?: Estado; frame?: number; borda?: string; fundo?: string; mascara?: Visual | null}> = React.memo(
  ({id, tam, estado = 'normal', frame = 0, borda, fundo = '#3b2414', mascara = null}) => {
    const k = (tam * 0.88) / 150;
    const cor = borda ?? corIA(id);
    return (
      <div
        style={{
          width: tam, height: tam, borderRadius: '50%', overflow: 'hidden', position: 'relative', background: fundo,
          border: `${Math.max(2, tam * 0.06)}px solid ${cor}`, boxShadow: `0 0 0 ${Math.max(1.5, tam * 0.03)}px ${TINTA}`, boxSizing: 'border-box',
        }}
      >
        <div style={{position: 'absolute', left: -35 * k, top: -38 * k}}>
          <Pessoa v={visualIA(id)} estado={estado} frame={frame} altura={400 * k} mascara={mascara} />
          {id === 'sonnet' ? (
            <svg width={220 * k} height={400 * k} viewBox="0 0 220 400" style={{position: 'absolute', left: 0, top: 0}}>
              <OculosDona frame={frame} semente={0} estado={estado} sentada={false} fala={false} />
            </svg>
          ) : null}
        </div>
      </div>
    );
  },
);

// Rádio portátil (walkie-talkie) desenhado
export const RadioPortatil: React.FC<{frame: number; tam?: number; ativo?: boolean}> = ({frame, tam = 90, ativo = true}) => {
  const luz = ativo ? (Math.sin(frame / 3) > 0 ? 1 : 0.35) : 0.25;
  return (
    <svg width={tam} height={tam * 1.6} viewBox="0 0 100 160" style={{overflow: 'visible', display: 'block'}}>
      <path d="M70 40 L76 2" stroke={TRACO} strokeWidth={7} strokeLinecap="round" />
      <path d="M70 40 L76 2" stroke="#4b4f58" strokeWidth={3.5} strokeLinecap="round" />
      <circle cx={76} cy={2} r={5} fill="#ef4444" stroke={TRACO} strokeWidth={2.5} opacity={0.6 + 0.4 * luz} />
      <rect x={14} y={36} width={72} height={118} rx={14} fill="#3f4a3a" stroke={TRACO} strokeWidth={5} />
      <rect x={20} y={42} width={30} height={106} rx={10} fill="#56634f" />
      <rect x={24} y={50} width={52} height={26} rx={5} fill={ativo ? '#ffcf5a' : '#6b6340'} stroke={TRACO} strokeWidth={3} opacity={ativo ? 0.75 + 0.25 * luz : 1} />
      {[0, 1, 2, 3, 4].map((i) => (
        <line key={i} x1={28} y1={90 + i * 11} x2={72} y2={90 + i * 11} stroke={TRACO} strokeWidth={4} strokeLinecap="round" />
      ))}
      <circle cx={70} cy={44} r={5} fill="#c99a3b" stroke={TRACO} strokeWidth={2} />
    </svg>
  );
};

// Broche da líder (estrela dourada com fita)
export const Broche: React.FC<{tam?: number; frame?: number}> = ({tam = 40, frame = 0}) => {
  const b = 0.5 + 0.5 * Math.sin(frame / 6);
  const pts = Array.from({length: 10}, (_, i) => {
    const r = i % 2 ? 9 : 20;
    const a = (i / 10) * Math.PI * 2 - Math.PI / 2;
    return `${25 + r * Math.cos(a)},${24 + r * Math.sin(a)}`;
  }).join(' ');
  return (
    <svg width={tam} height={tam * 1.3} viewBox="0 0 50 65" style={{overflow: 'visible', display: 'block'}}>
      <path d="M14 34 L8 62 L20 55 L26 64 L30 36 Z" fill="#b91c1c" stroke={TRACO} strokeWidth={3} strokeLinejoin="round" />
      <path d="M36 34 L44 60 L32 54 L26 64 L22 36 Z" fill="#dc2626" stroke={TRACO} strokeWidth={3} strokeLinejoin="round" />
      <circle cx={25} cy={24} r={22} fill="#f5c542" stroke={TRACO} strokeWidth={3.5} />
      <polygon points={pts} fill="#fff1b0" stroke="#a16207" strokeWidth={2} />
      <path d="M14 14 q6 -6 12 -6" stroke="#fff" strokeWidth={3} fill="none" opacity={0.5 + 0.5 * b} strokeLinecap="round" />
    </svg>
  );
};

// Coroa (para quem vence a eleição e no placar)
export const Coroa: React.FC<{tam?: number; frame?: number}> = ({tam = 120, frame = 0}) => {
  const b = 0.5 + 0.5 * Math.sin(frame / 5);
  return (
    <svg width={tam} height={tam * 0.75} viewBox="0 0 120 90" style={{overflow: 'visible', display: 'block'}}>
      <path d="M10 78 L4 22 L34 48 L60 6 L86 48 L116 22 L110 78 Z" fill="#f5c542" stroke={TRACO} strokeWidth={6} strokeLinejoin="round" />
      <path d="M16 70 L12 36 L34 56 L60 18 L86 56 L108 36 L104 70 Z" fill="#ffe27a" opacity={0.6} />
      <rect x={8} y={68} width={104} height={16} rx={5} fill="#d4a017" stroke={TRACO} strokeWidth={5} />
      {[28, 60, 92].map((x, i) => (
        <circle key={i} cx={x} cy={76} r={5} fill={i === 1 ? '#ef4444' : '#3b82f6'} stroke={TRACO} strokeWidth={2.5} />
      ))}
      <path d="M52 20 l8 -10 l8 10" stroke="#fff" strokeWidth={3} fill="none" opacity={b} strokeLinecap="round" />
    </svg>
  );
};

// Lupa desenhada
export const Lupa: React.FC<{tam?: number; rot?: number}> = ({tam = 160, rot = 0}) => (
  <svg width={tam} height={tam} viewBox="0 0 160 160" style={{overflow: 'visible', display: 'block', transform: `rotate(${rot}deg)`}}>
    <path d="M98 98 L148 148" stroke={TRACO} strokeWidth={26} strokeLinecap="round" />
    <path d="M100 100 L146 146" stroke="#7a4a28" strokeWidth={15} strokeLinecap="round" />
    <circle cx={60} cy={60} r={48} fill="rgba(200,235,255,0.25)" stroke={TRACO} strokeWidth={12} />
    <circle cx={60} cy={60} r={48} fill="none" stroke="#c99a3b" strokeWidth={5} />
    <path d="M30 46 Q40 26 62 24" stroke="#fff" strokeWidth={6} fill="none" strokeLinecap="round" opacity={0.8} />
  </svg>
);

// Interrogação desenhada (personagem confusa)
export const Interroga: React.FC<{tam?: number; cor?: string}> = ({tam = 60, cor = '#ffd34d'}) => (
  <div style={{fontFamily: FONTE_T, fontSize: tam, color: cor, WebkitTextStroke: `${tam * 0.08}px ${TINTA}`, paintOrder: 'stroke fill', lineHeight: 1}}>?</div>
);

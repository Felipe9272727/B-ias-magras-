// JOGO 6 — FINAL: BATTLE ROYALE NO PÁTIO (ideia de @Nitsu_edits). O pátio vira uma grade 5x5 em isométrico.
// A zona é um círculo de giz com fita de isolamento; fora dela, névoa e casas escurecidas (`zona`).
// Itens no chão (bola, mochila, apito), marcadores dos jogadores (pino com o rostinho, 2 vidas) e setas de ataque.
// celula(c, l) dá o centro de cada casa (c = coluna 0..4, l = linha 0..4) para o compositor pôr os Jogadores.
import React from 'react';
import {ESC, FONTE, FONTE_T, ruido, TINTA} from './base';
import {CeuTarde, Folhas, Mato, RaiosSol, Vinheta} from './Escola';
import {corJogo, nomeJogo} from './elenco';
import {fabricaForma} from './Forma';
import {RostoJogo} from './Jogador';

export const GRADE = 5;
export const CW = 262;
export const CH = 131;
const OX = 960;
const OY = 276;
export const ALTURA_FINAL = 220; // altura dos jogadores em pé numa casa

// canto da grade (coordenadas contínuas)
const pt = (gc: number, gl: number) => ({x: OX + ((gc - gl) * CW) / 2, y: OY + ((gc + gl) * CH) / 2});
// centro da casa (c, l)
export const celula = (c: number, l: number) => pt(c + 0.5, l + 0.5);
const losango = (c: number, l: number, enc = 0) => {
  const a = pt(c + enc, l + enc);
  const b = pt(c + 1 - enc, l + enc);
  const d = pt(c + 1 - enc, l + 1 - enc);
  const e = pt(c + enc, l + 1 - enc);
  return `M${a.x} ${a.y} L${b.x} ${b.y} L${d.x} ${d.y} L${e.x} ${e.y} Z`;
};

// terreno de cada casa [linha][coluna]: muda só o desenho do piso
export type Terreno = 'cimento' | 'quadra' | 'grama' | 'areia' | 'amarelinha';
export const TERRENO: Terreno[][] = [
  ['grama', 'cimento', 'cimento', 'quadra', 'quadra'],
  ['cimento', 'amarelinha', 'cimento', 'quadra', 'quadra'],
  ['areia', 'areia', 'cimento', 'cimento', 'grama'],
  ['areia', 'cimento', 'cimento', 'amarelinha', 'cimento'],
  ['grama', 'cimento', 'grama', 'cimento', 'grama'],
];
const COR_TERRENO: Record<Terreno, [string, string]> = {
  cimento: [ESC.piso, ESC.pisoSombra],
  quadra: [ESC.quadra, ESC.quadraSombra],
  grama: [ESC.grama, ESC.gramaEsc],
  areia: ['#e8c77a', '#c9a457'],
  amarelinha: [ESC.pisoClaro, ESC.pisoSombra],
};

export type Item = {tipo: 'bola' | 'mochila' | 'apito'; c: number; l: number};
export type Marcador = {id: string; c: number; l: number; vida?: number; escondido?: boolean; morto?: boolean};
export type Ataque = {de: [number, number]; para: [number, number]; acertou?: boolean};

type PropsFinal = {
  frame: number;
  zona?: {c: number; l: number; r: number} | null; // centro (em casas, pode ser fracionário) e raio em casas
  itens?: Item[];
  marcadores?: Marcador[];
  ataques?: Ataque[];
  turno?: number;
};

export const foraDaZona = (zona: {c: number; l: number; r: number} | null | undefined, c: number, l: number) =>
  !!zona && Math.hypot(c + 0.5 - zona.c, l + 0.5 - zona.l) > zona.r;

const ItemEl: React.FC<{item: Item; frame: number}> = ({item, frame}) => {
  const p = celula(item.c, item.l);
  const bob = Math.sin(frame / 8 + item.c * 2 + item.l) * 6;
  const brilho = 0.5 + 0.5 * Math.sin(frame / 5 + item.c);
  return (
    <g transform={`translate(${p.x + 50} ${p.y - 6})`}>
      <ellipse cx={0} cy={8} rx={40} ry={16} fill="#fff3a0" opacity={0.35 + brilho * 0.3} />
      <ellipse cx={0} cy={8} rx={24} ry={8} fill="rgba(40,10,30,0.35)" />
      <g transform={`translate(0 ${-24 + bob})`}>
        {item.tipo === 'bola' && (
          <g>
            <circle r={24} fill="#e2403a" stroke={TINTA} strokeWidth={5} />
            <path d="M-24 0 Q0 12 24 0 M0 -24 Q-10 0 0 24" stroke="#ffffff" strokeWidth={4} fill="none" />
            <circle cx={-8} cy={-10} r={6} fill="#ffffff" opacity={0.6} />
          </g>
        )}
        {item.tipo === 'mochila' && (
          <g>
            <path d="M-12 -30 Q0 -44 12 -30" stroke={TINTA} strokeWidth={8} fill="none" />
            <rect x={-26} y={-30} width={52} height={58} rx={14} fill="#3c7ddc" stroke={TINTA} strokeWidth={5} />
            <rect x={-18} y={0} width={36} height={22} rx={6} fill="#ffc93c" stroke={TINTA} strokeWidth={4} />
            <path d="M-18 -16 L18 -16" stroke="#8fc0ff" strokeWidth={4} />
          </g>
        )}
        {item.tipo === 'apito' && (
          <g transform="rotate(-14)">
            <path d="M-30 -12 L10 -12 Q28 -12 28 6 Q28 24 10 24 Q-4 24 -6 10 L-30 10 Z" fill="#cfd4da" stroke={TINTA} strokeWidth={5} strokeLinejoin="round" />
            <circle cx={10} cy={6} r={9} fill="#8b929c" stroke={TINTA} strokeWidth={3} />
            <path d="M-26 -12 Q-40 -40 -10 -44" stroke="#e2403a" strokeWidth={5} fill="none" />
          </g>
        )}
      </g>
      <path d={`M-30 ${-60 + bob} l6 -10 M30 ${-56 + bob} l8 -6 M0 ${-72 + bob} l0 -12`} stroke="#fff3a0" strokeWidth={4} strokeLinecap="round" opacity={brilho} />
    </g>
  );
};

// R4: plaquinha do nome desenhada numa segunda passada (por cima de todos os pinos: nunca some atrás da cabeça de outra)
const NomeMarcador: React.FC<{m: Marcador; frame: number; desce?: number}> = ({m, frame, desce = 0}) => {
  const p = celula(m.c, m.l);
  const pula = m.morto ? 0 : Math.abs(Math.sin(frame / 7 + m.c + m.l * 2)) * 6;
  const n = nomeJogo(m.id);
  return (
    <g data-chk="plaquinha" transform={`translate(${p.x} ${p.y + 30 + desce - pula})`} opacity={m.escondido ? 0.7 : 1}>
      <rect x={-n.length * 13 - 12} y={-22} width={n.length * 26 + 24} height={40} rx={10} fill="#fff4d6" stroke={TINTA} strokeWidth={4} />
      <text y={9} fontFamily={FONTE} fontWeight={900} fontSize={28} textAnchor="middle" fill="#24140a">{n}</text>
    </g>
  );
};
const MarcadorEl: React.FC<{m: Marcador; frame: number}> = ({m, frame}) => {
  const p = celula(m.c, m.l);
  const cor = corJogo(m.id);
  const pula = m.morto ? 0 : Math.abs(Math.sin(frame / 7 + m.c + m.l * 2)) * 6;
  const vida = m.vida ?? 2;
  return (
    <>
    <g transform={`translate(${p.x} ${p.y})`} opacity={m.escondido ? 0.55 : 1}>
      <ellipse cx={0} cy={0} rx={46} ry={20} fill={TINTA} />
      <ellipse cx={0} cy={-4} rx={42} ry={17} fill={m.morto ? '#6b6b6b' : cor} />
      <ellipse cx={-8} cy={-8} rx={20} ry={6} fill="#ffffff" opacity={0.35} />
      <g transform={`translate(0 ${-pula})`}>
        <rect x={-6} y={-70} width={12} height={66} fill="#e5e7eb" stroke={TINTA} strokeWidth={4} />
        <circle cx={0} cy={-106} r={44} fill={m.morto ? '#6b6b6b' : cor} stroke={TINTA} strokeWidth={6} />
        <RostoJogo id={m.id} tam={76} frame={frame} x={-38} y={-144} estado={m.morto ? 'morta' : 'normal'} cinza={m.morto} />
        {m.morto && <path d="M-34 -140 L34 -72 M34 -140 L-34 -72" stroke="#e2403a" strokeWidth={12} strokeLinecap="round" />}
        {/* vidas (2 golpes) */}
        {!m.morto && [0, 1].map((i) => (
          <g key={i} transform={`translate(${-16 + i * 32} -166) scale(0.9)`}>
            <path d="M0 10 C-22 -4 -14 -22 0 -12 C14 -22 22 -4 0 10 Z" fill={i < vida ? '#e2403a' : '#4b4f58'} stroke={TINTA} strokeWidth={4} strokeLinejoin="round" />
          </g>
        ))}
      </g>
      {m.escondido && (
        <g transform="translate(0 -40)">
          {[[-34, 0, 30], [0, -16, 36], [34, 0, 30]].map(([bx, by, r], i) => <circle key={i} cx={bx} cy={by} r={r + 5} fill={TINTA} />)}
          {[[-34, 0, 30], [0, -16, 36], [34, 0, 30]].map(([bx, by, r], i) => <circle key={'f' + i} cx={bx} cy={by} r={r} fill={ESC.grama} />)}
          <path d="M-20 -30 q14 -10 30 0" stroke="#c6d86a" strokeWidth={5} fill="none" strokeLinecap="round" />
        </g>
      )}
    </g>
    {m.escondido && !m.morto ? (
      // R4: quem está escondido fica meio apagado; a plaquinha explica
      <g transform={`translate(${p.x} ${p.y - 222}) rotate(-5)`}>
        <rect x={-118} y={-30} width={236} height={54} rx={12} fill="#2f4f3f" stroke={TINTA} strokeWidth={5} />
        <text y={12} fontFamily={FONTE_T} fontSize={36} textAnchor="middle" fill="#c6f0a0" letterSpacing={2}>ESCONDIDO</text>
      </g>
    ) : null}
    </>
  );
};

export const FundoFinal: React.FC<PropsFinal> = ({frame, zona = null, itens = [], turno}) => {
  const {F} = fabricaForma('fin-f');
  const topo = pt(-1, -1);
  const esq = pt(-1, 6);
  const dir = pt(6, -1);
  const baixo = pt(6, 6);
  const HM = 190; // altura dos muros
  const muroJanelas = (a: {x: number; y: number}, b: {x: number; y: number}, n: number, lado: number) =>
    Array.from({length: n}, (_, i) => {
      const t0 = (i + 0.22) / n;
      const t1 = (i + 0.78) / n;
      const x0 = a.x + (b.x - a.x) * t0;
      const y0 = a.y + (b.y - a.y) * t0;
      const x1 = a.x + (b.x - a.x) * t1;
      const y1 = a.y + (b.y - a.y) * t1;
      const quebrada = ruido(i * 3 + lado) < 0.35;
      return (
        <g key={i}>
          <path d={`M${x0} ${y0 - 130} L${x1} ${y1 - 130} L${x1} ${y1 - 50} L${x0} ${y0 - 50} Z`} fill={quebrada ? '#2a1a3a' : '#ffb27a'} stroke={TINTA} strokeWidth={5} />
          <path d={`M${(x0 + x1) / 2} ${(y0 + y1) / 2 - 130} L${(x0 + x1) / 2} ${(y0 + y1) / 2 - 50}`} stroke="#4a3448" strokeWidth={5} />
        </g>
      );
    });
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}>
      <CeuTarde frame={frame} horizonte={520} solX={1700} solY={200} />
      <rect x={0} y={420} width={1920} height={660} fill={ESC.gramaEsc} />
      {/* muros da escola nos dois lados de trás */}
      {F(`M${esq.x} ${esq.y} L${topo.x} ${topo.y} L${topo.x} ${topo.y - HM} L${esq.x} ${esq.y - HM} Z`, ESC.muro, {sh: ESC.muroSombra, dx: 14, sw: 6})}
      {F(`M${topo.x} ${topo.y} L${dir.x} ${dir.y} L${dir.x} ${dir.y - HM} L${topo.x} ${topo.y - HM} Z`, '#c99a6a', {sh: '#a87a50', dx: 14, sw: 6, rim: dir.x - 200})}
      <path d={`M${esq.x} ${esq.y - 50} L${topo.x} ${topo.y - 50} L${dir.x} ${dir.y - 50}`} stroke={ESC.muroFaixa} strokeWidth={50} fill="none" />
      <path d={`M${esq.x} ${esq.y - 75} L${topo.x} ${topo.y - 75} L${dir.x} ${dir.y - 75}`} stroke={TINTA} strokeWidth={4} fill="none" />
      {muroJanelas(esq, topo, 4, 0)}
      {muroJanelas(topo, dir, 4, 7)}
      <path d={`M${esq.x - 10} ${esq.y - HM} L${topo.x} ${topo.y - HM - 10} L${dir.x + 10} ${dir.y - HM}`} stroke="#a4532a" strokeWidth={22} fill="none" strokeLinejoin="round" />
      <path d={`M${esq.x - 10} ${esq.y - HM} L${topo.x} ${topo.y - HM - 10} L${dir.x + 10} ${dir.y - HM}`} stroke={TINTA} strokeWidth={4} fill="none" />
      <text x={(topo.x + dir.x) / 2} y={(topo.y + dir.y) / 2 - 150} fontFamily={FONTE_T} fontSize={40} textAnchor="middle" fill="#2c5d55" transform={`rotate(26.6 ${(topo.x + dir.x) / 2} ${(topo.y + dir.y) / 2 - 150})`}>PÁTIO</text>
      {/* chão do pátio (borda de 1 casa) */}
      <path d={`M${topo.x} ${topo.y} L${dir.x} ${dir.y} L${baixo.x} ${baixo.y} L${esq.x} ${esq.y} Z`} fill={ESC.pisoSombra} stroke={TINTA} strokeWidth={6} />
      <path d={`M${esq.x} ${esq.y} L${baixo.x} ${baixo.y} L${dir.x} ${dir.y} L${dir.x} ${dir.y + 26} L${baixo.x} ${baixo.y + 26} L${esq.x} ${esq.y + 26} Z`} fill="#7d5f45" stroke={TINTA} strokeWidth={5} />
      {/* casas */}
      {Array.from({length: GRADE * GRADE}, (_, k) => {
        const c = k % GRADE;
        const l = Math.floor(k / GRADE);
        const ter = TERRENO[l][c];
        const [cor, corS] = COR_TERRENO[ter];
        const fora = foraDaZona(zona, c, l);
        const cc = celula(c, l);
        return (
          <g key={k}>
            <path d={losango(c, l)} fill={cor} stroke={TINTA} strokeWidth={3} />
            <path d={losango(c, l, 0.08)} fill="none" stroke={corS} strokeWidth={4} opacity={0.6} />
            {ter === 'grama' && [0, 1, 2, 3].map((i) => <path key={i} d={`M${cc.x - 60 + i * 34} ${cc.y + (ruido(k + i) - 0.5) * 40} l4 -12 l4 12`} stroke="#3f6a2a" strokeWidth={3} fill="none" />)}
            {ter === 'areia' && [0, 1, 2].map((i) => <ellipse key={i} cx={cc.x + (ruido(k * 3 + i) - 0.5) * 120} cy={cc.y + (ruido(k * 5 + i) - 0.5) * 50} rx={14} ry={5} fill="#c9a457" />)}
            {ter === 'quadra' && <path d={`M${cc.x - 90} ${cc.y} L${cc.x + 90} ${cc.y}`} stroke={ESC.giz} strokeWidth={4} opacity={0.7} />}
            {ter === 'amarelinha' && (
              <g stroke={ESC.giz} strokeWidth={4} fill="none" opacity={0.85}>
                <path d={losango(c, l, 0.3)} />
                <path d={`M${pt(c + 0.5, l + 0.3).x} ${pt(c + 0.5, l + 0.3).y} L${pt(c + 0.5, l + 0.7).x} ${pt(c + 0.5, l + 0.7).y}`} />
              </g>
            )}
            {fora && <path d={losango(c, l)} fill="#1e1030" opacity={0.5} />}
            {fora && <path d={losango(c, l, 0.15)} fill="none" stroke="#e2403a" strokeWidth={4} strokeDasharray="10 8" opacity={0.6} />}
          </g>
        );
      })}
      {/* cantos: árvore, banco, escorregador pequeno, bebedouro */}
      {[[pt(-0.6, 2.5), '#5d8a3a'], [pt(5.6, 3.2), '#5d8a3a']].map(([p, cor], i) => {
        const q = p as {x: number; y: number};
        const bal = Math.sin(frame / 25 + i) * 3;
        return (
          <g key={i} transform={`translate(${q.x} ${q.y})`}>
            <ellipse cx={-30} cy={6} rx={70} ry={20} fill={ESC.sombraLonga} />
            <rect x={-10} y={-80} width={20} height={84} fill="#7a4a28" stroke={TINTA} strokeWidth={4} />
            <g transform={`rotate(${bal} 0 -80)`}>
              {[[-30, -110, 44], [24, -120, 48], [-4, -150, 44]].map(([bx, by, r], k) => <circle key={k} cx={bx} cy={by} r={r + 5} fill={TINTA} />)}
              {[[-30, -110, 44], [24, -120, 48], [-4, -150, 44]].map(([bx, by, r], k) => <circle key={'f' + k} cx={bx} cy={by} r={r} fill={cor as string} />)}
              <path d="M10 -176 q24 6 34 30" stroke="#ffb86a" strokeWidth={6} fill="none" strokeLinecap="round" />
            </g>
          </g>
        );
      })}
      <Mato x={pt(5.5, 5.3).x} y={pt(5.5, 5.3).y} frame={frame} />
      <Mato x={pt(-0.5, 5.6).x} y={pt(-0.5, 5.6).y} frame={frame} />
      {turno !== undefined && (
        <g transform="translate(1740 960) rotate(-3)">
          <rect x={-90} y={-46} width={180} height={92} rx={8} fill="#2f4f3f" stroke={TINTA} strokeWidth={6} />
          <text y={-12} fontFamily={FONTE} fontWeight={800} fontSize={18} textAnchor="middle" fill="#e8f0e0">TURNO</text>
          <text y={34} fontFamily={FONTE_T} fontSize={48} textAnchor="middle" fill="#fff6e0">{turno}</text>
        </g>
      )}
      {itens.map((it, i) => <ItemEl key={i} item={it} frame={frame} />)}
    </svg>
  );
};

// Frente: névoa fora da zona, fita de isolamento + círculo de giz, marcadores e setas de ataque
export const FrenteFinal: React.FC<PropsFinal> = ({frame, zona = null, marcadores = [], ataques = []}) => {
  const z = zona ? celula(zona.c - 0.5, zona.l - 0.5) : null;
  const rx = zona ? (zona.r * CW) / Math.SQRT2 : 0;
  const ry = zona ? (zona.r * CH) / Math.SQRT2 : 0;
  const ordenados = [...marcadores].sort((a, b) => a.c + a.l - (b.c + b.l));
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}>
      <defs>
        {z && (
          <mask id="fin-zona" maskUnits="userSpaceOnUse" x={0} y={0} width={1920} height={1080}>
            <path d={`M${pt(-1.2, -1.2).x} ${pt(-1.2, -1.2).y} L${pt(6.2, -1.2).x} ${pt(6.2, -1.2).y} L${pt(6.2, 6.2).x} ${pt(6.2, 6.2).y} L${pt(-1.2, 6.2).x} ${pt(-1.2, 6.2).y} Z`} fill="#ffffff" />
            <ellipse cx={z.x} cy={z.y} rx={rx} ry={ry} fill="#000000" />
          </mask>
        )}
      </defs>
      {z && (
        <g>
          {/* círculo de giz no chão */}
          <ellipse cx={z.x} cy={z.y} rx={rx} ry={ry} fill="none" stroke={ESC.giz} strokeWidth={10} opacity={0.9} />
          {/* névoa fora da zona */}
          <g mask="url(#fin-zona)">
            <rect x={0} y={0} width={1920} height={1080} fill="#4a2a6a" opacity={0.24} />
            {Array.from({length: 14}, (_, i) => {
              const a = (i / 14) * Math.PI * 2 + frame / 160;
              const dist = 1.15 + 0.25 * ruido(i);
              const nx = z.x + Math.cos(a) * rx * dist;
              const ny = z.y + Math.sin(a) * ry * dist;
              return <ellipse key={i} cx={nx + Math.sin(frame / 30 + i) * 20} cy={ny} rx={170 + ruido(i * 2) * 110} ry={70 + ruido(i * 3) * 40} fill="#e8dcf5" opacity={0.13 + 0.05 * Math.sin(frame / 20 + i)} />;
            })}
          </g>
          {/* borda da zona pulsando (fica claro quem está dentro) */}
          <ellipse cx={z.x} cy={z.y} rx={rx} ry={ry} fill="#ffe27a" opacity={0.1 + 0.06 * Math.sin(frame / 6)} />
          <ellipse cx={z.x} cy={z.y} rx={rx + 8 + 6 * Math.sin(frame / 6)} ry={ry + 4 + 3 * Math.sin(frame / 6)} fill="none" stroke="#ffe27a" strokeWidth={8} opacity={0.75} />
          {/* fita de isolamento zebrada com postes */}
          <ellipse cx={z.x} cy={z.y - 40} rx={rx + 6} ry={ry + 3} fill="none" stroke={TINTA} strokeWidth={14} />
          <ellipse cx={z.x} cy={z.y - 40} rx={rx + 6} ry={ry + 3} fill="none" stroke="#ffd23f" strokeWidth={9} />
          <ellipse cx={z.x} cy={z.y - 40} rx={rx + 6} ry={ry + 3} fill="none" stroke={TINTA} strokeWidth={9} strokeDasharray="18 18" strokeDashoffset={frame * 0.6} />
          {Array.from({length: 8}, (_, i) => {
            const a = (i / 8) * Math.PI * 2 + 0.2;
            const px = z.x + Math.cos(a) * (rx + 6);
            const py = z.y + Math.sin(a) * (ry + 3);
            return (
              <g key={i}>
                <rect x={px - 6} y={py - 56} width={12} height={58} fill="#e2403a" stroke={TINTA} strokeWidth={4} />
                <rect x={px - 6} y={py - 40} width={12} height={12} fill="#ffffff" />
                <ellipse cx={px} cy={py + 2} rx={16} ry={6} fill="#3a3f47" stroke={TINTA} strokeWidth={3} />
              </g>
            );
          })}
        </g>
      )}
      {z && (
        <g data-chk="zona" transform={`translate(${z.x} ${z.y + ry + 46}) rotate(-3)`}>
          <rect x={-150} y={-36} width={300} height={72} rx={14} fill="#ffd23f" stroke={TINTA} strokeWidth={6} />
          <text y={22} fontFamily={FONTE_T} fontSize={58} textAnchor="middle" fill="#24140a" letterSpacing={4}>ZONA</text>
        </g>
      )}
      {ordenados.map((m) => <MarcadorEl key={m.id} m={m} frame={frame} />)}
      {ordenados.map((m, k) => {
        // duas na mesma casa (ou coladas): a plaquinha da segunda desce um pouco
        const junto = ordenados.slice(0, k).filter((o) => Math.abs(o.c - m.c) + Math.abs(o.l - m.l) < 1.1).length;
        return <NomeMarcador key={`n${m.id}`} m={m} frame={frame} desce={junto * 46} />;
      })}
      {ataques.map((a, i) => {
        const p0 = celula(a.de[0], a.de[1]);
        const p1 = celula(a.para[0], a.para[1]);
        const mx = (p0.x + p1.x) / 2;
        const my = (p0.y + p1.y) / 2 - 120;
        const ang = (Math.atan2(p1.y - 60 - my, p1.x - mx) * 180) / Math.PI;
        const d = `M${p0.x} ${p0.y - 60} Q${mx} ${my} ${p1.x} ${p1.y - 60}`;
        return (
          <g key={i}>
            <path d={d} stroke={TINTA} strokeWidth={18} fill="none" strokeLinecap="round" />
            <path d={d} stroke="#ff5a3a" strokeWidth={10} fill="none" strokeLinecap="round" strokeDasharray="26 14" strokeDashoffset={-frame * 3} />
            <g transform={`translate(${p1.x} ${p1.y - 60}) rotate(${ang})`}>
              <path d="M-30 -22 L6 0 L-30 22 Z" fill="#ff5a3a" stroke={TINTA} strokeWidth={6} strokeLinejoin="round" />
            </g>
            {a.acertou && (
              <g transform={`translate(${p1.x} ${p1.y - 150}) scale(${1 + 0.1 * Math.sin(frame / 2)})`}>
                <path d="M0 -60 L16 -20 L58 -26 L26 4 L46 44 L4 22 L-32 50 L-22 8 L-58 -10 L-14 -22 Z" fill="#ffd23f" stroke={TINTA} strokeWidth={6} strokeLinejoin="round" />
                <text y={14} fontFamily={FONTE_T} fontSize={40} textAnchor="middle" fill="#7a1f1f">POW!</text>
              </g>
            )}
          </g>
        );
      })}
      <RaiosSol frame={frame} x={1900} y={160} op={0.45} />
      <Folhas frame={frame} n={7} y0={300} y1={1000} semente={6} />
      <Vinheta forca={0.5} />
    </svg>
  );
};

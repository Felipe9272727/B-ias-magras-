// Jogador de "OS JOGOS DA INFÂNCIA": a Pessoa do Porão (sem editar) + uniforme por cima + cabelos/acessórios novos.
// Uniforme: colete de Educação Física cinza-claro com número, viés e faixa na cor da IA, e crachá com o nome.
// Uso dentro de um <svg> (x, y = canto superior esquerdo) ou solto (HTML): mesmo tamanho da Pessoa (220x400 escalado).
import React, {useId} from 'react';
import {Estado, Pessoa} from '../porao/Pessoa';
import {ExtraJogos, membro} from './elenco';
import {clareia, escurece, FONTE, FONTE_T, pelesombra, RIM, TINTA} from './base';

const CX = 110;
type P = [number, number];
type Tipo = 'aberta' | 'punho' | 'apontar';
type Braco = {h: P; dir: P; mao: Tipo};

export type PropsJogador = {
  id: string;
  estado?: Estado;
  frame?: number;
  semente?: number;
  olhar?: number;
  altura?: number; // px na tela
  virada?: boolean;
  fala?: boolean;
  gesto?: boolean;
  x?: number; // posição do canto superior esquerdo (dentro de um svg)
  y?: number;
  uniforme?: boolean; // colete + crachá (padrão: sim)
  cinza?: boolean; // eliminada: vira silhueta cinza
};

// largura do desenho para uma altura
export const larguraJogador = (altura: number) => (altura * 220) / 400;

// ---------- cinemática do braço (cópia do Pessoa, para redesenhar o braço por cima do colete) ----------
const A_UP = 46;
const A_LO = 44;
const ik = (S: P, Halvo: P, dir: P): P[] => {
  let Hh = Halvo;
  let dx = Hh[0] - S[0];
  let dy = Hh[1] - S[1];
  let d = Math.hypot(dx, dy);
  const max = A_UP + A_LO - 1;
  if (d > max) {
    Hh = [S[0] + (dx / d) * max, S[1] + (dy / d) * max];
    dx = Hh[0] - S[0];
    dy = Hh[1] - S[1];
    d = max;
  }
  const t = (d * d + A_UP * A_UP - A_LO * A_LO) / (2 * d);
  const h = Math.sqrt(Math.max(0, A_UP * A_UP - t * t));
  const ux = dx / d;
  const uy = dy / d;
  const e1: P = [S[0] + ux * t - uy * h, S[1] + uy * t + ux * h];
  const e2: P = [S[0] + ux * t + uy * h, S[1] + uy * t - ux * h];
  const s1 = (e1[0] - S[0]) * dir[0] + (e1[1] - S[1]) * dir[1];
  const s2 = (e2[0] - S[0]) * dir[0] + (e2[1] - S[1]) * dir[1];
  return [S, s1 >= s2 ? e1 : e2, Hh];
};

export const Jogador: React.FC<PropsJogador> = ({
  id, estado = 'normal', frame = 0, semente = 0, olhar = 0, altura = 280, virada = false, fala = false, gesto = false, x = 0, y = 0, uniforme = true, cinza = false,
}) => {
  const base = 'jg' + useId().replace(/[^a-zA-Z0-9]/g, '');
  const m = membro(id);
  const v = m.visual;
  const ex = new Set<ExtraJogos>(m.extras);
  const k = v.corpo ?? 1;
  const morta = estado === 'morta';
  const t = frame + semente * 13;
  const falando = !morta && (estado === 'falando' || fala);
  const resp = morta ? 0 : Math.sin(t / 16) * 1.6;
  const tremor = estado === 'susto' ? Math.sin(frame * 2.7 + semente) * 1.5 : 0;
  const sway = Math.sin(t / 40) * 0.7;
  const skin = v.pele;
  const skinSh = pelesombra(skin);

  const inclina = (() => {
    const b0 = Math.sin(t / 31) * 1.2;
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
  const headT = `translate(${tremor * 0.5} ${-Math.abs(resp) * 0.5 + (falando ? Math.abs(Math.sin(t / 2.1)) * 1.2 : 0)}) rotate(${inclina} ${CX} 172)`;
  const DEITADA = `translate(${CX - 4} 336) rotate(-90) scale(0.86) translate(${-CX} -214)`;
  const cabecaT = morta ? `${DEITADA} ${headT}` : `rotate(${sway} ${CX} 392) translate(0 ${-resp * 0.8}) ${headT}`;
  const troncoT = morta ? DEITADA : `rotate(${sway} ${CX} 392) translate(${tremor * 0.4} ${-resp * 0.6})`;

  // ---------- poses dos braços (mesma lógica do Pessoa) ----------
  const sh = 33 * k;
  const SL: P = [CX - sh, 204];
  const SR: P = [CX + sh, 204];
  const bal = Math.sin(t / 21) * 2;
  const rest = (s: -1 | 1): Braco => ({h: [CX + s * (sh + 3) + bal * s * 0.5, 291], dir: [s * 0.3, 1], mao: 'aberta'});
  let bL: Braco = rest(-1);
  let bR: Braco = rest(1);
  const gestoL = Math.sin(t / 37) > 0.55;
  if (falando && estado !== 'apontando') {
    bR = {h: [CX + sh + 36 + Math.cos(t / 4.7) * 9, 238 + Math.sin(t / 3.9) * 15], dir: [0.15, 1], mao: 'aberta'};
    if (gestoL) bL = {h: [CX - sh - 34 - Math.cos(t / 5.1) * 8, 244 + Math.sin(t / 4.3) * 13], dir: [-0.15, 1], mao: 'aberta'};
    else bL = {h: [CX - sh - 12, 268 + Math.sin(t / 5.3) * 6], dir: [-0.3, 1], mao: 'aberta'};
  }
  switch (estado) {
    case 'pensando': bR = {h: [CX + 14, 183], dir: [0.4, 1], mao: 'punho'}; bL = {h: [CX + 18, 250], dir: [-0.2, 1], mao: 'punho'}; break;
    case 'susto': bL = {h: [CX - 44 + tremor, 190 + tremor], dir: [-0.9, 0.5], mao: 'aberta'}; bR = {h: [CX + 44 - tremor, 190 - tremor], dir: [0.9, 0.5], mao: 'aberta'}; break;
    case 'brava': bL = {h: [CX - sh - 12, 266], dir: [-1, 0.1], mao: 'punho'}; bR = {h: [CX + sh + 12, 266], dir: [1, 0.1], mao: 'punho'}; break;
    case 'apontando': bR = {h: [CX + sh + 86, 206 + Math.sin(t / 5) * 2], dir: [0, 1], mao: 'apontar'}; bL = {h: [CX - sh - 12, 266], dir: [-1, 0.1], mao: 'punho'}; break;
    case 'cochichando': bR = {h: [CX + 54, 158 + Math.sin(t / 6) * 2], dir: [0.5, 1], mao: 'aberta'}; break;
    case 'desconfiada': bL = {h: [CX + 28, 254], dir: [-0.2, 1], mao: 'punho'}; bR = {h: [CX - 26, 258], dir: [0.2, 1], mao: 'punho'}; break;
    case 'chorando': bR = {h: [CX + 38 + Math.sin(t / 3) * 3, 150], dir: [0.5, 1], mao: 'aberta'}; break;
    case 'sorriso': bL = {h: [CX - 7, 264], dir: [-0.5, 1], mao: 'punho'}; bR = {h: [CX + 7, 266], dir: [0.5, 1], mao: 'punho'}; break;
    default: break;
  }
  if (gesto && !morta && !falando && (estado === 'normal' || estado === 'sorriso' || estado === 'brava' || estado === 'desconfiada')) {
    const punho = estado === 'brava';
    bR = {h: [CX + sh + 30 + Math.cos(t / 4.2) * 12, 226 + Math.sin(t / 3.4) * 18], dir: [0.2, 1], mao: punho ? 'punho' : 'aberta'};
    if (Math.sin(t / 29) > 0) bL = {h: [CX - sh - 28 - Math.cos(t / 4.9) * 10, 238 + Math.sin(t / 3.9) * 14], dir: [-0.2, 1], mao: punho ? 'punho' : 'aberta'};
  }
  if (morta) {
    bR = {h: [CX + 4, 252], dir: [0.5, 1], mao: 'aberta'};
  }
  const frenteL = !morta && bL.h[1] < 200;

  const camisaCor = v.camisa;
  const mangaCor = v.mangaCurta ? skin : camisaCor;
  const limb = (pts: P[], wd: number, cores: string[]) => {
    const d = pts.map((p, i) => `${i ? 'L' : 'M'}${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join(' ');
    const segs = pts.slice(0, -1).map((p, i) => ({a: p, b: pts[i + 1], c: cores[Math.min(i, cores.length - 1)]}));
    const sd = (s: {a: P; b: P}, ox: number, oy: number) => `M${(s.a[0] + ox).toFixed(1)} ${(s.a[1] + oy).toFixed(1)} L${(s.b[0] + ox).toFixed(1)} ${(s.b[1] + oy).toFixed(1)}`;
    return (
      <g strokeLinecap="round" strokeLinejoin="round" fill="none">
        <path d={d} stroke={TINTA} strokeWidth={wd + 7} />
        {segs.map((s, i) => <path key={'f' + i} d={sd(s, 0, 0)} stroke={s.c} strokeWidth={wd} />)}
        {segs.map((s, i) => <path key={'s' + i} d={sd(s, -wd * 0.26, wd * 0.2)} stroke={escurece(s.c)} strokeWidth={wd * 0.42} />)}
        {segs.map((s, i) => <path key={'r' + i} d={sd(s, wd * 0.36, -wd * 0.1)} stroke={RIM} strokeWidth={wd * 0.22} opacity={0.75} />)}
      </g>
    );
  };
  const mao = (h: P, e: P, tipo: Tipo) => {
    const rot = (Math.atan2(h[1] - e[1], h[0] - e[0]) * 180) / Math.PI - 90;
    const dedo = (x1: number, y1: number, x2: number, y2: number, i: number) => (
      <g key={i} strokeLinecap="round">
        <path d={`M${x1} ${y1} L${x2} ${y2}`} stroke={TINTA} strokeWidth={9.5} />
        <path d={`M${x1} ${y1} L${x2} ${y2}`} stroke={skin} strokeWidth={5.2} />
      </g>
    );
    return (
      <g transform={`translate(${h[0].toFixed(1)} ${h[1].toFixed(1)}) rotate(${rot.toFixed(1)})`}>
        {tipo === 'aberta' && (
          <g>
            {dedo(-8, 8, -10, 21, 0)}{dedo(-2.5, 9, -3, 24, 1)}{dedo(3.5, 9, 4.5, 23, 2)}{dedo(9, 7, 12, 19, 3)}{dedo(-9, 0, -18, 8, 4)}
            <ellipse cx={0} cy={2} rx={11} ry={11} fill={skin} stroke={TINTA} strokeWidth={3} />
            <ellipse cx={-4} cy={4} rx={5} ry={7} fill={skinSh} opacity={0.5} />
          </g>
        )}
        {tipo === 'punho' && (
          <g>
            <ellipse cx={0} cy={4} rx={11.5} ry={11} fill={skin} stroke={TINTA} strokeWidth={3} />
            <path d="M-8 12 L8 12 M-8 7 Q-5 4 0 6 M0 6 Q5 4 8 7" stroke={TINTA} strokeWidth={2.2} fill="none" strokeLinecap="round" />
            <ellipse cx={-5} cy={3} rx={4} ry={6} fill={skinSh} opacity={0.45} />
            <path d="M-9 -2 Q-16 4 -10 12" stroke={TINTA} strokeWidth={2.5} fill="none" strokeLinecap="round" />
          </g>
        )}
        {tipo === 'apontar' && (
          <g>
            {dedo(0, 8, 0, 30, 0)}
            <ellipse cx={0} cy={3} rx={11.5} ry={10} fill={skin} stroke={TINTA} strokeWidth={3} />
            <path d="M-7 10 L7 10" stroke={TINTA} strokeWidth={2.2} strokeLinecap="round" />
            {dedo(-9, -1, -16, 7, 1)}
          </g>
        )}
      </g>
    );
  };
  const braco = (b: Braco, s: -1 | 1) => {
    const [S, E1, Hh] = ik(s < 0 ? SL : SR, b.h, b.dir);
    return (
      <g>
        {limb([S, E1, Hh], 17 * Math.min(1.15, 0.9 + k * 0.1), [camisaCor, mangaCor])}
        {mao(Hh, E1, b.mao)}
        {v.relogio && s < 0 && <circle cx={(Hh[0] * 3 + E1[0]) / 4} cy={(Hh[1] * 3 + E1[1]) / 4} r={6.8} fill="#cbd5e1" stroke={TINTA} strokeWidth={2.6} />}
      </g>
    );
  };

  // ---------- forma com sombra chapada + rim light + contorno ----------
  let nIds = 0;
  const nid = () => `${base}-${nIds++}`;
  const F = (d: string, fill: string, o: {sw?: number; sh?: string; dx?: number; rimX?: number; rim?: boolean} = {}) => {
    const cid = nid();
    return (
      <g>
        <defs>
          <clipPath id={cid}><path d={d} /></clipPath>
          <clipPath id={cid + 'r'}><rect x={o.rimX ?? CX + 8} y={-300} width={600} height={1200} /></clipPath>
        </defs>
        <path d={d} fill={o.sh ?? escurece(fill)} />
        <g clipPath={`url(#${cid})`}>
          <path d={d} fill={fill} transform={`translate(${o.dx ?? 8} -2)`} />
          {o.rim !== false && (
            <g clipPath={`url(#${cid}r)`}>
              <path d={d} fill="none" stroke={RIM} strokeWidth={9} opacity={0.75} />
            </g>
          )}
        </g>
        <path d={d} fill="none" stroke={TINTA} strokeWidth={o.sw ?? 3.6} strokeLinejoin="round" strokeLinecap="round" />
      </g>
    );
  };

  // ---------- colete de Educação Física ----------
  const cor = m.cor;
  const wv = 39 * k;
  const coleteD = `M${CX - 33 * k} 194 Q${CX - 26 * k} 188 ${CX - 18} 190 L${CX} 230 L${CX + 18} 190 Q${CX + 26 * k} 188 ${CX + 33 * k} 194 Q${CX + 30 * k} 214 ${CX + wv} 236 L${CX + wv + 2} 300 Q${CX + wv / 2} 306 ${CX} 304 Q${CX - wv / 2} 306 ${CX - wv - 2} 300 L${CX - wv} 236 Q${CX - 30 * k} 214 ${CX - 33 * k} 194 Z`;
  const vies = `M${CX - 33 * k} 194 Q${CX - 30 * k} 214 ${CX - wv} 236 M${CX + 33 * k} 194 Q${CX + 30 * k} 214 ${CX + wv} 236 M${CX - 18} 190 L${CX} 230 L${CX + 18} 190`;
  const faixaD = `M${CX - wv - 1} 270 Q${CX} 276 ${CX + wv + 1} 270 L${CX + wv + 2} 286 Q${CX} 292 ${CX - wv - 2} 286 Z`;
  const numero = String(m.numero).padStart(2, '0');
  const des = (cx: number) => (virada ? `translate(${2 * cx} 0) scale(-1 1)` : undefined);
  const crX = CX - 25 * k;
  const colete = (
    <g>
      {F(coleteD, '#d9dde2', {sh: '#aeb5bf', dx: 9})}
      <defs><clipPath id={base + 'cl'}><path d={coleteD} /></clipPath></defs>
      <g clipPath={`url(#${base}cl)`}>
        <path d={faixaD} fill={cor} stroke={TINTA} strokeWidth={2.4} />
        <path d={`M${CX - wv} 283 Q${CX} 289 ${CX + wv} 283`} stroke={escurece(cor, 0.25)} strokeWidth={3} fill="none" />
        {/* trama do tecido e amassados */}
        <path d={`M${CX - 26 * k} 250 q8 5 15 1 M${CX + 8 * k} 296 q10 4 20 -1 M${CX - 30 * k} 296 q6 -3 12 0`} stroke="#9aa2ad" strokeWidth={2.6} fill="none" strokeLinecap="round" />
        <path d={`M${CX + 20 * k} 238 q6 12 4 26`} stroke="#ffffff" strokeWidth={2.6} fill="none" strokeLinecap="round" opacity={0.6} />
      </g>
      <path d={vies} stroke={TINTA} strokeWidth={8} fill="none" strokeLinecap="round" strokeLinejoin="round" />
      <path d={vies} stroke={cor} strokeWidth={4.4} fill="none" strokeLinecap="round" strokeLinejoin="round" />
      {/* número grande no peito */}
      <g transform={des(CX)}>
        <text x={CX - 4} y={266} fontFamily={FONTE_T} fontSize={31} textAnchor="middle" fill="#ffffff" stroke={TINTA} strokeWidth={6} strokeLinejoin="round" letterSpacing={1}>{numero}</text>
        <text x={CX - 4} y={266} fontFamily={FONTE_T} fontSize={31} textAnchor="middle" fill={cor === '#e2e8f0' ? '#475569' : cor} letterSpacing={1}>{numero}</text>
      </g>
      {/* crachá preso no colete */}
      <g transform={`rotate(${-5 + Math.sin(t / 19) * 1.5} ${crX} 200)`}>
        <rect x={crX - 2} y={194} width={4} height={8} rx={1.5} fill="#9ca3af" stroke={TINTA} strokeWidth={1.6} />
        <rect x={crX - 13} y={200} width={26} height={19} rx={3} fill="#fdf8ec" stroke={TINTA} strokeWidth={2.4} />
        <rect x={crX - 13} y={200} width={26} height={6} rx={2} fill={cor} stroke={TINTA} strokeWidth={1.6} />
        <g transform={des(crX)}>
          <text x={crX} y={215} fontFamily={FONTE} fontWeight={800} fontSize={m.nome.length > 6 ? 5.2 : 6.6} textAnchor="middle" fill="#2a1d14">{m.nome.toUpperCase()}</text>
        </g>
      </g>
    </g>
  );

  // ---------- cabelos e acessórios novos ----------
  const cc = v.corCabelo;
  const tras: React.ReactNode[] = [];
  const frente: React.ReactNode[] = [];
  if (ex.has('ondulado')) {
    const mx = Math.sin(t / 11) * 3;
    tras.push(
      <g key="ond-t">
        {F(`M50 96 C34 40 84 28 110 30 C138 28 188 40 172 96 C192 140 ${178 + mx} 190 ${190 + mx} 236 C${170 + mx} 262 ${150 + mx} 250 140 236 L80 236 C${70 - mx} 252 ${46 - mx} 262 ${30 - mx} 236 C${42 - mx} 190 28 140 50 96 Z`, cc, {rimX: 150})}
        <path d={`M42 140 q-6 30 6 60 M178 140 q8 30 -4 60 M56 120 q-10 40 2 80`} stroke={escurece(cc, 0.4)} strokeWidth={3} fill="none" strokeLinecap="round" />
      </g>,
    );
    frente.push(
      <g key="ond-f">
        {F(`M50 116 C40 54 80 36 114 38 C150 40 182 60 170 116 C164 92 150 74 128 66 C118 82 98 74 92 70 C84 86 66 96 58 112 C56 114 52 116 50 116 Z`, cc, {rimX: 140})}
        {F(`M52 104 C40 140 46 180 38 214 Q54 212 62 190 C62 160 62 130 68 108 Z`, cc, {rim: false})}
        {F(`M168 104 C180 140 174 180 184 214 Q166 212 158 190 C158 160 158 130 152 108 Z`, cc, {rimX: 158})}
        <path d="M80 52 Q104 42 132 48 M150 70 q10 14 12 30" stroke={clareia(cc, 0.35)} strokeWidth={4.2} fill="none" strokeLinecap="round" opacity={0.7} />
      </g>,
    );
  }
  if (ex.has('tiara')) {
    frente.push(
      <g key="tiara">
        <path d="M58 82 Q110 44 162 82" stroke={TINTA} strokeWidth={13} fill="none" strokeLinecap="round" />
        <path d="M58 82 Q110 44 162 82" stroke="#facc15" strokeWidth={7.5} fill="none" strokeLinecap="round" />
        <path d="M80 66 Q110 52 140 66" stroke="#fff7c2" strokeWidth={2.4} fill="none" strokeLinecap="round" />
        <g transform={`translate(146 66) rotate(${18 + Math.sin(t / 13) * 4})`}>
          <path d="M0 0 L-16 -11 Q-20 0 -16 11 Z M0 0 L16 -11 Q20 0 16 11 Z" fill="#facc15" stroke={TINTA} strokeWidth={3} strokeLinejoin="round" />
          <circle r={5} fill="#eab308" stroke={TINTA} strokeWidth={2.6} />
        </g>
      </g>,
    );
  }
  if (ex.has('sardas')) {
    frente.push(
      <g key="sardas" fill="#b5562c" opacity={0.75}>
        {[[-38, 128], [-30, 133], [-42, 136], [-33, 140], [38, 128], [30, 133], [42, 136], [33, 140], [-6, 126], [6, 126]].map(([dx, yy], i) => (
          <circle key={i} cx={CX + dx} cy={yy} r={1.8} />
        ))}
      </g>,
    );
  }
  if (ex.has('flor')) {
    const flor = (fx: number, fy: number, r: number, i: number) => (
      <g key={'fl' + i} transform={`translate(${fx} ${fy}) rotate(${i * 30 + Math.sin(t / 15 + i) * 6})`}>
        {[0, 72, 144, 216, 288].map((a) => (
          <ellipse key={a} cx={0} cy={-r * 0.62} rx={r * 0.45} ry={r * 0.62} transform={`rotate(${a})`} fill="#fbcfe8" stroke={TINTA} strokeWidth={2.2} />
        ))}
        <circle r={r * 0.3} fill="#f472b6" stroke={TINTA} strokeWidth={2} />
        <circle cx={-r * 0.08} cy={-r * 0.1} r={r * 0.1} fill="#fde68a" />
      </g>
    );
    frente.push(<g key="flor">{flor(86, 30, 15, 0)}{flor(70, 46, 11, 1)}{flor(100, 20, 9, 2)}</g>);
  }
  if (ex.has('chiquinhas')) {
    const pula = Math.sin(t / 7) * 3;
    const puff = (s: -1 | 1) => {
      const px = CX + s * 70;
      const py = 64 + pula * (s > 0 ? 1 : -1) * 0.6;
      return (
        <g key={'pf' + s}>
          {[[0, 0, 30], [s * 12, -16, 20], [s * 16, 14, 20], [s * -6, 20, 16], [s * -4, -22, 16]].map(([dx, dy, r], i) => (
            <circle key={'o' + i} cx={px + dx} cy={py + dy} r={r + 3.6} fill={TINTA} />
          ))}
          {[[0, 0, 30], [s * 12, -16, 20], [s * 16, 14, 20], [s * -6, 20, 16], [s * -4, -22, 16]].map(([dx, dy, r], i) => (
            <circle key={'f' + i} cx={px + dx} cy={py + dy} r={r} fill={cc} />
          ))}
          <path d={`M${px - 14} ${py - 12} q8 -8 18 -4 M${px + s * 6} ${py + 8} q6 4 10 0`} stroke="#4a3a5a" strokeWidth={3} fill="none" strokeLinecap="round" />
        </g>
      );
    };
    tras.push(<g key="chq-t">{puff(-1)}{puff(1)}</g>);
    frente.push(
      <g key="chq-f">
        {F(`M52 108 C44 56 78 40 110 40 C142 40 176 56 168 108 C160 88 146 76 128 72 C120 78 100 78 92 72 C74 76 60 88 52 108 Z`, cc, {rimX: 130, sh: '#0b0610'})}
        <path d="M110 42 L110 72" stroke="#4a3a5a" strokeWidth={2.6} strokeLinecap="round" />
        <path d="M78 54 Q94 46 106 46 M116 46 Q132 46 146 56" stroke="#5b4a6e" strokeWidth={3.6} fill="none" strokeLinecap="round" opacity={0.8} />
        {([-1, 1] as const).map((s) => (
          <g key={s}>
            <ellipse cx={CX + s * 48} cy={70} rx={8} ry={11} fill="#facc15" stroke={TINTA} strokeWidth={3} transform={`rotate(${s * 30} ${CX + s * 48} 70)`} />
            <circle cx={CX + s * 52} cy={60} r={4.2} fill="#fde047" stroke={TINTA} strokeWidth={2.2} />
          </g>
        ))}
      </g>,
    );
  }
  if (ex.has('gorro')) {
    const pp = Math.sin(t / 8) * 4;
    frente.push(
      <g key="gorro">
        <path d={`M110 22 q${pp * 0.4} -8 ${pp} -14`} stroke={TINTA} strokeWidth={4} fill="none" />
        <defs><clipPath id={base + 'gr'}><path d="M50 96 C44 40 80 20 110 20 C140 20 176 40 170 96 Z" /></clipPath></defs>
        {F('M50 96 C44 40 80 20 110 20 C140 20 176 40 170 96 Z', '#0e7490', {rimX: 140})}
        <g clipPath={`url(#${base}gr)`}>
          {[40, 58].map((yy) => <rect key={yy} x={40} y={yy} width={140} height={9} fill="#f8fafc" opacity={0.95} />)}
          <path d="M80 30 L76 96 M100 22 L98 96 M120 22 L122 96 M140 30 L146 96" stroke="#0b5566" strokeWidth={2} opacity={0.5} />
        </g>
        <path d="M50 96 C44 40 80 20 110 20 C140 20 176 40 170 96 Z" fill="none" stroke={TINTA} strokeWidth={3.6} />
        {F('M46 84 Q110 70 174 84 L176 104 Q110 92 44 104 Z', '#155e75', {rimX: 150, sw: 3.4})}
        <path d="M60 86 l-1 14 M74 83 l-1 14 M88 81 l0 13 M102 80 l0 13 M116 80 l0 13 M130 81 l1 13 M144 83 l1 13 M158 85 l1 14" stroke="#0b3f4f" strokeWidth={2.4} strokeLinecap="round" />
        <g transform={`translate(${110 + pp} ${12 - Math.abs(pp) * 0.3})`}>
          {[0, 45, 90, 135, 180, 225, 270, 315].map((a) => (
            <circle key={a} cx={Math.cos((a * Math.PI) / 180) * 9} cy={Math.sin((a * Math.PI) / 180) * 9} r={8} fill={TINTA} />
          ))}
          {[0, 45, 90, 135, 180, 225, 270, 315].map((a) => (
            <circle key={'b' + a} cx={Math.cos((a * Math.PI) / 180) * 8} cy={Math.sin((a * Math.PI) / 180) * 8} r={6} fill="#f8fafc" />
          ))}
          <circle r={9} fill="#f8fafc" />
          <circle cx={-3} cy={-3} r={3} fill="#ffffff" />
        </g>
        <path d="M58 104 q-4 10 0 18 M64 104 q-2 8 2 14 M162 104 q4 10 0 18" stroke={TINTA} strokeWidth={6} fill="none" strokeLinecap="round" />
        <path d="M58 104 q-4 10 0 18 M64 104 q-2 8 2 14 M162 104 q4 10 0 18" stroke={cc} strokeWidth={3} fill="none" strokeLinecap="round" />
      </g>,
    );
  }
  if (ex.has('tinta')) {
    frente.push(
      <g key="tinta">
        <path d="M72 140 q4 -5 9 -2 q5 -1 4 5 q3 5 -4 6 q-3 4 -7 0 q-5 -1 -2 -9 Z" fill="#1e3a8a" opacity={0.8} />
        <path d="M78 150 q1 6 -1 10" stroke="#1e3a8a" strokeWidth={2.4} strokeLinecap="round" opacity={0.8} />
        <circle cx={88} cy={150} r={1.8} fill="#1e3a8a" opacity={0.8} />
        <circle cx={68} cy={150} r={1.4} fill="#1e3a8a" opacity={0.8} />
      </g>,
    );
  }
  if (ex.has('topete')) {
    const fl = (i: number) => Math.sin(t / 4.3 + i * 1.7) * 3;
    const topD = `M50 110 C38 70 56 44 76 40 C70 26 80 8 92 4 C92 18 98 24 104 26 C102 8 116 -12 132 -16 C126 0 130 14 138 22 C144 12 156 8 166 10 C158 22 160 36 170 54 C178 72 174 92 170 110 C162 92 150 82 136 80 C120 90 100 84 90 80 C76 86 60 94 50 110 Z`;
    frente.push(
      <g key="topete">
        <g transform={`translate(0 ${fl(0) * 0.3})`}>
          {F(topD, cc, {rimX: 128, sh: '#9a2a10'})}
          <path d={`M92 30 C96 40 100 46 110 52 M126 6 C ${120 + fl(1)} 24 120 36 130 52 M150 22 C146 34 150 46 160 60`} stroke="#ffb03a" strokeWidth={5} fill="none" strokeLinecap="round" />
          <path d={`M100 62 q10 -8 24 -4`} stroke="#ffd27a" strokeWidth={3.4} fill="none" strokeLinecap="round" opacity={0.9} />
          <circle cx={128 + fl(2)} cy={-24 + fl(3)} r={2.4} fill="#ffb03a" opacity={0.85} />
          <circle cx={96 - fl(1)} cy={-8 + fl(2)} r={1.8} fill="#ffd27a" opacity={0.8} />
        </g>
      </g>,
    );
  }
  if (ex.has('fuligem')) {
    frente.push(<path key="fuligem" d="M134 138 q10 -4 22 2 M138 146 q8 -2 14 1" stroke="#3f3a36" strokeWidth={4} fill="none" strokeLinecap="round" opacity={0.55} />);
  }
  if (ex.has('bone')) {
    frente.push(
      <g key="bone">
        {F('M128 40 Q176 22 200 46 Q196 58 168 60 Q150 54 128 56 Z', '#dc2626', {rimX: 160, sw: 3.4})}
        {F('M50 100 C44 48 80 30 110 30 C140 30 176 48 170 100 C150 86 128 82 110 82 C92 82 70 86 50 100 Z', '#ef4444', {rimX: 140})}
        <path d="M110 30 L110 82 M80 38 Q74 62 72 88 M140 38 Q146 62 148 88" stroke="#991b1b" strokeWidth={2.4} fill="none" strokeLinecap="round" />
        <circle cx={110} cy={31} r={5} fill="#ef4444" stroke={TINTA} strokeWidth={2.4} />
        {/* abertura de trás (virada pra frente) com tufo de cabelo */}
        <path d="M92 82 Q110 64 128 82 Z" fill={cc} stroke={TINTA} strokeWidth={3} strokeLinejoin="round" />
        <path d="M98 82 q4 -10 10 -12 M112 70 q6 4 8 12" stroke="#3a2e26" strokeWidth={2.4} fill="none" strokeLinecap="round" />
        <rect x={88} y={82} width={44} height={7} rx={3} fill="#fde047" stroke={TINTA} strokeWidth={2.4} />
        {/* raio na lateral */}
        <path d="M152 56 l-9 14 l7 0 l-6 13 l14 -17 l-7 0 l6 -10 Z" fill="#fde047" stroke={TINTA} strokeWidth={2.2} strokeLinejoin="round" />
        <path d="M54 98 Q48 116 56 130 L64 104 Z M166 98 Q172 116 164 130 L156 104 Z" fill={cc} stroke={TINTA} strokeWidth={3} strokeLinejoin="round" />
      </g>,
    );
  }
  if (ex.has('curativo')) {
    frente.push(
      <g key="curativo" transform="rotate(-18 112 128)">
        <rect x={98} y={123} width={28} height={10} rx={4} fill="#fcd9b0" stroke={TINTA} strokeWidth={2.2} />
        <rect x={107} y={124} width={10} height={8} fill="#f6c28d" />
        <circle cx={110} cy={127} r={0.9} fill="#b07a4a" /><circle cx={114} cy={129} r={0.9} fill="#b07a4a" />
      </g>,
    );
  }

  const w = larguraJogador(altura);
  const fid = base + 'cz';
  return (
    <svg x={x} y={y} width={w} height={altura} viewBox="0 0 220 400" overflow="visible" style={{overflow: 'visible', display: 'block'}}>
      {cinza && (
        <defs>
          <filter id={fid} x="-20%" y="-20%" width="140%" height="140%">
            <feColorMatrix type="matrix" values="0.21 0.5 0.08 0 0.08  0.21 0.5 0.08 0 0.08  0.21 0.5 0.08 0 0.1  0 0 0 0.85 0" />
          </filter>
        </defs>
      )}
      <g filter={cinza ? `url(#${fid})` : undefined}>
        <g transform={virada ? `translate(${CX * 2} 0) scale(-1 1)` : undefined}>
          {tras.length > 0 && <g transform={cabecaT}>{tras}</g>}
        </g>
        <Pessoa v={v} estado={estado} frame={frame} semente={semente} olhar={olhar} altura={400} virada={virada} fala={fala} gesto={gesto} />
        <g transform={virada ? `translate(${CX * 2} 0) scale(-1 1)` : undefined}>
          {uniforme && (
            <g transform={troncoT}>
              {colete}
              {braco(bR, 1)}
              {frenteL && braco(bL, -1)}
            </g>
          )}
          {frente.length > 0 && <g transform={cabecaT}>{frente}</g>}
        </g>
      </g>
    </svg>
  );
};

// Rostinho recortado num círculo (HUD, placar). 'morta' vira o rosto parado em cinza (quem chama desenha o X).
export const RostoJogo: React.FC<{id: string; tam: number; estado?: Estado; frame?: number; x?: number; y?: number; cinza?: boolean}> = ({id, tam, estado = 'normal', frame = 0, x = 0, y = 0, cinza = false}) => {
  const cid = 'rj' + useId().replace(/[^a-zA-Z0-9]/g, '');
  const k = (tam * 0.92) / 150;
  return (
    <svg x={x} y={y} width={tam} height={tam} viewBox={`0 0 ${tam} ${tam}`} overflow="hidden">
      <defs><clipPath id={cid}><circle cx={tam / 2} cy={tam / 2} r={tam / 2 - 1} /></clipPath></defs>
      <g clipPath={`url(#${cid})`}>
        <Jogador id={id} estado={estado === 'morta' ? 'normal' : estado} frame={estado === 'morta' ? 0 : frame} altura={400 * k} x={-34 * k} y={-30 * k} uniforme={false} cinza={cinza || estado === 'morta'} />
      </g>
    </svg>
  );
};

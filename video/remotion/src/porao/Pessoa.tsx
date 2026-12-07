// Personagens humanos CARTOON do "Porão" (cada IA tem um visual fixo). Tudo em SVG desenhado, sem emoji.
// Luz de lampião: sombra chapada do lado esquerdo, rim light laranja do lado direito, contorno grosso.
import React, {useId} from 'react';

export type Cabelo = 'curto' | 'longo' | 'coque' | 'rabo' | 'cacheado' | 'careca' | 'chapeu' | 'franja';
export type Extra = 'oculos' | 'barba' | 'bigode' | 'lenco' | 'macacao' | 'avental' | 'xale' | 'suspensorio';

export type Visual = {
  pele: string;
  cabelo: Cabelo;
  corCabelo: string;
  camisa: string;
  calca: string;
  sapato: string;
  extras?: Extra[];
  saia?: boolean;
  // opcionais (enriquecem o desenho)
  olhos?: string; // cor da íris
  cilios?: boolean;
  corpo?: number; // largura do corpo (1 = normal)
  mangaCurta?: boolean;
  longa?: boolean; // vestido até a canela
  mandibula?: 'largo' | 'normal' | 'fino';
  brincos?: boolean;
  colar?: boolean;
  rugas?: boolean;
  sorrisoCanto?: boolean; // sorriso de canto (esperta)
  bolsa?: boolean; // alça de bolsa cruzada (estudiosa)
  relogio?: boolean;
  nervoso?: boolean; // pinga suor de vez em quando
};

export type Estado =
  | 'normal' | 'falando' | 'pensando' | 'susto' | 'morta' | 'sorriso' | 'brava'
  | 'apontando' | 'cochichando' | 'desconfiada' | 'chorando';

// Visual fixo de cada IA do elenco (a cor da camisa é a cor da IA no vídeo)
export const VISUAIS: Record<string, Visual> = {
  minimax: {pele: '#e8b48a', cabelo: 'curto', corCabelo: '#1f1a17', camisa: '#f97316', calca: '#4b5563', sapato: '#3a2a1e', extras: ['oculos', 'suspensorio'], olhos: '#3b2a1c', corpo: 0.92, mandibula: 'fino', nervoso: true},
  sonnet: {pele: '#f1c6a0', cabelo: 'coque', corCabelo: '#aeb4bd', camisa: '#c2410c', calca: '#7c2d12', sapato: '#2b1d14', extras: ['xale', 'avental'], saia: true, longa: true, olhos: '#4b6a88', cilios: true, corpo: 1.06, rugas: true, colar: true, mandibula: 'normal'},
  qwen: {pele: '#d9a173', cabelo: 'longo', corCabelo: '#3b2417', camisa: '#8b5cf6', calca: '#1e3a5f', sapato: '#3a2a1e', olhos: '#5a3a24', cilios: true, bolsa: true, mandibula: 'fino'},
  luna: {pele: '#f3d2b3', cabelo: 'rabo', corCabelo: '#e7b860', camisa: '#84cc16', calca: '#365314', sapato: '#4a3524', extras: ['lenco'], saia: true, olhos: '#2f7fb0', cilios: true, mangaCurta: true, mandibula: 'fino'},
  mimo: {pele: '#a8714c', cabelo: 'cacheado', corCabelo: '#24150d', camisa: '#ef4444', calca: '#3f3f46', sapato: '#2b1d14', olhos: '#2b1a10', cilios: true, brincos: true, sorrisoCanto: true, mangaCurta: true, mandibula: 'normal'},
  glm: {pele: '#c98b63', cabelo: 'chapeu', corCabelo: '#5b3a22', camisa: '#10b981', calca: '#3b5b8a', sapato: '#3a2a1e', extras: ['barba', 'macacao'], olhos: '#3a2a1e', corpo: 1.22, mangaCurta: true, mandibula: 'largo'},
  deepseek: {pele: '#7a4a2e', cabelo: 'franja', corCabelo: '#120c08', camisa: '#3b82f6', calca: '#57534e', sapato: '#221811', extras: ['bigode'], olhos: '#1d120b', corpo: 1.04, mandibula: 'largo', relogio: true},
};

const TRACO = '#2a1d14';
const RIM = '#ff9a3c';
const CX = 110;

type P = [number, number];
type Tipo = 'aberta' | 'punho' | 'apontar';

// ---------- cores ----------
const rgb = (c: string): [number, number, number] => {
  const h = c.replace('#', '');
  const f = h.length === 3 ? h.split('').map((x) => x + x).join('') : h;
  return [parseInt(f.slice(0, 2), 16), parseInt(f.slice(2, 4), 16), parseInt(f.slice(4, 6), 16)];
};
const mix = (a: string, b: string, t: number): string => {
  const [r1, g1, b1] = rgb(a);
  const [r2, g2, b2] = rgb(b);
  const f = (x: number, y: number) => Math.round(x + (y - x) * t).toString(16).padStart(2, '0');
  return `#${f(r1, r2)}${f(g1, g2)}${f(b1, b2)}`;
};
const sombra = (c: string) => mix(c, '#2a1240', 0.32);
const luz = (c: string) => mix(c, '#ffffff', 0.28);
const pelesombra = (c: string) => mix(c, '#7a2e3a', 0.3);

// ---------- cinemática (braço de 2 ossos) ----------
const A_UP = 46;
const A_LO = 44;
const ik = (S: P, Halvo: P, dir: P): P[] => {
  let H = Halvo;
  let dx = H[0] - S[0];
  let dy = H[1] - S[1];
  let d = Math.hypot(dx, dy);
  const max = A_UP + A_LO - 1;
  if (d > max) {
    H = [S[0] + (dx / d) * max, S[1] + (dy / d) * max];
    dx = H[0] - S[0];
    dy = H[1] - S[1];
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
  return [S, s1 >= s2 ? e1 : e2, H];
};

type Braco = {h: P; dir: P; mao: Tipo};

type Props = {
  v: Visual;
  estado?: Estado;
  frame?: number;
  semente?: number;
  olhar?: number; // -1 esquerda, 1 direita
  altura?: number; // px na tela (o desenho tem 400 de altura; os pés ficam no fundo)
  mascara?: Visual | null; // traidora usando o rosto/cabelo da vítima por cima do próprio corpo (com costura à mostra)
  sentada?: boolean; // cadeira de balanço (a dona)
  virada?: boolean; // espelha horizontalmente
  fala?: boolean; // mexe a boca mesmo em outro estado (ex.: apontando e falando)
  gesto?: boolean; // gesticula com os braços sem mexer a boca (a dona resmungando, quem reage)
};

export const Pessoa: React.FC<Props> = ({v, estado = 'normal', frame = 0, semente = 0, olhar = 0, altura = 280, mascara = null, sentada = false, virada = false, fala = false, gesto = false}) => {
  const base = 'pes' + useId().replace(/[^a-zA-Z0-9]/g, '');
  let nIds = 0;
  const nid = () => `${base}-${nIds++}`;

  const ex = new Set(v.extras ?? []);
  const rosto = mascara ?? v;
  const exR = new Set(rosto.extras ?? []);
  const k = v.corpo ?? 1;
  const morta = estado === 'morta';
  const t = frame + semente * 13;
  const falando = !morta && (estado === 'falando' || fala);
  const resp = morta ? 0 : Math.sin(t / 16) * 1.6;
  const ph = (frame + semente * 37) % 97;
  const piscar = morta ? 1 : ph < 2 ? 0.55 : ph < 4 ? 1 : ph < 6 ? 0.5 : 0;
  const boca = falando ? Math.min(1, 0.12 + 0.88 * Math.abs(Math.sin(t / 2.1)) * (0.65 + 0.35 * Math.abs(Math.sin(t / 6.7)))) : 0;
  const tremor = estado === 'susto' ? Math.sin(frame * 2.7 + semente) * 1.5 : 0;
  const w = (altura * 220) / 400;

  const skin = v.pele;
  const skinSh = pelesombra(skin);
  const faceSkin = rosto.pele;
  const faceSh = pelesombra(faceSkin);

  // ---------- forma com sombra chapada + rim light + contorno ----------
  const F = (d: string, fill: string, o: {sw?: number; rim?: boolean; sh?: string | null; dx?: number; dy?: number; cx?: number; rw?: number} = {}) => {
    const id = nid();
    const rw = o.rw ?? 36;
    const shc = o.sh === undefined ? sombra(fill) : o.sh;
    const sw = o.sw ?? 3.6;
    return (
      <g>
        <defs>
          <clipPath id={id}><path d={d} /></clipPath>
          {rw > 0 ? (
            <>
              <linearGradient id={id + 'g'} gradientUnits="userSpaceOnUse" x1={o.cx ?? CX} y1={0} x2={(o.cx ?? CX) + rw} y2={0}>
                <stop offset="0" stopColor="#000" />
                <stop offset="1" stopColor="#fff" />
              </linearGradient>
              <mask id={id + 'm'} maskUnits="userSpaceOnUse" x={-300} y={-300} width={900} height={1200}>
                <rect x={-300} y={-300} width={900} height={1200} fill={`url(#${id}g)`} />
              </mask>
            </>
          ) : (
            <clipPath id={id + 'r'}><rect x={o.cx ?? CX} y={-200} width={400} height={900} /></clipPath>
          )}
        </defs>
        <path d={d} fill={shc ?? fill} />
        {shc && (
          <g clipPath={`url(#${id})`}>
            <path d={d} fill={fill} transform={`translate(${o.dx ?? 9} ${o.dy ?? -2})`} />
          </g>
        )}
        {o.rim !== false && (
          <g clipPath={`url(#${id})`}>
            <g {...(rw > 0 ? {mask: `url(#${id}m)`} : {clipPath: `url(#${id}r)`})}>
              <path d={d} fill="none" stroke={RIM} strokeWidth={9} opacity={0.8} />
            </g>
          </g>
        )}
        <path d={d} fill="none" stroke={TRACO} strokeWidth={sw} strokeLinejoin="round" strokeLinecap="round" />
      </g>
    );
  };
  const E = (cx: number, cy: number, rx: number, ry: number, fill: string, o: {sw?: number; rim?: boolean; sh?: string | null; dx?: number; rw?: number} = {}) =>
    F(`M${cx - rx} ${cy} A${rx} ${ry} 0 1 1 ${cx + rx} ${cy} A${rx} ${ry} 0 1 1 ${cx - rx} ${cy} Z`, fill, {rw: 0, ...o, cx});

  // ---------- membro com contorno (braço/perna) ----------
  const limb = (pts: P[], wd: number, cores: string[], rim = true) => {
    const d = pts.map((p, i) => `${i ? 'L' : 'M'}${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join(' ');
    const segs = pts.slice(0, -1).map((p, i) => ({a: p, b: pts[i + 1], c: cores[Math.min(i, cores.length - 1)]}));
    const sd = (s: {a: P; b: P}, ox: number, oy: number) => `M${(s.a[0] + ox).toFixed(1)} ${(s.a[1] + oy).toFixed(1)} L${(s.b[0] + ox).toFixed(1)} ${(s.b[1] + oy).toFixed(1)}`;
    return (
      <g strokeLinecap="round" strokeLinejoin="round" fill="none">
        <path d={d} stroke={TRACO} strokeWidth={wd + 7} />
        {segs.map((s, i) => <path key={'f' + i} d={sd(s, 0, 0)} stroke={s.c} strokeWidth={wd} />)}
        {segs.map((s, i) => <path key={'s' + i} d={sd(s, -wd * 0.26, wd * 0.2)} stroke={sombra(s.c)} strokeWidth={wd * 0.42} />)}
        {rim && segs.map((s, i) => <path key={'r' + i} d={sd(s, wd * 0.36, -wd * 0.1)} stroke={RIM} strokeWidth={wd * 0.22} opacity={0.75} />)}
      </g>
    );
  };

  // ---------- mão ----------
  const mao = (h: P, e: P, tipo: Tipo, key: string) => {
    const rot = (Math.atan2(h[1] - e[1], h[0] - e[0]) * 180) / Math.PI - 90;
    const dedo = (x1: number, y1: number, x2: number, y2: number, i: number) => (
      <g key={i} strokeLinecap="round">
        <path d={`M${x1} ${y1} L${x2} ${y2}`} stroke={TRACO} strokeWidth={9.5} />
        <path d={`M${x1} ${y1} L${x2} ${y2}`} stroke={skin} strokeWidth={5.2} />
      </g>
    );
    return (
      <g key={key} transform={`translate(${h[0].toFixed(1)} ${h[1].toFixed(1)}) rotate(${rot.toFixed(1)})`}>
        {tipo === 'aberta' && (
          <g>
            {dedo(-8, 8, -10, 21, 0)}
            {dedo(-2.5, 9, -3, 24, 1)}
            {dedo(3.5, 9, 4.5, 23, 2)}
            {dedo(9, 7, 12, 19, 3)}
            {dedo(-9, 0, -18, 8, 4)}
            <ellipse cx={0} cy={2} rx={11} ry={11} fill={skin} stroke={TRACO} strokeWidth={3} />
            <ellipse cx={-4} cy={4} rx={5} ry={7} fill={skinSh} opacity={0.5} />
          </g>
        )}
        {tipo === 'punho' && (
          <g>
            <ellipse cx={0} cy={4} rx={11.5} ry={11} fill={skin} stroke={TRACO} strokeWidth={3} />
            <path d="M-8 12 L8 12 M-8 7 Q-5 4 0 6 M0 6 Q5 4 8 7" stroke={TRACO} strokeWidth={2.2} fill="none" strokeLinecap="round" />
            <ellipse cx={-5} cy={3} rx={4} ry={6} fill={skinSh} opacity={0.45} />
            <path d="M-9 -2 Q-16 4 -10 12" stroke={TRACO} strokeWidth={2.5} fill="none" strokeLinecap="round" />
          </g>
        )}
        {tipo === 'apontar' && (
          <g>
            {dedo(0, 8, 0, 30, 0)}
            <ellipse cx={0} cy={3} rx={11.5} ry={10} fill={skin} stroke={TRACO} strokeWidth={3} />
            <path d="M-7 10 L7 10" stroke={TRACO} strokeWidth={2.2} strokeLinecap="round" />
            {dedo(-9, -1, -16, 7, 1)}
          </g>
        )}
      </g>
    );
  };

  // ---------- poses dos braços ----------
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
    case 'pensando':
      bR = {h: [CX + 14, 183], dir: [0.4, 1], mao: 'punho'};
      bL = {h: [CX + 18, 250], dir: [-0.2, 1], mao: 'punho'};
      break;
    case 'susto':
      bL = {h: [CX - 44 + tremor, 190 + tremor], dir: [-0.9, 0.5], mao: 'aberta'};
      bR = {h: [CX + 44 - tremor, 190 - tremor], dir: [0.9, 0.5], mao: 'aberta'};
      break;
    case 'brava':
      bL = {h: [CX - sh - 12, 266], dir: [-1, 0.1], mao: 'punho'};
      bR = {h: [CX + sh + 12, 266], dir: [1, 0.1], mao: 'punho'};
      break;
    case 'apontando':
      bR = {h: [CX + sh + 86, 206 + Math.sin(t / 5) * 2], dir: [0, 1], mao: 'apontar'};
      bL = {h: [CX - sh - 12, 266], dir: [-1, 0.1], mao: 'punho'};
      break;
    case 'cochichando':
      bR = {h: [CX + 54, 158 + Math.sin(t / 6) * 2], dir: [0.5, 1], mao: 'aberta'};
      break;
    case 'desconfiada':
      bL = {h: [CX + 28, 254], dir: [-0.2, 1], mao: 'punho'};
      bR = {h: [CX - 26, 258], dir: [0.2, 1], mao: 'punho'};
      break;
    case 'chorando':
      bR = {h: [CX + 38 + Math.sin(t / 3) * 3, 150], dir: [0.5, 1], mao: 'aberta'};
      break;
    case 'sorriso':
      bL = {h: [CX - 7, 264], dir: [-0.5, 1], mao: 'punho'};
      bR = {h: [CX + 7, 266], dir: [0.5, 1], mao: 'punho'};
      break;
    default:
      break;
  }
  // gesticular sem falar (sobrepõe a pose dos braços de estados calmos; na braveza, punho sacudindo)
  if (gesto && !morta && !falando && (estado === 'normal' || estado === 'sorriso' || estado === 'brava' || estado === 'desconfiada')) {
    const punho = estado === 'brava';
    bR = {h: [CX + sh + 30 + Math.cos(t / 4.2) * 12, 226 + Math.sin(t / 3.4) * 18], dir: [0.2, 1], mao: punho ? 'punho' : 'aberta'};
    if (Math.sin(t / 29) > 0) bL = {h: [CX - sh - 28 - Math.cos(t / 4.9) * 10, 238 + Math.sin(t / 3.9) * 14], dir: [-0.2, 1], mao: punho ? 'punho' : 'aberta'};
  }

  const camisaCor = v.camisa;
  const mangaCor = v.mangaCurta ? skin : camisaCor;

  const braco = (b: Braco, s: -1 | 1, key: string) => {
    const [S, E1, H] = ik(s < 0 ? SL : SR, b.h, b.dir);
    return (
      <g key={key}>
        {limb([S, E1, H], 17 * Math.min(1.15, 0.9 + k * 0.1), [camisaCor, mangaCor])}
        {mao(H, E1, b.mao, key + 'm')}
        {v.relogio && s < 0 && (
          <circle cx={(H[0] * 3 + E1[0]) / 4} cy={(H[1] * 3 + E1[1]) / 4} r={6.8} fill="#cbd5e1" stroke={TRACO} strokeWidth={2.6} />
        )}
      </g>
    );
  };
  const frenteL = bL.h[1] < 200;
  const frenteR = bR.h[1] < 200;

  // ---------- pernas e roupas de baixo ----------
  const pe = (x: number, s: number) => E(x + s * 4, 386, 18, 9, v.sapato, {dx: 4});
  const pernas = () => {
    if (sentada) {
      const sa = v.saia || v.longa;
      return (
        <g>
          {!sa && limb([[CX - 8, 328], [CX + 36, 332], [CX + 40, 372]], 25, [v.calca], false)}
          {!sa && limb([[CX + 6, 326], [CX + 54, 328], [CX + 58, 372]], 25, [v.calca], false)}
          {sa && limb([[CX + 36, 346], [CX + 40, 372]], 13, ['#8b8f98'], false)}
          {sa && limb([[CX + 54, 346], [CX + 58, 372]], 13, ['#8b8f98'], false)}
          {E(CX + 46, 378, 17, 9, v.sapato, {dx: 4})}
          {E(CX + 66, 378, 17, 9, v.sapato, {dx: 4})}
          {sa && F(`M${CX - 40 * k} 314 L${CX + 40 * k} 314 Q${CX + 64} 320 ${CX + 68} 344 L${CX + 64} 364 Q${CX + 14} 358 ${CX - 36 * k - 8} 346 Z`, v.calca, {cx: CX})}
        </g>
      );
    }
    if (v.longa) {
      return (
        <g>
          {limb([[CX - 13, 340], [CX - 15, 380]], 12, ['#8b8f98'], false)}
          {limb([[CX + 13, 340], [CX + 15, 380]], 12, ['#8b8f98'], false)}
          {pe(CX - 17, -1)}
          {pe(CX + 17, 1)}
          {F(`M${CX - 36 * k} 296 L${CX + 36 * k} 296 L${CX + 58 * k} 364 Q${CX} 378 ${CX - 58 * k} 364 Z`, v.calca, {cx: CX})}
          <path d={`M${CX - 14} 316 Q${CX - 20} 344 ${CX - 30} 366 M${CX + 8} 316 Q${CX + 12} 344 ${CX + 18} 370`} stroke={sombra(v.calca)} strokeWidth={3.2} fill="none" strokeLinecap="round" />
        </g>
      );
    }
    if (v.saia) {
      return (
        <g>
          {limb([[CX - 14, 340], [CX - 16, 380]], 14, [skin], false)}
          {limb([[CX + 14, 340], [CX + 16, 380]], 14, [skin], false)}
          {pe(CX - 18, -1)}
          {pe(CX + 18, 1)}
          {F(`M${CX - 34} 292 L${CX + 34} 292 L${CX + 56} 352 Q${CX} 366 ${CX - 56} 352 Z`, v.calca, {cx: CX})}
          <path d={`M${CX - 16} 302 L${CX - 26} 352 M${CX + 2} 304 L${CX + 2} 358 M${CX + 20} 302 L${CX + 30} 352`} stroke={sombra(v.calca)} strokeWidth={3} fill="none" strokeLinecap="round" />
          <path d={`M${CX - 55} 348 Q${CX} 362 ${CX + 55} 348`} stroke={luz(v.calca)} strokeWidth={3} fill="none" strokeLinecap="round" opacity={0.7} />
        </g>
      );
    }
    const lw = 25 * Math.min(1.2, 0.85 + k * 0.15);
    return (
      <g>
        {limb([[CX - 15 * k, 296], [CX - 17 * k, 340], [CX - 19 * k, 378]], lw, [v.calca], true)}
        {limb([[CX + 15 * k, 296], [CX + 17 * k, 340], [CX + 19 * k, 378]], lw, [v.calca], true)}
        {pe(CX - 20 * k, -1)}
        {pe(CX + 20 * k, 1)}
        <path d={`M${CX - 22 * k} 336 q6 5 12 2 M${CX + 12 * k} 338 q6 4 12 0`} stroke={sombra(v.calca)} strokeWidth={3} fill="none" strokeLinecap="round" />
      </g>
    );
  };

  // ---------- tronco ----------
  const torsoD = `M${CX - 30 * k} 192 Q${CX} 180 ${CX + 30 * k} 192 Q${CX + 42 * k} 196 ${CX + 40 * k} 218 L${CX + 36 * k} 302 Q${CX} 312 ${CX - 36 * k} 302 L${CX - 40 * k} 218 Q${CX - 42 * k} 196 ${CX - 30 * k} 192 Z`;
  const camisaBotao = v.cabelo === 'curto' || v.cabelo === 'franja' || v.cabelo === 'longo' || v.cabelo === 'cacheado';
  const tronco = () => (
    <g>
      {F(torsoD, camisaCor)}
      {!(ex.has('lenco') || ex.has('xale') || ex.has('macacao')) && (
        <path d={`M${CX - 17} 186 Q${CX} 214 ${CX + 17} 186 Q${CX} 192 ${CX - 17} 186 Z`} fill={skinSh} stroke={TRACO} strokeWidth={3} strokeLinejoin="round" />
      )}
      <path d={`M${CX - 22 * k} 244 q10 6 20 2 M${CX + 6 * k} 262 q12 6 24 0 M${CX - 28 * k} 280 q8 -4 14 0`} stroke={sombra(camisaCor)} strokeWidth={3.2} fill="none" strokeLinecap="round" />
      <path d={`M${CX + 14 * k} 214 q8 14 6 30`} stroke={luz(camisaCor)} strokeWidth={3} fill="none" strokeLinecap="round" opacity={0.6} />
      {(v.cabelo === 'curto' || v.cabelo === 'franja') && (
        <g stroke={TRACO} strokeWidth={3} strokeLinejoin="round" fill={luz(camisaCor)}>
          <path d={`M${CX - 4} 200 L${CX - 24} 186 L${CX - 20} 206 Z`} />
          <path d={`M${CX + 4} 200 L${CX + 24} 186 L${CX + 20} 206 Z`} />
        </g>
      )}
      {camisaBotao && !ex.has('macacao') && (
        <g fill={luz(camisaCor)} stroke={TRACO} strokeWidth={2}>
          <circle cx={CX} cy={226} r={2.6} />
          <circle cx={CX} cy={252} r={2.6} />
          <circle cx={CX} cy={278} r={2.6} />
        </g>
      )}
      {ex.has('suspensorio') && (
        <g>
          {F(`M${CX - 37 * k} 272 L${CX + 37 * k} 272 L${CX + 37 * k} 304 Q${CX} 314 ${CX - 37 * k} 304 Z`, v.calca, {cx: CX})}
          <g strokeLinecap="round" fill="none">
            <path d={`M${CX - 22 * k} 190 L${CX - 20 * k} 276 M${CX + 22 * k} 190 L${CX + 20 * k} 276`} stroke={TRACO} strokeWidth={11} />
            <path d={`M${CX - 22 * k} 190 L${CX - 20 * k} 276 M${CX + 22 * k} 190 L${CX + 20 * k} 276`} stroke="#7a4a28" strokeWidth={6} />
            <path d={`M${CX + 22 * k + 2} 190 L${CX + 20 * k + 2} 276`} stroke={RIM} strokeWidth={1.8} opacity={0.8} />
          </g>
          <g fill="#d4a54a" stroke={TRACO} strokeWidth={2}>
            <circle cx={CX - 20 * k} cy={277} r={4} />
            <circle cx={CX + 20 * k} cy={277} r={4} />
          </g>
          <path d={`M${CX + 4} 220 l18 0 l0 18 q-9 6 -18 0 z`} fill={luz(camisaCor)} stroke={TRACO} strokeWidth={2.6} strokeLinejoin="round" />
          <path d={`M${CX + 9} 220 l1 -9 M${CX + 17} 220 l-1 -10`} stroke="#2563eb" strokeWidth={3} strokeLinecap="round" />
          <path d={`M${CX + 17} 220 l-1 -10`} stroke="#dc2626" strokeWidth={3} strokeLinecap="round" />
        </g>
      )}
      {ex.has('macacao') && (
        <g>
          {F(`M${CX - 26 * k} 222 L${CX + 26 * k} 222 L${CX + 37 * k} 304 Q${CX} 314 ${CX - 37 * k} 304 Z`, v.calca, {cx: CX})}
          <path d={`M${CX - 24 * k} 222 L${CX - 30 * k} 190 M${CX + 24 * k} 222 L${CX + 30 * k} 190`} stroke={TRACO} strokeWidth={13} strokeLinecap="round" />
          <path d={`M${CX - 24 * k} 222 L${CX - 30 * k} 190 M${CX + 24 * k} 222 L${CX + 30 * k} 190`} stroke={v.calca} strokeWidth={8} strokeLinecap="round" />
          <circle cx={CX - 24 * k} cy={226} r={4.5} fill="#d4a54a" stroke={TRACO} strokeWidth={2.4} />
          <circle cx={CX + 24 * k} cy={226} r={4.5} fill="#d4a54a" stroke={TRACO} strokeWidth={2.4} />
          <path d={`M${CX - 14 * k} 250 L${CX + 14 * k} 250 L${CX + 14 * k} 276 Q${CX} 282 ${CX - 14 * k} 276 Z`} fill={sombra(v.calca)} stroke={TRACO} strokeWidth={2.8} strokeLinejoin="round" />
          <path d={`M${CX - 30 * k} 232 L${CX - 33 * k} 296 M${CX + 30 * k} 232 L${CX + 33 * k} 296`} stroke={luz(v.calca)} strokeWidth={2.2} strokeDasharray="5 4" fill="none" />
          <path d={`M${CX - 22 * k} 296 q8 6 16 2 M${CX + 8 * k} 292 q8 6 14 0`} stroke={sombra(v.calca)} strokeWidth={3} fill="none" strokeLinecap="round" />
        </g>
      )}
      {v.bolsa && (
        <g>
          <path d={`M${CX - 30 * k} 194 L${CX + 38 * k} 296`} stroke={TRACO} strokeWidth={11} strokeLinecap="round" />
          <path d={`M${CX - 30 * k} 194 L${CX + 38 * k} 296`} stroke="#8a5a30" strokeWidth={6} strokeLinecap="round" />
          <rect x={CX - 3} y={236} width={10} height={9} rx={2} fill="#d4a54a" stroke={TRACO} strokeWidth={2.2} transform={`rotate(34 ${CX + 2} 240)`} />
        </g>
      )}
      {ex.has('avental') && (
        <g>
          {F(`M${CX - 24} 228 Q${CX} 220 ${CX + 24} 228 L${CX + 32} 300 Q${CX} 308 ${CX - 32} 300 Z`, '#f5ecd7', {cx: CX, sh: '#d9cba8'})}
          <path d={`M${CX - 24} 228 L${CX - 30} 196 M${CX + 24} 228 L${CX + 30} 196`} stroke={TRACO} strokeWidth={8} strokeLinecap="round" />
          <path d={`M${CX - 24} 228 L${CX - 30} 196 M${CX + 24} 228 L${CX + 30} 196`} stroke="#f5ecd7" strokeWidth={4} strokeLinecap="round" />
          <path d={`M${CX - 32} 300 q4 8 8 0 q4 8 8 0 q4 8 8 0 q4 8 8 0 q4 8 8 0 q4 8 8 0 q4 8 8 0 q4 8 8 0`} stroke={TRACO} strokeWidth={2.6} fill="#f5ecd7" strokeLinejoin="round" />
          <path d={`M${CX - 12} 262 L${CX + 12} 262 L${CX + 12} 282 L${CX - 12} 282 Z`} fill="#eadfc0" stroke={TRACO} strokeWidth={2.6} strokeLinejoin="round" />
        </g>
      )}
      {ex.has('xale') && (
        <g>
          {F(`M${CX - 46 * k} 200 Q${CX - 34 * k} 180 ${CX} 184 Q${CX + 34 * k} 180 ${CX + 46 * k} 200 Q${CX + 52 * k} 238 ${CX + 22} 262 L${CX} 232 L${CX - 22} 262 Q${CX - 52 * k} 238 ${CX - 46 * k} 200 Z`, '#b7791f', {cx: CX})}
          <path d={`M${CX - 38 * k} 212 q6 10 14 12 M${CX + 26 * k} 208 q-4 14 -12 22 M${CX - 14} 240 q4 -4 10 -2`} stroke={sombra('#b7791f')} strokeWidth={3} fill="none" strokeLinecap="round" />
          <path d={`M${CX - 20} 196 l10 18 M${CX + 20} 196 l-10 18 M${CX - 34 * k} 202 l8 14 M${CX + 34 * k} 202 l-8 14`} stroke={luz('#b7791f')} strokeWidth={2.4} strokeLinecap="round" opacity={0.55} />
          {[-18, -9, 0, 9, 18].map((o, i) => (
            <g key={i}>
              <path d={`M${CX + o} ${i === 2 ? 233 : 252} q${Math.sin(t / 14 + i) * 2} 9 ${Math.sin(t / 14 + i + 1) * 3} 16`} stroke={TRACO} strokeWidth={4.6} fill="none" strokeLinecap="round" />
              <path d={`M${CX + o} ${i === 2 ? 233 : 252} q${Math.sin(t / 14 + i) * 2} 9 ${Math.sin(t / 14 + i + 1) * 3} 16`} stroke="#d69e2e" strokeWidth={2} fill="none" strokeLinecap="round" />
            </g>
          ))}
        </g>
      )}
      {ex.has('lenco') && (
        <g>
          {F(`M${CX - 24} 190 Q${CX} 178 ${CX + 24} 190 L${CX + 8} 222 Q${CX} 232 ${CX - 8} 222 Z`, '#facc15', {cx: CX})}
          <circle cx={CX} cy={202} r={7} fill="#eab308" stroke={TRACO} strokeWidth={3} />
          <path d={`M${CX + 4} 206 L${CX + 20 + Math.sin(t / 9) * 2} ${232 + Math.sin(t / 7)} L${CX + 4} 224 Z`} fill="#facc15" stroke={TRACO} strokeWidth={2.8} strokeLinejoin="round" />
          <g fill="#d97706"><circle cx={CX - 12} cy={200} r={1.8} /><circle cx={CX + 14} cy={198} r={1.8} /><circle cx={CX - 4} cy={214} r={1.8} /></g>
        </g>
      )}
      {v.colar && (
        <g fill="#f8fafc" stroke={TRACO} strokeWidth={1.8}>
          {[-14, -9, -3, 3, 9, 14].map((o, i) => (
            <circle key={i} cx={CX + o} cy={206 + 7 * Math.cos(o / 9)} r={2.6} />
          ))}
        </g>
      )}
    </g>
  );

  // ---------- cabeça ----------
  const jawN = rosto.mandibula ?? 'normal';
  const jw = jawN === 'largo' ? 44 : jawN === 'fino' ? 26 : 35;
  const R = jawN === 'largo' ? 58 : 56;
  const headD = `M${CX - R} 106 C${CX - R} 64 ${CX - 36} 48 ${CX} 48 C${CX + 36} 48 ${CX + R} 64 ${CX + R} 106 C${CX + R} 142 ${CX + jw} 168 ${CX} 168 C${CX - jw} 168 ${CX - R} 142 ${CX - R} 106 Z`;

  const hair = (c: string, tipo: Cabelo): {tras: React.ReactNode; frente: React.ReactNode} => {
    const sc = sombra(c);
    const hl = luz(c);
    const mexe = Math.sin(t / 9) * 4;
    switch (tipo) {
      case 'curto':
        return {
          tras: null,
          frente: (
            <g>
              {F(`M52 108 C42 60 70 38 110 38 C150 38 178 60 168 108 C160 92 154 82 146 78 C130 90 118 78 108 72 C94 84 76 86 64 82 C58 90 54 98 52 108 Z`, c, {cx: 110, sh: sc})}
              {F(`M100 42 C96 26 112 20 122 28 C112 28 110 34 112 42 Z`, c, {cx: 110, sh: sc, sw: 3})}
              <path d="M78 54 Q96 44 122 47" stroke={hl} strokeWidth={4.5} fill="none" strokeLinecap="round" opacity={0.55} />
            </g>
          ),
        };
      case 'franja':
        return {
          tras: null,
          frente: (
            <g>
              {F(`M50 110 C40 58 70 36 110 36 C150 36 180 58 170 110 L164 88 L156 94 L150 74 L138 86 L128 70 L116 84 L106 68 L94 84 L84 70 L74 86 L66 76 L58 94 Z`, c, {cx: 110, sh: '#05030a'})}
              <path d="M76 50 Q98 40 128 44" stroke="#4b5563" strokeWidth={4.5} fill="none" strokeLinecap="round" opacity={0.7} />
            </g>
          ),
        };
      case 'longo':
        return {
          tras: F(`M48 104 C38 44 80 32 110 32 C140 32 182 44 172 104 L184 238 Q160 264 134 248 L86 248 Q60 264 36 238 Z`, c, {cx: 110, sh: sc}),
          frente: (
            <g>
              {F(`M50 112 C42 60 72 40 110 40 C150 40 178 60 170 112 C160 86 142 66 114 62 C94 74 68 92 50 112 Z`, c, {cx: 110, sh: sc})}
              {F(`M52 108 C38 146 40 196 48 236 Q64 232 66 206 C60 172 62 134 68 110 Z`, c, {cx: 52, sh: sc, rim: false})}
              {F(`M168 108 C182 146 180 196 172 236 Q156 232 154 206 C160 172 158 134 152 110 Z`, c, {cx: 160, sh: sc})}
              <path d="M80 52 Q100 44 126 48" stroke={hl} strokeWidth={4.5} fill="none" strokeLinecap="round" opacity={0.5} />
              <g transform="rotate(-24 168 100)">
                <rect x={160} y={84} width={26} height={7} rx={2} fill="#facc15" stroke={TRACO} strokeWidth={2.4} />
                <path d="M186 84 L194 87.5 L186 91 Z" fill="#f3d2b3" stroke={TRACO} strokeWidth={2} />
                <rect x={160} y={84} width={6} height={7} fill="#f472b6" stroke={TRACO} strokeWidth={2} />
              </g>
            </g>
          ),
        };
      case 'rabo':
        return {
          tras: (
            <g>
              <g transform={`rotate(${mexe} 160 76)`}>
                {F(`M156 66 C198 54 218 98 208 140 C202 170 188 190 172 198 C180 162 184 128 160 100 Z`, c, {cx: 180, sh: sc})}
                <path d="M184 90 Q196 130 182 180" stroke={hl} strokeWidth={3.5} fill="none" strokeLinecap="round" opacity={0.55} />
              </g>
              {F(`M52 106 C44 52 78 36 110 36 C142 36 176 52 168 106 Z`, c, {cx: 110, sh: sc})}
            </g>
          ),
          frente: (
            <g>
              {F(`M50 110 C42 58 74 38 112 40 C150 42 178 60 168 110 C158 84 144 70 122 66 C104 82 80 86 66 100 C60 104 54 108 50 110 Z`, c, {cx: 110, sh: sc})}
              <path d="M78 52 Q100 44 128 48" stroke={hl} strokeWidth={4.5} fill="none" strokeLinecap="round" opacity={0.55} />
              <g transform={`rotate(${mexe * 0.5} 160 76)`}>
                <path d="M162 74 L146 62 Q141 74 146 87 Z M162 74 L178 62 Q183 74 178 87 Z" fill="#ef4444" stroke={TRACO} strokeWidth={3} strokeLinejoin="round" /><circle cx={162} cy={74} r={5} fill="#b91c1c" stroke={TRACO} strokeWidth={2.6} />
              </g>
            </g>
          ),
        };
      case 'cacheado': {
        const ring: [number, number, number][] = [[50, 96, 21], [48, 128, 17], [56, 62, 22], [78, 42, 23], [110, 34, 25], [142, 42, 23], [164, 62, 22], [172, 96, 21], [170, 128, 17], [40, 78, 14], [182, 78, 14]];
        const front: [number, number, number][] = [[72, 74, 16], [92, 64, 17], [114, 62, 17], [136, 68, 16], [154, 82, 13]];
        const blob = (list: [number, number, number][], pre: string) => (
          <g>
            {list.map(([x, y, r], i) => <circle key={pre + 'o' + i} cx={x} cy={y} r={r + 3.6} fill={TRACO} />)}
            {list.map(([x, y, r], i) => <circle key={pre + 'f' + i} cx={x} cy={y} r={r} fill={sc} />)}
            {list.map(([x, y, r], i) => <circle key={pre + 'l' + i} cx={x + 3} cy={y - 1.5} r={r - 3} fill={c} />)}
            {list.map(([x, y, r], i) => <path key={pre + 'h' + i} d={`M${x - r * 0.3} ${y - r * 0.5} q${r * 0.4} -${r * 0.3} ${r * 0.8} 0`} stroke={hl} strokeWidth={2.6} fill="none" strokeLinecap="round" opacity={0.5} />)}
          </g>
        );
        return {tras: blob(ring, 'a'), frente: blob(front, 'b')};
      }
      case 'coque':
        return {
          tras: (
            <g>
              {F(`M88 40 Q86 14 110 12 Q134 14 132 40 Q110 50 88 40 Z`, c, {cx: 110, sh: sc})}
              <path d="M96 24 Q110 16 124 26 M98 34 Q110 26 122 34" stroke={sc} strokeWidth={2.6} fill="none" strokeLinecap="round" />
              {F(`M52 106 C44 56 78 38 110 38 C142 38 176 56 168 106 Z`, c, {cx: 110, sh: sc})}
            </g>
          ),
          frente: (
            <g>
              {F(`M52 112 C42 62 70 42 110 42 C150 42 178 62 168 112 C164 98 158 86 150 80 C140 92 128 70 118 72 C108 78 96 72 88 76 C76 72 68 86 64 90 C58 96 54 104 52 112 Z`, c, {cx: 110, sh: sc})}
              <path d="M76 56 Q98 46 128 50 M70 70 Q76 62 86 60" stroke={hl} strokeWidth={4} fill="none" strokeLinecap="round" opacity={0.7} />
              <rect x={128} y={34} width={22} height={4.5} rx={2} fill="#8b5a2b" stroke={TRACO} strokeWidth={2.2} transform="rotate(-26 139 36)" />
            </g>
          ),
        };
      case 'chapeu':
        return {
          tras: null,
          frente: (
            <g>
              {F(`M52 100 Q46 124 56 140 L66 112 Z`, c, {cx: 56, sh: sc, sw: 3})}
              {F(`M168 100 Q174 124 164 140 L154 112 Z`, c, {cx: 162, sh: sc, sw: 3})}
              <path d={`M58 88 Q110 108 162 88 Q110 76 58 88 Z`} fill="#1b0f08" opacity={0.28} />
              {F(`M64 72 C60 22 92 10 110 10 C128 10 160 22 156 72 Z`, '#ecd08a', {cx: 110, sh: '#c79a4d'})}
              <path d="M70 40 Q110 30 150 40 M68 54 Q110 44 152 54 M82 22 Q110 16 138 22" stroke="#b78a3e" strokeWidth={2} fill="none" strokeLinecap="round" opacity={0.8} />
              {F(`M24 82 C20 62 60 60 110 60 C160 60 200 62 196 82 C194 96 150 98 110 98 C70 98 26 96 24 82 Z`, '#e3c27e', {cx: 110, sh: '#b98f48'})}
              <path d="M40 78 Q110 90 180 78 M54 86 Q110 94 166 86" stroke="#b78a3e" strokeWidth={2} fill="none" strokeLinecap="round" opacity={0.7} />
              <path d={`M62 62 Q110 74 158 62 L158 72 Q110 86 62 72 Z`} fill="#8b3a2a" stroke={TRACO} strokeWidth={3} strokeLinejoin="round" />
              <path d="M30 90 l-6 6 M40 94 l-4 8 M190 90 l7 5 M176 95 l4 7" stroke="#b78a3e" strokeWidth={2.6} strokeLinecap="round" />
            </g>
          ),
        };
      case 'careca':
      default:
        return {
          tras: null,
          frente: (
            <g>
              {F(`M52 100 Q46 120 54 134 L64 108 Z`, c, {cx: 56, sh: sc, sw: 3})}
              {F(`M168 100 Q174 120 166 134 L156 108 Z`, c, {cx: 162, sh: sc, sw: 3})}
              <path d="M82 58 Q100 50 118 56" stroke="#fff" strokeWidth={5} fill="none" strokeLinecap="round" opacity={0.4} />
            </g>
          ),
        };
    }
  };

  // olhos
  type Lid = {i: number; o: number};
  const lidFor = (s: -1 | 1): Lid => {
    switch (estado) {
      case 'brava': return {i: 14, o: 4};
      case 'desconfiada': return {i: 12, o: 12};
      case 'chorando': return {i: 3, o: 12};
      case 'cochichando': return {i: 6, o: 6};
      case 'pensando': return s === -1 ? {i: 4, o: 4} : {i: 0, o: 0};
      default: return {i: 0, o: 0};
    }
  };
  const gaze = (): [number, number] => {
    let gx = olhar * 4.5;
    let gy = 0;
    if (estado === 'pensando') {
      gx += 3;
      gy = -5;
    }
    if (estado === 'cochichando') gx = 6.5;
    if (estado === 'desconfiada') gx = -5.5 + olhar * 2;
    if (estado === 'chorando') gy = 3;
    if (estado === 'susto') gx += tremor * 0.5;
    return [gx, gy];
  };
  const olho = (s: -1 | 1) => {
    const ecx = CX + s * 23;
    const ecy = 114;
    const big = estado === 'susto';
    const rx = big ? 17.5 : 15.5;
    const ry = big ? 21 : 17.5;
    const id = nid();
    const [gx, gy] = gaze();
    const lid = lidFor(s);
    const blinkD = piscar * 2 * ry;
    const dIn = Math.max(lid.i, blinkD);
    const dOut = Math.max(lid.o, blinkD);
    const xi = ecx - s * (rx + 3);
    const xo = ecx + s * (rx + 3);
    const top = ecy - ry;
    const ir = big ? 8 : 10;
    const px = (Math.max(-5, Math.min(5, gx)) * (rx - ir)) / 5;
    const py = Math.max(-5, Math.min(5, gy)) * 0.8;
    const iris = rosto.olhos ?? '#4b3a2a';
    const fechado = dIn >= 2 * ry - 1;
    return (
      <g key={'olho' + s}>
        <defs><clipPath id={id}><ellipse cx={ecx} cy={ecy} rx={rx} ry={ry} /></clipPath></defs>
        <ellipse cx={ecx} cy={ecy} rx={rx} ry={ry} fill="#fffdf5" />
        <g clipPath={`url(#${id})`}>
          <circle cx={ecx + px} cy={ecy + py} r={ir} fill={iris} />
          <circle cx={ecx + px} cy={ecy + py + 3} r={ir - 1.5} fill={luz(iris)} opacity={0.35} />
          <circle cx={ecx + px} cy={ecy + py} r={big ? 3.8 : 5.6} fill="#0b0705" />
          <circle cx={ecx + px - 3.4} cy={ecy + py - 4} r={3.4} fill="#fff" />
          <circle cx={ecx + px + 3.6} cy={ecy + py + 3.8} r={1.6} fill="#fff" opacity={0.85} />
          {(dIn > 0.5 || dOut > 0.5) && <path d={`M${xo} ${top - 6} L${xi} ${top - 6} L${xi} ${top + dIn} L${xo} ${top + dOut} Z`} fill={faceSkin} />}
          <ellipse cx={ecx - 3} cy={top + 3} rx={rx} ry={5} fill="#000" opacity={0.12} />
        </g>
        <ellipse cx={ecx} cy={ecy} rx={rx} ry={ry} fill="none" stroke={TRACO} strokeWidth={3.4} />
        {(dIn > 0.5 || dOut > 0.5) && <path d={`M${xi} ${top + dIn} L${xo} ${top + dOut}`} stroke={TRACO} strokeWidth={4} strokeLinecap="round" />}
        {!fechado && <path d={`M${ecx - rx - 1} ${ecy - 6} Q${ecx} ${top - 5} ${ecx + rx + 1} ${ecy - 6}`} stroke={TRACO} strokeWidth={4.6} fill="none" strokeLinecap="round" />}
        {rosto.cilios && (
          <path d={`M${ecx + s * (rx - 1)} ${ecy - 8} l${s * 8} -6 M${ecx + s * (rx - 5)} ${ecy - 13} l${s * 6} -8 M${ecx + s * (rx + 1)} ${ecy - 2} l${s * 9} -2`} stroke={TRACO} strokeWidth={3.2} strokeLinecap="round" fill="none" />
        )}
        {morta && (
          <g>
            <ellipse cx={ecx} cy={ecy} rx={rx} ry={ry} fill="#fffdf5" stroke={TRACO} strokeWidth={3.4} />
            <path d={`M${ecx - 9} ${ecy - 9} L${ecx + 9} ${ecy + 9} M${ecx + 9} ${ecy - 9} L${ecx - 9} ${ecy + 9}`} stroke={TRACO} strokeWidth={5} strokeLinecap="round" />
          </g>
        )}
      </g>
    );
  };

  // sobrancelhas
  const corSobr = rosto.corCabelo === '#aeb4bd' ? '#8b929c' : rosto.corCabelo === '#e7b860' ? '#b8892f' : rosto.corCabelo === '#120c08' ? '#120c08' : sombra(rosto.corCabelo);
  const sobr = (s: -1 | 1) => {
    const espes = rosto.cabelo === 'franja' || rosto.cabelo === 'chapeu' ? 8 : 5.8;
    const fl = falando ? Math.sin(t / 2.6 + (s > 0 ? 1 : 0)) * 1.8 : 0;
    let inn = 88;
    let out = 88;
    let arch = -5;
    switch (estado) {
      case 'brava': inn = 98; out = 78; arch = 1; break;
      case 'susto': inn = 70; out = 70; arch = -8; break;
      case 'pensando': inn = s === -1 ? 90 : 76; out = s === -1 ? 92 : 70; arch = s === -1 ? 0 : -6; break;
      case 'desconfiada': inn = s === -1 ? 96 : 74; out = s === -1 ? 90 : 68; arch = s === -1 ? 0 : -8; break;
      case 'chorando': inn = 78; out = 96; arch = -2; break;
      case 'sorriso': inn = 84; out = 86; arch = -6; break;
      case 'cochichando': inn = 84; out = 82; arch = -4; break;
      case 'morta': inn = 80; out = 90; arch = -2; break;
      default: break;
    }
    const y1 = inn + fl;
    const y2 = out + fl;
    return (
      <path key={'sb' + s} d={`M${CX + s * 7} ${y1} Q${CX + s * 24} ${Math.min(y1, y2) + arch} ${CX + s * 41} ${y2}`} stroke={corSobr} strokeWidth={espes} fill="none" strokeLinecap="round" />
    );
  };

  // boca
  const y0 = 148;
  const bocaAberta = (m: number, wide: number, up: number, skew: number) => {
    const id = nid();
    const h = 5 + m * 26;
    const d = `M${CX - wide} ${y0 - up + skew} Q${CX} ${y0 - 4} ${CX + wide} ${y0 - up - skew} Q${CX} ${y0 + h} ${CX - wide} ${y0 - up + skew} Z`;
    const dente = 9 + Math.min(7, m * 7);
    return (
      <g>
        <defs><clipPath id={id}><path d={d} /></clipPath></defs>
        <path d={d} fill="#5a1520" />
        <g clipPath={`url(#${id})`}>
          <rect x={CX - wide} y={y0 - 14} width={wide * 2} height={dente} fill="#fffdf5" />
          <ellipse cx={CX} cy={y0 + h * 0.6 + 2} rx={wide * 0.62} ry={7 + m * 4} fill="#e0627a" />
        </g>
        <path d={d} fill="none" stroke={TRACO} strokeWidth={3.6} strokeLinejoin="round" />
      </g>
    );
  };
  const bocaEl = () => {
    if (morta) return <path d={`M${CX - 14} ${y0 + 2} q7 -6 14 0 t14 0`} stroke={TRACO} strokeWidth={3.6} fill="none" strokeLinecap="round" />;
    const hw = estado === 'sorriso' ? 22 : estado === 'pensando' ? 11 : 16;
    if (falando) return bocaAberta(boca, hw + 1, estado === 'sorriso' ? 4 : 0, rosto.sorrisoCanto ? 2 : 0);
    switch (estado) {
      case 'susto': {
        const id = nid();
        const d = `M${CX - 12} ${y0 - 3} Q${CX - 15} ${y0 + 24} ${CX} ${y0 + 24} Q${CX + 15} ${y0 + 24} ${CX + 12} ${y0 - 3} Q${CX} ${y0 - 9} ${CX - 12} ${y0 - 3} Z`;
        return (
          <g>
            <defs><clipPath id={id}><path d={d} /></clipPath></defs>
            <path d={d} fill="#5a1520" />
            <g clipPath={`url(#${id})`}>
              <rect x={CX - 14} y={y0 - 10} width={28} height={7} fill="#fffdf5" />
              <ellipse cx={CX} cy={y0 + 22} rx={9} ry={7} fill="#e0627a" />
            </g>
            <path d={d} fill="none" stroke={TRACO} strokeWidth={3.6} strokeLinejoin="round" />
          </g>
        );
      }
      case 'sorriso': {
        const id = nid();
        const sk = rosto.sorrisoCanto ? 4 : 0;
        const d = `M${CX - 24} ${y0 - 7 + sk} Q${CX} ${y0 + 1} ${CX + 24} ${y0 - 7 - sk} Q${CX + 18} ${y0 + 20} ${CX} ${y0 + 20} Q${CX - 18} ${y0 + 20} ${CX - 24} ${y0 - 7 + sk} Z`;
        return (
          <g>
            <defs><clipPath id={id}><path d={d} /></clipPath></defs>
            <path d={d} fill="#5a1520" />
            <g clipPath={`url(#${id})`}>
              <rect x={CX - 26} y={y0 - 12} width={52} height={11} fill="#fffdf5" />
              <ellipse cx={CX} cy={y0 + 18} rx={12} ry={7} fill="#e0627a" />
            </g>
            <path d={d} fill="none" stroke={TRACO} strokeWidth={3.6} strokeLinejoin="round" />
            <path d={`M${CX - 27} ${y0 - 10 + sk} q-3 3 -1 7 M${CX + 27} ${y0 - 10 - sk} q3 3 1 7`} stroke={TRACO} strokeWidth={3} fill="none" strokeLinecap="round" />
          </g>
        );
      }
      case 'brava':
        return <path d={`M${CX - 17} ${y0 + 6} Q${CX} ${y0 - 6} ${CX + 17} ${y0 + 6}`} stroke={TRACO} strokeWidth={4} fill="none" strokeLinecap="round" />;
      case 'pensando':
        return <path d={`M${CX - 12} ${y0 + 3} Q${CX + 2} ${y0 - 4} ${CX + 15} ${y0 - 2}`} stroke={TRACO} strokeWidth={4} fill="none" strokeLinecap="round" />;
      case 'desconfiada':
        return <path d={`M${CX - 15} ${y0 + 2} Q${CX - 2} ${y0 + 5} ${CX + 5} ${y0 + 1} Q${CX + 12} ${y0 - 2} ${CX + 17} ${y0 - 6}`} stroke={TRACO} strokeWidth={4} fill="none" strokeLinecap="round" />;
      case 'cochichando':
        return <path d={`M${CX - 10} ${y0 + 1} Q${CX + 4} ${y0 + 5} ${CX + 16} ${y0 - 4}`} stroke={TRACO} strokeWidth={4} fill="none" strokeLinecap="round" />;
      case 'chorando': {
        const tr = Math.sin(t / 2.4) * 1.5;
        return <path d={`M${CX - 17} ${y0 + 8 + tr} Q${CX - 8} ${y0 - 4} ${CX} ${y0 + 4 - tr} Q${CX + 8} ${y0 - 4} ${CX + 17} ${y0 + 8 + tr}`} stroke={TRACO} strokeWidth={4} fill="none" strokeLinecap="round" strokeLinejoin="round" />;
      }
      default: {
        const sk = rosto.sorrisoCanto ? 5 : 0;
        return <path d={`M${CX - hw} ${y0 - 2 + sk * 0.2} Q${CX} ${y0 + 8} ${CX + hw} ${y0 - 2 - sk}`} stroke={TRACO} strokeWidth={4} fill="none" strokeLinecap="round" />;
      }
    }
  };

  const rugas = () => !rosto.rugas ? null : (
    <g stroke={faceSh} strokeWidth={2.4} fill="none" strokeLinecap="round" opacity={0.9}>
      <path d={`M${CX - 38} 124 q-6 6 -8 12 M${CX + 38} 124 q6 6 8 12`} />
      <path d={`M${CX - 30} 146 q-6 6 -4 14 M${CX + 30} 146 q6 6 4 14`} />
      <path d={`M${CX - 14} 72 q14 -4 28 0 M${CX - 10} 78 q10 -3 20 0`} />
      <path d={`M${CX - 41} 112 l-6 -3 M${CX - 41} 118 l-7 1 M${CX + 41} 112 l6 -3 M${CX + 41} 118 l7 1`} />
    </g>
  );

  const barba = () => !exR.has('barba') ? null : (
    <g>
      {F(`M53 108 C50 160 76 192 110 192 C144 192 170 160 167 108 C160 130 148 138 138 136 C124 128 96 128 82 136 C72 138 60 130 53 108 Z`, rosto.corCabelo, {cx: 110, sh: sombra(rosto.corCabelo)})}
      <path d="M64 148 Q70 172 90 182 M156 148 Q150 172 130 182 M100 184 Q110 188 120 184" stroke={luz(rosto.corCabelo)} strokeWidth={3} fill="none" strokeLinecap="round" opacity={0.45} />
      {E(CX, 150, 21, 12, faceSkin, {sh: faceSh, rim: false, sw: 3})}
    </g>
  );
  const bigode = () => !exR.has('bigode') && !exR.has('barba') ? null : (
    F(`M${CX - 28} 140 Q${CX - 14} 126 ${CX} 134 Q${CX + 14} 126 ${CX + 28} 140 Q${CX + 16} 150 ${CX} 142 Q${CX - 16} 150 ${CX - 28} 140 Z`, rosto.corCabelo, {cx: CX, sh: sombra(rosto.corCabelo), sw: 3, rim: false})
  );

  const oculos = () => !exR.has('oculos') ? null : (
    <g>
      <g stroke="#3a2410" strokeWidth={4.4} fill="rgba(190,225,255,0.20)">
        <circle cx={CX - 23} cy={114} r={21} />
        <circle cx={CX + 23} cy={114} r={21} />
      </g>
      <path d={`M${CX - 2} 112 Q${CX} 108 ${CX + 2} 112 M${CX - 44} 108 L${CX - 56} 104 M${CX + 44} 108 L${CX + 56} 104`} stroke="#3a2410" strokeWidth={4} fill="none" strokeLinecap="round" />
      <path d={`M${CX - 35} 102 q4 -5 10 -6 M${CX + 11} 102 q4 -5 10 -6`} stroke="#fff" strokeWidth={3.2} fill="none" strokeLinecap="round" opacity={0.8} />
      <path d={`M${CX + 40} 118 a21 21 0 0 1 -8 12`} stroke={RIM} strokeWidth={2.6} fill="none" strokeLinecap="round" opacity={0.8} />
    </g>
  );

  // ---------- máscara (a traidora usa a pele/cabelo da vítima) ----------
  const maskBack = () => !mascara ? null : (
    <g>
      <g transform="translate(4 6)">{F(headD, v.pele, {cx: 110, sh: skinSh})}</g>
      {F(`M${CX - 52} 128 C${CX - 74} 150 ${CX - 66} 188 ${CX - 48} 204 C${CX - 54} 178 ${CX - 46} 152 ${CX - 40} 138 Z`, v.corCabelo, {cx: 40, sh: sombra(v.corCabelo), rim: false})}
      {F(`M${CX + 36} 48 C${CX + 52} 30 ${CX + 70} 38 ${CX + 74} 56 C${CX + 62} 48 ${CX + 52} 50 ${CX + 44} 58 Z`, v.corCabelo, {cx: 150, sh: sombra(v.corCabelo)})}
    </g>
  );
  const maskFront = () => !mascara ? null : (
    <g>
      <path d={headD} fill="none" stroke="#1a1410" strokeWidth={5.5} strokeDasharray="7 6" strokeLinecap="round" />
      <path d={headD} fill="none" stroke="#e8d9a8" strokeWidth={2.4} strokeDasharray="7 6" strokeLinecap="round" />
      <g stroke="#1a1410" strokeWidth={2.6} strokeLinecap="round">
        {[-36, -22, -8, 8, 22, 36].map((o, i) => <path key={i} d={`M${CX + o - 4} 160 l8 8 M${CX + o + 4} 160 l-8 8`} />)}
      </g>
      <path d={`M${CX + 20} 128 L${CX + 46} 122 L${CX + 50} 150 L${CX + 22} 156 Z`} fill="#d9c28a" stroke={TRACO} strokeWidth={3} strokeLinejoin="round" />
      <path d={`M${CX + 25} 131 L${CX + 43} 127 L${CX + 46} 146 L${CX + 26} 151 Z`} fill="none" stroke="#1a1410" strokeWidth={2} strokeDasharray="4 3" />
      <path d={`M${CX + 28} 134 l8 8 M${CX + 36} 134 l-8 8`} stroke="#1a1410" strokeWidth={2.2} strokeLinecap="round" />
      <g fill="none" strokeLinecap="round">
        <path d={`M${CX - 50} 90 Q${CX - 66} 108 ${CX - 56} 134`} stroke={TRACO} strokeWidth={8} />
        <path d={`M${CX - 50} 90 Q${CX - 66} 108 ${CX - 56} 134`} stroke="#8a8f99" strokeWidth={4} />
        <path d={`M${CX + 50} 90 Q${CX + 66} 108 ${CX + 56} 134`} stroke={TRACO} strokeWidth={8} />
        <path d={`M${CX + 50} 90 Q${CX + 66} 108 ${CX + 56} 134`} stroke="#8a8f99" strokeWidth={4} />
      </g>
    </g>
  );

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

  const cab = hair(rosto.corCabelo, rosto.cabelo);
  const orelhaCor = mascara ? v.pele : faceSkin;
  const orelhaSh = mascara ? skinSh : faceSh;

  const headT = `translate(${tremor * 0.5} ${-Math.abs(resp) * 0.5 + (falando ? Math.abs(Math.sin(t / 2.1)) * 1.2 : 0)}) rotate(${inclina} ${CX} 172)`;
  const cabeca = () => (
    <g transform={headT}>
      {maskBack()}
      {E(CX - R + 2, 116, 8, 12, orelhaCor, {sh: orelhaSh, rim: false, sw: 3})}
      {E(CX + R - 2, 116, 8, 12, orelhaCor, {sh: orelhaSh, sw: 3})}
      {rosto.brincos && (
        <g fill="none" stroke="#facc15" strokeWidth={3.4}>
          <circle cx={CX - R - 1} cy={134} r={5.5} />
          <circle cx={CX + R + 1} cy={134} r={5.5} />
        </g>
      )}
      {F(headD, faceSkin, {cx: CX, sh: faceSh, dx: 10, dy: -3})}
      <ellipse cx={CX - 36} cy={138} rx={estado === 'sorriso' || estado === 'chorando' ? 12 : 9} ry={6.5} fill="#ff5a6e" opacity={0.28} />
      <ellipse cx={CX + 36} cy={138} rx={estado === 'sorriso' || estado === 'chorando' ? 12 : 9} ry={6.5} fill="#ff5a6e" opacity={0.28} />
      {rugas()}
      <path d={`M${CX - 4} 122 Q${CX + 8} 134 ${CX - 2} 136 Q${CX - 8} 136 ${CX - 9} 132`} stroke={faceSh} strokeWidth={3.2} fill="none" strokeLinecap="round" strokeLinejoin="round" />
      <ellipse cx={CX + 5} cy={129} rx={2.4} ry={1.8} fill="#fff" opacity={0.35} />
      {barba()}
      {bocaEl()}
      {bigode()}
      {olho(-1)}
      {olho(1)}
      {sobr(-1)}
      {sobr(1)}
      {oculos()}
      {cab.frente}
      {maskFront()}
      {estado === 'chorando' && (
        <g>
          {([-1, 1] as const).map((s) => {
            const f = (t * 0.07 + (s > 0 ? 0.5 : 0)) % 1;
            return (
              <g key={s}>
                <path d={`M${CX + s * 24} 130 Q${CX + s * 30} 150 ${CX + s * 28} 170`} stroke="#7dd3fc" strokeWidth={6} fill="none" strokeLinecap="round" opacity={0.85} />
                <path d={`M${CX + s * 30} ${150 + f * 40} q-5 8 0 12 q5 -4 0 -12 Z`} fill="#bae6fd" stroke={TRACO} strokeWidth={2} />
              </g>
            );
          })}
        </g>
      )}
    </g>
  );

  // ---------- efeitos de estado (sempre desenhados em SVG) ----------
  const suor = (v.nervoso || false) && (estado === 'normal' || estado === 'falando') && !mascara && (ph + 30) % 150 < 70;
  const efeitos = () => (
    <g>
      {estado === 'pensando' && (
        <g fill="#fff" stroke={TRACO} strokeWidth={3}>
          <circle cx={CX + 66} cy={52 + Math.sin(t / 10) * 1.5} r={5} />
          <circle cx={CX + 78} cy={34 + Math.sin(t / 10 + 1) * 1.5} r={8} />
          <circle cx={CX + 96} cy={12 + Math.sin(t / 10 + 2) * 1.5} r={12} />
        </g>
      )}
      {estado === 'susto' && (
        <g stroke={TRACO} strokeWidth={2.4}>
          <path d={`M${CX + 62} 70 q8 14 0 22 q-8 -8 0 -22 Z`} fill="#7dd3fc" />
          <path d={`M${CX - 84} 86 l-12 -6 M${CX - 84} 100 l-14 2 M${CX + 84} 86 l12 -6 M${CX + 84} 100 l14 2`} strokeWidth={4} strokeLinecap="round" />
        </g>
      )}
      {estado === 'brava' && (
        <g stroke="#dc2626" strokeWidth={4.5} strokeLinecap="round" fill="none" transform={`translate(${CX + 66} 40) scale(${1 + 0.08 * Math.sin(t / 3)})`}>
          <path d="M-8 -8 Q-2 -2 -8 4 M8 -8 Q2 -2 8 4 M-8 -10 Q-2 -16 -8 -22 M8 -10 Q2 -16 8 -22" />
        </g>
      )}
      {suor && (
        <path d={`M${CX - 66} ${64 + ((ph + 30) % 150) * 0.3} q7 12 0 20 q-7 -8 0 -20 Z`} fill="#7dd3fc" stroke={TRACO} strokeWidth={2.4} />
      )}
      {estado === 'cochichando' && (
        <path d={`M${CX + 76} 136 q8 -4 16 0 M${CX + 78} 148 q10 -2 18 2 M${CX + 76} 160 q8 2 14 6`} stroke={TRACO} strokeWidth={2.4} fill="none" strokeLinecap="round" opacity={0.7} />
      )}
    </g>
  );

  // ---------- cadeira de balanço ----------
  const madeira = (d: string, w: number) => (
    <g fill="none" strokeLinecap="round">
      <path d={d} stroke={TRACO} strokeWidth={w + 5} />
      <path d={d} stroke="#7a4a28" strokeWidth={w} />
      <path d={d} stroke="#9a6a3a" strokeWidth={w * 0.3} transform="translate(-1.5 0)" opacity={0.0} />
    </g>
  );
  const cadeira = () => (
    <g>
      {madeira(`M${CX - 54} 172 L${CX - 50} 340`, 8)}
      {[196, 226, 256, 286].map((y) => <g key={y}>{madeira(`M${CX - 52} ${y} L${CX - 14} ${y}`, 5)}</g>)}
      {madeira(`M${CX - 50} 340 L${CX - 52} 384 M${CX + 64} 340 L${CX + 66} 384`, 7)}
      {F(`M${CX - 62} 322 L${CX + 76} 322 L${CX + 78} 338 L${CX - 60} 340 Z`, '#8b5a30', {cx: CX})}
      <path d={`M${CX - 94} 380 Q${CX + 10} 404 ${CX + 112} 380`} stroke={TRACO} strokeWidth={13} strokeLinecap="round" fill="none" />
      <path d={`M${CX - 94} 380 Q${CX + 10} 404 ${CX + 112} 380`} stroke="#9a6a3a" strokeWidth={7} strokeLinecap="round" fill="none" />
      <path d={`M${CX - 60} 391 Q${CX + 10} 400 ${CX + 90} 391`} stroke={RIM} strokeWidth={2.4} fill="none" strokeLinecap="round" opacity={0.7} />
    </g>
  );
  const cadeiraFrente = () => null;
  const manta = () => (
    <g>
      {F(`M${CX - 30} 318 Q${CX + 14} 334 ${CX + 62} 326 L${CX + 68} 358 Q${CX + 14} 376 ${CX - 26} 348 Z`, '#7f1d1d', {cx: CX, sw: 3.4})}
      <path d={`M${CX - 14} 332 l8 18 M${CX + 12} 336 l4 20 M${CX + 40} 334 l-2 20`} stroke={sombra('#7f1d1d')} strokeWidth={3} strokeLinecap="round" />
    </g>
  );

  // ---------- corpo em pé / sentada ----------
  const balanco = sentada ? Math.sin(t / 22) * 3.2 : 0;
  const dy = sentada ? 22 : 0;
  const emPe = (
    <g transform={`rotate(${sentada ? balanco : Math.sin(t / 40) * 0.7} ${CX} 392)`}>
      {sentada ? cadeira() : null}
      <g transform={`translate(0 ${dy - resp * 0.8})`}><g transform={headT}>{cab.tras}</g></g>
      {pernas()}
      <g transform={`translate(0 ${dy})`}>
        <g transform={`translate(${tremor * 0.4} ${-resp * 0.6})`}>
          {braco(bL, -1, 'bL')}
          {tronco()}
          {braco(bR, 1, 'bR')}
        </g>
      </g>
      {sentada ? manta() : null}
      <g transform={`translate(0 ${dy - resp * 0.8})`}>
        {F(`M${CX - 17} 156 L${CX - 17} 192 Q${CX} 202 ${CX + 17} 192 L${CX + 17} 156 Z`, skin, {cx: CX, sh: skinSh, dx: 8, sw: 3.4})}
        <path d={`M${CX - 15} 166 Q${CX} 178 ${CX + 15} 166 L${CX + 15} 156 L${CX - 15} 156 Z`} fill="#000" opacity={0.18} />
        {cabeca()}
        {efeitos()}
        {frenteL && braco(bL, -1, 'bL2')}
        {frenteR && braco(bR, 1, 'bR2')}
      </g>
    </g>
  );

  // ---------- morta: deitada no chão (cabeça à direita) ----------
  const deitada = (
    <g transform={`translate(${CX - 4} 336) rotate(-90) scale(0.86) translate(${-CX} -214)`}>
      <g transform={headT}>{cab.tras}</g>
      {pernas()}
      {braco({h: [CX - sh - 10, 290], dir: [-0.3, 1], mao: 'aberta'}, -1, 'dL')}
      {tronco()}
      {braco({h: [CX + 4, 252], dir: [0.5, 1], mao: 'aberta'}, 1, 'dR')}
      {F(`M${CX - 17} 156 L${CX - 17} 192 Q${CX} 202 ${CX + 17} 192 L${CX + 17} 156 Z`, skin, {cx: CX, sh: skinSh, dx: 8, sw: 3.4})}
      {cabeca()}
    </g>
  );

  return (
    <svg width={w} height={altura} viewBox="0 0 220 400" style={{overflow: 'visible', display: 'block'}}>
      <g transform={virada ? `translate(${CX * 2} 0) scale(-1 1)` : undefined}>
        <ellipse cx={CX + (morta ? -4 : sentada ? 10 : 0)} cy={392} rx={morta ? 150 : sentada ? 84 : 62 * Math.max(0.9, k)} ry={morta ? 12 : 11} fill="rgba(10,5,2,0.4)" />
        {morta ? deitada : emPe}
      </g>
    </svg>
  );
};

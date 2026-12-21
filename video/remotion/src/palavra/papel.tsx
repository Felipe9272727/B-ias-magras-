// Primitivas do "teatro de papel" de A PALAVRA SECRETA. Tudo em SVG puro (sem emoji, sem HTML), para dar prévia local.
import React from 'react';

export const W = 1920;
export const H = 1080;
export const CREME = '#fff4df';
export const TINTA = '#2b2233';
export const FONTE = 'Poppins, sans-serif';
export const TITULO = 'Bangers, Poppins, sans-serif';

export const clamp = (v: number, a = 0, b = 1) => Math.max(a, Math.min(b, v));
export const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
export const suave = (k: number) => {
  const x = clamp(k);
  return x * x * (3 - 2 * x);
};
export const prog = (t: number, a: number, d: number) => clamp((t - a) / Math.max(1, d));
// entrada com quique (0 -> ~1.1 -> 1)
export const pop = (k: number) => {
  const x = clamp(k);
  const c = 1.9;
  return x <= 0 ? 0 : x >= 1 ? 1 : 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2);
};
export const rnd = (s: number) => {
  const x = Math.sin(s * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};
const semente = (s: string) => {
  let h = 7;
  for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) % 99991;
  return h;
};

export const escurece = (hex: string, k: number) => {
  const n = parseInt(hex.slice(1), 16);
  const f = (v: number) => Math.round(clamp(k < 0 ? v + (255 - v) * -k : v * (1 - k), 0, 255));
  return `rgb(${f((n >> 16) & 255)},${f((n >> 8) & 255)},${f(n & 255)})`;
};

// Um pedaço de papel recortado: sombra deslocada + borda creme + cor
export const Papel: React.FC<{d: string; cor: string; borda?: number; sombra?: number; bordaCor?: string; op?: number}> = ({
  d, cor, borda = 6, sombra = 7, bordaCor = CREME, op = 0.3,
}) => (
  <g>
    {sombra > 0 && <path d={d} transform={`translate(${sombra * 0.7} ${sombra})`} fill="#120a1c" stroke="#120a1c" strokeWidth={borda} strokeLinejoin="round" opacity={op} />}
    <path d={d} fill={cor} stroke={borda > 0 ? bordaCor : 'none'} strokeWidth={borda} strokeLinejoin="round" />
  </g>
);

export const ret = (x: number, y: number, w: number, h: number) => `M${x} ${y}h${w}v${h}h${-w}z`;
export const elip = (cx: number, cy: number, rx: number, ry: number) => `M${cx - rx} ${cy}a${rx} ${ry} 0 1 0 ${rx * 2} 0a${rx} ${ry} 0 1 0 ${-rx * 2} 0z`;
export const poli = (p: number[][]) => `M${p.map((q) => q.join(' ')).join('L')}z`;

// retângulo cortado à tesoura (cantos tortos) ou rasgado embaixo
export const recorteD = (x: number, y: number, w: number, h: number, s = 1, torto = 7) => {
  const r = (i: number) => (rnd(s * 13 + i) - 0.5) * 2 * torto;
  return poli([[x + r(1), y + r(2)], [x + w / 2, y + r(3) * 0.5], [x + w + r(4), y + r(5)], [x + w + r(6), y + h + r(7)], [x + w / 2, y + h + r(8) * 0.5], [x + r(9), y + h + r(10)]]);
};
export const rasgadoD = (x: number, y: number, w: number, h: number, s = 1) => {
  const n = Math.max(6, Math.round(w / 34));
  const pts: number[][] = [[x, y], [x + w, y + 3]];
  for (let i = n; i >= 0; i--) pts.push([x + (w * i) / n, y + h + (rnd(s * 7 + i) - 0.5) * 20]);
  return poli(pts);
};

// ---- texto ----
export const larg = (s: string, tam: number, k = 0.585) => {
  let n = 0;
  for (const c of s) n += /[ilj.,;:!'|I ]/.test(c) ? 0.55 : /[mwMW]/.test(c) ? 1.45 : /[A-ZÁÉÍÓÚÂÊÔÃÕÇ]/.test(c) ? 1.18 : 1;
  return n * tam * k;
};
export const quebra = (texto: string, tam: number, max: number) => {
  const linhas: string[] = [];
  let l = '';
  for (const p of texto.split(' ')) {
    const n = l ? `${l} ${p}` : p;
    if (larg(n, tam) > max && l) {
      linhas.push(l);
      l = p;
    } else l = n;
  }
  if (l) linhas.push(l);
  return linhas;
};
export const Txt: React.FC<{x: number; y: number; tam: number; cor?: string; peso?: number; fonte?: string; anc?: 'start' | 'middle' | 'end'; contorno?: string; esp?: number; children: React.ReactNode}> = ({
  x, y, tam, cor = TINTA, peso = 800, fonte = FONTE, anc = 'middle', contorno, esp = 0, children,
}) => (
  <text x={x} y={y} fontSize={tam} fill={cor} fontFamily={fonte} fontWeight={fonte === TITULO ? 400 : peso} textAnchor={anc} letterSpacing={esp}
    stroke={contorno} strokeWidth={contorno ? tam * 0.16 : undefined} strokeLinejoin="round" paintOrder="stroke">
    {children}
  </text>
);

// ---- letras recortadas de revista (assinatura visual do vídeo) ----
const CORES_LETRA = ['#e0483e', '#f6cf4f', '#3f7fe0', '#fff4df', '#5fae4b', '#2b2233', '#f07ba8', '#2fb5a8'];
export const Recorte: React.FC<{texto: string; cx: number; cy: number; tam: number; t?: number; at?: number; passo?: number; cores?: string[]; max?: number}> = ({
  texto, cx, cy, tam, t = 999, at = 0, passo = 1.6, cores = CORES_LETRA, max = 1700,
}) => {
  const s = semente(texto);
  const lados = [...texto].map((c) => (c === ' ' ? tam * 0.36 : tam * (/[IÍ1!.,:]/.test(c) ? 0.46 : /[MW]/.test(c) ? 0.86 : 0.68)));
  const tot = lados.reduce((a, b) => a + b, 0);
  const k = Math.min(1, max / tot);
  let x = -tot / 2;
  return (
    <g transform={`translate(${cx} ${cy}) scale(${k})`}>
      {[...texto].map((c, i) => {
        const w = lados[i];
        const mx = x + w / 2;
        x += w;
        if (c === ' ') return null;
        const e = pop(prog(t, at + i * passo, 9));
        if (e <= 0) return null;
        const cor = cores[Math.floor(rnd(s + i * 3.7) * cores.length)];
        const clara = ['#f6cf4f', '#fff4df', '#f07ba8'].includes(cor);
        const rot = (rnd(s + i * 1.9) - 0.5) * 15 + Math.sin((t + i * 11) / 38) * 1.4;
        const dy = (rnd(s + i * 5.3) - 0.5) * tam * 0.12;
        return (
          <g key={i} transform={`translate(${mx} ${dy}) rotate(${rot}) scale(${e})`}>
            <Papel d={recorteD(-w * 0.52, -tam * 0.56, w * 1.04, tam * 1.12, s + i, tam * 0.045)} cor={cor} borda={tam * 0.035} sombra={tam * 0.06} bordaCor={clara ? '#ffffff' : CREME} />
            <Txt x={0} y={tam * 0.35} tam={tam * 0.98} fonte={rnd(s + i * 8.1) > 0.35 ? TITULO : FONTE} peso={900} cor={clara ? TINTA : CREME}>{c}</Txt>
          </g>
        );
      })}
    </g>
  );
};

// fita adesiva e alfinete
export const Fita: React.FC<{x: number; y: number; rot?: number; w?: number}> = ({x, y, rot = 0, w = 90}) => (
  <g transform={`translate(${x} ${y}) rotate(${rot})`}><path d={`M${-w / 2} -15l6 5l-6 5l6 5l-6 5l6 5l-6 5h${w}l-6 -5l6 -5l-6 -5l6 -5l-6 -5l6 -5z`} fill="#ffe9a8" opacity={0.82} /></g>
);
export const Alfinete: React.FC<{x: number; y: number; cor?: string}> = ({x, y, cor = '#e0483e'}) => (
  <g transform={`translate(${x} ${y})`}><ellipse cx={5} cy={8} rx={11} ry={9} fill="#000" opacity={0.25} /><circle r={11} fill={cor} /><circle cx={-3.5} cy={-4} r={3.6} fill="#fff" opacity={0.75} /></g>
);

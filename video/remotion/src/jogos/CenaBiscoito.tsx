// JOGO 2 — BISCOITO DE AÇÚCAR: close na carteira escolar com o biscoito redondo numa bandeja de lata.
// A forma carimbada (círculo, triângulo, estrela, guarda-chuva) vai sendo raspada pela agulha (`progresso` 0..1),
// trincas finas crescem com `trincas` (0..1), `quebrou` racha o biscoito e solta um caco, `sucesso` destaca a forma.
// Fundo = carteira + bandeja + biscoito. Frente = mão com a agulha, farelos, luz e vinheta.
import React from 'react';
import {ESC, FONTE, FONTE_T, ruido, TINTA} from './base';
import {Folhas, Vinheta} from './Escola';
import {fabricaForma} from './Forma';

export type FormaBiscoito = 'circulo' | 'triangulo' | 'estrela' | 'guarda-chuva';
export const FORMAS: FormaBiscoito[] = ['circulo', 'triangulo', 'estrela', 'guarda-chuva'];
export const NOME_FORMA: Record<FormaBiscoito, string> = {circulo: 'CÍRCULO', triangulo: 'TRIÂNGULO', estrela: 'ESTRELA', 'guarda-chuva': 'GUARDA-CHUVA'};

export const CENTRO_BISCOITO = {x: 960, y: 560, r: 330};
const ESC_FORMA = 300; // px por unidade do contorno

type Pt = [number, number];

const amostraLinha = (a: Pt, b: Pt, n: number): Pt[] => Array.from({length: n}, (_, i) => [a[0] + ((b[0] - a[0]) * i) / n, a[1] + ((b[1] - a[1]) * i) / n]);
const arco = (cx: number, cy: number, r: number, a0: number, a1: number, n: number): Pt[] =>
  Array.from({length: n}, (_, i) => {
    const a = a0 + ((a1 - a0) * i) / n;
    return [cx + Math.cos(a) * r, cy + Math.sin(a) * r];
  });

// contorno fechado de cada forma em unidades (centro 0,0; y para baixo)
const contornoUnit = (forma: FormaBiscoito): Pt[] => {
  switch (forma) {
    case 'circulo':
      return arco(0, 0, 0.62, -Math.PI / 2, Math.PI * 1.5, 72);
    case 'triangulo': {
      const v: Pt[] = [0, 1, 2].map((i) => {
        const a = -Math.PI / 2 + (i * 2 * Math.PI) / 3;
        return [Math.cos(a) * 0.74, Math.sin(a) * 0.74 + 0.1];
      });
      return [...amostraLinha(v[0], v[1], 24), ...amostraLinha(v[1], v[2], 24), ...amostraLinha(v[2], v[0], 24)];
    }
    case 'estrela': {
      const v: Pt[] = Array.from({length: 10}, (_, i) => {
        const a = -Math.PI / 2 + (i * Math.PI) / 5;
        const r = i % 2 === 0 ? 0.8 : 0.36;
        return [Math.cos(a) * r, Math.sin(a) * r + 0.05];
      });
      return v.flatMap((p, i) => amostraLinha(p, v[(i + 1) % 10], 8));
    }
    case 'guarda-chuva':
    default: {
      const yb = -0.02;
      const pts: Pt[] = [];
      pts.push(...arco(0, yb, 0.74, Math.PI, Math.PI * 2, 40)); // copa
      const bico = (xa: number, xb: number) => Array.from({length: 10}, (_, i): Pt => {
        const t = i / 10;
        return [xa + (xb - xa) * t, yb - Math.sin(Math.PI * t) * 0.09];
      });
      pts.push(...bico(0.74, 0.4), ...bico(0.4, 0.06));
      pts.push(...amostraLinha([0.06, yb], [0.06, 0.55], 12)); // cabo (lado direito)
      pts.push(...arco(-0.12, 0.55, 0.18, 0, Math.PI, 14)); // gancho (fora)
      pts.push(...amostraLinha([-0.3, 0.55], [-0.3, 0.5], 2));
      pts.push(...amostraLinha([-0.3, 0.5], [-0.22, 0.5], 2));
      pts.push(...arco(-0.12, 0.55, 0.1, Math.PI, 0, 10));
      pts.push(...amostraLinha([-0.02, 0.55], [-0.02, yb], 12)); // cabo (lado esquerdo)
      pts.push(...bico(-0.02, -0.38), ...bico(-0.38, -0.74));
      return pts;
    }
  }
};

const contornoPx = (forma: FormaBiscoito): Pt[] => contornoUnit(forma).map(([x, y]) => [CENTRO_BISCOITO.x + x * ESC_FORMA, CENTRO_BISCOITO.y + y * ESC_FORMA]);
const caminho = (pts: Pt[], fecha = true) => pts.map((p, i) => `${i ? 'L' : 'M'}${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join(' ') + (fecha ? ' Z' : '');

// ponto (px) do contorno depois de raspar a fração `p` (onde a ponta da agulha está)
export const pontoAgulha = (forma: FormaBiscoito, p: number): {x: number; y: number} => {
  const pts = contornoPx(forma);
  const fechado = [...pts, pts[0]];
  const seg = fechado.slice(1).map((q, i) => Math.hypot(q[0] - fechado[i][0], q[1] - fechado[i][1]));
  const total = seg.reduce((a, b) => a + b, 0);
  let alvo = Math.max(0, Math.min(1, p)) * total;
  for (let i = 0; i < seg.length; i++) {
    if (alvo <= seg[i]) {
      const t = seg[i] ? alvo / seg[i] : 0;
      return {x: fechado[i][0] + (fechado[i + 1][0] - fechado[i][0]) * t, y: fechado[i][1] + (fechado[i + 1][1] - fechado[i][1]) * t};
    }
    alvo -= seg[i];
  }
  return {x: pts[0][0], y: pts[0][1]};
};

// pedaço do contorno já raspado (polilinha do começo até a fração p)
const contornoParcial = (forma: FormaBiscoito, p: number): Pt[] => {
  const pts = contornoPx(forma);
  const fechado = [...pts, pts[0]];
  const n = fechado.length - 1;
  const seg = fechado.slice(1).map((q, i) => Math.hypot(q[0] - fechado[i][0], q[1] - fechado[i][1]));
  const total = seg.reduce((a, b) => a + b, 0);
  let alvo = Math.max(0, Math.min(1, p)) * total;
  const out: Pt[] = [fechado[0]];
  for (let i = 0; i < n; i++) {
    if (alvo <= seg[i]) {
      const t = seg[i] ? alvo / seg[i] : 0;
      out.push([fechado[i][0] + (fechado[i + 1][0] - fechado[i][0]) * t, fechado[i][1] + (fechado[i + 1][1] - fechado[i][1]) * t]);
      return out;
    }
    out.push(fechado[i + 1]);
    alvo -= seg[i];
  }
  return out;
};

type PropsBiscoito = {
  frame: number;
  forma?: FormaBiscoito;
  progresso?: number; // 0..1 do contorno já raspado
  trincas?: number; // 0..1 trincas finas de tensão
  quebrou?: boolean;
  sucesso?: boolean;
  pele?: string; // cor da mão que segura a agulha
  manga?: string; // cor da manga (cor da IA)
  semMao?: boolean;
};

const CARAMELO = '#d98f2b';

export const FundoBiscoito: React.FC<PropsBiscoito> = ({frame, forma = 'circulo', progresso = 0, trincas = 0, quebrou = false, sucesso = false}) => {
  const {F, eli} = fabricaForma('bis-f');
  const {x: cx, y: cy, r: R} = CENTRO_BISCOITO;
  const pts = contornoPx(forma);
  const d = caminho(pts);
  const ag = pontoAgulha(forma, progresso);
  const bolhas = Array.from({length: 70}, (_, i) => {
    const a = ruido(i * 1.7) * Math.PI * 2;
    const rr = Math.sqrt(ruido(i * 3.1)) * (R - 30);
    return {x: cx + Math.cos(a) * rr, y: cy + Math.sin(a) * rr, r: 4 + ruido(i * 5.3) * 11, claro: ruido(i * 7.7) > 0.5};
  });
  // trincas finas que crescem a partir do contorno
  const trincaEls = Array.from({length: 9}, (_, i) => {
    const p0 = pontoAgulha(forma, (i + 0.3) / 9);
    const a = ruido(i * 9.1) * Math.PI * 2;
    const L = (30 + ruido(i * 4.4) * 70) * Math.min(1, Math.max(0, trincas * 1.6 - i * 0.07));
    if (L < 2) return null;
    const m1 = {x: p0.x + Math.cos(a) * L * 0.5 + 6, y: p0.y + Math.sin(a) * L * 0.5 - 5};
    const m2 = {x: p0.x + Math.cos(a) * L, y: p0.y + Math.sin(a) * L};
    return <path key={i} d={`M${p0.x} ${p0.y} L${m1.x} ${m1.y} L${m2.x} ${m2.y}`} stroke="#6b3a10" strokeWidth={3} fill="none" strokeLinecap="round" />;
  });
  // racha grande ao quebrar: atravessa a forma a partir da agulha
  const ang = Math.atan2(ag.y - cy, ag.x - cx);
  const racha: Pt[] = [];
  for (let i = 0; i <= 8; i++) {
    const t = i / 8;
    const rr = R * 1.05 * (1 - t) + 20;
    const jit = (ruido(i * 2.9) - 0.5) * 50;
    racha.push([cx + Math.cos(ang + 0.15) * rr + Math.cos(ang + Math.PI / 2) * jit, cy + Math.sin(ang + 0.15) * rr + Math.sin(ang + Math.PI / 2) * jit]);
  }
  const caco = `M${cx + Math.cos(ang - 0.5) * R} ${cy + Math.sin(ang - 0.5) * R} A${R} ${R} 0 0 1 ${cx + Math.cos(ang + 0.5) * R} ${cy + Math.sin(ang + 0.5) * R} L${ag.x} ${ag.y} Z`;
  const brilhoOk = sucesso ? 0.6 + 0.4 * Math.sin(frame / 4) : 0;
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}>
      <defs>
        <clipPath id="bis-f-bisc"><circle cx={cx} cy={cy} r={R} /></clipPath>
        <radialGradient id="bis-f-brilho" cx={cx} cy={cy} r={R * 1.5} gradientUnits="userSpaceOnUse">
          <stop offset="0" stopColor="#fff3c4" stopOpacity="0.9" />
          <stop offset="1" stopColor="#ffd56a" stopOpacity="0" />
        </radialGradient>
      </defs>
      {/* tampo da carteira de madeira */}
      <rect x={0} y={0} width={1920} height={1080} fill="#b77a44" />
      {Array.from({length: 9}, (_, i) => (
        <g key={i}>
          <rect x={0} y={i * 124 - 10} width={1920} height={120} fill={i % 2 ? '#b0743f' : '#bd8049'} />
          <path d={`M0 ${i * 124 + 110} L1920 ${i * 124 + 104}`} stroke="#6e4220" strokeWidth={6} />
          {[0, 1, 2].map((k) => (
            <path key={k} d={`M${ruido(i * 3 + k) * 1700} ${i * 124 + 30 + k * 26} q120 -10 260 4 q100 8 220 -2`} stroke="#8a5530" strokeWidth={3} fill="none" opacity={0.55} />
          ))}
        </g>
      ))}
      {/* nós e rabiscos entalhados na carteira */}
      <ellipse cx={260} cy={240} rx={36} ry={18} fill="#8a5530" stroke="#6e4220" strokeWidth={4} />
      <ellipse cx={1650} cy={900} rx={44} ry={20} fill="#8a5530" stroke="#6e4220" strokeWidth={4} />
      <g fontFamily={FONTE_T} fill="none" stroke="#6e4220" strokeWidth={2.4} opacity={0.85}>
        <text x={210} y={880} fontSize={54} transform="rotate(-8 210 880)">JU + LEO</text>
        <text x={1520} y={200} fontSize={40} transform="rotate(6 1520 200)">SOCORRO</text>
        <text x={1460} y={1010} fontSize={34} transform="rotate(-4 1460 1010)">PROVA DIA 12</text>
      </g>
      <path d="M1580 248 l40 0 M120 960 q30 -20 60 0 q30 20 60 0" stroke="#6e4220" strokeWidth={4} fill="none" />
      {/* luz da janela na mesa (fim de tarde) */}
      <g opacity={0.22}>
        <path d="M1920 0 L1240 0 L560 1080 L1460 1080 Z" fill="#ffe2a0" />
        <path d="M1500 0 L1460 0 L820 1080 L880 1080 Z M1820 0 L1780 0 L1180 1080 L1240 1080 Z" fill="#5a2a2a" />
      </g>
      {/* objetos da carteira: lápis, borracha, apontador, régua, lancheira */}
      <g transform="translate(240 470) rotate(-28)">
        <rect x={-150} y={-14} width={260} height={28} fill="#ffc93c" stroke={TINTA} strokeWidth={5} />
        <path d="M110 -14 L160 0 L110 14 Z" fill="#f3d2b3" stroke={TINTA} strokeWidth={5} strokeLinejoin="round" />
        <path d="M144 -5 L160 0 L144 5 Z" fill={TINTA} />
        <rect x={-176} y={-14} width={30} height={28} rx={5} fill="#f472b6" stroke={TINTA} strokeWidth={5} />
        <path d="M-150 -4 L110 -4" stroke="#fff1a8" strokeWidth={4} />
        <path d="M-60 -14 l0 28 M-20 -14 l0 28" stroke="#d1a21a" strokeWidth={3} />
      </g>
      <g transform="translate(330 640) rotate(14)">
        {F('M-50 -26 L50 -26 L50 26 L-50 26 Z', '#f8fafc', {dx: 8, sw: 5, rim: 30})}
        <path d="M-50 -26 L-10 -26 L-10 26 L-50 26 Z" fill="#3c7ddc" stroke={TINTA} strokeWidth={5} />
      </g>
      <g transform="translate(1650 520) rotate(-12)">
        <rect x={-60} y={-260} width={70} height={520} rx={6} fill="#f3e6c4" stroke={TINTA} strokeWidth={5} opacity={0.95} />
        {Array.from({length: 26}, (_, i) => <path key={i} d={`M-60 ${-250 + i * 20} l${i % 5 === 0 ? 30 : 16} 0`} stroke={TINTA} strokeWidth={2.4} />)}
      </g>
      <g transform="translate(1560 860) rotate(8)">
        {F('M-100 -70 L100 -70 L110 70 L-110 70 Z', '#3c7ddc', {dx: 12, rim: 60})}
        <path d="M-60 -70 Q0 -130 60 -70" stroke={TINTA} strokeWidth={12} fill="none" />
        <path d="M-60 -70 Q0 -130 60 -70" stroke="#e2403a" strokeWidth={6} fill="none" />
        <rect x={-50} y={-30} width={100} height={50} rx={8} fill="#ffc93c" stroke={TINTA} strokeWidth={4} />
        <text x={0} y={4} fontFamily={FONTE} fontWeight={800} fontSize={20} textAnchor="middle" fill="#7a1f1f">MERENDA</text>
      </g>
      {/* concha com açúcar derretido e cubinhos de açúcar */}
      <g transform="translate(330 250) rotate(20)">
        <path d="M60 0 L300 -10" stroke={TINTA} strokeWidth={18} strokeLinecap="round" />
        <path d="M60 0 L300 -10" stroke="#9aa1ab" strokeWidth={10} strokeLinecap="round" />
        {F(eli(0, 0, 80, 56), '#7b818c', {dx: 10, sw: 6})}
        <ellipse cx={0} cy={-6} rx={58} ry={34} fill="#b8641a" stroke={TINTA} strokeWidth={4} />
        <ellipse cx={-14} cy={-14} rx={20} ry={8} fill="#f0a54a" />
      </g>
      {[[1360, 210], [1410, 240], [1380, 270]].map(([ux, uy], i) => (
        <g key={i} transform={`translate(${ux} ${uy}) rotate(${i * 17})`}>
          <path d="M-18 -10 L4 -20 L22 -8 L22 14 L0 24 L-18 12 Z" fill="#fffaf0" stroke={TINTA} strokeWidth={4} strokeLinejoin="round" />
          <path d="M-18 -10 L0 0 L22 -8 M0 0 L0 24" stroke="#d6cfc0" strokeWidth={3} fill="none" />
        </g>
      ))}
      {/* bandeja de lata */}
      <ellipse cx={cx - 30} cy={cy + 40} rx={R + 90} ry={R + 70} fill="rgba(60,20,30,0.35)" />
      {F(eli(cx, cy, R + 70, R + 70), '#aeb5bf', {dx: 22, sh: '#7b818c', rim: cx + R - 40, sw: 7})}
      <circle cx={cx} cy={cy} r={R + 40} fill="#c5cbd3" stroke="#7b818c" strokeWidth={6} />
      <path d={`M${cx - R - 20} ${cy - 120} A${R + 50} ${R + 50} 0 0 1 ${cx - 100} ${cy - R - 40}`} stroke="#ffffff" strokeWidth={10} fill="none" opacity={0.6} strokeLinecap="round" />
      {/* biscoito */}
      <circle cx={cx - 10} cy={cy + 16} r={R} fill="rgba(80,40,10,0.4)" />
      <g transform={quebrou ? `translate(${Math.sin(frame * 3) * 2} 0)` : undefined}>
        {F(eli(cx, cy, R, R), CARAMELO, {dx: 16, sh: '#a8661a', rim: cx + R * 0.5, rimCor: '#ffcf7a', sw: 7})}
        <g clipPath="url(#bis-f-bisc)">
          <circle cx={cx} cy={cy} r={R - 18} fill="none" stroke="#b8731f" strokeWidth={14} opacity={0.6} />
          {bolhas.map((b, i) => (
            <g key={i}>
              <circle cx={b.x} cy={b.y} r={b.r} fill={b.claro ? '#eaa94a' : '#c27a22'} opacity={0.75} />
              {b.claro && <circle cx={b.x - b.r * 0.3} cy={b.y - b.r * 0.3} r={b.r * 0.3} fill="#ffe2a0" opacity={0.8} />}
            </g>
          ))}
          <path d={`M${cx - R * 0.7} ${cy - R * 0.5} Q${cx - R * 0.3} ${cy - R * 0.9} ${cx + R * 0.2} ${cy - R * 0.85}`} stroke="#ffe7b0" strokeWidth={16} fill="none" strokeLinecap="round" opacity={0.55} />
        </g>
        {/* forma carimbada */}
        {sucesso && <circle cx={cx} cy={cy} r={R * 1.3} fill="url(#bis-f-brilho)" opacity={brilhoOk} />}
        <path d={d} fill={sucesso ? '#f2b35a' : 'none'} stroke="#a8661a" strokeWidth={10} strokeLinejoin="round" opacity={0.8} transform="translate(-3 3)" />
        <path d={d} fill="none" stroke="#f6c46e" strokeWidth={4} strokeLinejoin="round" transform="translate(3 -3)" opacity={0.85} />
        {/* parte já raspada (sulco fundo) */}
        {progresso > 0 && (
          <g strokeLinejoin="round" strokeLinecap="round" fill="none">
            <path d={caminho(contornoParcial(forma, progresso), false)} stroke="#2a1206" strokeWidth={13} />
            <path d={caminho(contornoParcial(forma, progresso), false)} stroke="#5a2a08" strokeWidth={5} transform="translate(-2 2)" />
            <path d={caminho(contornoParcial(forma, progresso), false)} stroke="#ffd27a" strokeWidth={2.4} transform="translate(5 -5)" opacity={0.9} />
          </g>
        )}
        {trincaEls}
        {/* farelinhos raspados perto do sulco */}
        {Array.from({length: Math.round(progresso * 26)}, (_, i) => {
          const p = pontoAgulha(forma, (i / 26) * progresso + 0.004);
          return <circle key={i} cx={p.x + (ruido(i * 3) - 0.5) * 40} cy={p.y + (ruido(i * 5) - 0.5) * 40} r={2 + ruido(i) * 4} fill="#f0b55a" stroke="#8a4a12" strokeWidth={1.4} />;
        })}
        {quebrou && (
          <g>
            <path d={caminho(racha, false)} stroke="#2a1206" strokeWidth={9} fill="none" strokeLinejoin="round" strokeLinecap="round" />
            <path d={caminho(racha, false)} stroke="#ffcf7a" strokeWidth={2.4} fill="none" strokeLinejoin="round" transform="translate(3 -3)" />
            {[2, 4, 6].map((i) => (
              <path key={i} d={`M${racha[i][0]} ${racha[i][1]} l${(ruido(i) - 0.5) * 120} ${(ruido(i * 2) - 0.5) * 120}`} stroke="#2a1206" strokeWidth={5} strokeLinecap="round" />
            ))}
            <g transform={`translate(${Math.cos(ang) * 46} ${Math.sin(ang) * 46 + 10}) rotate(8 ${ag.x} ${ag.y})`}>
              <path d={caco} fill={CARAMELO} stroke={TINTA} strokeWidth={6} strokeLinejoin="round" />
              <path d={caco} fill="#a8661a" opacity={0.35} />
            </g>
          </g>
        )}
      </g>
      {/* etiqueta com o nome da forma */}
      <g transform={`translate(${cx - R - 520} ${cy + 190}) rotate(-8)`}>
        <rect x={-10} y={-36} width={NOME_FORMA[forma].length * 22 + 30} height={56} rx={6} fill={ESC.papel} stroke={TINTA} strokeWidth={5} />
        <rect x={-18} y={-44} width={40} height={16} fill="#e9d48a" opacity={0.85} transform="rotate(-12)" />
        <text x={NOME_FORMA[forma].length * 11 + 5} y={6} fontFamily={FONTE_T} fontSize={38} textAnchor="middle" fill="#7a1f1f">{NOME_FORMA[forma]}</text>
      </g>
    </svg>
  );
};

export const FrenteBiscoito: React.FC<PropsBiscoito> = ({frame, forma = 'circulo', progresso = 0, quebrou = false, sucesso = false, pele = '#f1c6a0', manga = '#3b82f6', semMao = false}) => {
  const ag = pontoAgulha(forma, progresso);
  const treme = quebrou ? 0 : Math.sin(frame * 1.7) * 1.6 + Math.sin(frame * 0.6) * 1.2;
  const sobe = quebrou ? -40 : sucesso ? -60 : 0;
  const tx = ag.x + treme;
  const ty = ag.y + treme * 0.6 + sobe;
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}>
      {!semMao && (
        <g transform={`translate(${tx} ${ty})`}>
          {/* sombra da mão no biscoito */}
          <ellipse cx={-60} cy={60} rx={160} ry={70} fill="rgba(60,20,10,0.28)" transform="rotate(36 -60 60)" />
          {/* braço, mão e agulha: ponta da agulha em (0,0); o braço vem do canto de cima à direita */}
          <g transform="rotate(36)">
            {/* antebraço e manga na cor da IA */}
            <path d="M-62 -300 L-96 -1400 L110 -1400 L74 -300 Z" fill={pele} stroke={TINTA} strokeWidth={7} strokeLinejoin="round" />
            <path d="M40 -320 L70 -1400" stroke="#ff9a3c" strokeWidth={10} opacity={0.55} />
            <path d="M-84 -470 Q8 -440 100 -470 L130 -1400 L-120 -1400 Z" fill={manga} stroke={TINTA} strokeWidth={7} strokeLinejoin="round" />
            <path d="M-84 -470 Q8 -440 100 -470 L104 -520 Q8 -492 -88 -520 Z" fill={manga} stroke={TINTA} strokeWidth={6} strokeLinejoin="round" />
            <path d="M-80 -540 L-100 -1300" stroke={TINTA} strokeWidth={5} opacity={0.25} />
            <path d="M80 -540 L104 -1300" stroke="#ffffff" strokeWidth={8} opacity={0.25} />
            {/* agulha */}
            <path d="M0 0 L-6 -40 L-6 -250 Q0 -266 6 -250 L6 -40 Z" fill="#d7dde4" stroke={TINTA} strokeWidth={4.5} strokeLinejoin="round" />
            <ellipse cx={0} cy={-236} rx={2.6} ry={10} fill="#5b616c" />
            <path d="M-2 -40 L-2 -150" stroke="#ffffff" strokeWidth={2.4} opacity={0.9} />
            {/* palma e dedos fechados */}
            <ellipse cx={12} cy={-300} rx={82} ry={92} fill={pele} stroke={TINTA} strokeWidth={6} />
            <path d="M70 -330 Q100 -300 84 -262 M76 -272 Q104 -240 80 -214" stroke={TINTA} strokeWidth={5} fill={pele} strokeLinecap="round" />
            <path d="M60 -360 Q86 -330 80 -290" stroke="#ff9a3c" strokeWidth={8} fill="none" opacity={0.55} strokeLinecap="round" />
            <ellipse cx={-20} cy={-300} rx={30} ry={46} fill="#000000" opacity={0.08} />
            {/* polegar e indicador em pinça */}
            <path d="M-58 -262 Q-62 -196 -14 -176" stroke={TINTA} strokeWidth={46} fill="none" strokeLinecap="round" />
            <path d="M-58 -262 Q-62 -196 -14 -176" stroke={pele} strokeWidth={34} fill="none" strokeLinecap="round" />
            <path d="M66 -238 Q50 -184 14 -172" stroke={TINTA} strokeWidth={46} fill="none" strokeLinecap="round" />
            <path d="M66 -238 Q50 -184 14 -172" stroke={pele} strokeWidth={34} fill="none" strokeLinecap="round" />
            <path d="M8 -180 q10 -8 18 -2" stroke={TINTA} strokeWidth={3} fill="none" />
            <ellipse cx={22} cy={-176} rx={9} ry={7} fill="#fbe3e8" stroke={TINTA} strokeWidth={2.4} transform="rotate(-30 22 -176)" />
            <ellipse cx={-20} cy={-180} rx={9} ry={7} fill="#fbe3e8" stroke={TINTA} strokeWidth={2.4} transform="rotate(30 -20 -180)" />
            {quebrou && <path d="M14 -10 l22 -8 M16 6 l24 4 M-14 -10 l-22 -8" stroke={TINTA} strokeWidth={5} strokeLinecap="round" />}
            {/* gotinha de suor de nervoso */}
            {!quebrou && (frame % 70) < 40 && <path d={`M${-90} ${-380 + (frame % 70) * 1.2} q-8 14 0 20 q8 -6 0 -20 Z`} fill="#bfe6ff" stroke={TINTA} strokeWidth={3} />}
          </g>
          {/* faísquinhas de raspar */}
          {!quebrou && progresso > 0 && progresso < 1 && [0, 1, 2].map((i) => {
            const f = ((frame + i * 4) % 12) / 12;
            return <circle key={i} cx={-10 - f * 40 * (i - 1)} cy={-6 + f * 30} r={4 * (1 - f)} fill="#f0b55a" stroke={TINTA} strokeWidth={1.4} />;
          })}
        </g>
      )}
      {quebrou && (
        <g>
          {[0, 1, 2, 3, 4, 5, 6, 7].map((i) => {
            const a = (i / 8) * Math.PI * 2;
            return <path key={i} d={`M${ag.x + Math.cos(a) * 40} ${ag.y + Math.sin(a) * 40} L${ag.x + Math.cos(a) * 90} ${ag.y + Math.sin(a) * 90}`} stroke="#ffffff" strokeWidth={8} strokeLinecap="round" opacity={0.9} />;
          })}
          <g transform={`translate(${ag.x} ${ag.y - 120}) rotate(-8)`}>
            <text fontFamily={FONTE_T} fontSize={110} textAnchor="middle" fill={TINTA} stroke={TINTA} strokeWidth={14} strokeLinejoin="round">CRAC!</text>
            <text fontFamily={FONTE_T} fontSize={110} textAnchor="middle" fill="#ffe27a">CRAC!</text>
          </g>
        </g>
      )}
      <Folhas frame={frame} n={3} y0={100} y1={1000} semente={5} />
      <Vinheta forca={0.6} />
    </svg>
  );
};

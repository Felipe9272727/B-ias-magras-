// JOGO 5 — PONTE DE VIDRO: ponte de 10 passos sobre o vão do ginásio velho (vista lateral, um pouco de cima).
// Cada passo tem 2 placas: lado 'esq' (fileira de trás) e lado 'dir' (fileira da frente). Estados por placa:
// 'intacta' (vidro), 'quebrada' (só a moldura com cacos), 'segura' (testada: brilho verde e pegada de giz).
// `quebrando` anima os cacos caindo. Fila na plataforma de saída (esquerda), chegada à direita.
import React from 'react';
import {clamp, ESC, FONTE, FONTE_T, ruido, TINTA} from './base';
import {Bandeirinhas, Folhas, RaiosSol, Vinheta} from './Escola';
import {fabricaForma} from './Forma';

export type EstadoPlaca = 'intacta' | 'quebrada' | 'segura';
export type LadoPonte = 'esq' | 'dir';
export const PASSOS_PONTE = 10;
export const ALTURA_PONTE = 300; // altura dos jogadores nesta cena

const X0 = 320; // começo das placas
const X1 = 1600; // fim das placas
const PASSO = (X1 - X0) / PASSOS_PONTE;
const Y_TRAS = 690; // pés na fileira de trás (esq)
const Y_FRENTE = 772; // pés na fileira da frente (dir)
const SKEW = 44; // inclinação das placas (vista de cima)

// pés de quem pisa na placa (linha 0..9)
export const posPlaca = (linha: number, lado: LadoPonte) => ({
  x: X0 + (linha + 0.5) * PASSO + (lado === 'esq' ? SKEW * 0.5 : -SKEW * 0.5),
  y: lado === 'esq' ? Y_TRAS : Y_FRENTE,
});
export const VAGAS_FILA_PONTE = [{x: 250, y: Y_FRENTE - 14}, {x: 190, y: Y_TRAS + 10}, {x: 110, y: Y_FRENTE - 6}, {x: 50, y: Y_TRAS + 14}];
export const VAGAS_CHEGADA_PONTE = [{x: 1650, y: Y_FRENTE - 14}, {x: 1730, y: Y_TRAS + 10}, {x: 1800, y: Y_FRENTE - 6}, {x: 1870, y: Y_TRAS + 14}];

type PropsPonte = {
  frame: number;
  placas?: [EstadoPlaca, EstadoPlaca][]; // 10 linhas: [esq, dir]
  quebrando?: {linha: number; lado: LadoPonte; quadros: number} | null;
  destaque?: number | null; // linha atual (a placa numerada pisca)
};

const quad = (linha: number, lado: LadoPonte) => {
  const xa = X0 + linha * PASSO + 6;
  const xb = X0 + (linha + 1) * PASSO - 6;
  const yt = (lado === 'esq' ? Y_TRAS : Y_FRENTE) - 36;
  const yb = (lado === 'esq' ? Y_TRAS : Y_FRENTE) + 30;
  const sk = lado === 'esq' ? SKEW : 0;
  return {xa, xb, yt, yb, sk, d: `M${xa + sk} ${yt} L${xb + sk} ${yt} L${xb + sk - SKEW} ${yb} L${xa + sk - SKEW} ${yb} Z`};
};

export const FundoPonte: React.FC<PropsPonte & {semAvisos?: boolean}> = ({frame, placas, quebrando = null, destaque = null, semAvisos = false}) => {
  const {F, ret} = fabricaForma('pon-f');
  const estado = (l: number, lado: LadoPonte): EstadoPlaca => (placas?.[l]?.[lado === 'esq' ? 0 : 1] ?? 'intacta');
  const placaEl = (l: number, lado: LadoPonte) => {
    const q = quad(l, lado);
    const st = estado(l, lado);
    const recem = quebrando && quebrando.linha === l && quebrando.lado === lado && quebrando.quadros < 8;
    const moldura = (
      <path d={q.d} fill="none" stroke="#5b616c" strokeWidth={7} strokeLinejoin="round" />
    );
    if (st === 'quebrada' && !recem) {
      return (
        <g key={l + lado}>
          <path d={q.d} fill="#1a1230" opacity={0.55} />
          {/* cacos presos na moldura */}
          <path d={`M${q.xa + q.sk} ${q.yt} l26 0 l-14 14 Z M${q.xb + q.sk} ${q.yt} l-30 0 l10 18 l12 -8 Z M${q.xa + q.sk - SKEW} ${q.yb} l30 0 l-20 -12 Z M${q.xb + q.sk - SKEW} ${q.yb} l-22 0 l12 -16 Z`} fill="#bfe8f5" stroke={TINTA} strokeWidth={2.4} strokeLinejoin="round" opacity={0.9} />
          {moldura}
          <path d={q.d} fill="none" stroke={TINTA} strokeWidth={3} />
        </g>
      );
    }
    const segura = st === 'segura';
    const pulso = segura ? 0.5 + 0.5 * Math.sin(frame / 6 + l) : 0;
    const cx = (q.xa + q.xb) / 2 + q.sk - SKEW / 2;
    const cy = (q.yt + q.yb) / 2;
    return (
      <g key={l + lado}>
        {segura && <path d={q.d} fill="#3ee06a" opacity={0.25 + pulso * 0.2} transform={`translate(0 2)`} stroke="#3ee06a" strokeWidth={14} strokeLinejoin="round" />}
        <path d={q.d} fill={segura ? '#b8f5d0' : ESC.vidro} opacity={0.78} />
        <path d={`M${q.xa + q.sk + 14} ${q.yt + 4} L${q.xa + q.sk + 40} ${q.yt + 4} L${q.xa + q.sk + 10} ${q.yb - 4} L${q.xa + q.sk - 16} ${q.yb - 4} Z`} fill="#ffffff" opacity={0.55} />
        <path d={`M${q.xb + q.sk - 30} ${q.yt + 4} L${q.xb + q.sk - 22} ${q.yt + 4} L${q.xb + q.sk - 52} ${q.yb - 4} L${q.xb + q.sk - 60} ${q.yb - 4} Z`} fill="#ffffff" opacity={0.4} />
        {moldura}
        <path d={q.d} fill="none" stroke={TINTA} strokeWidth={3} />
        {segura && (
          <g transform={`translate(${cx} ${cy}) scale(1 0.42)`} opacity={0.95}>
            <path d="M-26 -10 q-6 -26 8 -30 q14 2 10 30 q-4 14 -18 0 Z M10 18 q-4 -26 10 -28 q14 4 8 30 q-6 12 -18 -2 Z" fill="#fff6e0" stroke={TINTA} strokeWidth={4} />
          </g>
        )}
        {recem && (
          <g>
            {[0, 1, 2, 3].map((i) => (
              <path key={i} d={`M${cx} ${cy} L${cx + Math.cos(i * 1.6) * 70} ${cy + Math.sin(i * 1.6) * 24}`} stroke="#ffffff" strokeWidth={4} strokeLinecap="round" />
            ))}
          </g>
        )}
      </g>
    );
  };
  // cacos caindo
  const cacos = quebrando
    ? Array.from({length: 18}, (_, i) => {
        const q = quad(quebrando.linha, quebrando.lado);
        const t = quebrando.quadros;
        const x = q.xa + ruido(i * 2.3) * (q.xb - q.xa) + (ruido(i * 7) - 0.5) * t * 3;
        const y = q.yt + 10 + t * (4 + ruido(i) * 4) + 0.6 * t * t * (0.6 + ruido(i * 5) * 0.4);
        if (y > 1120) return null;
        const rot = t * (8 + ruido(i * 3) * 20) + i * 40;
        const s = 0.6 + ruido(i * 9) * 0.9;
        return <path key={i} transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`} d="M-14 -10 L16 -6 L4 14 Z" fill="#bfe8f5" stroke={TINTA} strokeWidth={3} strokeLinejoin="round" opacity={clamp(1.4 - t / 40, 0, 1)} />;
      })
    : null;
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}>
      <defs>
        <linearGradient id="pon-f-vao" x1="0" y1="800" x2="0" y2="1080" gradientUnits="userSpaceOnUse">
          <stop offset="0" stopColor="#4a2a4a" />
          <stop offset="1" stopColor="#120a1e" />
        </linearGradient>
        <linearGradient id="pon-f-par" x1="0" y1="0" x2="0" y2="820" gradientUnits="userSpaceOnUse">
          <stop offset="0" stopColor="#4a3050" />
          <stop offset="1" stopColor="#b9766a" />
        </linearGradient>
      </defs>
      {/* parede alta do ginásio */}
      <rect x={0} y={0} width={1920} height={820} fill="url(#pon-f-par)" />
      {Array.from({length: 6}, (_, i) => {
        const jx = 120 + i * 300;
        return (
          <g key={i}>
            <path d={`M${jx} 300 L${jx} 140 Q${jx + 90} 70 ${jx + 180} 140 L${jx + 180} 300 Z`} fill="#ffb27a" stroke={TINTA} strokeWidth={6} />
            <path d={`M${jx + 90} 92 L${jx + 90} 300 M${jx} 210 L${jx + 180} 210`} stroke="#4a3448" strokeWidth={7} />
            {ruido(i * 3.7) < 0.4 && <path d={`M${jx + 20} 240 l30 20 l-12 14 l30 16`} stroke="#ffffff" strokeWidth={3} fill="none" />}
          </g>
        );
      })}
      <rect x={0} y={0} width={1920} height={50} fill="#3b2a3a" />
      {Array.from({length: 20}, (_, i) => <path key={i} d={`M${i * 100} 0 L${i * 100 + 50} 50 L${i * 100 + 100} 0`} stroke="#6b5a6a" strokeWidth={5} fill="none" />)}
      {/* espaldar e corda de escalar */}
      <g>
        {[30, 70, 110].map((ex) => <rect key={ex} x={ex} y={360} width={12} height={300} fill="#a86d3c" stroke={TINTA} strokeWidth={3} />)}
        {Array.from({length: 9}, (_, i) => <path key={i} d={`M24 ${350 + i * 30} L128 ${350 + i * 30}`} stroke="#c98a4a" strokeWidth={7} />)}
      </g>
      <path d={`M1790 50 Q${1790 + Math.sin(frame / 30) * 14} 300 ${1784 + Math.sin(frame / 30) * 22} 520`} stroke={TINTA} strokeWidth={16} fill="none" strokeLinecap="round" />
      <path d={`M1790 50 Q${1790 + Math.sin(frame / 30) * 14} 300 ${1784 + Math.sin(frame / 30) * 22} 520`} stroke="#d9b77a" strokeWidth={9} fill="none" strokeDasharray="8 6" strokeLinecap="round" />
      <Bandeirinhas x1={0} y1={60} x2={1920} y2={60} frame={frame} n={26} flecha={40} semente={11} />
      {/* faixa velha e prateleira de troféus empoeirados */}
      {/* R4: as placas somem quando a câmera está perto (close / seguindo): cortadas pareciam erro */}
      {!semAvisos ? (
      <g transform="translate(1440 560) rotate(3)">
        <path d="M-240 -40 L240 -40 L250 40 L60 40 L40 56 L20 40 L-250 40 Z" fill="#3c7ddc" stroke={TINTA} strokeWidth={6} strokeLinejoin="round" />
        <text y={14} fontFamily={FONTE_T} fontSize={42} textAnchor="middle" fill="#fff4d6" letterSpacing={2}>GINCANA DE 2009</text>
        <path d="M-250 -40 L-270 -70 M250 -40 L270 -70" stroke={TINTA} strokeWidth={4} />
      </g>
      ) : null}
      <g transform="translate(470 560)">
        <rect x={-180} y={0} width={360} height={18} fill="#7a4a28" stroke={TINTA} strokeWidth={5} />
        {[-130, -50, 40, 120].map((tx, i) => (
          <g key={i} transform={`translate(${tx} 0) scale(${0.8 + ruido(i) * 0.5})`}>
            <rect x={-22} y={-14} width={44} height={14} fill="#5b3a22" stroke={TINTA} strokeWidth={3} />
            <path d="M-26 -70 Q-26 -36 0 -30 Q26 -36 26 -70 Z" fill={i === 2 ? '#c0c6ce' : '#d0a03e'} stroke={TINTA} strokeWidth={4} />
            <path d="M-26 -62 q-16 0 -14 14 q2 10 14 6 M26 -62 q16 0 14 14 q-2 10 -14 6" fill="none" stroke={TINTA} strokeWidth={4} />
            <rect x={-5} y={-30} width={10} height={16} fill="#a07a2a" stroke={TINTA} strokeWidth={3} />
            <path d="M-14 -62 q4 16 2 26" stroke="#fff3c4" strokeWidth={4} fill="none" opacity={0.7} />
          </g>
        ))}
        <path d="M-170 -4 q60 -6 120 0" stroke="#e8d8c8" strokeWidth={3} opacity={0.5} />
      </g>
      {/* placa de aviso */}
      {!semAvisos ? (
      <g data-chk="aviso" transform="translate(800 420) rotate(-2)">
        {F(ret(-260, -50, 520, 100, 10), '#ffc93c', {dx: 10, sw: 6, rim: 200})}
        <text y={-6} fontFamily={FONTE_T} fontSize={38} textAnchor="middle" fill="#7a1f1f">PROIBIDO CORRER NA PONTE</text>
        <text y={34} fontFamily={FONTE} fontWeight={800} fontSize={20} textAnchor="middle" fill="#3a2410">(e proibido cair também)</text>
      </g>
      ) : null}
      {/* o vão */}
      <path d="M0 806 L1920 806 L1920 1080 L0 1080 Z" fill="url(#pon-f-vao)" />
      {/* paredes do buraco em perspectiva e o chão lá embaixo */}
      <path d="M300 810 L520 1030 L1400 1030 L1620 810" fill="none" stroke="#2a1830" strokeWidth={6} />
      <path d="M520 1030 L1400 1030 L1460 1080 L460 1080 Z" fill="#3a2a40" />
      
      {/* colchões azuis lá no fundo (queda cartoon) */}
      {[[720, 1058], [940, 1066], [1160, 1056]].map(([mx, my], i) => (
        <g key={i} transform={`rotate(${(ruido(i) - 0.5) * 12} ${mx} ${my})`}>
          <rect x={mx - 90} y={my - 22} width={180} height={40} rx={10} fill="#2d5a9a" stroke={TINTA} strokeWidth={4} />
          <path d={`M${mx - 60} ${my - 22} L${mx - 60} ${my + 18} M${mx} ${my - 22} L${mx} ${my + 18} M${mx + 60} ${my - 22} L${mx + 60} ${my + 18}`} stroke="#1e3f70" strokeWidth={3} />
        </g>
      ))}
      <text x={1500} y={990} fontFamily={FONTE_T} fontSize={46} fill="#ffffff" opacity={0.25} transform="rotate(-6 1500 990)">20 METROS</text>
      {/* cabos de sustentação do teto */}
      {Array.from({length: 6}, (_, i) => {
        const cx = X0 + i * PASSO * 2;
        return <path key={i} d={`M${cx} 50 L${cx + 40} ${Y_TRAS - 30}`} stroke="#2a2030" strokeWidth={4} opacity={0.8} />;
      })}
      {/* plataformas de saída e chegada */}
      {[[0, X0 - 10], [X1 + 10, 1930]].map(([a, b], i) => (
        <g key={i}>
          <rect x={a + 20} y={Y_FRENTE + 50} width={40} height={420} fill="#5b616c" stroke={TINTA} strokeWidth={5} />
          <rect x={b - 60} y={Y_FRENTE + 50} width={40} height={420} fill="#5b616c" stroke={TINTA} strokeWidth={5} />
          {F(`M${a - 10} ${Y_TRAS - 40} L${b + 10} ${Y_TRAS - 40} L${b - SKEW + 10} ${Y_FRENTE + 32} L${a - SKEW - 10} ${Y_FRENTE + 32} Z`, '#a86d3c', {dx: 10, sw: 6, rim: b - 80})}
          {F(`M${a - SKEW - 10} ${Y_FRENTE + 32} L${b - SKEW + 10} ${Y_FRENTE + 32} L${b - SKEW + 10} ${Y_FRENTE + 66} L${a - SKEW - 10} ${Y_FRENTE + 66} Z`, '#7a4a28', {dx: 8, sw: 6})}
          <text x={(a + b) / 2 - 10} y={Y_FRENTE + 58} fontFamily={FONTE_T} fontSize={28} textAnchor="middle" fill="#ffe9b8">{i === 0 ? 'SAÍDA' : 'CHEGADA'}</text>
        </g>
      ))}
      {/* vigas da ponte */}
      {(['esq', 'dir'] as const).map((lado) => {
        const y = (lado === 'esq' ? Y_TRAS : Y_FRENTE) + 30;
        const sk = lado === 'esq' ? 0 : -SKEW;
        return (
          <g key={lado}>
            <path d={`M${X0 + sk} ${y} L${X1 + sk} ${y} L${X1 + sk} ${y + 16} L${X0 + sk} ${y + 16} Z`} fill="#6b7280" stroke={TINTA} strokeWidth={5} />
            {Array.from({length: PASSOS_PONTE + 1}, (_, i) => <circle key={i} cx={X0 + sk + i * PASSO} cy={y + 8} r={4} fill="#c8ccd2" stroke={TINTA} strokeWidth={2} />)}
          </g>
        );
      })}
      {Array.from({length: PASSOS_PONTE}, (_, l) => (
        <g key={l}>
          {placaEl(l, 'esq')}
          {placaEl(l, 'dir')}
        </g>
      ))}
      {/* números dos passos */}
      {Array.from({length: PASSOS_PONTE}, (_, l) => {
        const x = X0 + (l + 0.5) * PASSO - SKEW;
        const ativo = destaque === l;
        const s = ativo ? 1.15 + 0.08 * Math.sin(frame / 3) : 1;
        return (
          <g key={'n' + l} transform={`translate(${x} ${Y_FRENTE + 84}) scale(${s})`}>
            <rect x={-24} y={-22} width={48} height={40} rx={6} fill={ativo ? '#ffc93c' : '#fff4d6'} stroke={TINTA} strokeWidth={4} />
            <text y={12} fontFamily={FONTE_T} fontSize={32} textAnchor="middle" fill="#24140a">{l + 1}</text>
          </g>
        );
      })}
      {cacos}
    </svg>
  );
};

export const FrentePonte: React.FC<PropsPonte> = ({frame}) => (
  <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}>
    <RaiosSol frame={frame} x={1900} y={80} op={0.55} />
    {/* poeira flutuando no vão */}
    {Array.from({length: 16}, (_, i) => {
      const px = (ruido(i) * 1920 + frame * (0.2 + ruido(i * 2) * 0.3)) % 1920;
      const py = 820 + ruido(i * 3) * 240 + Math.sin(frame / 25 + i) * 14;
      return <circle key={i} cx={px} cy={py} r={2 + ruido(i * 5) * 3} fill="#ffd9b0" opacity={0.25 + 0.2 * Math.sin(frame / 12 + i)} />;
    })}
    <Folhas frame={frame} n={3} y0={200} y1={700} semente={8} />
    <Vinheta forca={0.55} />
  </svg>
);

// O PRÊMIO: cofrinho de porquinho gigante pendurado por correntes no pátio. Cada eliminada joga moedas nele.
// Janelinha na barriga mostra as moedas acumuladas (sobe com `valor / valorMax`), placa com o valor embaixo.
// `caindo`: moedas caem do alto, entram pela fenda e o porquinho balança e brilha.
import React, {useId} from 'react';
import {clamp, FONTE, FONTE_T, ruido, TINTA} from './base';
import {fabricaForma} from './Forma';

export type PropsCofrinho = {
  frame: number;
  valor: number;
  valorMax?: number; // valor com o cofrinho cheio (para a janelinha)
  caindo?: boolean;
  rotulo?: string; // texto da placa (padrão: "R$ <valor>")
  x?: number; // centro (dentro de um svg)
  y?: number; // ponto de onde pendem as correntes
  escala?: number; // 1 = 600x760 px
  semPlaca?: boolean;
};

// "12500" -> "12.500"
export const formataValor = (v: number) => {
  const s = String(Math.round(Math.abs(v)));
  const partes: string[] = [];
  for (let i = s.length; i > 0; i -= 3) partes.unshift(s.slice(Math.max(0, i - 3), i));
  return (v < 0 ? '-' : '') + partes.join('.');
};

const ROSA = '#f59ab8';
const ROSA_SOMBRA = '#d56a91';

const Moeda: React.FC<{x: number; y: number; r: number; rot: number; giro?: number}> = ({x, y, r, rot, giro = 1}) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${Math.max(0.15, Math.abs(giro))} 1)`}>
    <circle r={r} fill="#e0a526" stroke={TINTA} strokeWidth={Math.max(2, r * 0.22)} />
    <circle r={r * 0.68} fill="#f7c948" stroke="#b07d12" strokeWidth={Math.max(1, r * 0.1)} />
    <path d={`M${-r * 0.15} ${-r * 0.4} L${-r * 0.15} ${r * 0.4} M${r * 0.15} ${-r * 0.4} L${r * 0.15} ${r * 0.4}`} stroke="#b07d12" strokeWidth={Math.max(1, r * 0.14)} strokeLinecap="round" />
    <path d={`M${-r * 0.55} ${-r * 0.35} q${r * 0.2} ${-r * 0.3} ${r * 0.5} ${-r * 0.3}`} stroke="#fff3c4" strokeWidth={Math.max(1, r * 0.14)} fill="none" strokeLinecap="round" />
  </g>
);
export {Moeda};

export const Cofrinho: React.FC<PropsCofrinho> = ({frame, valor, valorMax = 10000, caindo = false, rotulo, x = 960, y = 0, escala = 1, semPlaca = false}) => {
  const base = 'cof' + useId().replace(/[^a-zA-Z0-9]/g, '');
  const {F, eli} = fabricaForma(base);
  const cheio = clamp(valor / Math.max(1, valorMax), 0, 1);
  // balanço: leve sempre, forte quando moedas caem
  const ciclo = 20;
  const fase = (frame % ciclo) / ciclo;
  const impacto = caindo ? Math.max(0, 1 - fase * 2.5) : 0;
  const bal = Math.sin(frame / 23) * 2.2 + (caindo ? Math.sin(frame / 3) * 2.4 : 0);
  const pulo = impacto * 10;
  const piscar = frame % 131 < 5;
  const brilhoSlot = caindo ? 0.6 + 0.4 * Math.sin(frame / 2) : 0.25;

  const W0 = 600;
  // corrente com elos
  const corrente = (x0: number, x1: number, y1: number, key: string) => {
    const n = 9;
    return (
      <g key={key}>
        {Array.from({length: n}, (_, i) => {
          const tt = (i + 0.5) / n;
          const cx = x0 + (x1 - x0) * tt;
          const cy = y1 * tt;
          const vert = i % 2 === 0;
          return (
            <ellipse key={i} cx={cx} cy={cy} rx={vert ? 7 : 4} ry={vert ? 13 : 12} fill="none" stroke={TINTA} strokeWidth={vert ? 5.5 : 7} transform={`rotate(${Math.atan2(x1 - x0, y1) * -57.3} ${cx} ${cy})`} />
          );
        })}
        {Array.from({length: n}, (_, i) => {
          const tt = (i + 0.5) / n;
          const cx = x0 + (x1 - x0) * tt;
          const cy = y1 * tt;
          const vert = i % 2 === 0;
          return vert ? (
            <ellipse key={'c' + i} cx={cx} cy={cy} rx={7} ry={13} fill="none" stroke="#9aa1ab" strokeWidth={2.4} transform={`rotate(${Math.atan2(x1 - x0, y1) * -57.3} ${cx} ${cy})`} />
          ) : null;
        })}
      </g>
    );
  };

  const corpo = eli(300, 400, 210, 150);
  const janelaR = 62;
  const nivelY = 400 + 36 + janelaR - cheio * janelaR * 2;
  const moedasPilha: {x: number; y: number; r: number; rot: number}[] = [];
  for (let i = 0; i < 40; i++) {
    const mx = 262 + ruido(i * 3.1) * 110;
    const my = 400 + 36 + janelaR - ruido(i * 5.7) * cheio * janelaR * 2;
    moedasPilha.push({x: mx, y: my, r: 13 + ruido(i) * 5, rot: ruido(i * 2.3) * 180});
  }

  const moedasCaindo = caindo
    ? Array.from({length: 4}, (_, i) => {
        const f = ((frame + i * 5) % ciclo) / ciclo;
        const my = -120 + f * 380;
        return {x: 300 + Math.sin(i * 2.1) * 30 * (1 - f), y: my, giro: Math.cos(frame / 2.5 + i), vis: f < 0.92, i};
      })
    : [];

  const placaTxt = rotulo ?? `R$ ${formataValor(valor)}`;
  const tamPlaca = clamp(470 / Math.max(5, placaTxt.length), 38, 70);

  return (
    <svg x={x - (W0 / 2) * escala} y={y} width={W0 * escala} height={760 * escala} viewBox="0 0 600 760" overflow="visible" style={{overflow: 'visible'}}>
      <g transform={`rotate(${bal} 300 0)`}>
        {corrente(220, 236, 240, 'c1')}
        {corrente(380, 364, 240, 'c2')}
        {moedasCaindo.map((mc) => (mc.vis ? <Moeda key={mc.i} x={mc.x} y={mc.y} r={22} rot={0} giro={mc.giro} /> : null))}
        <g transform={`translate(0 ${-pulo * 0.3}) rotate(${impacto * Math.sin(frame) * 2} 300 400)`}>
          {/* rabinho em espiral */}
          <path d="M96 380 q-40 -10 -36 -40 q6 -26 28 -16 q14 10 -2 22 q-14 6 -18 -8" stroke={TINTA} strokeWidth={13} fill="none" strokeLinecap="round" />
          <path d="M96 380 q-40 -10 -36 -40 q6 -26 28 -16 q14 10 -2 22 q-14 6 -18 -8" stroke={ROSA} strokeWidth={7} fill="none" strokeLinecap="round" />
          {/* perninhas */}
          {[[170, 520], [240, 540], [360, 540], [430, 520]].map(([lx, ly], i) => (
            <g key={i}>{F(`M${lx - 26} ${ly - 30} L${lx + 26} ${ly - 30} L${lx + 22} ${ly + 22} Q${lx} ${ly + 30} ${lx - 22} ${ly + 22} Z`, ROSA, {sh: ROSA_SOMBRA, dx: 8, sw: 5.5, rim: lx + 6})}
              <path d={`M${lx - 20} ${ly + 16} Q${lx} ${ly + 24} ${lx + 20} ${ly + 16}`} stroke={TINTA} strokeWidth={3} fill="none" />
            </g>
          ))}
          {/* orelha de trás */}
          {F('M196 286 L178 208 L256 262 Z', ROSA_SOMBRA, {sh: '#b8587b', dx: 6, sw: 5.5})}
          {/* corpo */}
          {F(corpo, ROSA, {sh: ROSA_SOMBRA, dx: 26, rim: 420, rimW: 16})}
          {/* brilho de porcelana */}
          <path d="M150 330 Q190 280 260 268" stroke="#ffffff" strokeWidth={14} fill="none" strokeLinecap="round" opacity={0.55} />
          <circle cx={292} cy={266} r={7} fill="#ffffff" opacity={0.6} />
          {/* rachadura remendada com fita (escola abandonada) */}
          <path d="M120 420 l22 -10 l6 16 l20 -6 l10 14" stroke={TINTA} strokeWidth={3.4} fill="none" strokeLinejoin="round" />
          <g transform="rotate(24 146 420)"><rect x={116} y={410} width={60} height={18} fill="#f3e6c4" stroke={TINTA} strokeWidth={3} opacity={0.92} /><path d="M124 412 l0 14 M168 412 l0 14" stroke="#c9b88a" strokeWidth={2} /></g>
          {/* pintinhas desenhadas */}
          <g fill="#ffd0de" stroke={TINTA} strokeWidth={2.4}>
            <path d="M200 470 l6 12 l13 2 l-9 9 l2 13 l-12 -6 l-12 6 l2 -13 l-9 -9 l13 -2 Z" />
            <circle cx={378} cy={300} r={9} />
            <circle cx={150} cy={392} r={6} />
          </g>
          {/* janelinha da barriga com as moedas */}
          <defs><clipPath id={base + 'jan'}><circle cx={300} cy={436} r={janelaR} /></clipPath></defs>
          <circle cx={300} cy={436} r={janelaR + 12} fill="#c9cdd4" stroke={TINTA} strokeWidth={6} />
          <circle cx={300} cy={436} r={janelaR} fill="#4b2a3a" />
          <g clipPath={`url(#${base}jan)`}>
            <rect x={220} y={nivelY} width={160} height={200} fill="#b07d12" />
            {moedasPilha.map((mm, i) => <Moeda key={i} x={mm.x} y={mm.y} r={mm.r} rot={mm.rot} />)}
            <path d={`M240 ${nivelY + 4} Q300 ${nivelY - 6} 360 ${nivelY + 4}`} stroke="#fff3c4" strokeWidth={3} fill="none" opacity={cheio > 0.02 ? 0.8 : 0} />
            <path d="M262 400 Q280 386 300 384" stroke="#ffffff" strokeWidth={8} fill="none" strokeLinecap="round" opacity={0.45} />
            <rect x={220} y={360} width={160} height={160} fill="#bfe6ff" opacity={0.12} />
          </g>
          {[0, 60, 120, 180, 240, 300].map((a) => (
            <circle key={a} cx={300 + Math.cos((a * Math.PI) / 180) * (janelaR + 6)} cy={436 + Math.sin((a * Math.PI) / 180) * (janelaR + 6)} r={3.4} fill="#8b929c" stroke={TINTA} strokeWidth={1.6} />
          ))}
          {/* argolas das correntes */}
          {[236, 364].map((ax) => (
            <g key={ax}>
              <path d={`M${ax - 14} 262 Q${ax - 14} 236 ${ax} 236 Q${ax + 14} 236 ${ax + 14} 262`} fill="none" stroke={TINTA} strokeWidth={10} />
              <path d={`M${ax - 14} 262 Q${ax - 14} 236 ${ax} 236 Q${ax + 14} 236 ${ax + 14} 262`} fill="none" stroke="#9aa1ab" strokeWidth={5} />
              <ellipse cx={ax} cy={266} rx={22} ry={8} fill="#8b929c" stroke={TINTA} strokeWidth={4} />
            </g>
          ))}
          {/* fenda das moedas */}
          <ellipse cx={300} cy={262} rx={60} ry={22} fill="#ffe27a" opacity={brilhoSlot * 0.5} />
          <rect x={258} y={252} width={84} height={18} rx={9} fill="#3a1424" stroke={TINTA} strokeWidth={5} />
          <rect x={266} y={257} width={68} height={6} rx={3} fill="#ffcf4a" opacity={brilhoSlot} />
          {/* cabeça: orelha da frente, focinho, olhos */}
          {F('M412 268 L452 196 L470 290 Z', ROSA, {sh: ROSA_SOMBRA, dx: 8, sw: 5.5, rim: 450})}
          <path d="M440 236 L452 214 L458 262" fill="#f7b8cc" stroke={TINTA} strokeWidth={3} strokeLinejoin="round" />
          {F(eli(492, 392, 48, 58), '#f7b0c8', {sh: ROSA_SOMBRA, dx: 12, rim: 506, sw: 6})}
          <ellipse cx={482} cy={372} rx={9} ry={15} fill="#6b2140" stroke={TINTA} strokeWidth={3} />
          <ellipse cx={500} cy={410} rx={9} ry={15} fill="#6b2140" stroke={TINTA} strokeWidth={3} />
          {piscar ? (
            <path d="M386 330 q16 8 32 0" stroke={TINTA} strokeWidth={6} fill="none" strokeLinecap="round" />
          ) : (
            <g>
              <ellipse cx={402} cy={330} rx={17} ry={22} fill="#fffdf5" stroke={TINTA} strokeWidth={5} />
              <circle cx={408 + Math.sin(frame / 30) * 3} cy={334} r={10} fill="#1e1018" />
              <circle cx={404 + Math.sin(frame / 30) * 3} cy={328} r={4} fill="#ffffff" />
            </g>
          )}
          <path d="M376 300 q20 -12 42 -2" stroke={TINTA} strokeWidth={6} fill="none" strokeLinecap="round" />
          <ellipse cx={420} cy={372} rx={22} ry={12} fill="#ff6f91" opacity={0.45} />
          <path d="M424 420 q20 18 40 6" stroke={TINTA} strokeWidth={5} fill="none" strokeLinecap="round" />
          {/* brilho de dinheiro quando recebe */}
          {caindo && (
            <g>
              {[0, 1, 2, 3, 4].map((i) => {
                const a = i * 1.26 + frame / 18;
                const r0 = 230 + ((frame * 3 + i * 40) % 60);
                const sxx = 300 + Math.cos(a) * r0;
                const syy = 380 + Math.sin(a) * r0 * 0.7;
                const s = 0.6 + 0.6 * Math.abs(Math.sin(frame / 4 + i));
                return (
                  <path key={i} transform={`translate(${sxx} ${syy}) scale(${s})`} d="M0 -18 Q3 -3 18 0 Q3 3 0 18 Q-3 3 -18 0 Q-3 -3 0 -18 Z" fill="#fff3a0" stroke={TINTA} strokeWidth={3} strokeLinejoin="round" />
                );
              })}
            </g>
          )}
        </g>
        {/* placa do valor pendurada */}
        {!semPlaca && (
          <g transform={`rotate(${Math.sin(frame / 17) * 3} 300 560)`}>
            <path d="M240 560 L210 608 M360 560 L390 608" stroke={TINTA} strokeWidth={5} />
            <path d="M240 560 L210 608 M360 560 L390 608" stroke="#c9b88a" strokeWidth={2} />
            {F('M150 604 L450 604 Q462 604 462 616 L462 700 Q462 712 450 712 L150 712 Q138 712 138 700 L138 616 Q138 604 150 604 Z', '#2f6b4f', {sh: '#22503b', dx: 10, sw: 6, rim: 430})}
            <rect x={150} y={616} width={300} height={84} rx={8} fill="none" stroke="#e8d7a8" strokeWidth={3} strokeDasharray="10 6" />
            <text x={300} y={638} fontFamily={FONTE} fontWeight={800} fontSize={17} textAnchor="middle" fill="#e8f5e9" letterSpacing={3}>PRÊMIO</text>
            <text x={300} y={638 + tamPlaca * 0.92} fontFamily={FONTE_T} fontSize={tamPlaca} textAnchor="middle" fill="#ffe27a" stroke={TINTA} strokeWidth={5} strokeLinejoin="round" letterSpacing={1.5}>{placaTxt}</text>
            <text x={300} y={638 + tamPlaca * 0.92} fontFamily={FONTE_T} fontSize={tamPlaca} textAnchor="middle" fill="#ffe27a" letterSpacing={1.5}>{placaTxt}</text>
          </g>
        )}
      </g>
    </svg>
  );
};

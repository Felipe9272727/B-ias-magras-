// HUD de "OS JOGOS DA INFÂNCIA" (SVG 1920x1080, por cima de tudo). Grande para ler no celular.
// Esquerda: placa de lousa "JOGO 2 de 6 · BISCOITO" + faixa de rostinhos (eliminada = cinza com X vermelho).
// Direita: "VIVAS 8/12" e o cofrinho com o valor. `pulsoValor`/`pulsoVivas` = quadros desde a última mudança (pulinho).
import React from 'react';
import {clamp, elastico, FONTE, FONTE_T, TINTA} from './base';
import {formataValor} from './Cofrinho';
import {corJogo, IDS_JOGOS, nomeJogo} from './elenco';
import {fabricaForma} from './Forma';
import {RostoJogo} from './Jogador';

export type PropsHud = {
  frame: number;
  jogo: number; // 1..6
  totalJogos?: number;
  nomeJogo: string; // "BISCOITO"
  vivas: number;
  total?: number;
  valor: number;
  ids?: string[]; // ordem da faixa de rostinhos
  eliminadas?: string[];
  destaque?: string | null; // rostinho em destaque (quem está jogando/falando)
  pulsoValor?: number | null;
  pulsoVivas?: number | null;
  semRostos?: boolean;
};

export const HUD_DESCE = 40;
export const HUD_ALTURA = 290; // faixa ocupada no topo (para o compositor não pôr nada importante embaixo)

const pulo = (d: number | null | undefined) => (d === null || d === undefined || d < 0 || d > 24 ? 1 : 1 + 0.35 * (1 - elastico(d / 24)) + (d < 6 ? 0.25 * (d / 6) : 0));

const PorquinhoMini: React.FC<{x: number; y: number; s?: number; frame: number}> = ({x, y, s = 1, frame}) => (
  <g transform={`translate(${x} ${y}) scale(${s}) rotate(${Math.sin(frame / 15) * 4})`}>
    <path d="M-34 -6 q-14 -4 -14 -16 q2 -10 10 -6" stroke={TINTA} strokeWidth={7} fill="none" strokeLinecap="round" />
    <path d="M-34 -6 q-14 -4 -14 -16 q2 -10 10 -6" stroke="#f59ab8" strokeWidth={3.5} fill="none" strokeLinecap="round" />
    {[-20, -6, 10, 22].map((lx) => <rect key={lx} x={lx - 6} y={14} width={12} height={16} rx={3} fill="#f59ab8" stroke={TINTA} strokeWidth={4} />)}
    <path d="M10 -28 L18 -44 L26 -24 Z" fill="#f59ab8" stroke={TINTA} strokeWidth={4} strokeLinejoin="round" />
    <ellipse cx={0} cy={0} rx={40} ry={28} fill="#f59ab8" stroke={TINTA} strokeWidth={5} />
    <ellipse cx={-10} cy={-12} rx={14} ry={5} fill="#ffffff" opacity={0.6} />
    <ellipse cx={40} cy={2} rx={11} ry={13} fill="#f7b0c8" stroke={TINTA} strokeWidth={4} />
    <circle cx={38} cy={-2} r={2.6} fill="#6b2140" /><circle cx={42} cy={6} r={2.6} fill="#6b2140" />
    <circle cx={22} cy={-8} r={4} fill={TINTA} />
    <rect x={-12} y={-30} width={22} height={6} rx={3} fill="#3a1424" stroke={TINTA} strokeWidth={2.4} />
    <g transform={`translate(0 ${-44 - ((frame * 1.5) % 26)})`} opacity={1 - ((frame * 1.5) % 26) / 26}>
      <circle r={9} fill="#f7c948" stroke={TINTA} strokeWidth={3} />
    </g>
  </g>
);

export const Hud: React.FC<PropsHud> = ({frame, jogo, totalJogos = 6, nomeJogo: nome, vivas, total = 12, valor, ids = IDS_JOGOS, eliminadas = [], destaque = null, pulsoValor = null, pulsoVivas = null, semRostos = false}) => {
  const {F, ret} = fabricaForma('hud');
  const elim = new Set(eliminadas);
  // placa do jogo (lousa com moldura de madeira)
  const linha1 = `JOGO ${jogo} de ${totalJogos}`;
  const linha2 = nome.toUpperCase();
  const larg = clamp(Math.max(linha1.length * 30, linha2.length * 40) + 330, 560, 860);
  const balPlaca = Math.sin(frame / 40) * 0.6;
  const pv = pulo(pulsoVivas);
  const pval = pulo(pulsoValor);
  const vivasCor = vivas <= 3 ? '#ff5a4a' : '#ffffff';
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}>
      {/* tudo 40 px para dentro da área segura (o topo cortava no celular) */}
      <g transform={`translate(0 ${HUD_DESCE})`}>
      {/* ---------- placa do jogo ---------- */}
      <g transform={`translate(28 22) rotate(${balPlaca} 0 0)`}>
        <rect x={6} y={10} width={larg} height={124} rx={14} fill="rgba(20,8,20,0.45)" />
        {F(ret(0, 0, larg, 124, 14), '#8a5530', {dx: 10, sw: 6, rim: larg - 40})}
        <rect x={12} y={12} width={larg - 24} height={100} rx={8} fill="#2f4f3f" stroke={TINTA} strokeWidth={4} />
        <path d={`M24 22 Q${larg / 2} 18 ${larg - 30} 26`} stroke="#ffffff" strokeWidth={3} opacity={0.12} fill="none" />
        {/* quadradinho com o número do jogo */}
        <g transform="translate(70 62)">
          <circle r={42} fill="#ffc93c" stroke={TINTA} strokeWidth={6} />
          <text y={24} fontFamily={FONTE_T} fontSize={70} textAnchor="middle" fill="#24140a">{jogo}</text>
        </g>
        <text x={126} y={50} fontFamily={FONTE} fontWeight={800} fontSize={34} fill="#e8f0e0" letterSpacing={2}>{linha1}</text>
        <text x={124} y={102} fontFamily={FONTE_T} fontSize={58} fill="#fff6e0" letterSpacing={2}>{linha2}</text>
        {/* bolinhas de progresso dos jogos */}
        {Array.from({length: totalJogos}, (_, i) => (
          <circle key={i} cx={larg - 30 - (totalJogos - 1 - i) * 26} cy={36} r={9} fill={i < jogo - 1 ? '#7a8a7a' : i === jogo - 1 ? '#ffc93c' : 'none'} stroke="#e8f0e0" strokeWidth={3} />
        ))}
        <path d={`M30 116 L${larg - 30} 116`} stroke="#d9c7a0" strokeWidth={6} strokeLinecap="round" />
        <rect x={larg - 120} y={110} width={26} height={8} rx={3} fill="#f8fafc" stroke={TINTA} strokeWidth={2} />
      </g>

      {/* ---------- vivas e cofrinho ---------- */}
      <g transform="translate(1892 22)">
        <rect x={-540} y={10} width={534} height={124} rx={14} fill="rgba(20,8,20,0.45)" />
        {F(ret(-546, 0, 534, 124, 14), '#2b2f36', {dx: 10, sw: 6})}
        {/* vivas */}
        <g transform={`translate(-440 66) scale(${pv})`}>
          <text y={-30} fontFamily={FONTE} fontWeight={800} fontSize={33} textAnchor="middle" fill="#c6ccd4" letterSpacing={2}>VIVAS</text>
          <text y={38} fontFamily={FONTE_T} fontSize={70} textAnchor="middle" fill={vivasCor} stroke={TINTA} strokeWidth={4}>
            {vivas}
            <tspan fontSize={40} fill="#9aa1ab">/{total}</tspan>
          </text>
        </g>
        <path d="M-338 18 L-338 106" stroke="#4b4f58" strokeWidth={4} />
        {/* cofrinho */}
        <PorquinhoMini x={-276} y={72} s={0.95} frame={frame} />
        <g transform={`translate(-120 66) scale(${pval})`}>
          <text y={-30} fontFamily={FONTE} fontWeight={800} fontSize={33} textAnchor="middle" fill="#c6ccd4" letterSpacing={1}>PRÊMIO</text>
          <text y={30} fontFamily={FONTE_T} fontSize={valor >= 10000 ? 42 : 48} textAnchor="middle" fill="#ffe27a">R$ {formataValor(valor)}</text>
        </g>
        {pulsoValor !== null && pulsoValor !== undefined && pulsoValor >= 0 && pulsoValor < 30 && (
          <g transform={`translate(-120 ${176 - pulsoValor * 1.2})`} opacity={1 - pulsoValor / 30}>
            <text fontFamily={FONTE_T} fontSize={36} textAnchor="middle" fill="#7dff8a" stroke={TINTA} strokeWidth={5} strokeLinejoin="round">+ MOEDAS</text>
            <text fontFamily={FONTE_T} fontSize={36} textAnchor="middle" fill="#7dff8a">+ MOEDAS</text>
          </g>
        )}
      </g>

      {/* ---------- faixa de rostinhos ---------- */}
      {!semRostos && (
        <g transform="translate(34 164)">
          <rect x={-10} y={-8} width={ids.length * 70 + 12} height={82} rx={41} fill="rgba(20,8,20,0.55)" stroke={TINTA} strokeWidth={4} />
          {ids.map((id, i) => {
            const morta = elim.has(id);
            const dest = destaque === id && !morta;
            const tam = dest ? 74 : 62;
            const cx = 33 + i * 70;
            const cy = 33 + (dest ? -6 + Math.sin(frame / 5) * 2 : 0);
            const cor = corJogo(id);
            return (
              <g key={id}>
                {dest && <circle cx={cx} cy={cy} r={44} fill={cor} opacity={0.45 + 0.25 * Math.sin(frame / 4)} />}
                <circle cx={cx} cy={cy} r={tam / 2 + 4} fill={morta ? '#4b4f58' : cor} stroke={TINTA} strokeWidth={4} />
                <RostoJogo id={id} tam={tam} frame={frame} x={cx - tam / 2} y={cy - tam / 2} estado={morta ? 'morta' : dest ? 'falando' : 'normal'} cinza={morta} />
                {morta && (
                  <g>
                    <path d={`M${cx - 22} ${cy - 22} L${cx + 22} ${cy + 22} M${cx + 22} ${cy - 22} L${cx - 22} ${cy + 22}`} stroke={TINTA} strokeWidth={13} strokeLinecap="round" />
                    <path d={`M${cx - 22} ${cy - 22} L${cx + 22} ${cy + 22} M${cx + 22} ${cy - 22} L${cx - 22} ${cy + 22}`} stroke="#e2403a" strokeWidth={7} strokeLinecap="round" />
                  </g>
                )}
                {dest && (
                  <g transform={`translate(${cx} ${cy + 52})`}>
                    <rect x={-nomeJogo(id).length * 10.5 - 10} y={-20} width={nomeJogo(id).length * 21 + 20} height={36} rx={8} fill="#fff4d6" stroke={TINTA} strokeWidth={3} />
                    <text y={8} fontFamily={FONTE} fontWeight={800} fontSize={33} textAnchor="middle" fill="#24140a">{nomeJogo(id)}</text>
                  </g>
                )}
              </g>
            );
          })}
        </g>
      )}
      </g>
    </svg>
  );
};

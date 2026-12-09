// JOGO 1 — BATATINHA FRITA 1, 2, 3: pátio da escola com pista longa de 18 m em 12 faixas (vista lateral em perspectiva).
// Largada à esquerda, chegada à direita, o Inspetor depois da chegada. Semáforo de escola (verde/vermelho) pendurado,
// lousa com a rodada, cabo com gancho para o cofrinho. Fundo (atrás dos jogadores) + Frente (por cima).
import React from 'react';
import {ESC, FONTE, FONTE_T, ruido, TINTA} from './base';
import {Amarelinha, Arvore, Bandeirinhas, Bebedouro, CeuTarde, DesenhoCrianca, Escorregador, Folhas, Mato, Pneus, Pombo, PredioEscola, RaiosSol, Rachadura, Vinheta} from './Escola';
import {fabricaForma} from './Forma';

export const PISTA_METROS = 18;
export const FAIXAS = 12;
const Y0 = 600; // faixa 0 (mais longe)
const DY = 38; // distância entre faixas
const XL = 230; // largada (faixa mais perto)
const XR = 1490; // chegada (faixa mais perto)
const escFaixa = (f: number) => 0.74 + (0.26 * f) / (FAIXAS - 1);

// posição dos pés de um jogador na faixa `faixa` (0 = mais longe, 11 = mais perto) depois de `metros` (0 a 18)
export const posPista = (faixa: number, metros: number) => {
  const s = escFaixa(faixa);
  const xm = XL + (metros / PISTA_METROS) * (XR - XL);
  return {x: 960 + (xm - 960) * s, y: Y0 + faixa * DY, escala: s, altura: Math.round(250 * s * s)};
};
export const VAGAS_BATATINHA = Array.from({length: FAIXAS}, (_, f) => posPista(f, 0));
export const INSPETOR_BATATINHA = {x: 1740, y: 830, altura: 560};
export const COFRINHO_BATATINHA = {x: 1180, y: 40, escala: 0.42};
const SEMAFORO = {x: 1560, y: 140};

type PropsBatatinha = {
  frame: number;
  luz?: 'verde' | 'vermelho' | 'apagada';
  rodada?: number;
  rodadas?: number;
};

const linhaTransversal = (metros: number, ext = 22) => {
  const a = posPista(0, metros);
  const b = posPista(FAIXAS - 1, metros);
  return {x1: a.x, y1: a.y - ext, x2: b.x, y2: b.y + ext};
};

export const FundoBatatinha: React.FC<PropsBatatinha> = ({frame, luz = 'verde', rodada = 1, rodadas = 7}) => {
  const {F, ret} = fabricaForma('bat-f');
  const larg = linhaTransversal(0);
  const cheg = linhaTransversal(PISTA_METROS);
  const pisoTopo = 470;
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}>
      <CeuTarde frame={frame} horizonte={pisoTopo} solX={1650} solY={330} />
      {/* fundo distante: morros e casas */}
      <path d="M1300 470 Q1420 380 1560 420 Q1700 360 1940 410 L1940 480 L1300 480 Z" fill="#8a4a6a" opacity={0.7} />
      <PredioEscola x={-30} y={130} w={1360} h={340} frame={frame} janelas={7} />
      {/* desenhos de criança colados na barra verde */}
      <DesenhoCrianca x={160} y={410} tipo="sol" s={0.55} rot={-6} />
      <DesenhoCrianca x={420} y={405} tipo="casa" s={0.55} rot={4} />
      <DesenhoCrianca x={1010} y={408} tipo="bonecos" s={0.55} rot={-3} />
      {/* alambrado à direita */}
      <g>
        <path d="M1330 260 L1940 250 L1940 470 L1330 470 Z" fill="none" />
        {Array.from({length: 22}, (_, i) => (
          <path key={i} d={`M${1330 + i * 30} 262 L${1330 + i * 30 + 60} 470 M${1390 + i * 30} 262 L${1330 + i * 30} 470`} stroke="#5b5f6a" strokeWidth={2.4} opacity={0.75} />
        ))}
        <path d="M1330 262 L1940 252" stroke={TINTA} strokeWidth={8} />
        <path d="M1330 262 L1940 252" stroke="#9aa1ab" strokeWidth={4} />
        {[1340, 1560, 1780].map((px) => <rect key={px} x={px - 7} y={250} width={14} height={222} fill="#7b818c" stroke={TINTA} strokeWidth={4} />)}
        <path d="M1600 320 q30 20 20 60 l-10 -4" stroke="#9aa1ab" strokeWidth={3} fill="none" />
      </g>
      <Arvore x={1890} y={500} s={1} frame={frame} />
      {/* chão do pátio */}
      <rect x={0} y={pisoTopo} width={1920} height={1080 - pisoTopo} fill={ESC.piso} />
      <path d={`M0 ${pisoTopo} L1920 ${pisoTopo}`} stroke={TINTA} strokeWidth={6} />
      <rect x={0} y={pisoTopo} width={1920} height={26} fill={ESC.pisoSombra} opacity={0.6} />
      {/* placas de cimento */}
      {Array.from({length: 9}, (_, i) => <path key={i} d={`M${-200 + i * 280} ${pisoTopo} L${-600 + i * 340} 1080`} stroke={ESC.pisoSombra} strokeWidth={3} opacity={0.6} />)}
      {[520, 560].map((yy) => <path key={yy} d={`M0 ${yy} L1920 ${yy}`} stroke={ESC.pisoSombra} strokeWidth={3} opacity={0.5} />)}
      {/* objetos encostados no muro */}
      <Escorregador x={90} y={540} s={0.55} />
      <Bebedouro x={720} y={540} s={0.62} frame={frame} />
      <Pneus x={880} y={548} s={0.6} n={5} />
      <Bandeirinhas x1={-20} y1={150} x2={1340} y2={240} frame={frame} n={22} flecha={70} />
      <Bandeirinhas x1={300} y1={130} x2={1560} y2={160} frame={frame + 30} n={18} flecha={90} semente={3} />
      {/* lousa com a rodada */}
      <g transform="translate(470 452) rotate(-2)">
        <rect x={-4} y={60} width={10} height={40} fill="#7a4a28" stroke={TINTA} strokeWidth={4} />
        <rect x={126} y={60} width={10} height={40} fill="#7a4a28" stroke={TINTA} strokeWidth={4} />
        {F(ret(-20, -10, 172, 84, 6), '#7a4a28', {dx: 6, sw: 5})}
        <rect x={-10} y={0} width={152} height={64} fill="#2f4f3f" stroke={TINTA} strokeWidth={3} />
        <text x={66} y={24} fontFamily={FONTE} fontWeight={800} fontSize={15} textAnchor="middle" fill="#e8f0e0" opacity={0.9}>RODADA</text>
        <text x={66} y={58} fontFamily={FONTE_T} fontSize={34} textAnchor="middle" fill="#fff6e0">{rodada} de {rodadas}</text>
      </g>
      {/* faixas da pista */}
      {Array.from({length: FAIXAS}, (_, f) => {
        const a = posPista(f, -1.6);
        const b = posPista(f, PISTA_METROS + 2.2);
        const h0 = (DY / 2) * escFaixa(f);
        return (
          <path key={f} d={`M${a.x} ${a.y - h0} L${b.x} ${b.y - h0} L${b.x} ${b.y + h0} L${a.x} ${a.y + h0} Z`} fill={f % 2 ? '#c99c72' : '#d3a97e'} opacity={0.75} />
        );
      })}
      {Array.from({length: FAIXAS + 1}, (_, f) => {
        const ff = f - 0.5;
        const a = posPista(ff, -1.6);
        const b = posPista(ff, PISTA_METROS + 2.2);
        return <path key={'l' + f} d={`M${a.x} ${a.y} L${b.x} ${b.y}`} stroke={ESC.giz} strokeWidth={3 + f * 0.2} strokeDasharray="26 14" opacity={0.85} />;
      })}
      {/* marcas de metro */}
      {[3, 6, 9, 12, 15].map((mm) => {
        const l = linhaTransversal(mm, 18);
        const p = posPista(FAIXAS - 1, mm);
        return (
          <g key={mm}>
            <path d={`M${l.x1} ${l.y1} L${l.x2} ${l.y2}`} stroke={ESC.giz} strokeWidth={2.4} opacity={0.35} />
            <text x={p.x} y={p.y + 52} fontFamily={FONTE_T} fontSize={30} textAnchor="middle" fill={ESC.giz} opacity={0.9}>{mm} m</text>
          </g>
        );
      })}
      {/* números das faixas na largada */}
      {Array.from({length: FAIXAS}, (_, f) => {
        const p = posPista(f, -1.0);
        return <text key={f} x={p.x} y={p.y + 8 * p.escala} fontFamily={FONTE_T} fontSize={22 * p.escala} textAnchor="middle" fill={ESC.giz} opacity={0.8}>{f + 1}</text>;
      })}
      {/* largada */}
      <path d={`M${larg.x1} ${larg.y1} L${larg.x2} ${larg.y2}`} stroke={TINTA} strokeWidth={16} strokeLinecap="round" />
      <path d={`M${larg.x1} ${larg.y1} L${larg.x2} ${larg.y2}`} stroke="#e2403a" strokeWidth={10} strokeLinecap="round" />
      <g transform={`translate(${larg.x1 - 10} ${larg.y1 - 14}) rotate(-6)`}>
        <text fontFamily={FONTE_T} fontSize={42} fill="#e2403a" stroke={TINTA} strokeWidth={6} strokeLinejoin="round" textAnchor="middle">LARGADA</text>
        <text fontFamily={FONTE_T} fontSize={42} fill="#ffd0c0" textAnchor="middle">LARGADA</text>
      </g>
      {/* chegada quadriculada */}
      {Array.from({length: 24}, (_, i) => {
        const t0 = i / 24;
        const t1 = (i + 1) / 24;
        const xa = cheg.x1 + (cheg.x2 - cheg.x1) * t0;
        const ya = cheg.y1 + (cheg.y2 - cheg.y1) * t0;
        const xb = cheg.x1 + (cheg.x2 - cheg.x1) * t1;
        const yb = cheg.y1 + (cheg.y2 - cheg.y1) * t1;
        const wd = 22 + t0 * 8;
        return (
          <g key={i}>
            <path d={`M${xa} ${ya} L${xb} ${yb} L${xb + wd / 2} ${yb} L${xa + wd / 2} ${ya} Z`} fill={i % 2 ? '#ffffff' : TINTA} />
            <path d={`M${xa + wd / 2} ${ya} L${xb + wd / 2} ${yb} L${xb + wd} ${yb} L${xa + wd} ${ya} Z`} fill={i % 2 ? TINTA : '#ffffff'} />
          </g>
        );
      })}
      <path d={`M${cheg.x1} ${cheg.y1} L${cheg.x2} ${cheg.y2} M${cheg.x1 + 22} ${cheg.y1} L${cheg.x2 + 30} ${cheg.y2}`} stroke={TINTA} strokeWidth={4} />
      <g transform={`translate(${cheg.x1 + 10} ${cheg.y1 - 14}) rotate(-6)`}>
        <text fontFamily={FONTE_T} fontSize={42} fill="#ffffff" stroke={TINTA} strokeWidth={6} strokeLinejoin="round" textAnchor="middle">CHEGADA</text>
        <text fontFamily={FONTE_T} fontSize={42} fill="#fff6e0" textAnchor="middle">CHEGADA</text>
      </g>
      {/* rachaduras e mato */}
      <Rachadura x={600} y={700} s={1.2} />
      <Rachadura x={1220} y={900} s={1.4} rot={20} />
      <Rachadura x={300} y={1010} s={1.6} rot={-10} />
      <Mato x={1570} y={640} frame={frame} />
      <Mato x={60} y={760} frame={frame} s={1.2} />
      <Amarelinha x={1660} y={1072} s={0.5} sy={0.4} />
      <Pombo x={1500} y={520} frame={frame} />
      <Pombo x={1440} y={530} frame={frame + 21} s={0.85} virado />
      {/* sombras longas das coisas para a esquerda */}
      <path d="M1340 470 L1000 520 L1000 530 L1340 480 Z" fill={ESC.sombraLonga} />
      {/* cabo e gancho do cofrinho */}
      <path d={`M1300 130 Q${COFRINHO_BATATINHA.x} 60 1780 120`} stroke={TINTA} strokeWidth={5} fill="none" />
      <path d={`M${COFRINHO_BATATINHA.x} 82 l0 -30`} stroke={TINTA} strokeWidth={6} />
      <path d={`M${COFRINHO_BATATINHA.x - 8} 34 q8 -16 16 0 q0 12 -8 14`} stroke="#9aa1ab" strokeWidth={5} fill="none" />
      {/* semáforo de escola feito de lata */}
      <g transform={`translate(${SEMAFORO.x} ${SEMAFORO.y}) rotate(${Math.sin(frame / 25) * 2})`}>
        <path d="M0 -30 L0 -140" stroke={TINTA} strokeWidth={6} />
        {F(ret(-46, -30, 92, 190, 18), '#2b2f36', {rim: 20, dx: 10, sw: 6})}
        <path d="M-50 -2 Q0 -24 50 -2" stroke={TINTA} strokeWidth={8} fill="none" />
        {(['vermelho', 'verde'] as const).map((c, i) => {
          const on = luz === c;
          const cy = 24 + i * 84;
          const cor = c === 'verde' ? '#3ee06a' : '#ff3030';
          return (
            <g key={c}>
              {on && <circle cx={0} cy={cy} r={64 + Math.sin(frame / 3) * 4} fill={cor} opacity={0.25} />}
              <circle cx={0} cy={cy} r={32} fill={on ? cor : c === 'verde' ? '#1e4a2a' : '#4a1e1e'} stroke={TINTA} strokeWidth={5} />
              {on && <circle cx={-10} cy={cy - 10} r={9} fill="#ffffff" opacity={0.8} />}
              <path d={`M-36 ${cy - 26} Q0 ${cy - 46} 36 ${cy - 26}`} stroke={TINTA} strokeWidth={6} fill="#1a1d22" />
            </g>
          );
        })}
      </g>
    </svg>
  );
};

export const FrenteBatatinha: React.FC<PropsBatatinha> = ({frame, luz = 'verde'}) => {
  const verm = luz === 'vermelho';
  const pulso = verm ? 0.5 + 0.5 * Math.sin(frame / 3) : 0;
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}>
      <RaiosSol frame={frame} x={1900} y={260} op={0.8} />
      <Folhas frame={frame} n={9} y0={480} y1={1040} />
      {/* moitas no canto da frente */}
      <g>
        {[[-20, 1080, 90], [70, 1090, 70], [1880, 1080, 90], [1800, 1095, 60]].map(([bx, by, r], i) => (
          <g key={i}>
            <circle cx={bx} cy={by} r={r + 6} fill={TINTA} />
            <circle cx={bx} cy={by} r={r} fill={ESC.gramaEsc} />
            <circle cx={bx + 10} cy={by - 10} r={r - 14} fill={ESC.grama} />
            <path d={`M${bx - r * 0.3} ${by - r * 0.7} q${r * 0.4} -12 ${r * 0.7} 4`} stroke="#c6d86a" strokeWidth={5} fill="none" strokeLinecap="round" />
          </g>
        ))}
      </g>
      {/* carteira escolar quebrada no canto */}
      <g transform="translate(150 1040) rotate(-8)">
        <path d="M-60 0 L-50 -80 M40 0 L50 -80" stroke={TINTA} strokeWidth={14} strokeLinecap="round" />
        <path d="M-60 0 L-50 -80 M40 0 L50 -80" stroke="#7b818c" strokeWidth={8} strokeLinecap="round" />
        <path d="M-80 -86 L80 -96 L84 -76 L-76 -66 Z" fill="#c98a4a" stroke={TINTA} strokeWidth={6} strokeLinejoin="round" />
        <path d="M-60 -84 L40 -90" stroke="#a86d3c" strokeWidth={3} />
      </g>
      {verm && (
        <g opacity={0.35 + pulso * 0.2}>
          <Vinheta forca={0.9} cor="#b00010" />
        </g>
      )}
      <Vinheta forca={0.45} />
      {/* poeirinha brilhando no sol */}
      {Array.from({length: 14}, (_, i) => {
        const px = (ruido(i) * 1920 + frame * (0.3 + ruido(i * 2) * 0.4)) % 1920;
        const py = 300 + ruido(i * 3) * 600 + Math.sin(frame / 20 + i) * 20;
        return <circle key={i} cx={px} cy={py} r={2 + ruido(i * 4) * 3} fill="#fff1c4" opacity={0.35 + 0.3 * Math.sin(frame / 10 + i)} />;
      })}
    </svg>
  );
};

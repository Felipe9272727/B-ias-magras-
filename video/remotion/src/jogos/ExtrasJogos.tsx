// Peças de tela (fora do zoom da câmera) que deixam as regras claras no celular:
// placar fixo do duelo de bolinhas, barra da música da batatinha, contagem 3-2-1, tirinha de 3 quadros,
// "fios" de quem escolheu quem e o triângulo do cabo de guerra (ARRANCADA > RITMO > SEGURAR > ARRANCADA).
import React from 'react';
import {FONTE, FONTE_T, TINTA} from './base';
import {BolinhaGude} from './CenaGude';
import {corJogo, nomeJogo} from './elenco';
import {RostoJogo} from './Jogador';
import {Caixa, clamp, lerp, pop, prog, Pt} from './tiposJogos';

const CORES_B = ['#3c7ddc', '#e2403a', '#4fb35a', '#ffc93c', '#a855f7', '#06b6d4', '#f97316'];

// ---------- PLACAR FIXO DO DUELO (gude) ----------
export const ZONA_DUELO: Caixa = {left: 700, top: 40, width: 644, height: 250};
export const PlacarDuelo: React.FC<{
  a: string; b: string; bol: [number, number]; esconde: string | null; palpite?: 'par' | 'impar' | null; aposta?: number | null; f: number; pulso?: number | null;
}> = ({a, b, bol, esconde, palpite, aposta, f, pulso = null}) => {
  const L = ZONA_DUELO.left + 2;
  const T = ZONA_DUELO.top + 6;
  const W = 640;
  const adivinha = esconde ? (esconde === a ? b : a) : null;
  const s = pulso !== null && pulso >= 0 && pulso < 24 ? 1 + 0.45 * Math.sin((pulso / 24) * Math.PI) : 1;
  const lado = (id: string, n: number, i: 0 | 1) => {
    const X = (x: number) => (i === 0 ? x : W - x); // espelha o lado direito
    const papel = id === esconde ? 'ESCONDE' : id === adivinha ? 'ADIVINHA' : null;
    const nome = nomeJogo(id);
    return (
      <g key={id}>
        <circle cx={X(56)} cy={60} r={42} fill={corJogo(id)} stroke={TINTA} strokeWidth={5} />
        <RostoJogo id={id} tam={74} x={X(56) - 37} y={23} frame={f} />
        <text x={X(108)} y={40} fontFamily={FONTE} fontWeight={800} fontSize={Math.min(24, 150 / Math.max(1, nome.length * 0.6))} textAnchor={i === 0 ? 'start' : 'end'} fill="#fff6e0">{nome}</text>
        {/* bolinhas (até 20, 8 por fila) */}
        {Array.from({length: clamp(n, 0, 20)}, (_, k) => (
          <BolinhaGude key={k} x={X(116 + (k % 8) * 13)} y={58 + Math.floor(k / 8) * 13} r={6} cor={CORES_B[k % CORES_B.length]} />
        ))}
        <g transform={`translate(${X(262)} 92) scale(${s})`}>
          <text fontFamily={FONTE_T} fontSize={76} textAnchor="middle" fill="#ffe27a" stroke={TINTA} strokeWidth={10} paintOrder="stroke">{n}</text>
        </g>
        {papel ? (
          <g transform={`translate(${X(92)} 132)`}>
            <rect x={-70} y={-19} width={140} height={38} rx={19} fill={papel === 'ESCONDE' ? '#e2403a' : '#3c7ddc'} stroke={TINTA} strokeWidth={4} />
            <text y={10} fontFamily={FONTE_T} fontSize={28} textAnchor="middle" fill="#ffffff" letterSpacing={2}>{papel}</text>
          </g>
        ) : null}
      </g>
    );
  };
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0, pointerEvents: 'none'}}>
      <g data-chk="placar" transform={`translate(${L} ${T})`}>
        <rect x={4} y={10} width={W} height={160} rx={18} fill="rgba(20,8,20,0.5)" />
        <rect x={0} y={0} width={W} height={160} rx={18} fill="#2f4f3f" stroke={TINTA} strokeWidth={6} />
        <rect x={10} y={10} width={W - 20} height={140} rx={12} fill="none" stroke="#e8d7a8" strokeWidth={3} strokeDasharray="12 6" opacity={0.6} />
        <text x={W / 2} y={90} fontFamily={FONTE_T} fontSize={44} textAnchor="middle" fill="#d9e6d0">x</text>
        {lado(a, bol[0], 0)}
        {lado(b, bol[1], 1)}
        {palpite ? (
          <g transform={`translate(${W / 2 + 40} 194) scale(${pop(f - 4, 10)})`}>
            <rect x={-190} y={-30} width={380} height={60} rx={14} fill="#ffc93c" stroke={TINTA} strokeWidth={5} />
            <text y={14} fontFamily={FONTE_T} fontSize={40} textAnchor="middle" fill="#24140a" letterSpacing={1}>
              {palpite === 'par' ? 'PAR?' : 'ÍMPAR?'}{aposta ? ` · APOSTA ${aposta}` : ''}
            </text>
          </g>
        ) : null}
      </g>
    </svg>
  );
};

// ---------- BARRA DA MÚSICA (batatinha) ----------
export const ZONA_MUSICA: Caixa = {left: 740, top: 44, width: 590, height: 170};
export const BarraMusica: React.FC<{passos: number; secreta?: boolean; f: number}> = ({passos, secreta = false, f}) => {
  const L = ZONA_MUSICA.left;
  const T = ZONA_MUSICA.top;
  const enche = prog(f, 8, 8 + passos * 14); // a música "toca" passo por passo e para no valor
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0, pointerEvents: 'none'}}>
      <g data-chk="barra" transform={secreta ? `translate(1450 330) scale(${pop(f, 10) * 1.32}) translate(-295 0)` : `translate(${L + 295} ${T}) scale(${pop(f, 10)}) translate(-295 0)`}>
        <rect x={4} y={10} width={580} height={124} rx={16} fill="rgba(20,8,20,0.5)" />
        <rect x={0} y={0} width={580} height={124} rx={16} fill="#2b2f36" stroke={TINTA} strokeWidth={6} />
        {/* nota musical desenhada */}
        <g transform="translate(46 62)">
          <path d="M-6 18 L-6 -30 L22 -38 L22 10" stroke="#ffc93c" strokeWidth={7} fill="none" strokeLinejoin="round" />
          <ellipse cx={-14} cy={20} rx={12} ry={9} fill="#ffc93c" />
          <ellipse cx={14} cy={12} rx={12} ry={9} fill="#ffc93c" />
        </g>
        <text x={86} y={46} fontFamily={FONTE_T} fontSize={40} fill="#fff6e0" letterSpacing={2}>MÚSICA:</text>
        <text x={566} y={46} fontFamily={FONTE_T} fontSize={40} textAnchor="end" fill="#ffe27a">{passos} {passos === 1 ? 'PASSO' : 'PASSOS'}</text>
        {[0, 1, 2, 3].map((k) => {
          const cheio = clamp(enche * passos - k, 0, 1);
          const x = 86 + k * 120;
          return (
            <g key={k}>
              <rect x={x} y={64} width={108} height={44} rx={8} fill="#4b4f58" stroke={TINTA} strokeWidth={4} />
              <rect x={x + 4} y={68} width={100 * cheio} height={36} rx={6} fill={k < passos ? '#4fb35a' : '#4b4f58'} />
              <text x={x + 54} y={98} fontFamily={FONTE_T} fontSize={32} textAnchor="middle" fill={k < passos ? '#ffffff' : '#9aa1ab'}>{k + 1}</text>
            </g>
          );
        })}
        {secreta ? (
          <g transform={`translate(420 146) rotate(-4) scale(${pop(f - 14, 8)})`}>
            <rect x={-150} y={-26} width={300} height={56} rx={28} fill="#7c3aed" stroke={TINTA} strokeWidth={5} />
            <text y={14} fontFamily={FONTE_T} fontSize={40} textAnchor="middle" fill="#ffffff" letterSpacing={2}>SÓ VOCÊ VÊ</text>
          </g>
        ) : null}
      </g>
    </svg>
  );
};

// ---------- CONTAGEM 3-2-1 ----------
export const PASSO_CONTAGEM = 30;
export const Contagem: React.FC<{d: number; de?: number}> = ({d, de = 3}) => {
  const k = Math.floor(d / PASSO_CONTAGEM);
  if (k >= de) return null;
  const n = de - k;
  const dd = d - k * PASSO_CONTAGEM;
  const p = pop(dd, 7, 4);
  const sai = prog(dd, PASSO_CONTAGEM - 5, PASSO_CONTAGEM);
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0, pointerEvents: 'none'}}>
      {/* tela escurece: a contagem é o centro de tudo */}
      <rect width={1920} height={1080} fill="rgba(20,4,20,0.45)" />
      <circle cx={960} cy={540} r={260 + dd * 9} fill="none" stroke="#ffc93c" strokeWidth={22} opacity={1 - prog(dd, 0, PASSO_CONTAGEM)} />
      <g transform={`translate(960 540) scale(${p * (1 + sai * 0.4)})`} opacity={1 - sai}>
        <circle r={250} fill="rgba(30,6,30,0.75)" stroke={TINTA} strokeWidth={12} />
        <circle r={232} fill="none" stroke="#ffc93c" strokeWidth={8} />
        <text y={160} fontFamily={FONTE_T} fontSize={460} textAnchor="middle" fill="#ffe27a" stroke={TINTA} strokeWidth={22} paintOrder="stroke">{n}</text>
      </g>
    </svg>
  );
};

// ---------- TIRINHA DE 3 QUADROS ----------
const DesenhoQuadro: React.FC<{tipo: string; f: number}> = ({tipo, f}) => {
  const vidro = (x: number, rachado: boolean, marca: 'ok' | 'x' | null) => (
    <g transform={`translate(${x} 150)`}>
      <path d="M-80 -60 L80 -60 L100 60 L-100 60 Z" fill="#bfe8f7" stroke={TINTA} strokeWidth={6} opacity={0.95} />
      <path d="M-60 -48 L-20 -48 L-34 40 L-74 40 Z" fill="#ffffff" opacity={0.5} />
      {rachado ? <path d="M10 -58 L-6 -20 L22 -6 L2 30 L18 58 M-6 -20 L-40 -8 M22 -6 L60 10" stroke={TINTA} strokeWidth={5} fill="none" strokeLinejoin="round" /> : null}
      {marca === 'ok' ? <path d="M-30 96 L-6 120 L36 76" stroke="#16a34a" strokeWidth={16} fill="none" strokeLinecap="round" strokeLinejoin="round" /> : null}
      {marca === 'x' ? <path d="M-26 78 L26 126 M26 78 L-26 126" stroke="#e2403a" strokeWidth={16} strokeLinecap="round" /> : null}
    </g>
  );
  if (tipo === 'rachadura') {
    return (
      <g>
        {vidro(130, true, 'x')}
        {vidro(370, false, 'ok')}
        <text x={130} y={300} fontFamily={FONTE_T} fontSize={34} textAnchor="middle" fill="#e2403a">FALSO</text>
        <text x={370} y={300} fontFamily={FONTE_T} fontSize={34} textAnchor="middle" fill="#16a34a">FORTE</text>
      </g>
    );
  }
  if (tipo === 'tampa') {
    // o balão d'água vem, bate na tampa e estoura; o coração fica
    const t = (f % 60) / 60;
    const voa = clamp(t / 0.45, 0, 1);
    const bateu = t >= 0.45;
    const sp = clamp((t - 0.45) / 0.3, 0, 1);
    return (
      <g>
        <circle cx={330} cy={190} r={70} fill={corJogo('minimax')} stroke={TINTA} strokeWidth={6} />
        <RostoJogo id="minimax" tam={124} x={268} y={128} estado={bateu ? 'sorriso' : 'susto'} frame={f} />
        {/* coração que fica */}
        <path d="M330 92 C318 74 290 80 292 102 C294 120 330 136 330 136 C330 136 366 120 368 102 C370 80 342 74 330 92 Z" fill="#e2403a" stroke={TINTA} strokeWidth={5} transform="translate(0 -40) scale(1)" />
        {/* tampa (escudo) */}
        <g transform="translate(230 190)">
          <ellipse rx={30} ry={86} fill="#c9ced6" stroke={TINTA} strokeWidth={7} />
          <ellipse rx={14} ry={50} fill="#e9edf2" stroke={TINTA} strokeWidth={4} />
          <circle r={9} fill="#8b939e" stroke={TINTA} strokeWidth={3} />
        </g>
        {!bateu ? (
          <g transform={`translate(${lerp(30, 190, voa)} ${190 - Math.sin(Math.PI * voa) * 70})`}>
            <path d="M0 -34 C24 -34 30 -8 30 6 C30 26 16 36 0 36 C-16 36 -30 26 -30 6 C-30 -8 -24 -34 0 -34 Z" fill="#5ab4f0" stroke={TINTA} strokeWidth={5} />
            <path d="M-12 -20 C-6 -26 2 -26 6 -24" stroke="#fff" strokeWidth={5} fill="none" strokeLinecap="round" />
          </g>
        ) : (
          <g transform="translate(190 190)" opacity={1 - sp}>
            {Array.from({length: 9}).map((_, i) => {
              const a = (i / 9) * Math.PI * 2;
              return <circle key={i} cx={Math.cos(a) * (14 + sp * 60) - 20} cy={Math.sin(a) * (14 + sp * 60)} r={9} fill="#5ab4f0" stroke={TINTA} strokeWidth={3} />;
            })}
          </g>
        )}
        {bateu ? <text x={110} y={320} fontFamily={FONTE_T} fontSize={40} fill="#16a34a" opacity={prog(t, 0.5, 0.6)}>BLOQUEOU!</text> : null}
      </g>
    );
  }
  if (tipo === 'pensa') {
    return (
      <g>
        <circle cx={150} cy={190} r={86} fill={corJogo('inkling')} stroke={TINTA} strokeWidth={6} />
        <RostoJogo id="inkling" tam={150} x={75} y={115} estado="desconfiada" frame={f} />
        <circle cx={250} cy={104} r={12} fill="#fff" stroke={TINTA} strokeWidth={4} />
        <circle cx={278} cy={78} r={18} fill="#fff" stroke={TINTA} strokeWidth={4} />
        <ellipse cx={370} cy={70} rx={120} ry={56} fill="#fff" stroke={TINTA} strokeWidth={5} />
        <text x={370} y={84} fontFamily={FONTE_T} fontSize={40} textAnchor="middle" fill="#7a1f1f">ARMADILHA?</text>
      </g>
    );
  }
  // 'pula': pulou no vidro forte (o que a rachadura mandava)
  const t = (f % 40) / 40;
  return (
    <g>
      {vidro(130, true, null)}
      {vidro(370, false, 'ok')}
      <g transform={`translate(${lerp(250, 370, t)} ${70 - Math.sin(Math.PI * t) * 40})`}>
        <circle r={52} fill={corJogo('inkling')} stroke={TINTA} strokeWidth={5} />
        <RostoJogo id="inkling" tam={92} x={-46} y={-46} estado="sorriso" frame={f} />
      </g>
    </g>
  );
};
export const Quadros: React.FC<{quadros: {texto: string; desenho: string}[]; d: number; dur: number}> = ({quadros, d, dur}) => {
  const n = quadros.length;
  const W = 520;
  const gap = 40;
  const x0 = n === 1 ? 1300 : (1920 - n * W - (n - 1) * gap) / 2;
  const passo = Math.max(24, Math.min(60, Math.floor((dur - 30) / Math.max(1, n))));
  const sai = prog(d, dur - 8, dur);
  return (
    <div style={{position: 'absolute', inset: 0, pointerEvents: 'none', opacity: 1 - sai}}>
      {n > 1 ? <div style={{position: 'absolute', inset: 0, background: 'rgba(30,6,30,0.55)', opacity: prog(d, 0, 8)}} /> : null}
      {quadros.map((q, i) => {
        const p = pop(d - i * passo, 12, 4.5);
        return (
          <div
            key={i}
            data-chk="quadros"
            style={{
              position: 'absolute', left: x0 + i * (W + gap), top: n === 1 ? 330 : 250, width: W, height: 560, background: '#fdf6e3', border: `7px solid ${TINTA}`, borderRadius: 14,
              boxShadow: '0 16px 0 rgba(0,0,0,0.4)', transform: `scale(${p}) rotate(${(i - 1) * 1.5}deg)`, opacity: p > 0.01 ? 1 : 0,
            }}
          >
            <div style={{position: 'absolute', left: 14, top: 10, width: 54, height: 54, borderRadius: '50%', background: '#ffc93c', border: `5px solid ${TINTA}`, fontFamily: FONTE_T, fontSize: 40, textAlign: 'center', lineHeight: '50px', color: TINTA}}>{i + 1}</div>
            <svg width={W - 14} height={340} viewBox="0 0 500 340" style={{position: 'absolute', left: 0, top: 20}}>
              <DesenhoQuadro tipo={q.desenho} f={Math.max(0, d - i * passo)} />
            </svg>
            <div style={{position: 'absolute', left: 20, right: 20, top: 370, bottom: 14, display: 'flex', alignItems: 'center', justifyContent: 'center', textAlign: 'center', fontFamily: FONTE_T, fontSize: 52, lineHeight: 1.02, color: TINTA, letterSpacing: 1}}>
              {q.texto}
            </div>
          </div>
        );
      })}
    </div>
  );
};

// ---------- FIOS: quem escolheu quem (setas entre as cabeças) ----------
export const Fios: React.FC<{fios: {de: string; para: string; at?: number | null}[]; anc: Record<string, Pt>; f: number}> = ({fios, anc, f}) => {
  const ys = Object.values(anc).map((p) => p.y);
  const topo = Math.max(330, (ys.length ? Math.min(...ys) : 500) - 230);
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0, pointerEvents: 'none'}}>
      {fios.map((fi, k) => {
        const t0 = fi.at ?? 10 + k * 30;
        const d = f - t0;
        if (d < 0) return null;
        const p0 = anc[fi.de];
        const p1 = anc[fi.para];
        if (!p0 || !p1) return null;
        const a = {x: p0.x, y: p0.y - 120};
        const b = {x: p1.x + (p0.x < p1.x ? -34 : 34), y: p1.y - 125};
        const pico = topo + (Math.abs(p1.x - p0.x) > 500 ? 0 : 40) - (k % 2) * 18;
        const mx = (a.x + b.x) / 2;
        const path = `M${a.x} ${a.y} Q${mx} ${pico} ${b.x} ${b.y}`;
        const len = Math.hypot(b.x - a.x, b.y - a.y) + 2 * Math.abs(pico - Math.min(a.y, b.y)) + 60;
        const cresce = prog(d, 0, 14);
        const cor = corJogo(fi.de);
        const ang = (Math.atan2(b.y - pico, b.x - mx) * 180) / Math.PI;
        return (
          <g key={k}>
            <path d={path} stroke={TINTA} strokeWidth={20} fill="none" strokeLinecap="round" strokeDasharray={len} strokeDashoffset={len * (1 - cresce)} />
            <path d={path} stroke={cor} strokeWidth={11} fill="none" strokeLinecap="round" strokeDasharray={len} strokeDashoffset={len * (1 - cresce)} />
            {cresce >= 1 ? (
              <g transform={`translate(${b.x} ${b.y}) rotate(${ang}) scale(${pop(d - 14, 8)})`}>
                <path d="M-34 -24 L8 0 L-34 24 Z" fill={cor} stroke={TINTA} strokeWidth={6} strokeLinejoin="round" />
              </g>
            ) : null}
          </g>
        );
      })}
    </svg>
  );
};

// ---------- TRIÂNGULO DO CABO DE GUERRA ----------
// cada seta acende em sequência: ARRANCADA vence RITMO, RITMO vence SEGURAR, SEGURAR vence ARRANCADA
export const TrianguloCabo: React.FC<{f: number; aceso?: number | null}> = ({f, aceso = null}) => {
  const nos = [
    {t: 'ARRANCADA', x: 960, y: 250, cor: '#e2403a'},
    {t: 'RITMO', x: 1400, y: 800, cor: '#3c7ddc'},
    {t: 'SEGURAR', x: 520, y: 800, cor: '#16a34a'},
  ];
  const ciclo = 150;
  const k = aceso ?? Math.floor((f % ciclo) / (ciclo / 3));
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}>
      {nos.map((a, i) => {
        const b = nos[(i + 1) % 3];
        const on = i === k;
        const ax = lerp(a.x, b.x, 0.2);
        const ay = lerp(a.y, b.y, 0.2);
        const bx = lerp(a.x, b.x, 0.8);
        const by = lerp(a.y, b.y, 0.8);
        const ang = (Math.atan2(by - ay, bx - ax) * 180) / Math.PI;
        const mx = (ax + bx) / 2;
        const my = (ay + by) / 2;
        const nx = -(by - ay);
        const ny = bx - ax;
        const nl = Math.hypot(nx, ny) || 1;
        const lx = mx + (nx / nl) * -70;
        const ly = my + (ny / nl) * -70;
        return (
          <g key={i} opacity={on ? 1 : 0.35}>
            <path d={`M${ax} ${ay} L${bx} ${by}`} stroke={TINTA} strokeWidth={on ? 34 : 26} strokeLinecap="round" />
            <path d={`M${ax} ${ay} L${bx} ${by}`} stroke={on ? '#ffc93c' : '#d9c7a0'} strokeWidth={on ? 22 : 14} strokeLinecap="round" />
            <g transform={`translate(${bx} ${by}) rotate(${ang})`}>
              <path d="M-50 -38 L16 0 L-50 38 Z" fill={on ? '#ffc93c' : '#d9c7a0'} stroke={TINTA} strokeWidth={7} strokeLinejoin="round" />
            </g>
            <text x={lx} y={ly + 20} fontFamily={FONTE_T} fontSize={on ? 64 : 52} textAnchor="middle" fill="#fff6e0" stroke={TINTA} strokeWidth={8} paintOrder="stroke">VENCE</text>
          </g>
        );
      })}
      {nos.map((n, i) => {
        const on = i === k || (i + 2) % 3 === k;
        return (
          <g key={n.t} transform={`translate(${n.x} ${n.y}) scale(${on ? 1.08 + 0.03 * Math.sin(f / 4) : 1})`}>
            <rect x={-210} y={-64} width={420} height={128} rx={26} fill={n.cor} stroke={TINTA} strokeWidth={8} />
            <text y={26} fontFamily={FONTE_T} fontSize={76} textAnchor="middle" fill="#ffffff" stroke={TINTA} strokeWidth={6} paintOrder="stroke" letterSpacing={3}>{n.t}</text>
          </g>
        );
      })}
    </svg>
  );
};

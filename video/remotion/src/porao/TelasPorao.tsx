// Telas especiais do "Porão": eleição de líder, placar final (porta + prêmios + confete) e cartão de título.
import React from 'react';
import {TRACO, ruido, chama} from './estilo';
import {Ator, AtorPos, camFinal, Coroa, Mundo, Rosto} from './AtoresPorao';
import {Carimbo} from './OverlaysPorao';
import {clamp, corIA, FONTE, FONTE_T, lerp, nomeIA, pop, PRESOS, prog, saida, TINTA, VisualEleicao, VisualPlacar, VisualTitulo} from './tiposPorao';

// ---------- fundo de madeira com lampião balançando e poeira ----------
export const FundoMadeira: React.FC<{f: number; tom?: 'quente' | 'frio'; lampiao?: boolean}> = ({f, tom = 'quente', lampiao = true}) => {
  const ang = Math.sin(f / 26) * 7;
  const br = chama(f, 2);
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}>
      <defs>
        <radialGradient id="tp-luz" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stopColor={tom === 'quente' ? '#ffcf7a' : '#9cc7ff'} stopOpacity={0.55} />
          <stop offset="100%" stopColor={tom === 'quente' ? '#ff9a3a' : '#2c4a86'} stopOpacity={0} />
        </radialGradient>
        <radialGradient id="tp-vin" cx="50%" cy="50%" r="70%">
          <stop offset="55%" stopColor="#000" stopOpacity={0} />
          <stop offset="100%" stopColor="#000" stopOpacity={0.7} />
        </radialGradient>
      </defs>
      <rect width={1920} height={1080} fill={tom === 'quente' ? '#4a2c18' : '#1f2433'} />
      {Array.from({length: 12}).map((_, i) => (
        <g key={i}>
          <rect x={i * 160 + (ruido(i) - 0.5) * 6} y={-10} width={156} height={1100} fill={i % 2 ? (tom === 'quente' ? '#5a3620' : '#272d3f') : tom === 'quente' ? '#4e2f1c' : '#22283a'} stroke={TRACO} strokeWidth={5} />
          <ellipse cx={i * 160 + 60 + ruido(i + 3) * 40} cy={200 + ruido(i + 7) * 700} rx={16} ry={9} fill="none" stroke={TRACO} strokeWidth={3} opacity={0.45} />
          <circle cx={i * 160 + 18} cy={60} r={5} fill="#7b818c" stroke={TRACO} strokeWidth={2} />
          <circle cx={i * 160 + 18} cy={1020} r={5} fill="#7b818c" stroke={TRACO} strokeWidth={2} />
        </g>
      ))}
      {lampiao ? (
        <g transform={`rotate(${ang} 960 -40)`}>
          <circle cx={960} cy={300} r={520 * br} fill="url(#tp-luz)" />
          <line x1={960} y1={-40} x2={960} y2={230} stroke={TRACO} strokeWidth={6} />
          <path d="M925 230 H995 L985 250 H935 Z" fill="#4b4f58" stroke={TRACO} strokeWidth={5} />
          <path d="M935 250 Q920 300 940 340 H980 Q1000 300 985 250 Z" fill="#fff1c4" opacity={0.85} stroke={TRACO} strokeWidth={5} />
          <path d={`M960 ${282 + Math.sin(f / 3) * 3} Q972 305 960 322 Q948 305 960 ${282 + Math.sin(f / 3) * 3} Z`} fill="#ff9a3a" />
          <path d="M930 340 H990 L995 356 H925 Z" fill="#4b4f58" stroke={TRACO} strokeWidth={5} />
        </g>
      ) : null}
      {Array.from({length: 26}).map((_, i) => {
        const x = (ruido(i) * 1920 + f * (0.3 + ruido(i + 1) * 0.6)) % 1920;
        const y = (ruido(i + 20) * 1080 + Math.sin(f / 30 + i) * 30 + 1080) % 1080;
        return <circle key={i} cx={x} cy={y} r={2 + ruido(i + 5) * 3} fill="#fff1c4" opacity={0.25 + 0.25 * Math.sin(f / 15 + i)} />;
      })}
      <rect width={1920} height={1080} fill="url(#tp-vin)" />
    </svg>
  );
};

const pessoa = (id: string, x: number, chao: number, altura: number, estado: AtorPos['estado'], extra: Partial<AtorPos> = {}): AtorPos => ({
  id, x, chao, altura, estado, fala: false, olhar: 0, mascara: null, nome: nomeIA(id), disfarce: null, cor: corIA(id), dy: 0, sx: 1, sy: 1, visivel: true, semente: x % 17, foco: false, ...extra,
});

// ---------- ELEIÇÃO ----------
export const EleicaoView: React.FC<{v: VisualEleicao; f: number; dur: number; seed: number}> = ({v, f, dur, seed}) => {
  const votos = v.votos ?? {};
  const eleitores = Object.keys(votos);
  const ordem = (id: string) => {
    const i = PRESOS.indexOf(id);
    return i < 0 ? 99 : i;
  };
  const candidatos = Array.from(new Set(Object.values(votos))).sort((a, b) => ordem(a) - ordem(b));
  const total: Record<string, number> = {};
  for (const c of candidatos) total[c] = eleitores.filter((e) => votos[e] === c).length;
  const vencedora = v.vencedora ?? [...candidatos].sort((a, b) => total[b] - total[a])[0] ?? null;
  const n = Math.max(1, candidatos.length);
  const colW = Math.min(400, 1640 / n);
  const xc = (i: number) => 960 + (i - (n - 1) / 2) * colW;
  const nv = eleitores.length;
  const t0 = 26;
  const passo = clamp((dur * 0.6 - t0) / Math.max(1, nv), 10, 36);
  const VOO = 16;
  const tFim = t0 + nv * passo + VOO;
  const ganhou = f >= tFim + 6;
  const vx = (k: number) => 1180 + (k - (nv - 1) / 2) * Math.min(110, 1100 / Math.max(1, nv));
  const alt = Math.min(380, colW * 1.25);
  const cam = camFinal({x: 960, y: 560, z: 1}, f, dur, seed);
  return (
    <>
      <Mundo cam={cam}>
        <FundoMadeira f={f} />
        {candidatos.map((c, i) => {
          const venceu = ganhou && c === vencedora;
          const a = pessoa(c, xc(i), 840, alt, venceu ? 'sorriso' : ganhou ? 'desconfiada' : 'normal', {
            escuro: ganhou && !venceu ? 0.5 : 0, foco: venceu, olhar: 0, etiqueta: false, dy: venceu ? -Math.abs(Math.sin((f - tFim) / 5)) * 10 * (f - tFim < 40 ? 1 : 0) : 0,
          });
          const cont = eleitores.filter((e, k) => votos[e] === c && f >= t0 + k * passo + VOO).length;
          const ultimo = eleitores.reduce((m, e, k) => (votos[e] === c && f >= t0 + k * passo + VOO ? t0 + k * passo + VOO : m), -99);
          const pc = 1 + 0.35 * Math.max(0, 1 - (f - ultimo) / 10);
          const coroaY = venceu ? lerp(-300, 840 - alt * 0.9 + a.dy, saida(prog(f, tFim + 6, tFim + 22))) : 0;
          return (
            <React.Fragment key={c}>
              {venceu ? (
                <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0}}>
                  <g transform={`translate(${xc(i)} 620) rotate(${f * 0.8})`}>
                    {Array.from({length: 14}).map((_, j) => {
                      const ang = (j / 14) * Math.PI * 2;
                      return <polygon key={j} points={`0,0 ${Math.cos(ang - 0.08) * 900},${Math.sin(ang - 0.08) * 900} ${Math.cos(ang + 0.08) * 900},${Math.sin(ang + 0.08) * 900}`} fill="#ffe27a" opacity={0.18} />;
                    })}
                  </g>
                </svg>
              ) : null}
              <Ator a={a} frame={f} dona={c === 'sonnet'} />
              {venceu ? (
                <div style={{position: 'absolute', left: xc(i) - 60, top: coroaY - 80, transform: `rotate(${Math.sin(f / 8) * 4}deg)`}}>
                  <Coroa tam={120} frame={f} />
                </div>
              ) : null}
              {/* urna / placa de votos */}
              <div style={{position: 'absolute', left: xc(i) - colW * 0.42, top: 800, width: colW * 0.84, height: 200, background: 'linear-gradient(#a86d3c, #6b3f1f)', border: `6px solid ${TINTA}`, borderRadius: 14, boxShadow: '0 10px 0 rgba(0,0,0,0.45)', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center'}}>
                <div style={{position: 'absolute', top: 10, width: '50%', height: 12, background: TINTA, borderRadius: 6}} />
                <div style={{fontFamily: FONTE_T, fontSize: 104, lineHeight: 1, color: venceu ? '#ffd34d' : '#fff1c4', WebkitTextStroke: `4px ${TINTA}`, paintOrder: 'stroke fill', transform: `scale(${pc})`}}>{cont}</div>
                <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: 26, color: '#2a1608', background: '#f5e6c8', borderRadius: 8, padding: '0 12px', border: `3px solid ${corIA(c)}`}}>{nomeIA(c)}</div>
              </div>
            </React.Fragment>
          );
        })}
      </Mundo>
      {/* eleitores e cédulas voando */}
      <div style={{position: 'absolute', left: 700, right: 40, top: 26, textAlign: 'center', fontFamily: FONTE_T, fontSize: 80, color: '#ffe8b0', WebkitTextStroke: `4px ${TINTA}`, paintOrder: 'stroke fill', letterSpacing: 3, transform: `scale(${pop(f, 12)})`}}>ELEIÇÃO DE LÍDER</div>
      {eleitores.map((e, k) => {
        const tv = t0 + k * passo;
        const ativo = f >= tv - 4 && f < tv + VOO;
        return (
          <div key={e} style={{position: 'absolute', left: vx(k) - 36, top: 140, transform: `scale(${(ativo ? 1.2 : 1) * pop(f - k * 2, 10)}) translateY(${ativo ? -6 : 0}px)`, opacity: f > tv + VOO ? 0.55 : 1}}>
            <Rosto id={e} tam={72} />
          </div>
        );
      })}
      <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0, pointerEvents: 'none'}}>
        {eleitores.map((e, k) => {
          const tv = t0 + k * passo;
          const d = f - tv;
          if (d < 0 || d >= VOO) return null;
          const p = d / VOO;
          const ci = candidatos.indexOf(votos[e]);
          const ax = vx(k);
          const ay = 220;
          const bx = xc(ci);
          const by = 810;
          const x = lerp(ax, bx, p);
          const y = lerp(ay, by, p) - Math.sin(Math.PI * p) * 160;
          return (
            <g key={e} transform={`translate(${x} ${y}) rotate(${p * 540})`}>
              <rect x={-34} y={-22} width={68} height={44} rx={4} fill="#fffaf0" stroke={TINTA} strokeWidth={4} />
              <path d="M-20 -6 H20 M-20 6 H8" stroke={corIA(votos[e])} strokeWidth={5} strokeLinecap="round" />
            </g>
          );
        })}
      </svg>
      {ganhou && vencedora ? (
        <div style={{position: 'absolute', left: xc(candidatos.indexOf(vencedora)) - 200, width: 400, top: 650, display: 'flex', justifyContent: 'center'}}>
          <Carimbo texto="LÍDER!" d={f - tFim - 14} cor="#d4a017" fs={90} rot={-8} />
        </div>
      ) : null}
    </>
  );
};

// ---------- PLACAR ----------
const Confete: React.FC<{f: number; x0: number; x1: number; n?: number}> = ({f, x0, x1, n = 70}) => (
  <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0, pointerEvents: 'none'}}>
    {Array.from({length: n}).map((_, i) => {
      const x = x0 + ruido(i) * (x1 - x0) + Math.sin(f / 9 + i) * 20;
      const v = 4 + ruido(i + 30) * 5;
      const y = ((ruido(i + 60) * 1200 + f * v) % 1200) - 80;
      const cores = ['#ef4444', '#f59e0b', '#84cc16', '#3b82f6', '#8b5cf6', '#ffd34d'];
      return <rect key={i} x={x} y={y} width={14} height={8} fill={cores[i % cores.length]} transform={`rotate(${f * (3 + ruido(i) * 6) + i * 40} ${x + 7} ${y + 4})`} stroke={TINTA} strokeWidth={1.5} />;
    })}
  </svg>
);

const NomeChao: React.FC<{id: string; x: number}> = ({id, x}) => (
  <div style={{position: 'absolute', left: x, top: 992, transform: 'translateX(-50%)', background: '#f5e6c8', border: `4px solid ${corIA(id)}`, outline: `2px solid ${TINTA}`, borderRadius: 10, padding: '0 14px', fontFamily: FONTE, fontWeight: 800, fontSize: 24, color: '#2a1a0e', whiteSpace: 'nowrap'}}>
    {nomeIA(id)}
  </div>
);

export const PlacarView: React.FC<{v: VisualPlacar; f: number; dur: number; seed: number}> = ({v, f, dur, seed}) => {
  const sairam = v.sairam ?? [];
  const ficaram = v.ficaram ?? [];
  const venc = new Set(v.vencedores ?? []);
  const premios = (v.premios ?? []).slice(0, 6);
  const temA = sairam.length + ficaram.length > 0;
  const tA = temA ? (premios.length ? Math.max(60, Math.round(dur * 0.42)) : dur) : 0;
  const passo = premios.length ? clamp((dur - tA - 30) / premios.length, 16, 60) : 0;
  const cam = camFinal({x: 960, y: 560, z: 1}, f, dur, seed);
  const dimB = premios.length ? prog(f, tA - 6, tA + 8) : 0;
  const alt = 360;
  const xs = (lista: string[], a: number, b: number) => lista.map((_, i) => lerp(a, b, lista.length === 1 ? 0.5 : i / (lista.length - 1)));
  const xsS = xs(sairam, 170, 800);
  const xsF = xs(ficaram, 1140, 1760);
  return (
    <>
      <Mundo cam={cam}>
        <FundoMadeira f={f} lampiao={false} />
        {/* lado da porta (luz dourada) */}
        <div style={{position: 'absolute', left: 0, top: 0, width: 960, height: 1080, background: 'radial-gradient(ellipse at 480px 380px, rgba(255,240,180,0.85), rgba(255,200,90,0.35) 40%, rgba(0,0,0,0) 75%)'}} />
        <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0}}>
          <rect x={330} y={120} width={300} height={520} rx={12} fill="#fff6d0" stroke={TINTA} strokeWidth={14} />
          <path d={`M330 120 L${250 - Math.sin(f / 20) * 8} 160 L${250 - Math.sin(f / 20) * 8} 680 L330 640 Z`} fill="#7a4a28" stroke={TINTA} strokeWidth={10} strokeLinejoin="round" />
          {/* lado escuro com sombra da grade */}
          <rect x={960} y={0} width={960} height={1080} fill="#0c1424" opacity={0.55} />
          {Array.from({length: 8}).map((_, i) => (
            <polygon key={i} points={`${1080 + i * 110},0 ${1120 + i * 110},0 ${1180 + i * 115},1080 ${1120 + i * 115},1080`} fill="#000" opacity={0.25} />
          ))}
          <line x1={960} y1={0} x2={960} y2={1080} stroke={TINTA} strokeWidth={10} />
        </svg>
        {sairam.map((id, i) => {
          const a = pessoa(id, xsS[i], 980, alt, 'sorriso', {dy: -Math.abs(Math.sin((f + i * 6) / 6)) * 12, foco: venc.has(id), olhar: 0, etiqueta: false});
          return (
            <React.Fragment key={id}>
              <Ator a={a} frame={f} dona={id === 'sonnet'} />
              <NomeChao id={id} x={xsS[i]} />
              {venc.has(id) ? (
                <div style={{position: 'absolute', left: xsS[i] - 45, top: 980 - alt * 0.9 - 60 + a.dy, transform: `rotate(${Math.sin(f / 9 + i) * 6}deg)`}}>
                  <Coroa tam={90} frame={f} />
                </div>
              ) : null}
            </React.Fragment>
          );
        })}
        {ficaram.map((id, i) => (
          <React.Fragment key={id}>
            <Ator a={pessoa(id, xsF[i], 980, alt, 'chorando', {escuro: 0.35, olhar: -1, etiqueta: false})} frame={f} dona={id === 'sonnet'} />
            <NomeChao id={id} x={xsF[i]} />
          </React.Fragment>
        ))}
      </Mundo>
      {temA ? <Confete f={f} x0={0} x1={940} n={50} /> : null}
      <div style={{position: 'absolute', left: 120, top: 200, fontFamily: FONTE_T, fontSize: 96, color: '#ffd34d', WebkitTextStroke: `5px ${TINTA}`, paintOrder: 'stroke fill', transform: `rotate(-4deg) scale(${pop(f - 4, 12)})`, opacity: temA ? 1 : 0}}>SAÍRAM</div>
      <div style={{position: 'absolute', right: 120, top: 200, fontFamily: FONTE_T, fontSize: 96, color: '#c7d2fe', WebkitTextStroke: `5px ${TINTA}`, paintOrder: 'stroke fill', transform: `rotate(3deg) scale(${pop(f - 10, 12)})`, opacity: temA ? 1 : 0}}>FICARAM</div>
      {premios.length ? (
        <div style={{position: 'absolute', inset: 0, background: 'rgba(12,6,2,0.72)', opacity: dimB}}>
          {f >= tA ? <Confete f={f - tA} x0={0} x1={1920} n={80} /> : null}
          <div style={{position: 'absolute', left: 0, right: 0, top: 40, textAlign: 'center', fontFamily: FONTE_T, fontSize: 96, color: '#ffe8b0', WebkitTextStroke: `5px ${TINTA}`, paintOrder: 'stroke fill', letterSpacing: 4, transform: `scale(${pop(f - tA, 12)})`}}>OS PRÊMIOS</div>
          <div style={{position: 'absolute', left: 80, right: 80, top: 190, display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: 34}}>
            {premios.map((pr, k) => {
              const d = f - tA - 10 - k * passo;
              const p = pop(d, 13, 4.5);
              const sai = prog(f, dur - 8, dur);
              return (
                <div
                  key={k}
                  style={{
                    width: 520, height: 340, boxSizing: 'border-box', position: 'relative', transform: `translateY(${(1 - p) * 600}px) rotate(${(k % 2 ? 2 : -2) + Math.sin((f + k * 20) / 30)}deg) scale(${1 - sai * 0.2})`,
                    opacity: d < 0 ? 0 : 1 - sai, background: 'linear-gradient(#a86d3c, #6b3f1f)', border: `7px solid ${TINTA}`, borderRadius: 18, boxShadow: '0 14px 0 rgba(0,0,0,0.5)',
                    display: 'flex', flexDirection: 'column', alignItems: 'center', padding: '16px 20px',
                  }}
                >
                  <div style={{fontFamily: FONTE_T, fontSize: 42, color: '#ffd34d', WebkitTextStroke: `2.5px ${TINTA}`, paintOrder: 'stroke fill', textAlign: 'center', lineHeight: 1}}>{pr.titulo}</div>
                  <div style={{display: 'flex', alignItems: 'center', gap: 22, marginTop: 16}}>
                    <Rosto id={pr.id} tam={150} />
                    <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
                      <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 40, color: '#fff1c4', WebkitTextStroke: `5px ${TINTA}`, paintOrder: 'stroke fill'}}>{nomeIA(pr.id)}</div>
                      {pr.numero !== undefined && pr.numero !== null && pr.numero !== '' ? (
                        <div style={{fontFamily: FONTE_T, fontSize: 110, lineHeight: 1, color: '#7bff9a', WebkitTextStroke: `5px ${TINTA}`, paintOrder: 'stroke fill', transform: `scale(${1 + 0.3 * Math.max(0, 1 - (d - 10) / 10) * (d >= 10 ? 1 : 0)})`}}>{String(pr.numero)}</div>
                      ) : null}
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      ) : null}
    </>
  );
};

// ---------- TÍTULO ----------
export const TituloView: React.FC<{v: VisualTitulo; f: number; dur: number; seed: number}> = ({v, f, dur, seed}) => {
  const titulo = (v.titulo ?? '').toUpperCase();
  const len = titulo.length;
  const fs = len <= 12 ? 190 : len <= 22 ? 140 : len <= 34 ? 104 : 80;
  const desce = pop(f, 16, 3.8);
  const balanco = Math.sin(f / 22) * 2.2 * (0.4 + 0.6 * Math.max(0, 1 - f / 120));
  const sai = prog(f, dur - 8, dur);
  const cam = camFinal({x: 960, y: 540, z: 1}, f, dur, seed, {deriva: 0.1});
  const letras = titulo.split('');
  return (
    <>
      <Mundo cam={cam}>
        <FundoMadeira f={f} />
        <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 50% 55%, transparent 30%, rgba(0,0,0,0.45) 80%)'}} />
      </Mundo>
      <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: 1080, display: 'flex', justifyContent: 'center', transform: `translateY(${(1 - desce) * -900 + sai * -200}px)`, opacity: 1 - sai}}>
        <div style={{position: 'relative', marginTop: 200, transform: `rotate(${balanco}deg)`, transformOrigin: '50% -200px'}}>
          {/* cordas */}
          <svg width={1400} height={220} style={{position: 'absolute', left: '50%', top: -210, marginLeft: -700}}>
            <line x1={420} y1={0} x2={520} y2={220} stroke={TRACO} strokeWidth={9} />
            <line x1={980} y1={0} x2={880} y2={220} stroke={TRACO} strokeWidth={9} />
            <line x1={420} y1={0} x2={520} y2={220} stroke="#c9a46a" strokeWidth={4} strokeDasharray="10 6" />
            <line x1={980} y1={0} x2={880} y2={220} stroke="#c9a46a" strokeWidth={4} strokeDasharray="10 6" />
          </svg>
          <div style={{position: 'relative', padding: '40px 80px 46px', minWidth: 900, maxWidth: 1600, background: 'repeating-linear-gradient(0deg, rgba(0,0,0,0) 0 40px, rgba(60,30,10,0.35) 40px 44px), linear-gradient(#b67a44, #7a4a28)', border: `10px solid ${TINTA}`, borderRadius: 26, boxShadow: '0 22px 0 rgba(0,0,0,0.5), inset 0 8px 0 rgba(255,210,150,0.35)', textAlign: 'center'}}>
            {[{l: 18, t: 18}, {r: 18, t: 18}, {l: 18, b: 18}, {r: 18, b: 18}].map((q, i) => (
              <div key={i} style={{position: 'absolute', left: q.l, right: q.r, top: q.t, bottom: q.b, width: 18, height: 18, borderRadius: '50%', background: 'radial-gradient(circle at 35% 35%, #c9ced6, #4b4f58 70%)', border: `3px solid ${TINTA}`}} />
            ))}
            <div style={{fontFamily: FONTE_T, fontSize: fs, lineHeight: 1.02, letterSpacing: 4, color: '#ffe8b0', WebkitTextStroke: `${fs * 0.045}px ${TINTA}`, paintOrder: 'stroke fill', textShadow: `0 ${fs * 0.05}px 0 ${TINTA}`}}>
              {letras.map((c, i) => {
                const p = pop(f - 10 - i * 1.6, 10, 4.5);
                return (
                  <span key={i} style={{display: 'inline-block', transform: `translateY(${(1 - p) * -80}px) scale(${p}) rotate(${Math.sin(i * 1.7) * 4}deg)`, whiteSpace: 'pre'}}>
                    {c}
                  </span>
                );
              })}
            </div>
            {v.sub ? (
              <div style={{marginTop: 18, fontFamily: FONTE, fontWeight: 900, fontSize: 46, color: '#fff7e6', WebkitTextStroke: `6px ${TINTA}`, paintOrder: 'stroke fill', opacity: prog(f, 18 + len * 1.6, 30 + len * 1.6), transform: `translateY(${(1 - prog(f, 18 + len * 1.6, 30 + len * 1.6)) * 30}px)`}}>
                {v.sub}
              </div>
            ) : null}
          </div>
        </div>
      </div>
    </>
  );
};

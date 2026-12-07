// HUD do "Porão" (canto superior esquerdo): placa de madeira com DIA x/7 · RODADA, cadeado com os 4 dígitos
// já descobertos (rodinhas que giram quando um dígito novo aparece), VAGAS na porta e mini rostos de quem está vivo.
import React from 'react';
import {TRACO} from './estilo';
import {Broche, Rosto} from './AtoresPorao';
import {clamp, FONTE, FONTE_T, HudPorao, pop, prog, TINTA} from './tiposPorao';

const digitosDe = (s?: string): (string | null)[] => {
  const c = (s ?? '____').padEnd(4, '_').slice(0, 4).split('');
  return c.map((x) => (/[0-9]/.test(x) ? x : null));
};

const Rodinha: React.FC<{dig: string | null; novo: boolean; f: number; i: number}> = ({dig, novo, f, i}) => {
  const gira = novo && f < 26 + i * 3;
  const brilho = novo ? Math.max(0, 1 - Math.max(0, f - 26 - i * 3) / 20) : 0;
  const rolo = gira ? (f * 1.7 + i * 3) % 10 : 0;
  const off = gira ? (rolo % 1) * 56 : 0;
  const mostra = gira ? String(Math.floor(rolo)) : dig ?? '?';
  return (
    <div
      style={{
        position: 'relative', width: 44, height: 60, borderRadius: 8, overflow: 'hidden', border: `3px solid ${TINTA}`,
        background: 'linear-gradient(#8a6a40, #f1dfb2 30%, #fff4d6 50%, #f1dfb2 70%, #8a6a40)',
        boxShadow: brilho > 0 ? `0 0 ${18 * brilho}px ${8 * brilho}px rgba(255,210,80,${brilho})` : 'none',
      }}
    >
      <div style={{position: 'absolute', left: 0, right: 0, top: 6 - off, textAlign: 'center', fontFamily: FONTE_T, fontSize: 44, lineHeight: 1.1, color: dig || gira ? '#24140a' : 'rgba(36,20,10,0.35)'}}>
        {mostra}
      </div>
      <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(rgba(0,0,0,0.35), transparent 30%, transparent 70%, rgba(0,0,0,0.35))'}} />
    </div>
  );
};

export const HudPoraoView: React.FC<{hud: HudPorao; prev: HudPorao | null; elenco: string[]; f: number}> = ({hud, prev, elenco, f}) => {
  const dig = digitosDe(hud.digitos);
  const digAnt = prev ? digitosDe(prev.digitos) : dig;
  const vivos = new Set(hud.vivos ?? elenco);
  const vivosAnt = new Set(prev?.vivos ?? hud.vivos ?? elenco);
  const vagas = typeof hud.vagas === 'number' ? hud.vagas : 4;
  const balanco = Math.sin(f / 50) * 0.6;
  const liderNovo = !!hud.lider && prev?.lider !== hud.lider;
  return (
    <div style={{position: 'absolute', left: 20, top: 14, pointerEvents: 'none'}}>
      <div
        style={{
          position: 'relative', display: 'flex', alignItems: 'center', gap: 16, padding: '10px 22px 10px 26px', transform: `rotate(${balanco}deg)`, transformOrigin: '50% 0',
          background: 'repeating-linear-gradient(0deg, rgba(0,0,0,0) 0 16px, rgba(60,30,10,0.3) 16px 18px), linear-gradient(#a86d3c, #7a4a28)',
          border: `5px solid ${TINTA}`, borderRadius: 12, boxShadow: '0 8px 0 rgba(0,0,0,0.45), inset 0 4px 0 rgba(255,210,150,0.3)',
        }}
      >
        {[{l: 7, t: 7}, {r: 7, t: 7}, {l: 7, b: 7}, {r: 7, b: 7}].map((q, i) => (
          <div key={i} style={{position: 'absolute', left: q.l, right: q.r, top: q.t, bottom: q.b, width: 9, height: 9, borderRadius: '50%', background: '#4b4f58', border: `2px solid ${TINTA}`}} />
        ))}
        <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', lineHeight: 1}}>
          <div style={{fontFamily: FONTE_T, fontSize: 46, color: '#fff1c4', WebkitTextStroke: `2.5px ${TINTA}`, paintOrder: 'stroke fill', letterSpacing: 1}}>
            {hud.dia && hud.dia > 0 ? `DIA ${hud.dia}/7` : 'INÍCIO'}
          </div>
          {hud.rodada ? <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: 18, color: '#2a1608', background: '#f5e6c8', borderRadius: 6, padding: '1px 8px', marginTop: 3}}>RODADA {hud.rodada}</div> : null}
        </div>
        {/* cadeado com as 4 rodinhas */}
        <div style={{position: 'relative', paddingTop: 20}}>
          <svg width={210} height={36} viewBox="0 0 210 36" style={{position: 'absolute', left: 0, top: -8}}>
            <path d="M60 36 V20 Q60 4 105 4 Q150 4 150 20 V36" fill="none" stroke={TINTA} strokeWidth={14} />
            <path d="M60 36 V20 Q60 4 105 4 Q150 4 150 20 V36" fill="none" stroke="#9aa0aa" strokeWidth={7} />
          </svg>
          <div style={{position: 'relative', display: 'flex', gap: 5, padding: '6px 8px', background: 'linear-gradient(#5b616c, #33373e)', border: `4px solid ${TINTA}`, borderRadius: 10}}>
            {dig.map((d, i) => (
              <Rodinha key={i} dig={d} novo={!!d && !digAnt[i]} f={f} i={i} />
            ))}
          </div>
        </div>
        <div style={{display: 'flex', alignItems: 'center', gap: 8}}>
          <svg width={34} height={50} viewBox="0 0 34 50">
            <rect x={3} y={3} width={28} height={44} rx={3} fill="#5a3620" stroke={TINTA} strokeWidth={4} />
            <rect x={8} y={8} width={18} height={34} fill="#ffd37a" opacity={0.85} />
            <circle cx={23} cy={27} r={3} fill={TRACO} />
          </svg>
          <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', lineHeight: 1}}>
            <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: 16, color: '#f5e6c8'}}>VAGAS</div>
            <div style={{fontFamily: FONTE_T, fontSize: 44, color: '#7bff9a', WebkitTextStroke: `2.5px ${TINTA}`, paintOrder: 'stroke fill'}}>{vagas}</div>
          </div>
        </div>
        {typeof hud.radios === 'number' ? (
          <div style={{display: 'flex', alignItems: 'center', gap: 8, marginLeft: 4}}>
            <svg width={34} height={50} viewBox="0 0 34 50">
              <line x1={22} y1={14} x2={28} y2={2} stroke={TINTA} strokeWidth={4} strokeLinecap="round" />
              <rect x={4} y={12} width={24} height={36} rx={5} fill="#3f3f46" stroke={TINTA} strokeWidth={4} />
              <rect x={9} y={18} width={14} height={9} rx={2} fill={(hud.radios ?? 0) > (prev?.radios ?? 0) && f % 16 < 8 ? '#ff6a2a' : '#7bff9a'} />
              <circle cx={16} cy={37} r={4} fill="#9aa0aa" />
            </svg>
            <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', lineHeight: 1}}>
              <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: 16, color: '#f5e6c8'}}>RÁDIOS</div>
              <div style={{fontFamily: FONTE_T, fontSize: 44, color: '#ffb04a', WebkitTextStroke: `2.5px ${TINTA}`, paintOrder: 'stroke fill',
                transform: `scale(${(hud.radios ?? 0) > (prev?.radios ?? 0) ? 1 + 0.35 * Math.max(0, 1 - f / 14) : 1})`}}>{hud.radios}</div>
            </div>
          </div>
        ) : null}
      </div>
      {/* mini rostos */}
      <div style={{display: 'flex', gap: 8, marginTop: 12, marginLeft: 8}}>
        {elenco.map((id, i) => {
          const vivo = vivos.has(id);
          const morreuAgora = !vivo && vivosAnt.has(id);
          const x = morreuAgora ? clamp(f / 15, 0, 1) : vivo ? 0 : 1;
          const treme = morreuAgora && f < 20 ? Math.sin(f * 2.5) * 4 : 0;
          const ehLider = hud.lider === id;
          const pb = ehLider ? (liderNovo ? pop(f - 6 - i, 12) : 1) : 0;
          return (
            <div key={id} style={{position: 'relative', transform: `translateX(${treme}px) scale(${vivo ? 1 : 0.86})`, opacity: vivo ? 1 : 0.75}}>
              <div style={{filter: vivo ? undefined : `grayscale(${Math.min(1, x + 0.2)})`}}>
                <Rosto id={id} tam={52} />
              </div>
              {x > 0 ? (
                <svg width={52} height={52} viewBox="0 0 52 52" style={{position: 'absolute', left: 0, top: 0}}>
                  <path d={`M10 10 L${10 + 32 * clamp(x * 2, 0, 1)} ${10 + 32 * clamp(x * 2, 0, 1)}`} stroke="#dc2626" strokeWidth={7} strokeLinecap="round" />
                  {x > 0.5 ? <path d={`M42 10 L${42 - 32 * clamp(x * 2 - 1, 0, 1)} ${10 + 32 * clamp(x * 2 - 1, 0, 1)}`} stroke="#dc2626" strokeWidth={7} strokeLinecap="round" /> : null}
                </svg>
              ) : null}
              {pb > 0 ? (
                <div style={{position: 'absolute', right: -10, top: -14 - (1 - Math.min(1, pb)) * 40, transform: `scale(${pb})`, opacity: prog(pb, 0, 0.3)}}>
                  <Broche tam={24} frame={f} />
                </div>
              ) : null}
            </div>
          );
        })}
      </div>
    </div>
  );
};

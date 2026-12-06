// Quadro animado "QUEM VOTOU EM QUEM" (votacao da casa no sigilo).
// Cada voto entra voando, um por vez, na linha do alvo; o contador sobe e a mais votada acende no fim.
// ZERO emojis: tudo em SVG/CSS.
import React from 'react';
import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {CabecaIA, IconeBalanca} from './AvataresParedao';
import type {CaixaRet} from './HudParedao';
import {cl, CONTORNO, ElencoIA, FONTE, FONTE_MONO, getIA, PAINEL, type VotoAnimado} from './tipos';

export const QuadroVotos: React.FC<{
  titulo: string;
  sub?: string | null;
  votos: VotoAnimado[];
  dur: number;
  box: CaixaRet;
  elencoMap: Record<string, ElencoIA>;
}> = ({titulo, sub, votos, dur, box, elencoMap}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const ent = spring({frame: f, fps, config: {damping: 14, stiffness: 140}});
  const saida = interpolate(f, [dur - 10, dur], [1, 0], cl);

  // Alvos na ordem do total final (maior primeiro)
  const totalFinal: Record<string, number> = {};
  for (const v of votos) totalFinal[v.para] = (totalFinal[v.para] ?? 0) + (v.peso ?? 1);
  const alvos = Object.keys(totalFinal).sort((a, b) => totalFinal[b] - totalFinal[a]);
  const ultimoVoto = Math.max(0, ...votos.map((v) => v.at));
  const tudoChegou = f >= ultimoVoto + 14;
  const maxTotal = Math.max(1, ...Object.values(totalFinal));
  const alturaLinha = Math.min(150, (box.height - 130) / Math.max(1, alvos.length) - 12);
  const cab = Math.max(52, Math.min(84, alturaLinha - 26));

  return (
    <div
      style={{
        position: 'absolute',
        ...box,
        ...PAINEL,
        border: '3.5px solid #f59e0b',
        background: 'linear-gradient(180deg, rgba(30,22,8,0.96), rgba(8,10,22,0.97))',
        padding: '16px 22px',
        boxSizing: 'border-box',
        display: 'flex',
        flexDirection: 'column',
        gap: 12,
        transform: `scale(${0.82 + 0.18 * ent}) translateY(${(1 - ent) * 40}px)`,
        opacity: Math.min(ent, saida),
        zIndex: 30,
      }}
    >
      <div style={{display: 'flex', alignItems: 'center', justifyContent: 'space-between', borderBottom: '2px solid rgba(255,255,255,0.14)', paddingBottom: 8}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 12}}>
          <IconeBalanca size={30} cor="#fbbf24" />
          <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 32, color: '#fef08a', letterSpacing: 1.4, ...CONTORNO(3)}}>{titulo}</span>
        </div>
        {sub ? (
          <span style={{fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 17, color: '#fde68a', background: 'rgba(245,158,11,0.18)', borderRadius: 8, padding: '4px 12px'}}>
            {sub}
          </span>
        ) : null}
      </div>

      <div style={{display: 'flex', flexDirection: 'column', gap: 12, flex: 1, justifyContent: 'center'}}>
        {alvos.map((alvo) => {
          const ia = getIA(alvo, elencoMap);
          const meus = votos.filter((v) => v.para === alvo);
          const chegados = meus.filter((v) => f >= v.at);
          const total = chegados.reduce((acc, v) => acc + (v.peso ?? 1), 0);
          const ultimo = chegados.length ? Math.max(...chegados.map((v) => v.at)) : -99;
          const pop = f - ultimo < 12 ? 1 + 0.4 * (1 - (f - ultimo) / 12) : 1;
          const lider = tudoChegou && totalFinal[alvo] === maxTotal;
          const pulso = 0.5 + 0.5 * Math.sin(f / 5);
          return (
            <div
              key={alvo}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: 16,
                height: alturaLinha,
                background: lider ? 'linear-gradient(90deg, rgba(220,38,38,0.32), rgba(34,16,54,0.82))' : 'rgba(34,16,54,0.78)',
                border: `3px solid ${lider ? '#ef4444' : 'rgba(255,255,255,0.14)'}`,
                borderRadius: 14,
                padding: '0 16px',
                boxShadow: lider ? `0 0 ${18 + pulso * 16}px rgba(239,68,68,0.55)` : undefined,
              }}
            >
              <CabecaIA id={alvo} size={cab} f={f} borda={lider ? '#ef4444' : ia.cor} humor={lider ? 'traido' : 'desconfiado'} elencoMap={elencoMap} />
              <div style={{width: 170, flex: 'none'}}>
                <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 28, color: '#fff', lineHeight: 1.05, ...CONTORNO(2)}}>{ia.apelido}</div>
                {lider ? (
                  <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 14, color: '#fecaca', letterSpacing: 1}}>MAIS VOTADA</div>
                ) : null}
              </div>
              {/* Votos chegando */}
              <div style={{flex: 1, display: 'flex', alignItems: 'center', gap: 10, position: 'relative', height: '100%'}}>
                <div
                  style={{
                    position: 'absolute',
                    left: 0,
                    top: '50%',
                    height: 10,
                    marginTop: -5,
                    borderRadius: 6,
                    width: `${(total / maxTotal) * 100}%`,
                    background: `linear-gradient(90deg, ${ia.cor}55, ${ia.cor})`,
                    opacity: 0.45,
                  }}
                />
                {meus.map((v, k) => {
                  const d = f - v.at;
                  if (d < 0) return null;
                  const s = spring({frame: d, fps, config: {damping: 11, stiffness: 170}});
                  const voo = (1 - s) * 260;
                  return (
                    <div key={`${v.de}_${k}`} style={{position: 'relative', transform: `translate(${voo}px, ${-voo * 0.45}px) scale(${0.4 + 0.6 * s})`, opacity: Math.min(1, s * 1.6)}}>
                      <CabecaIA id={v.de} size={cab - 10} f={f + k * 7} humor="desconfiado" elencoMap={elencoMap} />
                      {(v.peso ?? 1) > 1 ? (
                        <span style={{position: 'absolute', right: -10, top: -10, fontFamily: FONTE, fontWeight: 900, fontSize: 16, color: '#0b1020', background: '#ec4899', border: '2px solid #fff', borderRadius: 8, padding: '0 6px'}}>
                          x{v.peso}
                        </span>
                      ) : null}
                      {v.marca ? (
                        <span style={{position: 'absolute', left: '50%', bottom: -18, transform: 'translateX(-50%)', whiteSpace: 'nowrap', fontFamily: FONTE, fontWeight: 900, fontSize: 15, color: '#fff', background: '#dc2626', border: '2px solid #fff', borderRadius: 7, padding: '2px 8px'}}>
                          {v.marca}
                        </span>
                      ) : null}
                    </div>
                  );
                })}
              </div>
              <div style={{width: 92, flex: 'none', textAlign: 'right', fontFamily: FONTE, fontWeight: 900, fontSize: 58, color: lider ? '#fca5a5' : '#fde047', lineHeight: 1, transform: `scale(${pop})`, ...CONTORNO(4)}}>
                {total}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
